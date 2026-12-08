#!/usr/bin/env python3
"""Race Code toolkit: extract, audit, settle and evaluate the daily RaceMetrics Cards.

Standard library only, so it runs in any fresh cloud session.

  rc.py extract CARD.html --date YYYY-MM-DD [--slug SLUG] [--stage evening|final]
  rc.py results-sql --date YYYY-MM-DD           # SQL for the RaceMetrics run_query tool
  rc.py settle --date YYYY-MM-DD --results R.json [R2.json ...]
  rc.py evaluate [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--out report.md]
  rc.py blend [--from ...] [--to ...]            # fits market vs model weights on settled days

Data lives in <repo>/race-code-data/ (override with RC_DATA). Probabilities in the card are
percentages; everything here converts them to 0-1 and renormalises over runners that ran.
"""
import argparse, csv, datetime as dt, json, math, os, random, re, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DATA = os.environ.get("RC_DATA", os.path.join(REPO, "race-code-data"))
CARDS, SETTLED, REPORTS = (os.path.join(DATA, d) for d in ("cards", "settled", "reports"))
LEDGER = os.path.join(DATA, "ledger.csv")
COMMISSION = 0.02
EPS = 1e-6

# Runner fields kept from the card (card key -> our name). Missing keys become None:
# the card's schema changes between days, so never assume a field exists.
KEEP = {
    "hid": "hid", "h": "horse", "c": "cloth", "d": "draw", "t": "trainer", "j": "jockey",
    "ev": "price", "eve": "evening_price", "mv": "move_factor",
    "mkp": "p_market", "dp": "p_data", "dpure": "p_data_pure", "rmp": "p_rmp", "cons": "p_cons",
    "evx": "edge", "agree": "agree", "bb": "best_rank", "opp": "oppose_rank",
    "plc": "p_place", "ewok": "ew_flag", "rel": "reliability", "relb": "reliability_band",
    "plead": "p_lead", "sty": "style", "score": "star_score", "dslr": "days_off",
    "ofr": "official_rating", "pwr": "power_rank", "ins": "hidden_form",
}
PROB_FIELDS = ["p_market", "p_data", "p_data_pure", "p_rmp", "p_cons"]


def die(msg):
    sys.exit("rc.py: " + msg)


def ensure_dirs():
    for d in (CARDS, SETTLED, REPORTS):
        os.makedirs(d, exist_ok=True)


def js_const(text, name):
    m = re.search(r"const %s\s*=\s*" % re.escape(name), text)
    if not m:
        return None
    try:
        return json.JSONDecoder().raw_decode(text, m.end())[0]
    except ValueError:
        return None


def ffloat(v):
    try:
        f = float(v)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- extract + audit
def cmd_extract(a):
    ensure_dirs()
    text = open(a.card, encoding="utf-8").read()
    D = js_const(text, "D")
    if not isinstance(D, list) or not D:
        die("no race data (const D) found in %s" % a.card)
    track = js_const(text, "L")
    model_block = js_const(text, "M")  # Card Builder contract: model, blend and thresholds used
    h1 = re.search(r"<h1>(.*?)</h1>", text, re.S)
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    races = []
    for r in D:
        runners = []
        for x in r.get("runners", []):
            row = {v: x.get(k) for k, v in KEEP.items()}
            for p in PROB_FIELDS:
                f = ffloat(row[p])
                row[p] = None if f is None else f / 100.0
            runners.append(row)
        races.append({
            "race_id": r.get("id"), "time": r.get("time"), "course": r.get("course"),
            "irish": r.get("irl"), "name": r.get("name"), "type": r.get("type"),
            "class": r.get("cls"), "handicap": r.get("hcp"), "furlongs": r.get("fur"),
            "model": r.get("model"), "template": r.get("tpl"), "pace_shape": (r.get("pacef") or {}).get("shape"),
            "grade": (r.get("fc") or {}).get("grade"), "ew": r.get("ew"), "non_runners": r.get("nrs"),
            "runners": runners,
        })
    card = {
        "date": a.date, "slug": a.slug, "stage": a.stage,
        "extracted_at": dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds") + "Z",
        "header": h1.group(1).strip() if h1 else None, "title": title.group(1).strip() if title else None,
        "races": races, "track_record": track, "model_block": model_block,
    }
    issues = audit(card)
    card["audit"] = issues
    out = os.path.join(CARDS, "%s.json" % a.date)
    if os.path.exists(out) and not a.force:
        old = json.load(open(out))
        if old.get("stage") == "final" and a.stage != "final":
            die("%s already holds the final card; pass --force to overwrite with an earlier stage" % out)
    json.dump(card, open(out, "w"), indent=1, default=str)
    n = sum(len(r["runners"]) for r in races)
    print("wrote %s: %d races, %d runners, stage %s" % (out, len(races), n, a.stage))
    print("AUDIT: %d issue(s)" % len(issues))
    for i in issues:
        print(" - [%s] %s" % (i["severity"], i["msg"]))


def audit(card):
    """Pre-publication checks. Every rule here exists because a real card broke it."""
    out = []
    add = lambda sev, msg: out.append({"severity": sev, "msg": msg})
    races = card["races"]
    runners = [x for r in races for x in r["runners"]]
    day = dt.date.fromisoformat(card["date"])
    dayname = day.strftime("%A")
    for label in ("header", "title"):
        s = card.get(label) or ""
        if s and dayname.lower() not in s.lower():
            add("HIGH", "%s says %r but the card is for %s %s" % (label, s, dayname, card["date"]))
    m = re.search(r"(\d+)\s+races", card.get("header") or "")
    if m and int(m.group(1)) != len(races):
        add("HIGH", "header says %s races; data holds %d" % (m.group(1), len(races)))
    courses = {r["course"] for r in races}
    words = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
    m = re.search(r"(\w+)\s+meetings", card.get("header") or "")
    if m and words.get(m.group(1).lower()) not in (None, len(courses)):
        add("MEDIUM", "header says %s meetings; data has %d (%s)" % (m.group(1), len(courses), ", ".join(sorted(courses))))
    rmp_n = sum(x["p_rmp"] is not None for x in runners)
    if rmp_n == 0:
        sev = "HIGH" if card.get("stage") == "final" else "INFO"
        add(sev, "no RMP on any runner (RMP is struck about 07:30-08:00 UK); best bets cannot qualify and "
                 "any 'oppose' flags rest on the data price alone")
        if any(x["oppose_rank"] for x in runners):
            add("HIGH", "%d bets to oppose published without RMP: the rules require the combined chance"
                % sum(bool(x["oppose_rank"]) for x in runners))
    elif rmp_n < len(runners):
        add("MEDIUM", "RMP missing on %d of %d runners" % (len(runners) - rmp_n, len(runners)))
    for r in races:
        tag = "%s %s" % (r["time"], r["course"])
        for p in ("p_cons", "p_data", "p_market"):
            vals = [x[p] for x in r["runners"] if x[p] is not None]
            if vals and abs(sum(vals) - 1) > 0.03:
                add("MEDIUM", "%s: %s sums to %.3f, not 1" % (tag, p, sum(vals)))
        for x in r["runners"]:
            pr = ffloat(x["price"])
            if pr is not None and pr <= 1.0:
                add("HIGH", "%s %s: price %.2f is not a valid decimal price" % (tag, x["horse"], pr))
            if x["best_rank"] and (x["p_rmp"] is None or not x["agree"]):
                add("HIGH", "%s %s is a best bet without data-RMP agreement" % (tag, x["horse"]))
            if x["best_rank"] and pr and pr > 21.0:
                add("HIGH", "%s %s is a best bet at %.2f, above the 21.0 cap" % (tag, x["horse"], pr))
            if x["oppose_rank"] and pr and pr > 4.5:
                add("HIGH", "%s %s opposed at %.2f, above the 4.5 cap" % (tag, x["horse"], pr))
    M = card.get("model_block")
    if not isinstance(M, dict):
        add("MEDIUM", "no model block (const M): the card does not record the model, blend and thresholds "
                      "it used, so its data price cannot be tracked (see card-builder-instructions.md)")
    else:
        if M.get("card_date") and M["card_date"] != card["date"]:
            add("HIGH", "model block card_date %s does not match %s" % (M["card_date"], card["date"]))
        if not M.get("spec_version"):
            add("MEDIUM", "model block has no spec_version")
    nb = sum(bool(x["best_rank"]) for x in runners)
    if card.get("stage") == "final" and rmp_n and nb == 0:
        add("INFO", "RMP present but no best bets qualified: check whether the 10%/10% thresholds are too tight")
    return out


# ---------------------------------------------------------------- results SQL
# Compact on purpose: the reply passes through the agent's context before it is saved, so one
# row per race, each runner "hid:W|L|N:bsp" (W won, L lost, N non-runner; BSP decimal, stake in).
RESULT_SQL = """SELECT hir.HIR_RNo AS r, STRING_AGG(CONCAT(hir.HIR_HNo, ':',
  CASE WHEN ISNULL(hir.HIR_NonRunner,0)=1 THEN 'N' WHEN hir.HIR_Won=1 THEN 'W' ELSE 'L' END, ':',
  CASE WHEN hir.HIR_BSP > 0 THEN CAST(ROUND(hir.HIR_BSP + 1.0, 2) AS DECIMAL(9,2)) END), ' ') AS x
FROM NEW_HIR hir INNER JOIN NEW_RH rh ON rh.RH_RNo = hir.HIR_RNo
WHERE rh.RH_Results = 1 AND hir.HIR_RNo IN (%s)
GROUP BY hir.HIR_RNo"""


def load_card(date):
    p = os.path.join(CARDS, "%s.json" % date)
    if not os.path.exists(p):
        die("no extracted card for %s (run extract first)" % date)
    return json.load(open(p))


def cmd_results_sql(a):
    card = load_card(a.date)
    chunks, cur, n = [], [], 0
    for r in card["races"]:
        k = len(r["runners"]) + 2  # allow for late declarations / reserves
        if cur and n + k > 450:
            chunks.append(cur); cur, n = [], 0
        cur.append(r["race_id"]); n += k
    if cur:
        chunks.append(cur)
    for i, ids in enumerate(chunks, 1):
        print("-- query %d of %d (save the reply as results-%d.json)" % (i, len(chunks), i))
        print(RESULT_SQL % ", ".join(str(x) for x in ids))
        print()


# ---------------------------------------------------------------- settle
def load_results(paths):
    """Accepts the run_query reply ({"rows": [...]}) or a bare list, in compact or long form."""
    out = {}
    for p in paths:
        d = json.load(open(p))
        for row in (d["rows"] if isinstance(d, dict) else d):
            if "x" in row:
                for tok in (row["x"] or "").split():
                    hid, st, bsp = (tok.split(":") + ["", ""])[:3]
                    out[(int(row["r"]), int(hid))] = {"nr": st == "N", "won": 1 if st == "W" else 0,
                                                      "pos": 1 if st == "W" else None, "bsp": ffloat(bsp)}
            else:
                r = dict(row)
                r.setdefault("race_id", r.get("r")); r.setdefault("hid", r.get("h"))
                r.setdefault("won", r.get("w")); r.setdefault("p_rmp_raw", r.get("rmp"))
                out[(int(r["race_id"]), int(r["hid"]))] = r
    return out


def renorm(vals):
    s = sum(v for v in vals if v is not None)
    return [None if v is None or s <= 0 else v / s for v in vals]


def cmd_settle(a):
    ensure_dirs()
    card = load_card(a.date)
    res = load_results(a.results)
    out_rows, missing = [], 0
    for r in card["races"]:
        ran = []
        for x in r["runners"]:
            rr = res.get((int(r["race_id"]), int(x["hid"])))
            if rr is None:
                missing += 1
                continue
            if int(rr.get("nr") or 0):
                continue  # non-runner: dropped, field renormalised below
            ran.append((x, rr))  # fallers, pulled-up etc. ran and lost
        if not ran or not any(int(rr.get("won") or 0) for _, rr in ran):
            continue  # unresulted or void race
        # Renormalise each probability over runners that actually ran
        cols = {p: renorm([x[p] for x, _ in ran]) for p in PROB_FIELDS}
        bsp_imp = renorm([1 / ffloat(rr["bsp"]) if ffloat(rr.get("bsp")) else None for _, rr in ran])
        rmp_live = renorm([ffloat(rr.get("p_rmp_raw")) for _, rr in ran])
        for i, (x, rr) in enumerate(ran):
            won = int(rr.get("won") or 0)
            bsp = ffloat(rr.get("bsp")); price = ffloat(x["price"])
            row = {
                "date": card["date"], "race_id": r["race_id"], "time": r["time"], "course": r["course"],
                "type": r["type"], "handicap": r["handicap"], "model": r["model"], "field": len(ran),
                "hid": x["hid"], "horse": x["horse"], "pos": rr.get("pos"), "won": won,
                "price": price, "bsp": bsp,
                "p_bsp": bsp_imp[i], "p_rmp_live": rmp_live[i],
                "best_rank": x["best_rank"], "oppose_rank": x["oppose_rank"],
                "reliability_band": x["reliability_band"], "agree": x["agree"],
                "edge": x["edge"], "hidden_form": "|".join(x["hidden_form"] or []),
            }
            for p in PROB_FIELDS:
                row[p] = cols[p][i]
            # Closing-line value: positive = the card's price beat Betfair SP
            row["clv"] = math.log(price / bsp) if price and bsp else None
            if x["best_rank"] and bsp:
                row["pl_best_bsp"] = (bsp - 1) * (1 - COMMISSION) if won else -1.0
                row["pl_best_price"] = (price - 1) if (won and price) else -1.0
            if x["oppose_rank"] and bsp:
                row["pl_lay_bsp"] = -(bsp - 1) if won else (1 - COMMISSION)
            out_rows.append(row)
    if not out_rows:
        die("nothing settled: are the results in yet? (Betfair SP appears the morning after racing)")
    fields = sorted({k for r in out_rows for k in r}, key=lambda k: (k not in ("date", "race_id", "time", "course"), k))
    p = os.path.join(SETTLED, "%s.csv" % a.date)
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(out_rows)
    summ = day_summary(out_rows, card)
    write_ledger(summ)
    print("settled %s: %d runners in %d races (%d card runners had no result row)"
          % (a.date, len(out_rows), len({r['race_id'] for r in out_rows}), missing))
    print(json.dumps(summ, indent=1))


def day_summary(rows, card):
    best = [r for r in rows if r.get("pl_best_bsp") is not None]
    opp = [r for r in rows if r.get("pl_lay_bsp") is not None]
    ll = {p: logloss(rows, p) for p in PROB_FIELDS + ["p_bsp"]}
    return {
        "date": card["date"], "slug": card.get("slug"), "stage": card.get("stage"),
        "races": len({r["race_id"] for r in rows}), "runners": len(rows),
        "best_n": len(best), "best_wins": sum(r["won"] for r in best),
        "best_exp": round(sum(r["p_bsp"] or 0 for r in best), 3),
        "best_pl_bsp": round(sum(r["pl_best_bsp"] for r in best), 2),
        "best_clv": round(mean([r["clv"] for r in best if r["clv"] is not None]) or 0, 4),
        "opp_n": len(opp), "opp_wins": sum(r["won"] for r in opp),
        "opp_exp": round(sum(r["p_bsp"] or 0 for r in opp), 3),
        "opp_pl_lay": round(sum(r["pl_lay_bsp"] for r in opp), 2),
        **{"ll_" + k[2:]: (round(v[0], 4) if v else None) for k, v in ll.items()},
        "audit_high": sum(1 for i in card.get("audit", []) if i["severity"] == "HIGH"),
    }


def write_ledger(summ):
    rows = []
    if os.path.exists(LEDGER):
        rows = [r for r in csv.DictReader(open(LEDGER)) if r["date"] != summ["date"]]
    rows.append({k: summ[k] for k in summ})
    rows.sort(key=lambda r: r["date"])
    fields = list(summ.keys())
    with open(LEDGER, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore"); w.writeheader(); w.writerows(rows)


# ---------------------------------------------------------------- evaluation
def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def races_of(rows):
    g = defaultdict(list)
    for r in rows:
        g[(r["date"], r["race_id"])].append(r)
    return g


def logloss(rows, p):
    """Mean winner log loss per race for probability column p, over races where p covers the field."""
    vals = []
    for _, rr in races_of(rows).items():
        if any(x.get(p) in (None, "") for x in rr):
            continue
        w = [x for x in rr if int(x["won"])]
        if len(w) != 1:
            continue
        vals.append(-math.log(max(float(w[0][p]), EPS)))
    return (mean(vals), len(vals)) if vals else None


def paired(rows, p, q):
    """Per-race log-loss difference p minus q: mean, SE, n. Negative means p is sharper."""
    diffs = []
    for _, rr in races_of(rows).items():
        if any(x.get(p) in (None, "") or x.get(q) in (None, "") for x in rr):
            continue
        w = [x for x in rr if int(x["won"])]
        if len(w) != 1:
            continue
        diffs.append(-math.log(max(float(w[0][p]), EPS)) + math.log(max(float(w[0][q]), EPS)))
    n = len(diffs)
    if n < 2:
        return None
    m = sum(diffs) / n
    sd = math.sqrt(sum((d - m) ** 2 for d in diffs) / (n - 1))
    return m, sd / math.sqrt(n), n


def ae_bands(rows, p, bands=((0, .05), (.05, .1), (.1, .2), (.2, .35), (.35, 1.01))):
    out = []
    for lo, hi in bands:
        b = [r for r in rows if r.get(p) not in (None, "") and lo <= float(r[p]) < hi]
        if not b:
            continue
        exp = sum(float(r[p]) for r in b); won = sum(int(r["won"]) for r in b)
        out.append((lo, hi, len(b), won, exp, won / exp if exp else None))
    return out


def boot_ci(vals, n=4000, seed=7):
    if len(vals) < 2:
        return None
    rnd = random.Random(seed)
    sims = sorted(sum(rnd.choice(vals) for _ in vals) for _ in range(n))
    return sims[int(.025 * n)], sims[int(.975 * n)]


def load_settled(frm, to):
    rows = []
    if not os.path.isdir(SETTLED):
        return rows
    for fn in sorted(os.listdir(SETTLED)):
        d = fn[:-4]
        if not fn.endswith(".csv") or (frm and d < frm) or (to and d > to):
            continue
        for r in csv.DictReader(open(os.path.join(SETTLED, fn))):
            for k, v in r.items():
                if v == "":
                    r[k] = None
            rows.append(r)
    return rows


def cmd_evaluate(a):
    rows = load_settled(a.frm, a.to)
    if not rows:
        die("no settled days in range")
    days = sorted({r["date"] for r in rows})
    L = []
    say = L.append
    say("# Race Code review: %s to %s" % (days[0], days[-1]))
    say("")
    say("%d settled days, %d races, %d runners. Generated %s UTC by rc.py evaluate."
        % (len(days), len(races_of(rows)), len(rows), dt.datetime.now(dt.timezone.utc).replace(tzinfo=None).strftime("%Y-%m-%d %H:%M")))
    say("")
    say("## 1. Calibration: winner log loss per race (lower is better)")
    say("")
    say("| Probability | Races | Log loss | vs Betfair SP (mean diff, SE) | vs card market |")
    say("|---|---|---|---|---|")
    names = {"p_bsp": "Betfair SP (benchmark, known only at the off)", "p_market": "Card market (margin removed)",
             "p_data": "Data price (blended)", "p_data_pure": "Data price (pure)", "p_rmp": "RMP (card)",
             "p_cons": "Consensus (data+RMP)", "p_rmp_live": "RMP (from connector)"}
    for p in ["p_bsp", "p_market", "p_cons", "p_data", "p_data_pure", "p_rmp", "p_rmp_live"]:
        ll = logloss(rows, p)
        if not ll:
            continue
        d1 = paired(rows, p, "p_bsp") if p != "p_bsp" else None
        d2 = paired(rows, p, "p_market") if p not in ("p_bsp", "p_market") else None
        f = lambda d: "%+.4f (%.4f, n=%d)" % d if d else "–"
        say("| %s | %d | %.4f | %s | %s |" % (names[p], ll[1], ll[0], f(d1), f(d2)))
    say("")
    say("A difference smaller than twice its SE is noise. Beating the card market is the bar for "
        "adding information; beating Betfair SP is rare and would be remarkable.")
    say("")
    say("## 2. A/E by the model's own chance (consensus)")
    say("")
    say("| Chance band | Runners | Wins | Expected | A/E |")
    say("|---|---|---|---|---|")
    for lo, hi, n, w, e, ae in ae_bands(rows, "p_cons"):
        say("| %.0f-%.0f%% | %d | %d | %.1f | %s |" % (lo * 100, min(hi, 1) * 100, n, w, e, "%.2f" % ae if ae else "–"))
    say("")
    say("Read against the Betfair SP bands below: a model that is right should match its own expectation, "
        "and where it disagrees with the market it should be the one nearer the truth.")
    say("")
    say("| BSP chance band | Runners | Wins | Expected | A/E |")
    say("|---|---|---|---|---|")
    for lo, hi, n, w, e, ae in ae_bands(rows, "p_bsp"):
        say("| %.0f-%.0f%% | %d | %d | %.1f | %s |" % (lo * 100, min(hi, 1) * 100, n, w, e, "%.2f" % ae if ae else "–"))
    say("")
    say("## 3. Where the model disagrees with the market")
    say("")
    say("Runners whose consensus chance is at least 25% above / below the card market's, settled at Betfair SP "
        "after 2% commission. A/E is against BSP-implied chance.")
    say("")
    say("| Group | Bets | Wins | A/E vs BSP | Level-stake P/L (BSP) | 95% bootstrap | Mean CLV |")
    say("|---|---|---|---|---|---|---|")
    def grp(label, sel):
        if not sel:
            return
        pl = [((float(r["bsp"]) - 1) * (1 - COMMISSION) if int(r["won"]) else -1.0) for r in sel if r["bsp"]]
        exp = sum(float(r["p_bsp"]) for r in sel if r["p_bsp"])
        w = sum(int(r["won"]) for r in sel)
        ci = boot_ci(pl)
        say("| %s | %d | %d | %s | %+.2f | %s | %s |" % (
            label, len(pl), w, "%.2f" % (w / exp) if exp else "–", sum(pl),
            "%+.1f to %+.1f" % ci if ci else "–",
            "%+.3f" % mean([float(r["clv"]) for r in sel if r["clv"]]) if any(r["clv"] for r in sel) else "–"))
    have = [r for r in rows if r["p_cons"] and r["p_market"]]
    grp("Model >= 1.25x market", [r for r in have if float(r["p_cons"]) >= 1.25 * float(r["p_market"])])
    grp("Model <= 0.80x market", [r for r in have if float(r["p_cons"]) <= 0.80 * float(r["p_market"])])
    grp("Published best bets", [r for r in rows if r["best_rank"]])
    say("")
    opp = [r for r in rows if r["oppose_rank"] and r["bsp"]]
    if opp:
        pl = [(-(float(r["bsp"]) - 1) if int(r["won"]) else 1 - COMMISSION) for r in opp]
        exp = sum(float(r["p_bsp"]) for r in opp if r["p_bsp"]); w = sum(int(r["won"]) for r in opp)
        ci = boot_ci(pl)
        say("Bets to oppose (laid at BSP): %d bets, %d won (expected %.1f, A/E %.2f, below 1 is good), "
            "lay P/L %+.2f, 95%% bootstrap %s." % (len(opp), w, exp, w / exp if exp else float("nan"), sum(pl),
                                                    "%+.1f to %+.1f" % ci if ci else "–"))
        say("")
    say("## 4. Reliability bands")
    say("")
    say("| Band | Runners | Log-loss gap, consensus minus market (per runner-race) |")
    say("|---|---|---|")
    for band in ("low", "medium", "high"):
        sel = [r for r in rows if r["reliability_band"] == band and r["p_cons"] and r["p_market"]]
        if sel:
            w = [r for r in sel if int(r["won"])]
            gap = mean([-math.log(max(float(r["p_cons"]), EPS)) + math.log(max(float(r["p_market"]), EPS)) for r in w])
            say("| %s | %d | %s (winners: %d) |" % (band, len(sel), "%+.3f" % gap if gap is not None else "–", len(w)))
    say("")
    say("## 5. Ledger")
    say("")
    if os.path.exists(LEDGER):
        lr = [r for r in csv.DictReader(open(LEDGER)) if (not a.frm or r["date"] >= a.frm) and (not a.to or r["date"] <= a.to)]
        say("| Date | Races | Best n/wins (exp) | Best P/L BSP | Oppose n/wins (exp) | Lay P/L | LL cons | LL market | LL BSP | Audit HIGH |")
        say("|---|---|---|---|---|---|---|---|---|---|")
        for r in lr:
            say("| %s | %s | %s/%s (%s) | %s | %s/%s (%s) | %s | %s | %s | %s | %s |" % (
                r["date"], r["races"], r["best_n"], r["best_wins"], r["best_exp"], r["best_pl_bsp"],
                r["opp_n"], r["opp_wins"], r["opp_exp"], r["opp_pl_lay"], r.get("ll_cons"), r.get("ll_market"),
                r.get("ll_bsp"), r.get("audit_high")))
    say("")
    say("Small-sample warning: with fewer than ~300 bets or ~500 races nothing here is proof. "
        "Treat movements as leads to test on the historical data, not as results.")
    text = "\n".join(L) + "\n"
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        open(a.out, "w").write(text)
        print("wrote", a.out)
    print(text)


# ---------------------------------------------------------------- blend fit
def cmd_blend(a):
    """Fit p ∝ market^a · model^b (conditional logit, Newton) on settled races.

    Tells you how much weight the model deserves beside the market. The card currently blends
    linearly 75% data / 25% market; a fitted b near 0 means the model adds little."""
    rows = load_settled(a.frm, a.to)
    model = a.model
    races = []
    for _, rr in races_of(rows).items():
        if any(not x.get("p_market") or not x.get(model) for x in rr):
            continue
        if sum(int(x["won"]) for x in rr) != 1:
            continue
        races.append([(math.log(max(float(x["p_market"]), EPS)), math.log(max(float(x[model]), EPS)), int(x["won"])) for x in rr])
    if len(races) < 30:
        die("only %d usable races: need 30+ (and 500+ before acting on it)" % len(races))

    def ll_grad_hess(beta, which):
        ll = 0.0; g = [0.0] * len(which); H = [[0.0] * len(which) for _ in which]
        for race in races:
            xs = [[r[i] for i in which] for r in race]
            u = [sum(b * x for b, x in zip(beta, xv)) for xv in xs]
            m = max(u); e = [math.exp(v - m) for v in u]; s = sum(e); p = [v / s for v in e]
            xbar = [sum(p[k] * xs[k][j] for k in range(len(xs))) for j in range(len(which))]
            for k, r in enumerate(race):
                if r[2]:
                    ll += u[k] - m - math.log(s)
                    for j in range(len(which)):
                        g[j] += xs[k][j] - xbar[j]
            for j in range(len(which)):
                for l in range(len(which)):
                    H[j][l] -= sum(p[k] * (xs[k][j] - xbar[j]) * (xs[k][l] - xbar[l]) for k in range(len(xs)))
        return ll, g, H

    def fit(which, start):
        beta = list(start)
        for _ in range(50):
            ll, g, H = ll_grad_hess(beta, which)
            if len(which) == 1:
                step = [g[0] / H[0][0]]
            else:
                det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
                step = [(H[1][1] * g[0] - H[0][1] * g[1]) / det, (-H[1][0] * g[0] + H[0][0] * g[1]) / det]
            beta = [b - s for b, s in zip(beta, step)]
            if max(abs(s) for s in step) < 1e-7:
                break
        ll, g, H = ll_grad_hess(beta, which)
        if len(which) == 1:
            se = [math.sqrt(-1 / H[0][0])]
        else:
            det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
            se = [math.sqrt(-H[1][1] / det), math.sqrt(-H[0][0] / det)]
        return beta, se, ll

    b1, s1, ll1 = fit([0], [1.0])
    b2, s2, ll2 = fit([0, 1], [1.0, 0.0])
    n = len(races)
    print("Races: %d (model column %s)" % (n, model))
    print("Market only:      a=%.3f (SE %.3f)                 mean LL %.4f" % (b1[0], s1[0], -ll1 / n))
    print("Market + model:   a=%.3f (SE %.3f)  b=%.3f (SE %.3f)  mean LL %.4f" % (b2[0], s2[0], b2[1], s2[1], -ll2 / n))
    print("Model weight z = %.2f; likelihood-ratio chi2(1) = %.2f" % (b2[1] / s2[1], 2 * (ll2 - ll1)))
    print("In-sample fit on few races: a lead for proposals, never a reason to change the card on its own.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    e = sp.add_parser("extract"); e.add_argument("card"); e.add_argument("--date", required=True)
    e.add_argument("--slug"); e.add_argument("--stage", default="final", choices=["evening", "final"])
    e.add_argument("--force", action="store_true"); e.set_defaults(f=cmd_extract)
    q = sp.add_parser("results-sql"); q.add_argument("--date", required=True); q.set_defaults(f=cmd_results_sql)
    s = sp.add_parser("settle"); s.add_argument("--date", required=True); s.add_argument("--results", nargs="+", required=True)
    s.set_defaults(f=cmd_settle)
    v = sp.add_parser("evaluate"); v.add_argument("--from", dest="frm"); v.add_argument("--to")
    v.add_argument("--out"); v.set_defaults(f=cmd_evaluate)
    b = sp.add_parser("blend"); b.add_argument("--from", dest="frm"); b.add_argument("--to")
    b.add_argument("--model", default="p_cons", choices=["p_cons", "p_data", "p_data_pure", "p_rmp", "p_rmp_live"])
    b.set_defaults(f=cmd_blend)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()

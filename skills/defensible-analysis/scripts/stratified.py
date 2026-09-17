#!/usr/bin/env python3
"""
Stratified two-group comparison for observational data with a market- or
model-implied baseline.

Built for the pattern that keeps recurring in Ed's work: two groups (A and B),
a rate outcome, an "expected" benchmark per group, and a stratifying control
variable. Horse Race Base A/E-by-OR-band exports are the canonical input, but
anything with the shape (stratum, n, successes, actual/expected ratio) works —
fund cohorts vs a benchmark, regions vs a model, anything.

What it does that a naive read of the same table does not:

  1. Confidence intervals on the DIFFERENCE, not two overlapping intervals.
  2. Equivalence testing (TOST) against a stated margin, so a null result
     becomes "we can rule out anything larger than X" rather than "not
     significant".
  3. Direct standardisation — reweights each group onto the other's stratum
     distribution, because an unadjusted aggregate ratio silently carries the
     composition of the group's own strata.
  4. Inverse-variance meta-analysis across strata, with I-squared, instead of
     counting how many strata cleared p<.05.
  5. Holm-Bonferroni on the per-stratum tests.
  6. A design-effect multiplier for clustering (rides share jockeys, trainers
     and races; naive binomial standard errors are too narrow).

Usage:
    python3 stratified.py data.csv --margin 0.05 --deff 2.0
    python3 stratified.py --demo

CSV columns (header required; win_pct accepted in place of wins):
    stratum,a_n,a_wins,a_ae,b_n,b_wins,b_ae
Optional: a_win_pct / b_win_pct instead of a_wins / b_wins.
"""

import argparse
import csv
import math
import sys
from dataclasses import dataclass

Z95 = 1.959963985


# ---------------------------------------------------------------- primitives

def wilson_ci(k, n, z=Z95):
    """Wilson score interval for a proportion. Behaves at k=0 and k=n."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (centre - half, centre + half)


def prop_diff_ci(k1, n1, k2, n2, deff=1.0, z=Z95):
    """CI on p1 - p2 (Wald with a design-effect multiplier on the variance)."""
    if n1 == 0 or n2 == 0:
        return (float("nan"),) * 3
    p1, p2 = k1 / n1, k2 / n2
    var = deff * (p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    se = math.sqrt(var)
    d = p1 - p2
    return (d, d - z * se, d + z * se)


def prop_diff_p(k1, n1, k2, n2, deff=1.0):
    """Two-sided p-value for p1 - p2, pooled-variance z test."""
    if n1 == 0 or n2 == 0:
        return float("nan")
    p = (k1 + k2) / (n1 + n2)
    if p in (0.0, 1.0):
        return 1.0
    se = math.sqrt(deff * p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    z = (k1 / n1 - k2 / n2) / se
    return 2 * (1 - _norm_cdf(abs(z)))


def _norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def ae_se(wins, expwins, deff=1.0):
    """
    Standard error of an actual/expected ratio.

    Treats the numerator as Poisson and the denominator as fixed, which is the
    right first approximation when 'expected' comes from market prices rather
    than from the same sample. deff inflates it for clustering.
    """
    if expwins <= 0 or wins <= 0:
        return float("nan")
    return math.sqrt(deff * wins) / expwins


def tost(diff, se, margin, z=Z95):
    """
    Two one-sided tests for equivalence. Returns (p_equivalence, conclusion).

    Equivalence is declared when the whole 90% CI (the conventional TOST
    interval for a 5% one-sided test) sits inside +/- margin.
    """
    if se != se or se == 0:
        return (float("nan"), "indeterminate")
    p_lo = 1 - _norm_cdf((diff + margin) / se)   # H0: diff <= -margin
    p_hi = _norm_cdf((diff - margin) / se)       # H0: diff >= +margin
    p = max(p_lo, p_hi)
    lo, hi = diff - 1.6448536 * se, diff + 1.6448536 * se
    if lo > -margin and hi < margin:
        verdict = "equivalent within margin"
    elif lo > margin or hi < -margin:
        verdict = "difference exceeds margin"
    else:
        verdict = "inconclusive - cannot rule out a difference of this size"
    return (p, verdict)


def holm(pvals):
    """Holm-Bonferroni adjusted p-values, order preserved."""
    idx = sorted(range(len(pvals)), key=lambda i: pvals[i])
    m = len(pvals)
    out = [0.0] * m
    running = 0.0
    for rank, i in enumerate(idx):
        adj = min(1.0, (m - rank) * pvals[i])
        running = max(running, adj)
        out[i] = running
    return out


def sign_test(pos, neg):
    """Exact two-sided sign test."""
    n = pos + neg
    if n == 0:
        return float("nan")
    k = max(pos, neg)
    tail = sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n
    return min(1.0, 2 * tail)


# ---------------------------------------------------------------- data model

@dataclass
class Stratum:
    label: str
    a_n: int
    a_wins: float
    a_ae: float
    b_n: int
    b_wins: float
    b_ae: float

    @property
    def a_exp(self):
        return self.a_wins / self.a_ae if self.a_ae else float("nan")

    @property
    def b_exp(self):
        return self.b_wins / self.b_ae if self.b_ae else float("nan")

    def usable(self, min_wins):
        return self.a_wins >= min_wins and self.b_wins >= min_wins


def load_csv(path):
    strata = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            def wins(side):
                if row.get(f"{side}_wins"):
                    return float(row[f"{side}_wins"])
                return float(row[f"{side}_n"]) * float(row[f"{side}_win_pct"]) / 100
            strata.append(Stratum(
                label=row["stratum"],
                a_n=int(float(row["a_n"])), a_wins=wins("a"), a_ae=float(row["a_ae"]),
                b_n=int(float(row["b_n"])), b_wins=wins("b"), b_ae=float(row["b_ae"]),
            ))
    return strata


# ---------------------------------------------------------------- the report

def standardise(strata, onto):
    """
    Direct standardisation of each group's A/E onto a common stratum mix.

    Weights are the reference group's expected wins in each stratum, which is
    the correct weight for an A/E because an aggregate A/E is already an
    expected-wins-weighted mean of its strata.
    """
    def weighted(ae_of, weight_of):
        num = den = 0.0
        for s in strata:
            w = weight_of(s)
            ae = ae_of(s)
            if w != w or ae != ae or w <= 0:
                continue
            num += ae * w
            den += w
        return num / den if den else float("nan")

    wa = lambda s: s.a_exp
    wb = lambda s: s.b_exp
    ref = wa if onto == "a" else wb
    return (weighted(lambda s: s.a_ae, ref), weighted(lambda s: s.b_ae, ref))


def meta_fixed(strata, deff, min_wins):
    """Inverse-variance fixed-effect pool of per-stratum A/E differences."""
    num = den = 0.0
    parts = []
    for s in strata:
        if not s.usable(min_wins):
            continue
        sa, sb = ae_se(s.a_wins, s.a_exp, deff), ae_se(s.b_wins, s.b_exp, deff)
        if sa != sa or sb != sb:
            continue
        d, v = s.a_ae - s.b_ae, sa * sa + sb * sb
        if v <= 0:
            continue
        num += d / v
        den += 1 / v
        parts.append((s.label, d, v))
    if not parts:
        return None
    pooled = num / den
    se = math.sqrt(1 / den)
    Q = sum((d - pooled) ** 2 / v for _, d, v in parts)
    df = len(parts) - 1
    i2 = max(0.0, (Q - df) / Q) * 100 if Q > 0 else 0.0
    return pooled, se, Q, df, i2, len(parts)


def report(strata, margin, deff, min_wins, name_a, name_b):
    W = 78
    def rule(ch="-"):
        print(ch * W)

    A_n = sum(s.a_n for s in strata)
    B_n = sum(s.b_n for s in strata)
    A_w = sum(s.a_wins for s in strata)
    B_w = sum(s.b_wins for s in strata)
    A_e = sum(s.a_exp for s in strata)
    B_e = sum(s.b_exp for s in strata)
    A_ae, B_ae = A_w / A_e, B_w / B_e

    print()
    rule("=")
    print(f"STRATIFIED COMPARISON   {name_a} (A) vs {name_b} (B)")
    print(f"strata={len(strata)}  equivalence margin=+/-{margin}  design effect={deff}")
    rule("=")

    # --- 1. aggregate rates
    print("\n1. AGGREGATE RATES")
    print(f"   A: n={A_n:>10,}  successes={A_w:>10,.0f}  rate={A_w/A_n*100:6.3f}%")
    print(f"   B: n={B_n:>10,}  successes={B_w:>10,.0f}  rate={B_w/B_n*100:6.3f}%")
    d, lo, hi = prop_diff_ci(A_w, A_n, B_w, B_n, deff)
    p = prop_diff_p(A_w, A_n, B_w, B_n, deff)
    print(f"   difference = {d*100:+.3f} pp   95% CI [{lo*100:+.3f}, {hi*100:+.3f}]   p={p:.2g}")
    print(f"   relative:  A/B = {(A_w/A_n)/(B_w/B_n):.4f}")

    # --- 2. what the baseline already expected
    print("\n2. IMPLIED BASELINE PER OBSERVATION  (mean of implied probabilities)")
    pa, pb = A_e / A_n * 100, B_e / B_n * 100
    print(f"   A: {pa:6.3f}%     B: {pb:6.3f}%     ratio A/B = {pa/pb:.4f}")
    print(f"   Compare with the raw rate ratio above. If the two ratios match, the")
    print(f"   whole raw gap is accounted for by the baseline's prior assessment.")
    print(f"   NB: report THIS, not the arithmetic mean of odds - the mean of a")
    print(f"   skewed odds distribution is dominated by its tail.")
    book = 1 / A_ae
    print(f"\n   Implied book from A/E: {book:.4f}  (~{(book-1)*100:.1f}% overround)")
    if book > 1.05:
        print(f"   -> 'Expected' looks UN-NORMALISED. Fine for a like-for-like")
        print(f"      comparison; NOT fine if the groups face different field sizes.")

    # --- 3. A/E difference with CI and equivalence
    print("\n3. ACTUAL/EXPECTED  (the market- or model-adjusted comparison)")
    sa, sb = ae_se(A_w, A_e, deff), ae_se(B_w, B_e, deff)
    sed = math.hypot(sa, sb)
    dae = A_ae - B_ae
    print(f"   A: {A_ae:.4f} (SE {sa:.4f})     B: {B_ae:.4f} (SE {sb:.4f})")
    print(f"   difference = {dae:+.4f}   95% CI [{dae-Z95*sed:+.4f}, {dae+Z95*sed:+.4f}]")
    print(f"   as a share of A/E: {dae/B_ae*100:+.2f}%  "
          f"(CI +/-{Z95*sed/B_ae*100:.2f}%)")
    pe, verdict = tost(dae, sed, margin)
    print(f"   TOST vs margin {margin}: p={pe:.3g}  ->  {verdict.upper()}")
    print(f"   Read as: the data rule out any adjusted difference larger than")
    print(f"   about {Z95*sed:.3f} in A/E units, in either direction.")

    # --- 4. composition
    print("\n4. DIRECT STANDARDISATION  (removes the stratum-mix difference)")
    a_on_a, b_on_a = standardise(strata, "a")
    a_on_b, b_on_b = standardise(strata, "b")
    print(f"   on A's mix:  A={a_on_a:.4f}  B={b_on_a:.4f}   diff {a_on_a-b_on_a:+.4f}")
    print(f"   on B's mix:  A={a_on_b:.4f}  B={b_on_b:.4f}   diff {a_on_b-b_on_b:+.4f}")
    unadj = dae
    avg = ((a_on_a - b_on_a) + (a_on_b - b_on_b)) / 2
    print(f"   unadjusted diff {unadj:+.4f}  ->  standardised diff {avg:+.4f}")
    if abs(avg - unadj) > 0.5 * Z95 * sed:
        print(f"   -> COMPOSITION MATTERS. The unadjusted figure is the wrong")
        print(f"      headline; quote the standardised one and say which mix.")
    else:
        print(f"   -> Composition is not driving the aggregate.")

    # --- 5. per-stratum
    print("\n5. PER-STRATUM  (Holm-adjusted; strata with <"
          f"{min_wins} successes either side excluded from tests)")
    usable = [s for s in strata if s.usable(min_wins)]
    raws = [prop_diff_p(s.a_wins, s.a_n, s.b_wins, s.b_n, deff) for s in usable]
    adjs = holm(raws) if raws else []
    print(f"   {'stratum':<10}{'A rate':>9}{'B rate':>9}{'raw p':>9}{'Holm p':>9}"
          f"{'A A/E':>8}{'B A/E':>8}{'dA/E':>9}")
    for s, rp, ap in zip(usable, raws, adjs):
        print(f"   {s.label:<10}{s.a_wins/s.a_n*100:>8.2f}%{s.b_wins/s.b_n*100:>8.2f}%"
              f"{rp:>9.3g}{ap:>9.3g}{s.a_ae:>8.2f}{s.b_ae:>8.2f}"
              f"{s.a_ae-s.b_ae:>+9.3f}")
    sig_raw = sum(1 for p in raws if p < .05)
    sig_adj = sum(1 for p in adjs if p < .05)
    print(f"   rate difference significant: {sig_raw}/{len(usable)} raw, "
          f"{sig_adj}/{len(usable)} after Holm")
    rpos = sum(1 for s in usable if s.a_wins / s.a_n > s.b_wins / s.b_n)
    rneg = len(usable) - rpos
    print(f"   rate direction: A>B in {rpos}, B>A in {rneg}"
          f"   sign test p={sign_test(rpos, rneg):.4f}")
    print("   -> Counting how many strata clear p<.05 is fragile: it moves with")
    print("      the stratum width, the multiplicity correction and the design")
    print("      effect. Directional consistency and the pooled estimate do not.")

    # --- 6. direction and pooling
    print("\n6. POOLED A/E DIFFERENCE ACROSS STRATA")
    pos = sum(1 for s in usable if s.a_ae > s.b_ae)
    neg = sum(1 for s in usable if s.a_ae < s.b_ae)
    print(f"   direction: A>B in {pos}, B>A in {neg}, tied {len(usable)-pos-neg}"
          f"   sign test p={sign_test(pos, neg):.3f}")
    m = meta_fixed(strata, deff, min_wins)
    if m:
        pooled, se, Q, df, i2, k = m
        print(f"   inverse-variance pool over {k} strata:")
        print(f"     pooled dA/E = {pooled:+.4f}  95% CI "
              f"[{pooled-Z95*se:+.4f}, {pooled+Z95*se:+.4f}]  z={pooled/se:.2f}")
        print(f"     Q={Q:.1f} df={df}  I2={i2:.0f}%"
              f"  ({'no' if i2 < 25 else 'material'} heterogeneity across strata)")
        pe2, v2 = tost(pooled, se, margin)
        print(f"     TOST vs margin {margin}: {v2}")

    print("\n7. WHAT THIS STILL CANNOT TELL YOU")
    print("   A/E parity is consistent with BOTH 'no real difference' AND 'a real")
    print("   difference the baseline already prices correctly'. Nothing in this")
    print("   output separates those two. Say so in the report, every time.")
    rule("=")
    print()


# ---------------------------------------------------------------- demo data

DEMO = [
    # GB Flat, female vs male jockeys by Official Rating band.
    # Reconstructed from the published summary table (A/E to 2dp, win% to 2dp),
    # so treat the low-order digits as approximate.
    ("<45",    1274,  2.36, 0.73,   8197,  2.64, 0.71),
    ("45-49", 13916,  5.40, 0.80,  76855,  6.01, 0.80),
    ("50-54", 11584,  8.41, 0.86,  80556,  8.82, 0.84),
    ("55-59", 12527,  8.73, 0.82, 100265,  9.70, 0.83),
    ("60-64", 12268,  9.65, 0.86, 112042, 10.39, 0.85),
    ("65-69", 11084, 10.05, 0.84, 118325, 11.08, 0.86),
    ("70-74",  9268, 11.17, 0.89, 114488, 12.03, 0.86),
    ("75-79",  6901, 11.65, 0.93, 102259, 12.73, 0.87),
    ("80-84",  4932, 10.54, 0.85,  78836, 12.89, 0.87),
    ("85-89",  3377, 10.13, 0.89,  58298, 11.91, 0.87),
    ("90-94",  1754,  9.18, 0.82,  40540, 10.44, 0.84),
    ("95-99",   987,  9.32, 0.89,  29715, 10.22, 0.85),
    ("100-104",  558, 10.39, 0.92,  21396, 11.22, 0.86),
    ("105-109",  305,  9.84, 0.77,  14867, 13.88, 0.88),
    ("110-114",   77, 16.88, 0.97,   8494, 16.15, 0.87),
    ("115-119",   38, 13.16, 0.64,   3006, 19.89, 0.88),
    ("120+",      12, 41.67, 1.03,    991, 34.81, 0.96),
]


def demo_strata():
    return [Stratum(lab, an, an * ap / 100, aae, bn, bn * bp / 100, bae)
            for lab, an, ap, aae, bn, bp, bae in DEMO]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", nargs="?", help="input CSV")
    ap.add_argument("--demo", action="store_true",
                    help="run on the GB Flat jockey-sex data")
    ap.add_argument("--margin", type=float, default=0.05,
                    help="equivalence margin in A/E units (default 0.05). "
                         "SET THIS DELIBERATELY - it is the smallest difference "
                         "you would call practically meaningful.")
    ap.add_argument("--deff", type=float, default=1.0,
                    help="design effect for clustering (try 1.5-2.5 when "
                         "observations share jockeys, trainers or races)")
    ap.add_argument("--min-wins", type=int, default=5,
                    help="minimum successes per side for a stratum to be tested")
    ap.add_argument("--name-a", default="Group A")
    ap.add_argument("--name-b", default="Group B")
    args = ap.parse_args()

    if args.demo:
        strata = demo_strata()
        args.name_a = args.name_a if args.name_a != "Group A" else "Female"
        args.name_b = args.name_b if args.name_b != "Group B" else "Male"
    elif args.csv:
        strata = load_csv(args.csv)
    else:
        ap.error("give a CSV path or --demo")

    report(strata, args.margin, args.deff, args.min_wins, args.name_a, args.name_b)


if __name__ == "__main__":
    sys.exit(main())

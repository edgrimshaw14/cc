# How to judge the card and any change to it

## Metrics

| Metric | What it answers | Where |
|---|---|---|
| Winner log loss per race, paired vs card market and vs BSP | Does the card's chance know more than the price? | `rc.py evaluate` §1 |
| A/E by chance band (model and BSP) | Is it calibrated; where is it over- or under-confident? | §2 |
| Disagreement groups at BSP, bootstrap CI, CLV | Does disagreeing with the market make money? | §3 |
| Best bets back P/L, opposes lay P/L (BSP, 2% commission) | The published product | §3, ledger |
| Blend fit `p ∝ market^a · model^b` | How much weight the model earns beside the market | `rc.py blend` |

Paired differences: a gap smaller than about twice its SE is noise. Beating the **card market**
is the bar for adding information. Beating **Betfair SP** would be remarkable (it is the sharpest
price there is); it is a benchmark, never a selection input.

## Gates for a proposal (stop at the first failure)

0. **Hypothesis card**: mechanism in racing terms; who misprices and why; the price available at
   decision time; windows fixed before looking; search width counted.
1. **Information**: on the long history (§ Long-history checks), the change improves log loss
   against the evening market by at least 2 SE, in each of two separate periods.
2. **Stability**: same sign by period, by Flat/Jumps, GB/Ireland where samples allow.
3. **Money**: the selection rule it implies is above breakeven at BSP after commission on unseen
   races, not carried by one horse, course or month. Report A/E with its interval; trust A/E over
   ROI when they disagree.
4. **Execution**: the price exists when the card is published; no reliance on BOG.
5. **Forward**: after approval, the ledger is watched against a pre-set kill rule (changelog).

Verdicts: REJECT, RESEARCH LEAD, READY FOR DECISION, APPROVED, LIVE, REVERSED. Never "proven".

## Dating a card (titles are by weekday and have been wrong)

```sql
SELECT MIN(rh.RH_DateTime) AS first_off, MAX(rh.RH_DateTime) AS last_off, COUNT(*) AS races
FROM NEW_RH rh WHERE rh.RH_RNo IN (<first, middle and last race_id from the card>)
```

## Long-history checks (server-side, one summary row per period: cheap on quota)

RMP exists from 30 Jul 2026, so always split into at least two periods and quote both.

**A. Log loss: RMP vs evening market vs BSP** (run 8 Dec 2026; results in backlog RC-001)

```sql
WITH f AS (
  SELECT hir.HIR_RNo AS r, hir.HIR_Won AS w,
    CAST(mp.MP_Prob AS FLOAT) / NULLIF(SUM(CAST(mp.MP_Prob AS FLOAT)) OVER (PARTITION BY hir.HIR_RNo),0) AS prmp,
    srs.SRS_EveDevigProb / NULLIF(SUM(srs.SRS_EveDevigProb) OVER (PARTITION BY hir.HIR_RNo),0) AS peve,
    (1.0/(hir.HIR_BSP+1.0)) / NULLIF(SUM(1.0/(hir.HIR_BSP+1.0)) OVER (PARTITION BY hir.HIR_RNo),0) AS pbsp,
    SUM(CASE WHEN mp.MP_Prob IS NULL OR srs.SRS_EveDevigProb IS NULL OR hir.HIR_BSP IS NULL OR hir.HIR_BSP<=0
        THEN 1 ELSE 0 END) OVER (PARTITION BY hir.HIR_RNo) AS bad,
    rh.RH_DateTime AS dtm
  FROM NEW_HIR hir INNER JOIN NEW_RH rh ON rh.RH_RNo = hir.HIR_RNo
  LEFT JOIN ModelPrices mp ON mp.MP_RNo = hir.HIR_RNo AND mp.MP_HNo = hir.HIR_HNo AND mp.MP_Model = 'v3-37feat-jun26'
  LEFT JOIN SystemRunnerStats srs ON srs.SRS_RNo = hir.HIR_RNo AND srs.SRS_HNo = hir.HIR_HNo
  WHERE rh.RH_Results = 1 AND ISNULL(hir.HIR_NonRunner,0) = 0
    AND rh.RH_DateTime >= '2026-08-01' AND rh.RH_DateTime < '<today>'
), wn AS (SELECT * FROM f WHERE w = 1 AND bad = 0 AND prmp > 0 AND peve > 0 AND pbsp > 0)
SELECT CASE WHEN dtm < '2026-10-01' THEN 'Aug-Sep' ELSE 'Oct on' END AS period, COUNT(*) AS races,
  AVG(-LOG(prmp)) AS ll_rmp, AVG(-LOG(peve)) AS ll_eve, AVG(-LOG(pbsp)) AS ll_bsp
FROM wn GROUP BY CASE WHEN dtm < '2026-10-01' THEN 'Aug-Sep' ELSE 'Oct on' END
```

**B. Blend weight grid** `p ∝ eve^(1-k) · rmp^k`, normalised per race: compute `POWER(pe,1-k)*POWER(pr,k)`
for several k in one CTE, divide each by its `SUM() OVER (PARTITION BY race)`, average `-LOG()` over
winners. Add `STDEV(LOG(p0)-LOG(pk))/SQRT(COUNT(*))` for the SE of the gain. Filters such as
`rh.RH_RaceTypeID`, handicap flag or Irish courses go in the WHERE of the first CTE (race-level only).
Also test the breakfast/morning devig if the card's decision time moves.

**C. Money test for a blend** (gate 3): settle at BSP the runners where the blended chance exceeds
`1/HIR_EveningPrice` by a margin m, with an every-runner baseline on the same races; report bets,
wins, expected wins (BSP-implied), A/E, P/L at `HIR_BSP*0.98`. Fix m before looking (e.g. 10%), and
count every m you try.

The card's own data price has no history in the database: it can only be judged forward through the
ledger, or by the card builder re-running its fit. Ask Ed for the fit sample if a proposal needs it.

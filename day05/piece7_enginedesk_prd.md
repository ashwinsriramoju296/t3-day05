# Piece 7 PRD: ENGINEDESK

- **Name:** ENGINEDESK
- **Track / Piece:** Track 3 (AI-First Product Manager), Day 5 (2026-12-24), Piece 7
- **Industry (primary):** Aerospace
- **Country buyer:** Kuwait
- **Buyer archetype:** Kuwait aerospace fleet team (engine condition desk)
- **Product type (rotation):** observation dashboard
- **Dataset used:** NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008. Repo slice: first 30 rows of train_FD001.txt, engine 1 cycles 1-30 (`data/cmapss_slice.csv`). Full train_FD001 read during build: 20,631 rows, 100 engines, 26 columns.

## Problem
A Kuwait aerospace fleet team receives engine sensor snapshots from its fleet and must rank which engine to inspect first. Today the desk reads raw sensor columns and sorts by feel. It cannot tell at a glance which engine is far from its own healthy baseline and which has margin, and it has no single ranked queue for the morning review. The desk needs a condition band per engine and a fleet ranking, without a claim about exact remaining life.

## Buyer
The buyer is the head of the engine condition desk at a Kuwait aerospace operator or fleet-support company. The user is a condition monitoring engineer. The economic buyer controls inspection slots and lease/availability commitments. Kuwait was chosen because its aviation fleet support market is compact and depends on high availability in a hot, dusty environment where early sensor deviations matter.

## Dataset
NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008. The repo slice holds the first 30 rows of train_FD001.txt (engine 1, cycles 1-30) with columns unit, cycle, s2, s3, s4, s7, s11, s12, s14, s15. Full file read during build: 20,631 rows, 100 engines, cycle lengths 128 to 362. C-MAPSS is NASA simulation data, not a real fleet, so the product is a method proof and must be retrained on the operator's own engine history.

## AI feature
A reference-deviation condition index and fleet ranking. ENGINEDESK fits a median and MAD for seven sensors from a reference slice. For each snapshot it scores the deviation of each sensor in MAD units, averages the top two, and assigns HEALTHY below 2.5, WATCH from 2.5, and CRITICAL from 5.0. It also ranks a list of engine snapshots worst first by health score. Every output lists the top three deviating sensors, one action (release to service, schedule engine inspection, ground and inspect) and a fixed note that it is not a remaining-useful-life claim.

## Prototype
`t3d5/enginedesk.py` holds validation, training, prediction and fleet ranking. `python3 -m t3d5.cli enginedesk --data data/cmapss_slice.csv --record '{...}'` prints JSON, and `--rank` accepts a JSON list. Input validation rejects bad unit or cycle values, out-of-range sensors, non-numeric values, and missing fields. Tests are in `tests/test_enginedesk.py`.

## PRD text
ENGINEDESK is an engine condition dashboard for a Kuwait aerospace fleet team. It reads one engine sensor snapshot and returns a health score, a condition band, the top three deviating sensors, one action, and a fixed non-RUL note. It also accepts a fleet snapshot list and returns one priority-ranked queue for the morning review. It does not replace airworthiness judgement and it does not publish a remaining-life number.

The flow has four steps. First, the desk builds a reference from a slice of its own healthy engine snapshots, giving a median and median absolute deviation for seven sensors. Second, each intake snapshot enters from a nightly batch or manual upload. Third, the service computes how far each sensor sits from the reference median in MAD units and averages the two largest deviations into a health score. Fourth, the fleet list is sorted worst first and each snapshot maps to one action: HEALTHY releases to service, WATCH schedules an engine inspection, CRITICAL grounds the engine for inspection. The engineer records the inspection outcome against the ranked queue.

The first release is narrow. It uses seven sensors and no operating-regime clustering. Thresholds (2.5 and 5.0) are product defaults tuned on the train_FD001 slice and must be re-tuned on the operator's own engine types. C-MAPSS is simulation data, so the pilot must not treat the slice numbers as a fleet result. The PRD forbids any remaining-useful-life marketing claim because the method measures sensor deviation only. A pilot adds an outcome field so engineers can mark whether a grounded engine was found degraded.

A 60-day pilot succeeds when the desk uses the ranked queue in the morning review, engineers agree with a sample of bands, and the head of the condition desk asks to extend it to a second engine family.

## Pricing (KWD)
Proposed list prices for this product proof, not observed market prices: **KWD 3,500** one-time setup and reference calibration; **KWD 780 per month** per engine family node; **KWD 2 per evaluated snapshot** above 6,000 snapshots per month.

## GTM channel and first buyer archetype
Channel: direct pilot with the engine condition desk head at a Kuwait aerospace operator, through one aviation engineering integrator. First buyer archetype: Kuwait aerospace fleet team.

## FDC creative asset idea
One-page brief text: title "RANK THE ENGINE, NOT THE SPREADSHEET". Top line: "Raw sensors do not tell the desk which engine to open first." Three boxes: "Compare to your own healthy baseline", "Rank the fleet worst first", "Get one action per engine". Footer: "Condition index only. Not a life prediction."

## Thinking skills (5)
Safety, Systems, Probabilistic, Decision, Constraint.

## Key insight
An engine condition desk acts faster on a ranked fleet queue from its own healthy baseline than on a raw sensor table or an unauditable life prediction.

## Decision
Ship a seven-sensor deviation index with a fleet ranking and explicitly refuse to claim remaining useful life.

## Risk killed
The risk of engineers trusting an unauditable life number is killed by a deterministic median and MAD reference plus a fixed non-RUL note on every output.

## Status
PASS. Prototype and tests run on the real 30-row C-MAPSS train_FD001 slice.

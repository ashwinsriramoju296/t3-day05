# t3-day05: Track 3, Day 5 (2026-12-24) (AI-First Product Manager)

Day 5 catch-up. Three product proofs for three industries and three countries: Aerospace (Kuwait), Resorts (Bahrain), E-Commerce (EU). No industry+country combination repeats an earlier piece.

| Piece | Product | Industry | Country | Dataset | Prototype |
|---|---|---|---|---|---|
| 7 | ENGINEDESK | Aerospace | Kuwait | NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008 | `t3d5/enginedesk.py` |
| 8 | RESORTLEDGER | Resorts | Bahrain | Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns | `t3d5/resortledger.py` |
| 9 | CARTKEEP | E-Commerce | EU | Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns (proxy for subscription-commerce churn) | `t3d5/cartkeep.py` |

PRDs: `day05/piece7_enginedesk_prd.md`, `day05/piece8_resortledger_prd.md`, `day05/piece9_cartkeep_prd.md`.

## What is real and what is not
- All files in `data/` are real rows from the named public datasets (see `data/MANIFEST.md`). No simulated rows are committed.
- C-MAPSS is NASA simulation data from train_FD001.txt. ENGINEDESK reports a sensor-deviation condition band, not a remaining-useful-life prediction.
- CARTKEEP uses Kaggle Telco Customer Churn as a proxy for subscription-commerce fields. The dataset is telecom churn, not e-commerce data; the product is a method proof.
- RESORTLEDGER and CARTKEEP are smoothed naive-Bayes scorecards. Their probabilities are ranking signals, not calibrated production probabilities.
- All prices are proposed list prices for these product proofs, not observed market prices.
- No client names, no client data, no invented links.

## Layout
```
t3d5/__init__.py
t3d5/enginedesk.py     ENGINEDESK (Kuwait Aerospace, real C-MAPSS slice, not an RUL claim)
t3d5/resortledger.py   RESORTLEDGER (Bahrain Resorts, real Hotel Booking Demand slice)
t3d5/cartkeep.py       CARTKEEP (EU E-Commerce, real Telco slice as proxy)
t3d5/cli.py            CLI: enginedesk, resortledger, cartkeep
tests/                 unittest suite (15 tests)
data/                  real dataset slices + MANIFEST.md
scripts/fetch_datasets.py  rebuild slices from public sources
day05/                 one PRD per piece
```

## Run
```
cd t3-day05
python3 -m unittest discover -s tests -t . -v
python3 -m t3d5.cli enginedesk --data data/cmapss_slice.csv --record '{"unit":1,"cycle":1,"s2":641.82,"s3":1589.70,"s4":1400.60,"s7":554.36,"s11":47.47,"s12":521.66,"s14":8138.62}'
python3 -m t3d5.cli resortledger --data data/hotel_slice.csv --booking '{"booking_ref":"SYN-1","market_segment":"Online TA","deposit_type":"No Deposit","customer_type":"Transient","lead_time":200,"total_of_special_requests":0,"previous_cancellations":0,"adr_bhd":180,"stays_in_weekend_nights":2,"stays_in_week_nights":3}'
python3 -m t3d5.cli cartkeep --data data/telco_slice.csv --customer '{"Contract":"Month-to-month","InternetService":"Fiber optic","PaymentMethod":"Electronic check","TechSupport":"No","OnlineSecurity":"No","PaperlessBilling":"Yes","tenure":2,"MonthlyCharges":49}'
```
Python 3.12, standard library only. No install step.

## Test result (real output, run 2026-12-24)
```
$ python3 -m unittest discover -s tests -t . 
Ran 15 tests in 0.009s

OK
```

## Full-data checks run during build (not committed)
- Telco Customer Churn: 7,043 rows, 1,869 churned, base rate 26.5%. Month-to-month 42.7% churn, Two year 2.8%. Fiber optic 41.9%, DSL 19.0%.
- Hotel Booking Demand: 119,390 rows, 44,224 cancelled, 37.0% cancel. Resort Hotel 40,060 rows, 27.8% cancel. Non Refund rows cancel 14,494 of 14,587 (99.4%, source-file quirk).
- NASA C-MAPSS train_FD001: 20,631 rows, 100 engines, 26 columns, cycle length 128 to 362. Repo slice: 30 rows, engine 1 cycles 1-30, columns unit, cycle, s2, s3, s4, s7, s11, s12, s14, s15.

## BLOCKED-TOOL
- None for t3-day05. All allowed datasets were fetched from public sources and the tests ran.

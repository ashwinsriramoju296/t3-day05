# Piece 9 PRD: CARTKEEP

- **Name:** CARTKEEP
- **Track / Piece:** Track 3 (AI-First Product Manager), Day 5 (2026-12-24), Piece 9
- **Industry (primary):** E-Commerce
- **Country buyer:** EU
- **Buyer archetype:** EU subscription e-commerce brand (CRM and win-back team)
- **Product type (rotation):** observation dashboard
- **Dataset used:** Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns. Repo slice: first 30 real rows (`data/telco_slice.csv`). Full file read during build: 7,043 rows, 1,869 churned, base rate 26.5%. The dataset is telecom churn and is used here as a proxy for subscription-commerce churn fields.

## Problem
An EU subscription commerce brand sells recurring boxes or memberships. Its win-back team sees cancellations only after the subscriber clicks cancel, and it has no priority order across churned and at-risk subscribers. The team wastes discount codes on low-value subscribers and misses high-value ones. It needs a win-back queue ranked by annual EUR value at risk, with one action per subscriber: personal call, email incentive, or no outreach.

## Buyer
The buyer is the head of CRM at an EU subscription e-commerce brand. The user is a retention or win-back manager. The economic buyer controls discount budget and email send volume. EU was chosen because subscription boxes and memberships are common there and consent rules favour a self-hosted, explainable scorecard over a black-box model.

## Dataset
Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns. This dataset describes telecom subscribers, not e-commerce shoppers. It is used as a proxy because it carries the same shape of fields: contract type, service tier, payment method, support, security, paperless billing, tenure, and monthly charge. The product is a method proof; the brand must retrain the scorecard on its own subscriber records during the pilot. Full-file checks: Month-to-month churn 42.7%, Two year 2.8%; Fiber optic 41.9%, DSL 19.0%; electronic check 45.3%.

## AI feature
A smoothed naive-Bayes log-odds scorecard over six categorical fields, a tenure band, and a monthly charge. The service maps contract to plan type, internet service to product tier, and support or security to loyalty perks in the brand's own field names. Per subscriber it returns a churn band (HIGH at 0.35 or above, WATCH from 0.15, LOW below 0.15), annual value in EUR (monthly charge times 12), annual value at risk, the top three drivers, and one action: personal win-back call for HIGH, win-back email with incentive for WATCH, no outreach for LOW.

## Prototype
`t3d5/cartkeep.py` holds validation, training and prediction. `python3 -m t3d5.cli cartkeep --data data/telco_slice.csv --customer '{...}'` prints JSON. Input validation rejects unknown contract values, negative tenure, negative or non-numeric monthly charge, and missing fields. Tests are in `tests/test_cartkeep.py`.

## PRD text
CARTKEEP is a win-back priority dashboard for an EU subscription e-commerce brand. It reads one subscriber record and returns a churn band, annual EUR value, annual EUR value at risk, the three fields that pushed the score, and one action. It does not send messages and it does not issue discount codes. It runs beside the CRM as a scoring service with a JSON interface and a CLI for pilot use.

The flow has four steps. First, the brand maps its subscription fields onto the scorecard inputs: plan type, product tier, payment method, loyalty perk, paperless flag, tenure, and monthly charge. Second, the service scores each subscriber and assigns HIGH, WATCH, or LOW. Third, it computes annual value as monthly charge times twelve and annual value at risk as score times annual value. Fourth, the win-back team sorts by annual value at risk and applies the action map: HIGH gets a personal win-back call with an offer approved by the team; WATCH gets a win-back email with an incentive; LOW gets no outreach.

The first release is narrow. It uses six categorical fields and two numeric fields. It does not predict category affinity and it does not price discounts. Thresholds (0.35 and 0.15) are product defaults to be re-tuned on the brand's own win-back outcomes. The score is a ranking signal, not a calibrated probability, so the CRM shows the band, drivers, and value at risk. The PRD states plainly that the public dataset is telecom churn used as a proxy; any pilot claim must come from the brand's own retrained scorecard. A pilot tracks win-back rate by band and by action.

A 90-day pilot succeeds when the win-back team works HIGH records first, the CRM lead confirms the top drivers match team experience on a sample, and the brand asks to keep the queue for the next season.

## Pricing (EUR)
Proposed list prices for this product proof, not observed market prices: **EUR 3,200** one-time setup and field mapping; **EUR 650 per month** per brand for up to 50,000 subscribers; **EUR 0.01 per scored subscriber per month** above 50,000. Self-hosted deployment is included.

## GTM channel and first buyer archetype
Channel: founder-led direct sales to the CRM lead at an EU subscription e-commerce brand, plus one e-commerce CRM integrator for write-back. First buyer archetype: EU subscription e-commerce brand.

## FDC creative asset idea
One-page brief text: title "CALL THE SUBSCRIBER WORTH SAVING". Top line: "Discount codes should go where the annual value is." Three boxes: "Rank by annual EUR value at risk", "Show three plain reasons", "Give one win-back action". Footer: "Runs on your subscriber data. No black box."

## Thinking skills (5)
Economic, Empathy, Probabilistic, Systems, Decision.

## Key insight
A win-back team spends limited discount budget best when the queue is ranked by annual EUR value at risk, not by raw churn risk.

## Decision
Rank subscribers by annual value at risk, map contract-like plan fields to win-back actions, and label the public dataset as a telecom proxy in every product surface.

## Risk killed
The risk of treating telecom churn data as e-commerce truth is killed by naming it a proxy in the README, PRD, and module docstring, and requiring a retrain on the brand's own records.

## Status
PASS. Prototype and tests run on the real 30-row Telco Customer Churn slice used as a proxy.

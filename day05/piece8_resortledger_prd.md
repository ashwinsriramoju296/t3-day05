# Piece 8 PRD: RESORTLEDGER

- **Name:** RESORTLEDGER
- **Track / Piece:** Track 3 (AI-First Product Manager), Day 5 (2026-12-24), Piece 8
- **Industry (primary):** Resorts
- **Country buyer:** Bahrain
- **Buyer archetype:** Bahrain resort group (revenue and reservations desk)
- **Product type (rotation):** yacht/hotel/resort AI
- **Dataset used:** Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns. Repo slice: first 30 real rows, all Resort Hotel (`data/hotel_slice.csv`). Full file read during build: 119,390 rows, 44,224 cancelled, base rate 37.0%.

## Problem
A Bahrain resort group takes long-lead bookings from online and offline travel agents, direct guests, and corporate accounts. Late cancellations free rooms too close to arrival to resell at peak weekends. The reservations desk confirms every booking the same way and sees cancellation patterns only after the arrival date. It needs a triage list ranked by BHD value at risk, with one deposit or reconfirmation action per booking.

## Buyer
The buyer is the director of revenue at a Bahrain resort group. The user is a reservations agent or revenue analyst. The economic buyer controls deposit policy and room inventory. Bahrain was chosen because it has a compact set of resort properties driven by regional weekend and event demand, so a value-at-risk queue fits the short lead times of the market.

## Dataset
Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns. The repo slice holds the first 30 real rows, all Resort Hotel. Full-file checks: 119,390 rows, 37.0% cancel rate; Resort Hotel 27.8%; City Hotel 41.7%. The source file has a quirk: Non Refund rows are 99.4% cancelled. The product reports this quirk in notes and does not force a deposit policy from it.

## AI feature
A smoothed naive-Bayes cancellation scorecard over market segment, deposit type, customer type, lead-time band, special-request band, and previous-cancellation band. Per booking it returns a cancellation band (HIGH at 0.35 or above, WATCH from 0.20, LOW below 0.20), booking value in BHD (daily rate times nights), value at risk in BHD, the top three drivers, and one action: review deposit policy and reconfirm for HIGH, send a reconfirmation with a deadline for WATCH, confirm as booked for LOW. The score is a ranking signal, not a calibrated probability.

## Prototype
`t3d5/resortledger.py` holds validation, training and prediction. `python3 -m t3d5.cli resortledger --data data/hotel_slice.csv --booking '{...}'` prints JSON. Input validation rejects bad deposit types, negative lead time, negative daily rate, empty booking references, and missing fields. Tests are in `tests/test_resortledger.py`.

## PRD text
RESORTLEDGER is a reservations triage tool for a Bahrain resort group. It reads one booking record and returns a cancellation band, the booking value in BHD, the BHD value at risk, the three fields that pushed the score, and one desk action. It does not reject a booking, change a rate, or auto-cancel a room. It runs beside the property management system as a scoring service with a JSON interface and a CLI for pilot use.

The flow has four steps. First, the resort sends new and changed bookings from its reservation export with descriptive fields only and no guest personal data. Second, the scorecard scores each booking and assigns HIGH, WATCH, or LOW. Third, the service computes booking value as daily rate times nights, then value at risk as score times booking value. Fourth, the desk sorts by value at risk and applies the action map: for HIGH, review the deposit policy and reconfirm with the agent; for WATCH, send a reconfirmation with a deadline; for LOW, confirm as booked.

The first release is narrow. It uses three categorical fields and three numeric bands. It does not forecast peak events or automate deposits. Thresholds (0.35 and 0.20) are product defaults to be re-tuned on the resort's own seasons. The PRD records the source-file quirk that Non Refund rows cancel at 99.4% and forbids the service from turning deposit type into an automatic non-refundable rule. A pilot also checks that any reconfirmation deadline fits each channel partner's contract.

A 90-day pilot succeeds when the desk works HIGH value-at-risk bookings first, the revenue director confirms the top drivers match desk experience on a sample, and the group asks to keep the queue for the next peak season.

## Pricing (BHD)
Proposed list prices for this product proof, not observed market prices: **BHD 2,800** one-time setup and booking export mapping; **BHD 540 per month** per resort property; **BHD 0.06 per scored booking** above 8,000 bookings per month.

## GTM channel and first buyer archetype
Channel: founder-led direct sales to the revenue director of a Bahrain resort group, plus one regional hospitality system integrator. First buyer archetype: Bahrain resort group.

## FDC creative asset idea
One-page brief text: title "SEE THE BHD THAT MIGHT WALK OUT". Top line: "Late cancellations should not surprise the reservations desk." Three boxes: "Rank by BHD value at risk", "Show the top three drivers", "Give one action per booking". Footer: "Advisory only. The desk decides."

## Thinking skills (5)
Economic, Probabilistic, Empathy, Sequential, Decision.

## Key insight
A resort desk acts on cancellation risk only when it is expressed as BHD value at risk, so the product should sell a ranked money-at-risk queue rather than a churn probability list.

## Decision
Rank bookings by BHD value at risk and keep deposit policy and cancellation decisions with a human agent.

## Risk killed
The risk of the source-data deposit quirk driving unsafe policy is killed by flagging the 99.4% Non Refund quirk in the notes and never turning deposit type into an automatic rule.

## Status
PASS. Prototype and tests run on the real 30-row Hotel Booking Demand slice.

# Phase 10: Agent Layer On vs Off Comparison (30 Paired Seeds)

Paired Monte Carlo over seeds `1..30` (1 simulated year + 720 h warm-up per replication) comparing the 63-area hydraulic/failure model with **Agents OFF** vs **Agents ON**.

## 1. Declared Behavioural Parameters

| Parameter | Value | Basis |
|---|---|---|
| Household rooftop storage | `4.0 h` mean demand | Declared assumption: typical Egyptian urban residential rooftop tank (~4 h mean demand, ~33 L/capita). |
| Household tank adoption | `65%` of residential areas | Declared assumption: 65% of residential households maintain local storage tanks. |
| Post-outage refill surge | `35%` of mean demand/h | Declared assumption: post-outage tank refill adds up to 35% of mean area demand per hour until full. |
| Water tanker fleet | `4 x 20 m3` (2 h turnaround = `40 m3/h`, threshold >= `2 h`) | Declared assumption: 4 municipal 20 m3 water tankers at 2 h round-trip (40 m3/h max fleet relief), dispatched after >=2 consecutive shortage hours, prioritized by population. |
| Repair crew dispatch | `+0.5 h` mobilization; `0.85x` expedited factor on trunks/main pumps | Declared assumption: 0.5 h field mobilization travel time; 0.85x expedited repair factor on primary trunks and main pump stations via pre-staged spares/overtime. |

## 2. Paired Results (Same 30 Seeds: 1..30)

| Metric | Agents OFF | Agents ON | Paired Change (ON - OFF) |
|---|---:|---:|---:|
| Mean shortage hours / year | 18.53 h/yr | 17.20 h/yr | -1.33 +/- 0.85 h/yr |
| Mean unserved volume / year | 4,288.3 m3/yr | 2,429.5 m3/yr | -1,858.8 m3/yr |
| Household rooftop storage buffered | 0.0 m3/yr | 1,264.2 m3/yr | +1,264.2 m3/yr |
| Post-outage household refill demand | 0.0 m3/yr | 1,056.6 m3/yr | +1,056.6 m3/yr |
| Emergency water tanker relief | 0.0 m3/yr | 415.2 m3/yr | +415.2 m3/yr |

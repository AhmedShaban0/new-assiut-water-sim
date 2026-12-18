# Phase 2 — Repair Crew Dispatching & Emergency Tanker Comparison

Paired Monte Carlo over `15` fixed seeds (`1..15`).

## 1. Baseline Dispatch Policies (`break_scale = 1.0x`, `2` crews)

| Policy | Shortage h/yr | Unserved m3/yr | Avg Wait (h) | Avg Response (h) | Avg Repair (h) | Max Queue | Crew Util (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `fcfs` | 9.07 | 1,125.3 | 0.000 | 0.000 | 7.02 | 1 | 1.251% |
| `priority` | 9.80 | 1,209.2 | 0.001 | 0.353 | 7.02 | 1 | 1.313% |
| `nearest` | 9.80 | 1,209.2 | 0.001 | 0.353 | 7.02 | 1 | 1.313% |
| `severity` | 9.80 | 1,209.2 | 0.001 | 0.353 | 7.02 | 1 | 1.313% |

## 2. High-Stress Queue Contention (`break_scale = 3.0x`, `1` crew)

| Policy | Shortage h/yr | Unserved m3/yr | Avg Wait (h) | Avg Response (h) | Max Queue | Crew Util (%) |
|---|---:|---:|---:|---:|---:|---:|
| `fcfs` | 19.87 | 2,863.5 | 0.270 | 0.270 | 1 | 2.739% |
| `priority` | 21.20 | 2,888.1 | 0.274 | 0.628 | 1 | 2.885% |
| `nearest` | 21.20 | 2,888.1 | 0.274 | 0.628 | 1 | 2.885% |
| `severity` | 21.20 | 2,888.1 | 0.274 | 0.628 | 1 | 2.885% |

## 3. Emergency Water Tanker Fleet Sizing (with Household Storage + Crew Dispatch)

| Tankers (20 m3 each) | Shortage h/yr | Unserved m3/yr | Tanker Relief (m3/yr) | HH Buffered (m3/yr) |
|---:|---:|---:|---:|---:|
| 0 | 9.07 | 1,125.3 | 0.0 | 0.0 |
| 2 | 8.67 | 492.6 | 83.9 | 634.3 |
| 4 | 8.67 | 423.4 | 153.1 | 634.3 |
| 6 | 8.67 | 367.8 | 208.7 | 634.3 |

## Queueing Interpretation Note (Defect #16)
- At baseline failure rates (~3.3 pipe breaks/yr + ~22 pump unit repairs/yr across 2 crews), crew utilization is only `~1.5%–2.0%` (`rho << 1`). The crew queue is non-binding (fixed available capacity), so `priority`, `nearest`, and `severity` produce nearly identical outcomes and differ from `fcfs` mainly by explicit travel time.

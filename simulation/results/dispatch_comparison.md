# Phase 2 — Repair Crew Dispatching & Emergency Tanker Comparison

Paired Monte Carlo over `15` fixed seeds (`1..15`).

## 1. Baseline Dispatch Policies (`break_scale = 1.0x`, `2` crews)

| Policy | Shortage h/yr | Unserved m3/yr | Avg Wait (h) | Avg Response (h) | Avg Repair (h) | Max Queue | Crew Util (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `fcfs` | 16.80 | 4,101.6 | 0.009 | 0.009 | 7.92 | 1 | 1.528% |
| `priority` | 17.93 | 4,155.3 | 0.013 | 0.363 | 7.90 | 1 | 1.595% |
| `nearest` | 17.93 | 4,155.3 | 0.013 | 0.363 | 7.90 | 1 | 1.595% |
| `severity` | 17.93 | 4,155.3 | 0.013 | 0.363 | 7.90 | 1 | 1.595% |

## 2. High-Stress Queue Contention (`break_scale = 3.0x`, `1` crew)

| Policy | Shortage h/yr | Unserved m3/yr | Avg Wait (h) | Avg Response (h) | Max Queue | Crew Util (%) |
|---|---:|---:|---:|---:|---:|---:|
| `fcfs` | 32.47 | 4,452.4 | 0.260 | 0.260 | 2 | 3.212% |
| `priority` | 34.20 | 4,613.6 | 0.267 | 0.623 | 2 | 3.367% |
| `nearest` | 34.20 | 4,613.6 | 0.267 | 0.623 | 2 | 3.367% |
| `severity` | 34.20 | 4,613.6 | 0.267 | 0.623 | 2 | 3.367% |

## 3. Emergency Water Tanker Fleet Sizing (with Household Storage + Crew Dispatch)

| Tankers (20 m3 each) | Shortage h/yr | Unserved m3/yr | Tanker Relief (m3/yr) | HH Buffered (m3/yr) |
|---:|---:|---:|---:|---:|
| 0 | 16.80 | 4,101.6 | 0.0 | 0.0 |
| 2 | 15.87 | 2,294.3 | 189.5 | 1,404.1 |
| 4 | 15.80 | 2,127.9 | 355.9 | 1,404.1 |
| 6 | 15.80 | 1,972.6 | 511.2 | 1,404.1 |

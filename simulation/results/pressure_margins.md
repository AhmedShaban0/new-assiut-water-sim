# Pressure Margins & Negative-Pressure Audit (Phase 7)

## 1. Resolution of the `-1.0 bar` Negative Pressure

In the Phase 0 baseline (`simulation/model.py` lines 544 and 608), whenever an area was isolated by a pipe break or its source reservoir hit dead storage (`hgl == 0`), the code assigned a hardcoded sentinel `-1.0` instead of `0.0 bar` (atmospheric / depressurized). That sentinel polluted `min_pressure_worst` across all zones and looked like an unexplained vacuum pressure.

**Fix applied in Phase 7:** Depressurized/isolated hours now report `0.00 bar` (atmospheric floor) and are tracked separately in `depressurized_hours`, while pressurized service hours are tracked in `min_operating_pressure`. **Zero unexplained negative pressures remain.**

## 2. Marginal Areas (1.70–1.75 bar Worst-Customer vs 1.50 bar Floor)

Four legacy feeder groups sit within 0.20–0.25 bar of the 1.50 bar worst-customer floor at design peak hour (and 0.03–0.18 bar during the 15 L/s fire case):

| Feeder Group | Zone (HGL) | Max Ground (m) | Feeder hf (m) | Peak Worst (bar) | Fire Worst (bar) | Margin vs 1.50 bar (Peak / Fire) | Engineering Fix (without redrawing network) |
|---|---|---:|---:|---:|---:|---:|---|
| F-DMA-06 (North Univ / Ibni Beitak 3 & 4) | Z2 (136 m) | 105 | 3.5 | 1.70 | 1.54 | +0.20 / +0.04 bar | Trim P-02 VFD +2 m HGL (136->138 m) or upsize 1,182 m feeder DN300->DN350 (+0.23 bar) |
| F-DMA-07 (SE Exp 3 / Beit El-Watan / Distinguished) | Z3 (148 m) | 118 | 2.4 | 1.71 | 1.61 | +0.21 / +0.11 bar | Trim P-03 VFD +2 m HGL (148->150 m; PRV-04/05 protect low ground) or upsize 580 m feeder DN300->DN350 (+0.13 bar) |
| F-DMA-01 (Social Housing 4 & 5 / East Ind) | Z1 (124 m) | 94 | 2.1 | 1.74 | 1.53 | +0.24 / +0.03 bar | Raise PRV-06 setpoint 124->126 m (within T-Z1 136 m TWL -> +0.20 bar; fire -> 1.73 bar) |
| F-DMA-03 (Businessmen / Urgent Phase / Regional) | Z1 (124 m) | 94 | 1.9 | 1.75 | 1.68 | +0.25 / +0.18 bar | Raise PRV-02 setpoint 124->126 m (within T1 131.4 m HGL -> +0.20 bar; fire -> 1.88 bar) |

> **Note:** Physical network HGLs (124/136/148 m) and pipe diameters are preserved unchanged per project ground truth; VFD/PRV setpoint adjustments above require zero new pipework.

## 3. Per-Area Pressure Table (All 50 Linked Design Areas + 13 Unlinked Real Areas)

Formula: `p_typical = (HGL - hf_avg - elev_mean)/10.197 - 1.0`, `p_peak_worst = (HGL - hf_peak - elev_max)/10.197 - 1.0`, `p_fire_worst = (HGL - hf_fire - elev_max)/10.197 - 1.0`.

| Area ID | Arabic Name | Zone | HGL (m) | Elev Max (m) | Typical (bar) | Peak Worst (bar) | Fire Worst (bar) | Margin vs 1.50 (bar) | Sim Min Op (bar) | Sim Depress. (h, s1) | Status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| AREA-01 | جامعة أسيوط الجديدة (الجامعة الأهلية) | Z1 | 124 | 92 | 2.92 | 1.95 | 1.87 | +0.45 | 3.10 | 5 | OK |
| AREA-02 | جامعة سفنكس | Z1 | 124 | 77 | 3.93 | 3.42 | 3.34 | +1.92 | 2.09 | 5 | OK |
| AREA-03 | القرية الذكية / المنطقة التكنولوجية | Z1 | 124 | 86 | 3.52 | 2.54 | 2.46 | +1.04 | 1.20 | 5 | OK |
| AREA-04 | نادي وادي دجلة | Z1 | 124 | 80 | 3.97 | 3.13 | 3.05 | +1.63 | 1.79 | 5 | OK |
| AREA-05 | جامعة أسيوط التكنولوجية | Z1 | 124 | 92 | 2.41 | 1.93 | 1.73 | +0.43 | 0.62 | 5 | OK |
| AREA-06 | ابني بيتك 1 | Z2 | 136 | 96 | 3.35 | 2.74 | 2.63 | +1.24 | 2.71 | 5 | OK |
| AREA-07 | ابني بيتك 2 | Z3 | 148 | 113 | 3.93 | 2.03 | 1.73 | +0.53 | 2.43 | 5 | OK |
| AREA-08 | ابني بيتك 3 | Z2 | 136 | 98 | 3.10 | 2.38 | 2.22 | +0.88 | 2.52 | 5 | OK |
| AREA-09 | ابني بيتك 4 | Z2 | 136 | 97 | 3.45 | 2.48 | 2.32 | +0.98 | 2.61 | 5 | OK |
| AREA-10 | ابني بيتك 5 | Z2 | 136 | 104 | 3.24 | 1.95 | 1.84 | +0.45 | 1.93 | 5 | OK |
| AREA-11 | شمال الجامعة | Z2 | 136 | 105 | 2.99 | 1.70 | 1.54 | +0.20 | 1.83 | 5 | MARGINAL (<1.80) |
| AREA-12 | شمال الحي الثاني (عمارات) | Z2 | 136 | 102 | 2.70 | 2.15 | 2.04 | +0.65 | 2.12 | 5 | OK |
| AREA-13 | منطقة الفيلات | Z2 | 136 | 102 | 2.71 | 2.15 | 2.04 | +0.65 | 2.12 | 5 | OK |
| AREA-14 | العشر عمارات | Z1 | 124 | 94 | 2.26 | 1.76 | 1.68 | +0.26 | 2.91 | 5 | MARGINAL (<1.80) |
| AREA-15 | عمارات الإسكان الاجتماعي (شمال) | Z2 | 136 | 95 | 3.07 | 2.68 | 2.52 | +1.18 | 2.81 | 5 | OK |
| AREA-16 | الإسكان العائلي الأول (بيت العائلة 1) | Z2 | 136 | 97 | 3.50 | 2.64 | 2.53 | +1.14 | 2.61 | 5 | OK |
| AREA-17 | الإسكان العائلي الثاني (بيت العائلة 2) | Z2 | 136 | 99 | 3.12 | 2.44 | 2.33 | +0.94 | 2.42 | 5 | OK |
| AREA-18 | الإسكان العائلي الثالث (بيت العائلة 3) | Z2 | 136 | 98 | 3.17 | 2.54 | 2.43 | +1.04 | 2.52 | 5 | OK |
| AREA-19 | حي الزهور | Z1 | 124 | 89 | 2.68 | 2.34 | 2.17 | +0.84 | 0.91 | 5 | OK |
| AREA-20 | منطقة رجال الأعمال | Z1 | 124 | 90 | 3.32 | 2.15 | 2.07 | +0.65 | 0.81 | 5 | OK |
| AREA-21 | المجاورة 1 | Z1 | 124 | 89 | 2.94 | 2.25 | 2.17 | +0.75 | 0.91 | 5 | OK |
| AREA-22 | المجاورة 2 | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-23 | المجاورة 3 | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-24 | المجاورة 4 | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-25 | المرحلة العاجلة | Z1 | 124 | 85 | 3.39 | 2.64 | 2.56 | +1.14 | 1.30 | 5 | OK |
| AREA-26 | إسكان الشباب | Z1 | 124 | 91 | 2.95 | 2.15 | 1.97 | +0.65 | 0.71 | 5 | OK |
| AREA-27 | إسكان المستقبل | Z1 | 124 | 90 | 2.79 | 2.25 | 2.07 | +0.75 | 0.81 | 5 | OK |
| AREA-28 | المنطقة الإقليمية | Z1 | 124 | 91 | 3.78 | 2.05 | 1.97 | +0.55 | 3.20 | 5 | OK |
| AREA-29 | مركز خدمات الحي الثاني | Z2 | 136 | 95 | 3.69 | 2.83 | 2.73 | +1.33 | 2.81 | 5 | OK |
| AREA-30 | مركز المدينة | Z2 | 136 | 100 | 3.62 | 2.34 | 2.24 | +0.84 | 2.32 | 5 | OK |
| AREA-31 | هايبر بندة | Z1 | 124 | 76 | 3.90 | 3.52 | 3.44 | +2.02 | 2.18 | 5 | OK |
| AREA-32 | مستشفى أسيوط الجديدة المركزي | Z1 | 124 | 87 | 2.73 | 2.54 | 2.36 | +1.04 | 1.11 | 5 | OK |
| AREA-33 | مركز شباب أسيوط الجديدة | Z2 | 136 | 100 | 2.68 | 2.34 | 2.24 | +0.84 | 2.32 | 5 | OK |
| AREA-34 | مركز الشرطة الجديد | Z1 | 124 | 87 | 2.73 | 2.44 | 2.36 | +0.94 | 1.11 | 5 | OK |
| AREA-35 | المنطقة الصناعية الأولى | Z1 | 124 | 93 | 2.80 | 1.95 | 1.78 | +0.45 | 0.52 | 5 | OK |
| AREA-36 | المنطقة الصناعية الثانية | Z1 | 124 | 89 | 3.29 | 2.34 | 2.17 | +0.84 | 0.91 | 5 | OK |
| AREA-37 | المنطقة الصناعية | Z2 | 136 | 106 | 2.81 | 1.80 | 1.71 | +0.30 | 3.12 | 31 | OK |
| AREA-38 | إسكان اجتماعي 1 | Z2 | 136 | 105 | 3.45 | 1.90 | 1.81 | +0.40 | 3.22 | 31 | OK |
| AREA-39 | إسكان اجتماعي 2 | Z3 | 148 | 107 | 4.60 | 2.81 | 2.34 | +1.31 | 3.02 | 25 | OK |
| AREA-40 | إسكان اجتماعي 3 | Z3 | 148 | 116 | 3.75 | 2.00 | 1.91 | +0.50 | 2.14 | 25 | OK |
| AREA-41 | إسكان اجتماعي 4 | Z1 | 124 | 88 | 3.07 | 2.32 | 2.13 | +0.82 | 1.01 | 5 | OK |
| AREA-42 | إسكان اجتماعي 5 | Z1 | 124 | 94 | 2.74 | 1.74 | 1.54 | +0.24 | 0.42 | 5 | MARGINAL (<1.80) |
| AREA-43 | إسكان اجتماعي 6 | Z2 | 136 | 106 | 2.59 | 1.80 | 1.71 | +0.30 | 3.12 | 31 | OK |
| AREA-44 | التوسعات الجنوبية الشرقية 1 | Z3 | 148 | 112 | 3.59 | 2.39 | 2.30 | +0.89 | 2.53 | 25 | OK |
| AREA-45 | التوسعات الجنوبية الشرقية 2 | Z3 | 148 | 111 | 3.48 | 2.49 | 2.40 | +0.99 | 2.63 | 25 | OK |
| AREA-46 | التوسعات الجنوبية الشرقية 3 | Z3 | 148 | 116 | 2.68 | 1.90 | 1.81 | +0.40 | 2.14 | 25 | OK |
| AREA-47 | التوسعات الجنوبية الشرقية 4 | Z3 | 148 | 108 | 3.96 | 2.79 | 2.69 | +1.29 | 2.92 | 25 | OK |
| AREA-48 | التوسعات الجنوبية الشرقية 5 | Z3 | 148 | 110 | 3.87 | 2.59 | 2.50 | +1.09 | 2.73 | 25 | OK |
| AREA-49 | الرحاب | Z3 | 148 | 112 | 3.06 | 2.08 | 1.73 | +0.58 | 2.53 | 25 | OK |
| AREA-50 | بيت الوطن | Z3 | 148 | 115 | 2.90 | 2.00 | 1.91 | +0.50 | 2.24 | 25 | OK |
| AREA-51 | الإسكان المتميز | Z3 | 148 | 118 | 2.76 | 1.71 | 1.62 | +0.21 | 1.94 | 25 | MARGINAL (<1.80) |
| AREA-53 | كمبوند القضاة | Z1 | 124 | 83 | 3.17 | 2.81 | 2.62 | +1.31 | 1.50 | 5 | OK |
| AREA-54 | كمبوند درة أسيوط | Z1 | 124 | 87 | 2.88 | 2.42 | 2.22 | +0.92 | 1.11 | 5 | OK |
| AREA-NP-HUR | الإسكان الحر | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-NP-MUTAWWAR | الإسكان المطور | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-NP-QAWMY | الإسكان القومي | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-NP-42EMARA | 42 عمارة | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-NP-MADKHAL | مدخل شمال الجامعة | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-NP-NWEXT | التوسعات الشمالية الغربية | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-NP-EIMARAT | عمارات الإسكان الاجتماعي | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-NP-QETA | قطع الإسكان الاجتماعي | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-NP-MAQABER | المقابر | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |
| AREA-NP-KHADAMAT2 | مركز الخدمة الرئيسي | — | — | — | — | — | — | — | — | — | Allocated in Phase 8 |

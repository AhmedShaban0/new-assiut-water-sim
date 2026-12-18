# Area -> Feeder -> Trunk -> Pressure Zone Mapping (63 Real Areas)

Single official city division from `web/src/data/real_areas.json` mapped to the 11 physical feeders (`FEED-01`..`FEED-11`), 3 trunks (`T1`, `M500`, `H900`), and 3 pressure zones (HGL `124 / 136 / 148 m`).

## Allocation Rule (Zero Invented Data)
- **50 linked areas (`direct_design_district`)**: retain their exact published population, mean demand, peak demand, ground elevation, trunk, feeder, and pressure zone from `design/design_v27-final.json`.
- **13 unlinked areas (3 `pdf_traced` + 10 `no_published_boundary`, `zero_invention_folded_into_parent_hayy`)**: because no independent population or demand is published for these sub-areas, they receive `pop = 0`, `q_avg = 0.00 L/s`, `q_ph = 0.00 L/s` (their demand is already included in their parent hayy's metered districts), and map to the nearest linked area in the same hayy for feeder, trunk, pressure zone, and ground elevation.
- **Preserved Totals**: Population = **85,344** (exact), Mean Demand = **221.28 L/s** (**221.3 L/s**), Peak Hourly Demand = **517.77 L/s** (**517.7 L/s**).

| Area ID | Arabic Name | Hayy | Boundary | Pop | q_avg (L/s) | q_ph (L/s) | Elev Max (m) | Feeder | Trunk | Zone | HGL (m) | Allocation Rule |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|
| AREA-01 | جامعة أسيوط الجديدة (الجامعة الأهلية) | المنطقة الإقليمية | pdf_traced | 0 | 2.81 | 6.57 | 92 | FEED-03 | M500 | Z1 | 124 | direct_design_district |
| AREA-02 | جامعة سفنكس | المنطقة الإقليمية | pdf_traced | 0 | 0.27 | 0.63 | 77 | FEED-03 | T1 | Z1 | 124 | direct_design_district |
| AREA-03 | القرية الذكية / المنطقة التكنولوجية | المنطقة الإقليمية | pdf_traced | 0 | 1.21 | 2.83 | 86 | FEED-03 | T1 | Z1 | 124 | direct_design_district |
| AREA-04 | نادي وادي دجلة | المنطقة الإقليمية | pdf_traced | 0 | 0.37 | 0.86 | 80 | FEED-03 | T1 | Z1 | 124 | direct_design_district |
| AREA-05 | جامعة أسيوط التكنولوجية | المرحلة الثانية | pdf_traced | 0 | 0.18 | 0.41 | 92 | FEED-01 | H900 | Z1 | 124 | direct_design_district |
| AREA-06 | ابني بيتك 1 | الحي الثاني | pdf_traced | 1,252 | 2.90 | 6.78 | 96 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-07 | ابني بيتك 2 | الحي الثالث | pdf_traced | 7,066 | 16.36 | 38.27 | 113 | FEED-11 | M500 | Z3 | 148 | direct_design_district |
| AREA-08 | ابني بيتك 3 | الحي الثاني | pdf_traced | 545 | 1.26 | 2.95 | 98 | FEED-06 | T1 | Z2 | 136 | direct_design_district |
| AREA-09 | ابني بيتك 4 | الحي الثالث | pdf_traced | 4,078 | 9.44 | 22.09 | 97 | FEED-06 | M500 | Z2 | 136 | direct_design_district |
| AREA-10 | ابني بيتك 5 | الحي الأول | pdf_traced | 2,033 | 4.71 | 11.01 | 104 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-11 | شمال الجامعة | الحي الثالث | pdf_traced | 6,142 | 14.22 | 33.27 | 105 | FEED-06 | M500 | Z2 | 136 | direct_design_district |
| AREA-12 | شمال الحي الثاني (عمارات) | الحي الثاني | pdf_traced | 638 | 1.48 | 3.46 | 102 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-13 | منطقة الفيلات | الحي الثاني | pdf_traced | 1,004 | 2.32 | 5.44 | 102 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-14 | العشر عمارات | الحي الثاني | pdf_traced | 124 | 0.29 | 0.67 | 94 | FEED-03 | M500 | Z1 | 124 | direct_design_district |
| AREA-15 | عمارات الإسكان الاجتماعي (شمال) | الحي الثالث | pdf_traced | 81 | 0.19 | 0.44 | 95 | FEED-06 | M500 | Z2 | 136 | direct_design_district |
| AREA-16 | الإسكان العائلي الأول (بيت العائلة 1) | الحي الأول | pdf_traced | 1,531 | 3.54 | 8.29 | 97 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-17 | الإسكان العائلي الثاني (بيت العائلة 2) | الحي الأول | pdf_traced | 1,481 | 3.43 | 8.02 | 99 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-18 | الإسكان العائلي الثالث (بيت العائلة 3) | الحي الأول | pdf_traced | 924 | 2.14 | 5.00 | 98 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-19 | حي الزهور | الحي الأول | pdf_traced | 539 | 1.25 | 2.92 | 89 | FEED-02 | T1 | Z1 | 124 | direct_design_district |
| AREA-20 | منطقة رجال الأعمال | الحي الثاني | pdf_traced | 5,709 | 13.21 | 30.92 | 90 | FEED-03 | T1 | Z1 | 124 | direct_design_district |
| AREA-21 | المجاورة 1 | الحي الثاني | pdf_traced | 2,833 | 6.56 | 15.34 | 89 | FEED-03 | T1 | Z1 | 124 | direct_design_district |
| AREA-22 | المجاورة 2 | الحي الثاني | pdf_traced | 0 | 0.00 | 0.00 | 89 | FEED-03 | T1 | Z1 | 124 | zero_invention_folded_into_parent_hayy |
| AREA-23 | المجاورة 3 | الحي الثاني | pdf_traced | 0 | 0.00 | 0.00 | 90 | FEED-03 | T1 | Z1 | 124 | zero_invention_folded_into_parent_hayy |
| AREA-24 | المجاورة 4 | الحي الثاني | pdf_traced | 0 | 0.00 | 0.00 | 90 | FEED-03 | T1 | Z1 | 124 | zero_invention_folded_into_parent_hayy |
| AREA-25 | المرحلة العاجلة | الحي الأول | pdf_traced | 2,988 | 6.92 | 16.18 | 85 | FEED-03 | T1 | Z1 | 124 | direct_design_district |
| AREA-26 | إسكان الشباب | الحي الأول | pdf_traced | 1,227 | 2.84 | 6.65 | 91 | FEED-02 | T1 | Z1 | 124 | direct_design_district |
| AREA-27 | إسكان المستقبل | الحي الأول | pdf_traced | 1,289 | 2.98 | 6.98 | 90 | FEED-02 | T1 | Z1 | 124 | direct_design_district |
| AREA-28 | المنطقة الإقليمية | المنطقة الإقليمية | pdf_traced | 0 | 7.62 | 17.84 | 91 | FEED-03 | M500 | Z1 | 124 | direct_design_district |
| AREA-29 | مركز خدمات الحي الثاني | الحي الثاني | pdf_traced | 0 | 1.35 | 3.17 | 95 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-30 | مركز المدينة | مركز المدينة | pdf_traced | 0 | 1.83 | 4.28 | 100 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-31 | هايبر بندة | المنطقة الإقليمية | pdf_traced | 0 | 0.09 | 0.22 | 76 | FEED-03 | T1 | Z1 | 124 | direct_design_district |
| AREA-32 | مستشفى أسيوط الجديدة المركزي | الحي الأول | pdf_traced | 0 | 0.04 | 0.09 | 87 | FEED-02 | T1 | Z1 | 124 | direct_design_district |
| AREA-33 | مركز شباب أسيوط الجديدة | مركز المدينة | pdf_traced | 0 | 0.19 | 0.45 | 100 | FEED-05 | T1 | Z2 | 136 | direct_design_district |
| AREA-34 | مركز الشرطة الجديد | الحي الثاني | pdf_traced | 0 | 0.04 | 0.09 | 87 | FEED-03 | T1 | Z1 | 124 | direct_design_district |
| AREA-35 | المنطقة الصناعية الأولى | الحي الأول | pdf_traced | 0 | 1.87 | 4.37 | 93 | FEED-02 | T1 | Z1 | 124 | direct_design_district |
| AREA-36 | المنطقة الصناعية الثانية | الحي الأول | pdf_traced | 0 | 1.75 | 4.09 | 89 | FEED-02 | T1 | Z1 | 124 | direct_design_district |
| AREA-37 | المنطقة الصناعية | المرحلة الثانية | pdf_traced | 0 | 3.79 | 8.87 | 106 | FEED-04 | H900 | Z2 | 136 | direct_design_district |
| AREA-38 | إسكان اجتماعي 1 | المرحلة الثانية | pdf_traced | 3,676 | 8.51 | 19.91 | 105 | FEED-04 | H900 | Z2 | 136 | direct_design_district |
| AREA-39 | إسكان اجتماعي 2 | المرحلة الثانية | pdf_traced | 2,740 | 6.34 | 14.84 | 107 | FEED-10 | H900 | Z3 | 148 | direct_design_district |
| AREA-40 | إسكان اجتماعي 3 | المرحلة الثانية | pdf_traced | 4,686 | 10.85 | 25.38 | 116 | FEED-09 | H900 | Z3 | 148 | direct_design_district |
| AREA-41 | إسكان اجتماعي 4 | المرحلة الثانية | pdf_traced | 2,498 | 5.78 | 13.53 | 88 | FEED-01 | H900 | Z1 | 124 | direct_design_district |
| AREA-42 | إسكان اجتماعي 5 | المرحلة الثانية | pdf_traced | 3,143 | 7.27 | 17.02 | 94 | FEED-01 | H900 | Z1 | 124 | direct_design_district |
| AREA-43 | إسكان اجتماعي 6 | المرحلة الثانية | pdf_traced | 4,060 | 9.40 | 21.99 | 106 | FEED-04 | H900 | Z2 | 136 | direct_design_district |
| AREA-44 | التوسعات الجنوبية الشرقية 1 | المرحلة الثانية | pdf_traced | 669 | 1.55 | 3.63 | 112 | FEED-09 | H900 | Z3 | 148 | direct_design_district |
| AREA-45 | التوسعات الجنوبية الشرقية 2 | المرحلة الثانية | pdf_traced | 899 | 2.08 | 4.87 | 111 | FEED-09 | H900 | Z3 | 148 | direct_design_district |
| AREA-46 | التوسعات الجنوبية الشرقية 3 | المرحلة الثانية | pdf_traced | 2,684 | 6.21 | 14.54 | 116 | FEED-07 | H900 | Z3 | 148 | direct_design_district |
| AREA-47 | التوسعات الجنوبية الشرقية 4 | المرحلة الثانية | pdf_traced | 502 | 1.16 | 2.72 | 108 | FEED-09 | H900 | Z3 | 148 | direct_design_district |
| AREA-48 | التوسعات الجنوبية الشرقية 5 | المرحلة الثانية | pdf_traced | 1,023 | 2.37 | 5.54 | 110 | FEED-09 | H900 | Z3 | 148 | direct_design_district |
| AREA-49 | الرحاب | المرحلة الثانية | pdf_traced | 6,830 | 15.81 | 37.00 | 112 | FEED-08 | H900 | Z3 | 148 | direct_design_district |
| AREA-50 | بيت الوطن | المرحلة الثانية | pdf_traced | 2,219 | 5.14 | 12.02 | 115 | FEED-07 | H900 | Z3 | 148 | direct_design_district |
| AREA-51 | الإسكان المتميز | المرحلة الثانية | pdf_traced | 8,231 | 19.05 | 44.59 | 118 | FEED-07 | H900 | Z3 | 148 | direct_design_district |
| AREA-53 | كمبوند القضاة | المرحلة الثانية | pdf_traced | 0 | 0.15 | 0.36 | 83 | FEED-01 | H900 | Z1 | 124 | direct_design_district |
| AREA-54 | كمبوند درة أسيوط | المرحلة الثانية | pdf_traced | 0 | 0.16 | 0.38 | 87 | FEED-01 | H900 | Z1 | 124 | direct_design_district |
| AREA-NP-HUR | الإسكان الحر | الحي الأول | no_published_boundary | 0 | 0.00 | 0.00 | 90 | FEED-02 | T1 | Z1 | 124 | zero_invention_folded_into_parent_hayy |
| AREA-NP-MUTAWWAR | الإسكان المطور | الحي الأول | no_published_boundary | 0 | 0.00 | 0.00 | 89 | FEED-02 | T1 | Z1 | 124 | zero_invention_folded_into_parent_hayy |
| AREA-NP-QAWMY | الإسكان القومي | الحي الأول | no_published_boundary | 0 | 0.00 | 0.00 | 89 | FEED-02 | T1 | Z1 | 124 | zero_invention_folded_into_parent_hayy |
| AREA-NP-42EMARA | 42 عمارة | الحي الثالث | no_published_boundary | 0 | 0.00 | 0.00 | 95 | FEED-06 | M500 | Z2 | 136 | zero_invention_folded_into_parent_hayy |
| AREA-NP-MADKHAL | مدخل شمال الجامعة | الحي الثالث | no_published_boundary | 0 | 0.00 | 0.00 | 105 | FEED-06 | M500 | Z2 | 136 | zero_invention_folded_into_parent_hayy |
| AREA-NP-NWEXT | التوسعات الشمالية الغربية | الحي الخامس | no_published_boundary | 0 | 0.00 | 0.00 | 105 | FEED-06 | M500 | Z2 | 136 | zero_invention_folded_into_parent_hayy |
| AREA-NP-EIMARAT | عمارات الإسكان الاجتماعي | المرحلة الثانية | no_published_boundary | 0 | 0.00 | 0.00 | 112 | FEED-08 | H900 | Z3 | 148 | zero_invention_folded_into_parent_hayy |
| AREA-NP-QETA | قطع الإسكان الاجتماعي | المرحلة الثانية | no_published_boundary | 0 | 0.00 | 0.00 | 108 | FEED-09 | H900 | Z3 | 148 | zero_invention_folded_into_parent_hayy |
| AREA-NP-MAQABER | المقابر | المرحلة الثانية | no_published_boundary | 0 | 0.00 | 0.00 | 106 | FEED-04 | H900 | Z2 | 136 | zero_invention_folded_into_parent_hayy |
| AREA-NP-KHADAMAT2 | مركز الخدمة الرئيسي | المرحلة الثانية | no_published_boundary | 0 | 0.00 | 0.00 | 108 | FEED-09 | H900 | Z3 | 148 | zero_invention_folded_into_parent_hayy |

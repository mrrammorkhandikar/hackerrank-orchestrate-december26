# Phase 6D Targeted Hybrid Independent Evaluation

**Run label:** phase6d_hybrid_v2
**Generated (UTC):** 2026-12-12T18:44:06.435168+00:00
**Cases evaluated:** 500

## Verdict distribution

| Dimension | PASS | PARTIAL | FAIL | UNVERIFIED |
|-----------|------|---------|------|------------|
| Overall | 500 | 0 | 0 | 0 |
| Evidence | 500 | 0 | 0 | 0 |
| Reasoning | 500 | 0 | 0 | 0 |
| Decision | 500 | 0 | 0 | 0 |

**Hard violations:** 0

## Run summary

- **input_csv:** code\dev_outputs\phase6d_hybrid_candidate\live_run_v2\output_candidate.csv
- **elapsed_seconds:** 9.164
- **prefer_sample:** False

## Aggregation rules

- Hard budget, eligibility, or historical evidence violations ⇒ overall **FAIL** (never PASS).
- Required but unverified visual claims ⇒ no unconditional reasoning PASS; overall at best PARTIAL.
- Any FAIL dimension ⇒ overall FAIL.
- Mixed PASS + UNVERIFIED ⇒ PARTIAL.

## Limitations

- Semantic visual understanding is unmarked or UNVERIFIED without live multimodal inspection.
- Hard feasibility, budget, eligibility, and funded secondary-limit checks use direct DB queries and marketing.metrics primitives (evaluation.independent_checks), not decide_for_context alone.
- decide_for_context remains a non-authoritative allocation cross-check; feasible alternatives may differ without automatic FAIL.
- Net-value unit economics and creative visual semantics have documented independent-check gaps.
- This report is not a substitute for the final 500-case scored evaluation.md unless run_label says so.

## Per-case verdicts

### case_36

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2372, delivery_2373, outcome-report_4980, outcome-report_4982, secondary-report_2383, secondary-report_2384
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_37

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_131, delivery_1314, delivery_1316, outcome-report_2768, outcome-report_2772, secondary-report_1383, secondary-report_1385
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_38

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_814, delivery_816, outcome-report_1628, outcome-report_1632, secondary-report_883, secondary-report_885
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_41

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_41, delivery_544, delivery_545, outcome-report_1142, outcome-report_1144, outcome-report_1146, secondary-report_633, secondary-report_634, secondary-report_635
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_43

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_820, outcome-report_1643, secondary-report_889
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_44

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2374, delivery_2375, outcome-report_4984, outcome-report_4986, secondary-report_2385, secondary-report_2386
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_46

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1960, delivery_1962, delivery_1963, outcome-report_4120, outcome-report_4124, secondary-report_2029, secondary-report_2031
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_47

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_47, delivery_600, delivery_601, outcome-report_1254, outcome-report_1256, outcome-report_1258, secondary-report_691, secondary-report_692, secondary-report_693
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_48

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_48, delivery_594, delivery_595, outcome-report_1242, outcome-report_1244, outcome-report_1246, secondary-report_685, secondary-report_686, secondary-report_687
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_49

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1335, delivery_1336, delivery_1338, outcome-report_2811, outcome-report_2813, outcome-report_2817, secondary-report_1404, secondary-report_1405, secondary-report_1407
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_50

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_09, ad-limit_10, delivery_750, delivery_751, delivery_752, outcome-report_1499, outcome-report_1501, outcome-report_1503, secondary-report_819, secondary-report_820, secondary-report_821
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_52

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_52, ad-limit_703, delivery_621, delivery_623, delivery_624, outcome-report_1298, outcome-report_1300, outcome-report_1302, outcome-report_1304, secondary-report_714, secondary-report_715, secondary-report_716, secondary-report_717
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_54

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_713, ad-limit_714, ad-limit_715, delivery_825, delivery_826, delivery_827, outcome-report_1653, outcome-report_1654, outcome-report_1656, secondary-report_894, secondary-report_895, secondary-report_896
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_55

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_72, delivery_828, delivery_829, delivery_830, outcome-report_1659, outcome-report_1661, outcome-report_1663, secondary-report_897, secondary-report_898, secondary-report_899
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_57

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1964, delivery_1966, delivery_1967, outcome-report_4128, outcome-report_4132, secondary-report_2032, secondary-report_2034
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_58

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_58, ad_131, ad_184, delivery_697, delivery_698, delivery_699, delivery_700, outcome-report_1450, outcome-report_1456, outcome-report_5213, outcome-report_5215, secondary-report_795, secondary-report_796, secondary-report_797, secondary-report_798
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_59

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_737, ad-limit_739, delivery_831, delivery_832, delivery_833, outcome-report_1666, outcome-report_1668, outcome-report_1671, secondary-report_900, secondary-report_901, secondary-report_902
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_60

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_834, delivery_835, delivery_836, outcome-report_1673, outcome-report_1675, outcome-report_1677, secondary-report_903, secondary-report_904, secondary-report_905
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_61

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_63, delivery_1968, delivery_1970, outcome-report_4136, outcome-report_4140, secondary-report_2035, secondary-report_2037
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_62

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_137, ad-limit_138, ad-limit_140, delivery_1345, delivery_1346, outcome-report_2833, outcome-report_2835, secondary-report_1414, secondary-report_1415
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_63

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_707, ad-limit_708, ad-limit_709, ad_28, ad_29, delivery_837, delivery_838, delivery_839, outcome-report_1681, outcome-report_1682, outcome-report_1684, secondary-report_906, secondary-report_907, secondary-report_908
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_64

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_131, delivery_1971, delivery_1973, outcome-report_4142, outcome-report_4146, secondary-report_2038, secondary-report_2040
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_65

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_840, delivery_842, outcome-report_1686, outcome-report_1691, secondary-report_909, secondary-report_911
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_67

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_844, delivery_845, outcome-report_1695, outcome-report_1698, secondary-report_913, secondary-report_914
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_68

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_92, delivery_1974, delivery_1976, outcome-report_4148, outcome-report_4152, secondary-report_2041, secondary-report_2043
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_70

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_846, outcome-report_1703, secondary-report_915
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_71

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_71, ad-limit_817, ad-limit_820, ad_201, delivery_1979, delivery_1980, outcome-report_4161, outcome-report_5234, outcome-report_5235, secondary-report_2044, secondary-report_2045, secondary-report_2046, video-segment_560
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_72

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_85, delivery_1981, delivery_1983, outcome-report_4163, outcome-report_4167, secondary-report_2047, secondary-report_2049
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_73

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1985, delivery_1987, delivery_1988, outcome-report_4172, outcome-report_4176, secondary-report_2050, secondary-report_2052
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_74

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_848, outcome-report_1708, secondary-report_917
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_75

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_637, ad-limit_638, delivery_1989, delivery_1991, outcome-report_4180, outcome-report_4184, secondary-report_2053, secondary-report_2055
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_76

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_850, delivery_851, delivery_852, outcome-report_1710, outcome-report_1712, outcome-report_1715, secondary-report_2511, secondary-report_2512
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_77

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_77, delivery_585, delivery_586, outcome-report_1224, outcome-report_1226, outcome-report_1228, secondary-report_675, secondary-report_676, secondary-report_677
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_78

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_78, ad-limit_923, ad-limit_927, ad_219, delivery_1992, delivery_1994, outcome-report_4190, outcome-report_5270, outcome-report_5271, secondary-report_2056, secondary-report_2057, secondary-report_2058
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_80

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_80, delivery_667, delivery_668, outcome-report_1388, outcome-report_1390, outcome-report_1392, secondary-report_761, secondary-report_762, secondary-report_763
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_81

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_853, outcome-report_1720, secondary-report_922
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_82

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_489, ad-limit_490, ad-limit_491, delivery_2376, delivery_2377, outcome-report_4988, outcome-report_4990, secondary-report_2387, secondary-report_2388
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_83

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_76, delivery_855, delivery_856, delivery_857, outcome-report_1723, outcome-report_1724, outcome-report_1727, secondary-report_924, secondary-report_925, secondary-report_926
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_85

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_85, delivery_654, delivery_655, delivery_656, outcome-report_1364, outcome-report_1366, outcome-report_1368, secondary-report_748, secondary-report_749, secondary-report_751
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_86

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_86, ad-limit_863, ad-limit_867, ad_208, delivery_1995, delivery_1997, outcome-report_4196, outcome-report_5250, outcome-report_5251, secondary-report_2059, secondary-report_2060, secondary-report_2061, video-segment_608
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_87

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_77, delivery_861, delivery_862, outcome-report_1737, outcome-report_1738, secondary-report_930, secondary-report_931
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_88

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_12, ad-limit_13, delivery_753, delivery_754, delivery_755, outcome-report_1505, outcome-report_1507, outcome-report_1509, secondary-report_822, secondary-report_823, secondary-report_824
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_89

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_89, delivery_564, delivery_565, delivery_566, outcome-report_1184, outcome-report_1186, outcome-report_1188, secondary-report_654, secondary-report_655, secondary-report_657
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_90

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1358, delivery_1360, delivery_1361, delivery_1362, delivery_1363, outcome-report_2861, outcome-report_2865, outcome-report_2867, outcome-report_2869, outcome-report_2871, secondary-report_1427, secondary-report_1429, secondary-report_1430, secondary-report_1431, secondary-report_1432
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_91

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_48, ad-limit_49, delivery_789, delivery_790, delivery_791, outcome-report_1577, outcome-report_1579, outcome-report_1581, secondary-report_858, secondary-report_859, secondary-report_860
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_93

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_93, ad-limit_901, ad-limit_904, ad_215, delivery_1999, delivery_2000, outcome-report_4202, outcome-report_5262, outcome-report_5263, secondary-report_2062, secondary-report_2063, secondary-report_2064
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_94

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1370, delivery_1372, delivery_1373, outcome-report_2885, outcome-report_2889, outcome-report_2891, secondary-report_1439, secondary-report_1441, secondary-report_1442
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_99

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2001, delivery_2003, delivery_2004, outcome-report_4204, outcome-report_4208, secondary-report_2065, secondary-report_2067
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_100

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_493, ad-limit_494, ad-limit_495, delivery_2378, delivery_2379, delivery_2380, outcome-report_4992, outcome-report_4994, outcome-report_4996, secondary-report_2389, secondary-report_2390, secondary-report_2391
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_101

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_652, ad-limit_653, ad_101, delivery_2006, delivery_2007, outcome-report_4215, outcome-report_4217, secondary-report_2069, secondary-report_2070
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_102

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_863, outcome-report_1744, secondary-report_932
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_103

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_646, ad-limit_647, ad_54, delivery_2008, delivery_2010, outcome-report_4219, outcome-report_4223, secondary-report_2071, secondary-report_2073
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_106

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_117, delivery_2011, delivery_2013, outcome-report_4225, outcome-report_4229, secondary-report_2074, secondary-report_2076
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_107

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_107, ad_156, delivery_574, delivery_575, delivery_576, outcome-report_1202, outcome-report_1204, outcome-report_1206, outcome-report_1208, secondary-report_664, secondary-report_665, secondary-report_666, secondary-report_667
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_109

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_79, delivery_871, delivery_872, delivery_873, outcome-report_1760, outcome-report_1762, outcome-report_1764, secondary-report_940, secondary-report_941, secondary-report_942
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_111

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_139, ad_140, delivery_877, delivery_878, delivery_879, outcome-report_1774, outcome-report_1776, outcome-report_1778, secondary-report_946, secondary-report_947, secondary-report_948
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_112

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_112, delivery_641, delivery_642, outcome-report_1336, outcome-report_1338, outcome-report_1340, secondary-report_734, secondary-report_735, secondary-report_736
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_113

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_45, ad-limit_46, delivery_786, delivery_787, delivery_788, outcome-report_1571, outcome-report_1573, outcome-report_1575, secondary-report_855, secondary-report_856, secondary-report_857
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_114

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_880, outcome-report_1783, secondary-report_949
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_115

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_154, ad-limit_155, delivery_1391, outcome-report_2930, secondary-report_1460
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_116

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_882, delivery_884, outcome-report_1785, outcome-report_1789, secondary-report_951, secondary-report_953
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_117

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1393, delivery_1395, delivery_1396, delivery_1397, delivery_1398, outcome-report_2934, outcome-report_2938, outcome-report_2940, outcome-report_2942, outcome-report_2944, secondary-report_1462, secondary-report_1464, secondary-report_1465, secondary-report_1466, secondary-report_1467
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_118

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_81, delivery_885, delivery_886, outcome-report_1792, outcome-report_1793, secondary-report_954, secondary-report_955
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_119

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_82, delivery_887, delivery_888, delivery_889, outcome-report_1797, outcome-report_1799, outcome-report_1801, secondary-report_956, secondary-report_957, secondary-report_958
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_121

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_57, ad-limit_58, delivery_798, delivery_799, delivery_800, outcome-report_1595, outcome-report_1597, outcome-report_1599, secondary-report_867, secondary-report_868, secondary-report_869
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_122

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_66, ad-limit_67, delivery_807, delivery_808, delivery_809, outcome-report_1613, outcome-report_1615, outcome-report_1617, secondary-report_876, secondary-report_877, secondary-report_878
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_123

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_123, delivery_661, delivery_662, outcome-report_1376, outcome-report_1378, outcome-report_1380, secondary-report_755, secondary-report_756, secondary-report_757
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_124

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_83, delivery_893, delivery_894, delivery_895, outcome-report_1811, outcome-report_1813, outcome-report_1815, secondary-report_962, secondary-report_963, secondary-report_964
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_126

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_126, ad-limit_803, ad-limit_807, ad_199, delivery_2015, delivery_2017, outcome-report_4238, outcome-report_5230, outcome-report_5231, secondary-report_2077, secondary-report_2078, secondary-report_2079, video-segment_548
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_127

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_127, ad-limit_793, ad-limit_796, ad_197, delivery_2019, delivery_2020, outcome-report_4244, outcome-report_5226, outcome-report_5227, secondary-report_2080, secondary-report_2081, secondary-report_2082, video-segment_536
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_128

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_128, delivery_532, delivery_533, delivery_534, outcome-report_1120, outcome-report_1122, outcome-report_1124, secondary-report_621, secondary-report_622, secondary-report_624
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_129

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_84, delivery_896, delivery_897, outcome-report_1819, outcome-report_1820, secondary-report_965, secondary-report_966
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_131

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_09, delivery_2021, delivery_2023, outcome-report_4246, outcome-report_4250, secondary-report_2083, secondary-report_2085
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_132

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_09, delivery_2025, delivery_2027, outcome-report_4255, outcome-report_4259, secondary-report_2086, secondary-report_2088
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_133

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2028, delivery_2030, delivery_2031, outcome-report_4261, outcome-report_4265, secondary-report_2089, secondary-report_2091
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_134

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_134, delivery_547, delivery_548, outcome-report_1148, outcome-report_1150, outcome-report_1152, secondary-report_636, secondary-report_637, secondary-report_638
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_135

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_899, delivery_900, outcome-report_1825, outcome-report_1828, secondary-report_968, secondary-report_969
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_138

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_21, ad-limit_22, ad_21, ad_23, delivery_762, delivery_763, delivery_764, outcome-report_1523, outcome-report_1525, outcome-report_1527, secondary-report_831, secondary-report_832, secondary-report_833
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_139

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_85, delivery_901, delivery_902, outcome-report_1831, outcome-report_1832, secondary-report_970, secondary-report_971
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_140

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2032, delivery_2034, delivery_2035, outcome-report_4270, outcome-report_4274, secondary-report_2092, secondary-report_2094
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_141

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_903, delivery_904, delivery_905, outcome-report_1835, outcome-report_1837, outcome-report_1839, secondary-report_972, secondary-report_973, secondary-report_974
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_142

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2036, delivery_2038, delivery_2039, outcome-report_4279, outcome-report_4283, secondary-report_2095, secondary-report_2097
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_143

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_497, ad-limit_498, ad-limit_499, delivery_2381, delivery_2382, outcome-report_4998, outcome-report_5000, secondary-report_2392, secondary-report_2393
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_145

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_749, ad-limit_751, delivery_906, delivery_907, delivery_908, outcome-report_1843, outcome-report_1844, outcome-report_1846, secondary-report_975, secondary-report_976, secondary-report_977
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_147

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_909, delivery_910, delivery_911, outcome-report_1848, outcome-report_1850, outcome-report_1852, secondary-report_978, secondary-report_979, secondary-report_980
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_148

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_180, ad-limit_181, ad-limit_183, delivery_1412, delivery_1413, outcome-report_2973, outcome-report_2975, secondary-report_1481, secondary-report_1482
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_149

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_912, outcome-report_1857, secondary-report_981
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_150

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_184, ad_50, ad_51, delivery_1414, delivery_1416, outcome-report_2977, outcome-report_2981, secondary-report_1483, secondary-report_1485
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_151

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_914, delivery_915, delivery_916, outcome-report_1859, outcome-report_1861, outcome-report_1863, secondary-report_983, secondary-report_984, secondary-report_985
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_152

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2040, delivery_2042, delivery_2043, outcome-report_4287, outcome-report_4291, secondary-report_2098, secondary-report_2100
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_153

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_42, ad-limit_43, delivery_783, delivery_784, delivery_785, outcome-report_1565, outcome-report_1567, outcome-report_1569, secondary-report_852, secondary-report_853, secondary-report_854
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_155

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_920, delivery_922, outcome-report_1872, outcome-report_1877, secondary-report_989, secondary-report_991
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_156

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_186, delivery_1417, delivery_1419, outcome-report_2984, outcome-report_2988, secondary-report_1486, secondary-report_1488
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_157

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_97, delivery_2044, delivery_2046, outcome-report_4295, outcome-report_4299, secondary-report_2101, secondary-report_2103
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_158

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2383, delivery_2384, outcome-report_5002, outcome-report_5004, secondary-report_2394, secondary-report_2395
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_160

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_21, delivery_2047, delivery_2049, outcome-report_4301, outcome-report_4305, secondary-report_2104, secondary-report_2106
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_161

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_161, delivery_647, delivery_648, delivery_649, delivery_650, outcome-report_1350, outcome-report_1352, outcome-report_1356, secondary-report_2500, secondary-report_741, secondary-report_742, secondary-report_744
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_162

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_685, ad-limit_686, delivery_2051, delivery_2053, outcome-report_4310, outcome-report_4314, secondary-report_2107, secondary-report_2109
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_164

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_923, delivery_925, outcome-report_1884, outcome-report_5212, secondary-report_992, secondary-report_994
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_165

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_501, ad-limit_502, ad-limit_503, delivery_2385, delivery_2386, outcome-report_5006, outcome-report_5008, secondary-report_2396, secondary-report_2397
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_166

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_166, delivery_670, delivery_671, outcome-report_1394, outcome-report_1396, outcome-report_1398, secondary-report_764, secondary-report_765, secondary-report_766
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_168

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_87, delivery_929, delivery_930, delivery_931, outcome-report_1893, outcome-report_1895, outcome-report_1897, secondary-report_1000, secondary-report_998, secondary-report_999
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_169

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1428, delivery_1429, delivery_1431, delivery_1432, delivery_1433, outcome-report_3007, outcome-report_3009, outcome-report_3013, outcome-report_3015, outcome-report_3017, secondary-report_1497, secondary-report_1498, secondary-report_1500, secondary-report_1501, secondary-report_1502
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_170

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_107, delivery_2054, delivery_2056, outcome-report_4316, outcome-report_4320, secondary-report_2110, secondary-report_2112
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_171

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_67, delivery_2058, delivery_2060, outcome-report_4325, outcome-report_4329, secondary-report_2113, secondary-report_2115
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_172

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_88, delivery_932, delivery_933, delivery_934, outcome-report_1901, outcome-report_1903, outcome-report_1905, secondary-report_1001, secondary-report_1002, secondary-report_1003
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_173

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1434, delivery_1435, delivery_1437, delivery_1438, delivery_1439, outcome-report_3019, outcome-report_3021, outcome-report_3025, outcome-report_3027, outcome-report_3029, secondary-report_1503, secondary-report_1504, secondary-report_1506, secondary-report_1507, secondary-report_1508
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_175

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1446, delivery_1447, delivery_1449, delivery_1450, delivery_1451, outcome-report_3043, outcome-report_3045, outcome-report_3049, outcome-report_3051, outcome-report_3053, secondary-report_1515, secondary-report_1516, secondary-report_1518, secondary-report_1519, secondary-report_1520
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_176

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_41, delivery_2061, delivery_2063, outcome-report_4331, outcome-report_4335, secondary-report_2116, secondary-report_2118
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_177

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_50, delivery_935, outcome-report_1911, secondary-report_1004
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_178

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1452, delivery_1454, delivery_1455, delivery_1456, delivery_1457, outcome-report_3055, outcome-report_3059, outcome-report_3061, outcome-report_3063, outcome-report_3065, secondary-report_1521, secondary-report_1523, secondary-report_1524, secondary-report_1525, secondary-report_1526
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_179

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_937, delivery_939, outcome-report_1913, outcome-report_1917, secondary-report_1006, secondary-report_1008
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_180

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_50, delivery_940, delivery_942, outcome-report_1919, outcome-report_1923, secondary-report_1009, secondary-report_1011
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_182

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_39, ad-limit_40, delivery_780, delivery_781, delivery_782, outcome-report_1559, outcome-report_1561, outcome-report_1563, secondary-report_849, secondary-report_850, secondary-report_851
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_183

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_50, delivery_1461, delivery_1463, delivery_1464, delivery_1465, delivery_1466, outcome-report_3074, outcome-report_3078, outcome-report_3080, outcome-report_3082, outcome-report_3084, secondary-report_1530, secondary-report_1532, secondary-report_1533, secondary-report_1534, secondary-report_1535
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_184

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_184, delivery_629, delivery_630, outcome-report_1312, outcome-report_1314, outcome-report_1316, secondary-report_721, secondary-report_722, secondary-report_723
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_188

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_664, ad-limit_665, ad_33, delivery_2065, delivery_2067, outcome-report_4340, outcome-report_4344, secondary-report_2119, secondary-report_2121
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_189

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_140, delivery_947, delivery_948, outcome-report_1933, outcome-report_1936, secondary-report_2518
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_190

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_102, delivery_2068, delivery_2070, delivery_2071, outcome-report_4346, outcome-report_4350, secondary-report_2122, secondary-report_2124
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_191

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_200, ad-limit_201, ad-limit_203, ad_118, delivery_1472, delivery_1473, outcome-report_3097, outcome-report_3099, secondary-report_1541, secondary-report_1542
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_192

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_192, ad-limit_823, ad-limit_826, ad_201, delivery_2073, delivery_2074, outcome-report_4358, outcome-report_5236, outcome-report_5237, secondary-report_2125, secondary-report_2126, secondary-report_2127
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_193

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_102, delivery_2075, delivery_2077, delivery_2078, outcome-report_4360, outcome-report_4364, secondary-report_2128, secondary-report_2130
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_195

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_505, ad-limit_506, ad-limit_507, delivery_2387, delivery_2388, delivery_2389, outcome-report_5010, outcome-report_5012, outcome-report_5014, secondary-report_2398, secondary-report_2399, secondary-report_2400
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_196

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_196, delivery_632, delivery_633, outcome-report_1318, outcome-report_1320, outcome-report_1322, secondary-report_724, secondary-report_725, secondary-report_726
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_197

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_725, ad-limit_726, ad-limit_727, delivery_949, delivery_950, delivery_951, outcome-report_1938, outcome-report_1940, outcome-report_1943, secondary-report_1018, secondary-report_1019, secondary-report_1020
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_198

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2079, delivery_2081, delivery_2082, outcome-report_4368, outcome-report_4372, secondary-report_2131, secondary-report_2133
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_199

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_51, delivery_953, delivery_954, outcome-report_1947, outcome-report_1950, secondary-report_1022, secondary-report_1023
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_200

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_200, delivery_634, delivery_635, delivery_636, outcome-report_1324, outcome-report_1326, outcome-report_1328, secondary-report_727, secondary-report_728, secondary-report_730
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_201

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_208, delivery_1476, delivery_1478, outcome-report_3105, outcome-report_3109, secondary-report_1545, secondary-report_1547
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_202

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_955, delivery_957, outcome-report_1952, outcome-report_1957, secondary-report_1024, secondary-report_1026
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_205

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_509, ad-limit_510, ad-limit_511, delivery_2390, delivery_2391, delivery_2392, outcome-report_5016, outcome-report_5018, outcome-report_5020, secondary-report_2401, secondary-report_2402, secondary-report_2403
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_207

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_513, ad-limit_514, ad-limit_515, delivery_2393, delivery_2394, outcome-report_5022, outcome-report_5024, secondary-report_2404, secondary-report_2405
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_208

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1484, delivery_1486, delivery_1487, delivery_1488, delivery_1489, outcome-report_3123, outcome-report_3127, outcome-report_3129, outcome-report_3131, outcome-report_3133, secondary-report_1553, secondary-report_1555, secondary-report_1556, secondary-report_1557, secondary-report_1558
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_209

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_961, delivery_962, delivery_963, outcome-report_1966, outcome-report_1968, outcome-report_1971, secondary-report_2506, secondary-report_2508
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_210

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_90, delivery_964, delivery_965, delivery_966, outcome-report_1974, outcome-report_1975, outcome-report_1978, secondary-report_1033, secondary-report_1034, secondary-report_1035
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_211

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_51, delivery_1490, delivery_1491, delivery_1493, delivery_1494, delivery_1495, outcome-report_3135, outcome-report_3137, outcome-report_3141, outcome-report_3143, outcome-report_3145, secondary-report_1559, secondary-report_1560, secondary-report_1562, secondary-report_1563, secondary-report_1564
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_212

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_217, delivery_1497, delivery_1498, outcome-report_3149, outcome-report_3151, secondary-report_1566, secondary-report_1567
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_213

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1499, delivery_1501, delivery_1502, delivery_1503, delivery_1504, outcome-report_3154, outcome-report_3158, outcome-report_3160, outcome-report_3162, outcome-report_3164, secondary-report_1568, secondary-report_1570, secondary-report_1571, secondary-report_1572, secondary-report_1573
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_214

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1505, delivery_1506, delivery_1508, delivery_1509, delivery_1510, outcome-report_3166, outcome-report_3168, outcome-report_3172, outcome-report_3174, outcome-report_3176, secondary-report_1574, secondary-report_1575, secondary-report_1577, secondary-report_1578, secondary-report_1579
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_215

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1511, delivery_1512, delivery_1514, delivery_1515, delivery_1516, outcome-report_3178, outcome-report_3180, outcome-report_3184, outcome-report_3186, outcome-report_3188, secondary-report_1580, secondary-report_1581, secondary-report_1583, secondary-report_1584, secondary-report_1585
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_216

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_216, ad-limit_779, ad-limit_783, ad_195, delivery_2083, delivery_2085, outcome-report_4381, outcome-report_5222, outcome-report_5223, secondary-report_2134, secondary-report_2135, secondary-report_2136, video-segment_524
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_217

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2086, delivery_2088, delivery_2089, outcome-report_4383, outcome-report_4387, secondary-report_2137, secondary-report_2139
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_218

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_967, delivery_969, outcome-report_1981, outcome-report_1985, secondary-report_1036, secondary-report_1038
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_219

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_219, ad_13, delivery_539, delivery_541, delivery_542, outcome-report_1134, outcome-report_1136, outcome-report_1138, outcome-report_1140, secondary-report_629, secondary-report_630, secondary-report_631, secondary-report_632
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_221

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_517, ad-limit_518, ad-limit_519, ad_139, ad_140, delivery_2395, delivery_2396, outcome-report_5026, outcome-report_5028, secondary-report_2406, secondary-report_2407
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_222

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_222, delivery_590, delivery_591, delivery_592, outcome-report_1236, outcome-report_1238, outcome-report_1240, secondary-report_681, secondary-report_682, secondary-report_684
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_224

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_521, ad-limit_522, ad-limit_523, delivery_2397, delivery_2398, delivery_2399, outcome-report_5030, outcome-report_5032, outcome-report_5034, secondary-report_2408, secondary-report_2409, secondary-report_2410
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_225

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_91, delivery_970, delivery_971, outcome-report_1988, outcome-report_1989, secondary-report_1039, secondary-report_1040
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_226

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_972, delivery_973, delivery_974, outcome-report_1992, outcome-report_1994, outcome-report_1996, secondary-report_1041, secondary-report_1042, secondary-report_1043
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_227

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_92, delivery_975, delivery_976, outcome-report_1999, outcome-report_2000, secondary-report_1044, secondary-report_1045
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_228

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_228, ad-limit_809, ad-limit_813, ad_199, delivery_2090, delivery_2092, outcome-report_4395, outcome-report_5232, outcome-report_5233, secondary-report_2140, secondary-report_2141, secondary-report_2142
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_229

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_21, delivery_2093, delivery_2095, outcome-report_4397, outcome-report_4401, secondary-report_2143, secondary-report_2145
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_231

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_980, delivery_981, delivery_982, outcome-report_2010, outcome-report_2012, outcome-report_2014, secondary-report_1049, secondary-report_1050, secondary-report_1051
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_232

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_93, delivery_983, delivery_984, delivery_985, outcome-report_2017, outcome-report_2018, outcome-report_2021, secondary-report_1052, secondary-report_1053, secondary-report_1054
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_233

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_30, ad-limit_31, delivery_771, delivery_772, delivery_773, outcome-report_1541, outcome-report_1543, outcome-report_1545, secondary-report_840, secondary-report_841, secondary-report_842
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_234

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1522, delivery_1523, delivery_1525, delivery_1526, delivery_1527, outcome-report_3201, outcome-report_3203, outcome-report_3207, outcome-report_3209, outcome-report_3211, secondary-report_1591, secondary-report_1592, secondary-report_1594, secondary-report_1595, secondary-report_1596
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_235

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_94, delivery_986, delivery_987, delivery_988, outcome-report_2025, outcome-report_2026, outcome-report_2029, secondary-report_1055, secondary-report_1056, secondary-report_1057
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_236

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_628, ad-limit_629, delivery_2098, delivery_2099, outcome-report_4408, outcome-report_4410, secondary-report_2147, secondary-report_2148
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_237

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_676, ad-limit_677, delivery_2100, delivery_2102, outcome-report_4412, outcome-report_4416, secondary-report_2149, secondary-report_2151
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_238

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_989, outcome-report_2035, secondary-report_1058
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_240

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2103, delivery_2105, delivery_2106, outcome-report_4418, outcome-report_4422, secondary-report_2152, secondary-report_2154
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_241

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_241, ad-limit_877, ad-limit_880, ad_210, delivery_2108, delivery_2109, outcome-report_4431, outcome-report_5254, outcome-report_5255, secondary-report_2155, secondary-report_2156, secondary-report_2157
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_242

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_97, delivery_2110, delivery_2112, outcome-report_4433, outcome-report_4437, secondary-report_2158, secondary-report_2160
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_243

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_994, delivery_996, outcome-report_2043, outcome-report_2047, secondary-report_1063, secondary-report_1065
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_244

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_244, delivery_553, delivery_554, outcome-report_1160, outcome-report_1162, outcome-report_1164, secondary-report_642, secondary-report_643, secondary-report_644
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_245

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_743, ad-limit_745, delivery_997, delivery_998, delivery_999, outcome-report_2051, outcome-report_2052, outcome-report_2054, secondary-report_1066, secondary-report_1067, secondary-report_1068
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_246

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_246, ad-limit_853, ad-limit_856, ad_207, delivery_2114, delivery_2115, outcome-report_4443, outcome-report_5246, outcome-report_5247, secondary-report_2161, secondary-report_2162, secondary-report_2163, video-segment_593
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_247

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_731, ad-limit_732, ad-limit_733, delivery_1000, delivery_1001, delivery_1002, outcome-report_2056, outcome-report_2058, outcome-report_2061, secondary-report_1069, secondary-report_1070, secondary-report_1071
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_249

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_249, ad-limit_769, ad-limit_772, ad_193, delivery_1532, delivery_1533, delivery_1534, delivery_1535, delivery_1536, outcome-report_3224, outcome-report_3226, outcome-report_3228, outcome-report_3230, outcome-report_5218, outcome-report_5219, secondary-report_1600, secondary-report_1601, secondary-report_1602, secondary-report_1603, secondary-report_1604
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_250

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_250, delivery_597, delivery_598, outcome-report_1248, outcome-report_1250, outcome-report_1252, secondary-report_688, secondary-report_689, secondary-report_690
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_251

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_251, delivery_688, delivery_689, outcome-report_1430, outcome-report_1432, outcome-report_1434, secondary-report_784, secondary-report_785, secondary-report_786
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_253

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1003, outcome-report_2066, secondary-report_1072
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_254

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_97, delivery_1005, delivery_1006, outcome-report_2069, outcome-report_2070, secondary-report_1074, secondary-report_1075
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_255

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1539, delivery_1540, delivery_1542, delivery_1543, delivery_1544, outcome-report_3236, outcome-report_3238, outcome-report_3242, outcome-report_3244, outcome-report_3246, secondary-report_1608, secondary-report_1609, secondary-report_1611, secondary-report_1612, secondary-report_1613
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_256

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_230, delivery_1545, delivery_1547, outcome-report_3248, outcome-report_3252, secondary-report_1614, secondary-report_1616
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_257

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_63, delivery_2116, delivery_2118, outcome-report_4445, outcome-report_4449, secondary-report_2164, secondary-report_2166
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_258

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_233, delivery_1549, delivery_1550, outcome-report_3257, outcome-report_3259, secondary-report_1618, secondary-report_1619
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_260

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_98, delivery_1010, delivery_1011, delivery_1012, outcome-report_2081, outcome-report_2082, outcome-report_2085, secondary-report_1079, secondary-report_1080, secondary-report_1081
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_261

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_235, delivery_1552, delivery_1553, outcome-report_3264, outcome-report_3266, secondary-report_1621, secondary-report_1622
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_263

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_99, delivery_1013, delivery_1014, delivery_1015, outcome-report_2089, outcome-report_2090, outcome-report_2093, secondary-report_1082, secondary-report_1083, secondary-report_1084
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_264

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_525, ad-limit_526, ad-limit_527, delivery_2400, delivery_2401, outcome-report_5036, outcome-report_5038, secondary-report_2411, secondary-report_2412
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_265

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_239, delivery_1558, delivery_1559, outcome-report_3278, outcome-report_3280, secondary-report_1627, secondary-report_1628
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_266

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_240, delivery_1560, delivery_1562, outcome-report_3283, outcome-report_3287, secondary-report_1629, secondary-report_1631
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_267

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_46, delivery_2119, delivery_2121, outcome-report_4451, outcome-report_4455, secondary-report_2167, secondary-report_2169
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_268

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_268, ad-limit_829, ad-limit_832, ad_203, delivery_2123, delivery_2124, outcome-report_4461, outcome-report_5238, outcome-report_5239, secondary-report_2170, secondary-report_2171, secondary-report_2172, video-segment_569
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_270

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1563, delivery_1565, delivery_1566, delivery_1567, delivery_1568, outcome-report_3290, outcome-report_3294, outcome-report_3296, outcome-report_3298, outcome-report_3300, secondary-report_1632, secondary-report_1634, secondary-report_1635, secondary-report_1636, secondary-report_1637
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_272

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1020, delivery_1021, outcome-report_2104, outcome-report_2107, secondary-report_1089, secondary-report_1090
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_273

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_50, delivery_2125, delivery_2127, delivery_2128, outcome-report_4463, outcome-report_4467, secondary-report_2173, secondary-report_2175
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_274

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2129, delivery_2131, delivery_2132, outcome-report_4472, outcome-report_4476, secondary-report_2176, secondary-report_2178
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_275

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_75, ad_76, delivery_719, delivery_720, delivery_721, outcome-report_1494, outcome-report_1496, outcome-report_1498, secondary-report_816, secondary-report_817, secondary-report_818
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_276

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_46, delivery_2133, delivery_2135, outcome-report_4480, outcome-report_4484, secondary-report_2179, secondary-report_2181
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_277

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2136, delivery_2138, delivery_2139, outcome-report_4486, outcome-report_4490, secondary-report_2182, secondary-report_2184
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_281

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_100, delivery_1028, delivery_1029, delivery_1030, outcome-report_2123, outcome-report_2125, outcome-report_2127, secondary-report_1097, secondary-report_1098, secondary-report_1099
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_282

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_746, ad-limit_748, delivery_1031, delivery_1032, delivery_1033, outcome-report_2130, outcome-report_2132, outcome-report_2135, secondary-report_1100, secondary-report_1101, secondary-report_1102
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_283

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_41, delivery_2140, delivery_2142, outcome-report_4494, outcome-report_4498, secondary-report_2185, secondary-report_2187
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_285

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2144, delivery_2146, delivery_2147, outcome-report_4503, outcome-report_4507, secondary-report_2188, secondary-report_2190
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_287

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2148, delivery_2150, delivery_2151, outcome-report_4511, outcome-report_4515, secondary-report_2191, secondary-report_2193
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_288

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2152, delivery_2154, delivery_2155, outcome-report_4520, outcome-report_4524, secondary-report_2194, secondary-report_2196
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_289

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1576, delivery_1577, delivery_1579, delivery_1580, delivery_1581, outcome-report_3317, outcome-report_3319, outcome-report_3323, outcome-report_3325, outcome-report_3327, secondary-report_1645, secondary-report_1646, secondary-report_1648, secondary-report_1649, secondary-report_1650
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_290

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_252, ad-limit_253, ad-limit_255, delivery_1582, delivery_1583, outcome-report_3329, outcome-report_3331, secondary-report_1651, secondary-report_1652
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_291

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_761, ad-limit_763, delivery_1037, delivery_1038, delivery_1039, outcome-report_2143, outcome-report_2145, outcome-report_2148, secondary-report_1106, secondary-report_1107, secondary-report_1108
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_293

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_15, ad-limit_16, ad_13, delivery_756, delivery_757, delivery_758, outcome-report_1511, outcome-report_1513, outcome-report_1515, secondary-report_825, secondary-report_826, secondary-report_827, video-segment_446
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_294

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_294, delivery_559, delivery_560, outcome-report_1172, outcome-report_1174, outcome-report_1176, secondary-report_648, secondary-report_649, secondary-report_650
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_295

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1586, delivery_1588, delivery_1589, delivery_1590, delivery_1591, outcome-report_3337, outcome-report_3341, outcome-report_3343, outcome-report_3345, outcome-report_3347, secondary-report_1655, secondary-report_1657, secondary-report_1658, secondary-report_1659, secondary-report_1660
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_296

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2402, delivery_2403, outcome-report_5040, outcome-report_5042, secondary-report_2413, secondary-report_2414
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_297

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1592, delivery_1594, delivery_1595, delivery_1596, delivery_1597, outcome-report_3349, outcome-report_3353, outcome-report_3355, outcome-report_3357, outcome-report_3359, secondary-report_1661, secondary-report_1663, secondary-report_1664, secondary-report_1665, secondary-report_1666
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_298

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_101, delivery_1040, delivery_1041, outcome-report_2151, outcome-report_2152, secondary-report_1109, secondary-report_1110
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_299

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1042, delivery_1044, outcome-report_2155, outcome-report_2159, secondary-report_1111, secondary-report_1113
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_300

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_107, delivery_2156, delivery_2158, outcome-report_4529, outcome-report_4533, secondary-report_2197, secondary-report_2199
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_302

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_302, delivery_678, delivery_679, delivery_680, outcome-report_1412, outcome-report_1414, outcome-report_1416, secondary-report_773, secondary-report_774, secondary-report_776
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_303

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_667, ad-limit_668, delivery_2160, delivery_2162, outcome-report_4538, outcome-report_4542, secondary-report_2200, secondary-report_2202
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_304

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_123, delivery_2163, delivery_2165, outcome-report_4544, outcome-report_4548, secondary-report_2203, secondary-report_2205
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_305

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_305, ad-limit_887, ad-limit_891, ad_213, delivery_2166, delivery_2168, outcome-report_4554, outcome-report_5258, outcome-report_5259, secondary-report_2206, secondary-report_2207, secondary-report_2208
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_306

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2169, delivery_2171, delivery_2172, outcome-report_4556, outcome-report_4560, secondary-report_2209, secondary-report_2211
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_307

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_716, ad-limit_717, ad-limit_718, delivery_1045, delivery_1046, delivery_1047, outcome-report_2161, outcome-report_2163, outcome-report_2166, secondary-report_1114, secondary-report_1115, secondary-report_1116
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_308

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_734, ad-limit_735, ad-limit_736, delivery_1048, delivery_1049, delivery_1050, outcome-report_2170, outcome-report_2171, outcome-report_2173, secondary-report_1117, secondary-report_1118, secondary-report_1119
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_309

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1051, delivery_1052, delivery_1053, outcome-report_2175, outcome-report_2177, outcome-report_2179, secondary-report_1120, secondary-report_1121, secondary-report_1122
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_311

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_102, delivery_1054, delivery_1055, outcome-report_2182, outcome-report_2183, secondary-report_1123, secondary-report_1124
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_312

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_268, ad-limit_269, delivery_1602, outcome-report_3369, secondary-report_1671
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_313

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_529, ad-limit_530, ad-limit_531, delivery_2404, delivery_2405, delivery_2406, outcome-report_5044, outcome-report_5046, outcome-report_5048, secondary-report_2415, secondary-report_2416, secondary-report_2417
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_314

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2173, delivery_2175, delivery_2176, outcome-report_4564, outcome-report_4568, secondary-report_2212, secondary-report_2214
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_315

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_117, delivery_1056, outcome-report_2189, secondary-report_1125
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_316

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1604, delivery_1606, delivery_1607, outcome-report_3373, outcome-report_3377, outcome-report_3379, secondary-report_1673, secondary-report_1675, secondary-report_1676
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_317

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_317, delivery_556, delivery_557, outcome-report_1166, outcome-report_1168, outcome-report_1170, secondary-report_645, secondary-report_646, secondary-report_647
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_318

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_318, delivery_568, delivery_569, outcome-report_1190, outcome-report_1192, outcome-report_1194, secondary-report_658, secondary-report_659, secondary-report_660
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_319

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_533, ad-limit_534, ad-limit_535, delivery_2407, delivery_2408, delivery_2409, outcome-report_5050, outcome-report_5052, outcome-report_5054, secondary-report_2418, secondary-report_2419, secondary-report_2420
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_320

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_537, ad-limit_538, ad-limit_539, delivery_2410, delivery_2411, delivery_2412, outcome-report_5056, outcome-report_5058, outcome-report_5060, secondary-report_2421, secondary-report_2422, secondary-report_2423
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_322

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1058, delivery_1060, outcome-report_2191, outcome-report_2195, secondary-report_1127, secondary-report_1129
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_323

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1061, delivery_1063, outcome-report_2202, outcome-report_5211, secondary-report_1130, secondary-report_1132
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_325

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2177, delivery_2179, delivery_2180, outcome-report_4573, outcome-report_4577, secondary-report_2215, secondary-report_2217
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_326

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_58, delivery_2181, delivery_2183, outcome-report_4582, outcome-report_4586, secondary-report_2218, secondary-report_2220
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_327

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_104, delivery_1064, delivery_1065, outcome-report_2205, outcome-report_2206, secondary-report_1133, secondary-report_1134
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_328

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_541, ad-limit_542, ad-limit_543, delivery_2413, delivery_2414, delivery_2415, outcome-report_5062, outcome-report_5064, outcome-report_5066, secondary-report_2424, secondary-report_2425, secondary-report_2426
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_329

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1066, delivery_1068, outcome-report_2209, outcome-report_2214, secondary-report_1135, secondary-report_1137
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_330

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_278, delivery_1613, delivery_1615, outcome-report_3392, outcome-report_3396, secondary-report_1682, secondary-report_1684
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_331

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_85, delivery_2184, delivery_2186, outcome-report_4588, outcome-report_4592, secondary-report_2221, secondary-report_2223
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_332

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_545, ad-limit_546, ad-limit_547, delivery_2416, delivery_2417, outcome-report_5068, outcome-report_5070, secondary-report_2427, secondary-report_2428
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_333

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_549, ad-limit_550, ad-limit_551, delivery_2418, delivery_2419, outcome-report_5072, outcome-report_5074, secondary-report_2429, secondary-report_2430
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_334

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_281, delivery_1617, delivery_1618, outcome-report_3401, outcome-report_3403, secondary-report_1686, secondary-report_1687
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_335

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_282, ad-limit_283, ad-limit_285, delivery_1619, delivery_1620, outcome-report_3406, outcome-report_3408, secondary-report_1688, secondary-report_1689
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_336

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2188, delivery_2190, delivery_2191, outcome-report_4597, outcome-report_4601, secondary-report_2224, secondary-report_2226
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_337

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_337, delivery_550, delivery_551, outcome-report_1154, outcome-report_1156, outcome-report_1158, secondary-report_639, secondary-report_640, secondary-report_641
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_339

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_50, delivery_1072, delivery_1074, outcome-report_2223, outcome-report_2228, secondary-report_1141, secondary-report_1143
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_340

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1621, delivery_1623, delivery_1624, delivery_1625, delivery_1626, outcome-report_3410, outcome-report_3414, outcome-report_3416, outcome-report_3418, outcome-report_3420, secondary-report_1690, secondary-report_1692, secondary-report_1693, secondary-report_1694, secondary-report_1695
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_342

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1630, delivery_1631, delivery_1633, delivery_1634, delivery_1635, outcome-report_3429, outcome-report_3431, outcome-report_3435, outcome-report_3437, outcome-report_3439, secondary-report_1699, secondary-report_1700, secondary-report_1702, secondary-report_1703, secondary-report_1704
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_343

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_755, ad-limit_757, delivery_1075, delivery_1076, delivery_1077, outcome-report_2230, outcome-report_2232, outcome-report_2235, secondary-report_1144, secondary-report_1145, secondary-report_1146
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_346

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_752, ad-limit_754, delivery_1081, delivery_1082, delivery_1083, outcome-report_2244, outcome-report_2246, outcome-report_2249, secondary-report_1150, secondary-report_1151, secondary-report_1152
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_347

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_347, delivery_571, delivery_572, outcome-report_1196, outcome-report_1198, outcome-report_1200, secondary-report_661, secondary-report_662, secondary-report_663
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_348

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1084, outcome-report_2254, secondary-report_1153
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_349

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_24, ad_25, delivery_1086, delivery_1087, delivery_1088, outcome-report_2256, outcome-report_2258, outcome-report_2261, secondary-report_2501, secondary-report_2502
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_350

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2192, delivery_2194, delivery_2195, outcome-report_4606, outcome-report_4610, secondary-report_2227, secondary-report_2229
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_351

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1639, delivery_1640, delivery_1642, delivery_1643, delivery_1644, outcome-report_3448, outcome-report_3450, outcome-report_3454, outcome-report_3456, outcome-report_3458, secondary-report_1708, secondary-report_1709, secondary-report_1711, secondary-report_1712, secondary-report_1713
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_352

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_27, ad-limit_28, delivery_768, delivery_769, delivery_770, outcome-report_1535, outcome-report_1537, outcome-report_1539, secondary-report_837, secondary-report_838, secondary-report_839
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_353

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_290, delivery_1645, delivery_1647, outcome-report_3460, outcome-report_3464, secondary-report_1714, secondary-report_1716
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_354

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2196, delivery_2198, delivery_2199, outcome-report_4614, outcome-report_4618, secondary-report_2230, secondary-report_2232
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_355

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_355, delivery_708, delivery_709, delivery_710, outcome-report_1470, outcome-report_1472, outcome-report_1474, outcome-report_1476, secondary-report_805, secondary-report_806, secondary-report_807, secondary-report_808
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_358

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_139, ad_140, delivery_1089, delivery_1090, delivery_1091, outcome-report_2263, outcome-report_2265, outcome-report_2268, secondary-report_2520, secondary-report_2521
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_359

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_117, delivery_2200, delivery_2202, outcome-report_4622, outcome-report_4626, secondary-report_2233, secondary-report_2235
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_360

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1092, delivery_1093, delivery_1094, outcome-report_2270, outcome-report_2272, outcome-report_2274, secondary-report_1161, secondary-report_1162, secondary-report_1163
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_361

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1095, delivery_1097, outcome-report_2276, outcome-report_2280, secondary-report_1164, secondary-report_1166
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_362

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1656, delivery_1658, delivery_1659, delivery_1660, delivery_1661, outcome-report_3483, outcome-report_3487, outcome-report_3489, outcome-report_3491, outcome-report_3493, secondary-report_1725, secondary-report_1727, secondary-report_1728, secondary-report_1729, secondary-report_1730
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_364

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2204, delivery_2206, delivery_2207, outcome-report_4631, outcome-report_4635, secondary-report_2236, secondary-report_2238
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_365

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_296, ad-limit_297, delivery_1662, outcome-report_3495, secondary-report_1731
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_366

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_106, delivery_1101, delivery_1102, delivery_1103, outcome-report_2290, outcome-report_2291, outcome-report_2294, secondary-report_1170, secondary-report_1171, secondary-report_1172
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_367

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_300, ad-limit_301, ad-limit_303, delivery_1664, delivery_1665, outcome-report_3499, outcome-report_3501, secondary-report_1733, secondary-report_1734
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_370

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_308, ad-limit_309, ad-limit_311, delivery_1668, delivery_1669, outcome-report_3507, outcome-report_3509, secondary-report_1737, secondary-report_1738
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_371

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_75, delivery_2208, delivery_2210, outcome-report_4640, outcome-report_4644, secondary-report_2239, secondary-report_2241
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_372

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_118, delivery_1670, delivery_1671, delivery_1673, delivery_1674, delivery_1675, outcome-report_3511, outcome-report_3513, outcome-report_3517, outcome-report_3519, outcome-report_3521, secondary-report_1739, secondary-report_1740, secondary-report_1742, secondary-report_1743, secondary-report_1744
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_374

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_36, ad-limit_37, delivery_777, delivery_778, delivery_779, outcome-report_1553, outcome-report_1555, outcome-report_1557, secondary-report_846, secondary-report_847, secondary-report_848
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_375

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_553, ad-limit_554, ad-limit_555, delivery_2420, delivery_2421, outcome-report_5076, outcome-report_5078, secondary-report_2431, secondary-report_2432
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_376

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_376, ad-limit_839, ad-limit_843, ad_205, delivery_2212, delivery_2214, outcome-report_4653, outcome-report_5242, outcome-report_5243, secondary-report_2242, secondary-report_2243, secondary-report_2244, video-segment_584
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_377

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_13, delivery_2215, delivery_2217, outcome-report_4655, outcome-report_4659, secondary-report_2245, secondary-report_2247
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_378

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_378, delivery_658, delivery_659, outcome-report_1370, outcome-report_1372, outcome-report_1374, secondary-report_752, secondary-report_753, secondary-report_754
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_379

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_379, ad-limit_859, ad-limit_862, ad_207, delivery_2220, delivery_2221, outcome-report_4668, outcome-report_5248, outcome-report_5249, secondary-report_2248, secondary-report_2249, secondary-report_2250
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_380

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1107, delivery_1108, delivery_1109, outcome-report_2305, outcome-report_2306, outcome-report_2308, secondary-report_2513, secondary-report_2514
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_382

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1113, delivery_1114, delivery_1115, outcome-report_2319, outcome-report_2320, outcome-report_2322, secondary-report_2522, secondary-report_2523
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_383

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_557, ad-limit_558, ad-limit_559, delivery_2422, delivery_2423, outcome-report_5080, outcome-report_5082, secondary-report_2433, secondary-report_2434
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_384

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_92, delivery_2222, delivery_2224, outcome-report_4670, outcome-report_4674, secondary-report_2251, secondary-report_2253
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_385

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_314, ad-limit_315, ad-limit_317, delivery_1679, delivery_1680, outcome-report_3530, outcome-report_3532, secondary-report_1748, secondary-report_1749
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_386

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_561, ad-limit_562, ad-limit_563, delivery_2424, delivery_2425, outcome-report_5084, outcome-report_5086, secondary-report_2435, secondary-report_2436
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_387

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1681, delivery_1683, delivery_1684, delivery_1685, delivery_1686, outcome-report_3534, outcome-report_3538, outcome-report_3540, outcome-report_3542, outcome-report_3544, secondary-report_1750, secondary-report_1752, secondary-report_1753, secondary-report_1754, secondary-report_1755
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_388

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_388, ad-limit_911, ad-limit_915, ad_216, delivery_2226, delivery_2228, outcome-report_4683, outcome-report_5266, outcome-report_5267, secondary-report_2254, secondary-report_2255, secondary-report_2256
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_389

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1116, delivery_1117, delivery_1118, outcome-report_2326, outcome-report_2327, outcome-report_2329, secondary-report_2509, secondary-report_2510
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_390

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_107, ad_117, ad_118, delivery_1119, delivery_1120, outcome-report_2332, outcome-report_2333, secondary-report_1188, secondary-report_1189
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_391

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_391, ad-limit_937, ad-limit_940, ad_220, delivery_2230, delivery_2231, outcome-report_4689, outcome-report_5274, outcome-report_5275, secondary-report_2257, secondary-report_2258, secondary-report_2259, video-segment_620
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_392

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_565, ad-limit_566, ad-limit_567, delivery_2426, delivery_2427, outcome-report_5088, outcome-report_5090, secondary-report_2437, secondary-report_2438
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_393

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_393, delivery_527, delivery_528, outcome-report_1108, outcome-report_1110, outcome-report_1112, secondary-report_615, secondary-report_616, secondary-report_617
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_394

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_394, ad-limit_775, ad-limit_778, ad_193, delivery_1687, delivery_1688, delivery_1690, delivery_1691, delivery_1692, outcome-report_3546, outcome-report_3548, outcome-report_3554, outcome-report_3556, outcome-report_5220, outcome-report_5221, secondary-report_1756, secondary-report_1757, secondary-report_1758, secondary-report_1759, secondary-report_1760
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_395

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1121, delivery_1122, delivery_1123, outcome-report_2336, outcome-report_2338, outcome-report_2340, secondary-report_1190, secondary-report_1191, secondary-report_1192
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_396

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_318, delivery_1693, delivery_1695, outcome-report_3558, outcome-report_3562, secondary-report_1762, secondary-report_1764
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_397

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_397, ad-limit_869, ad-limit_873, ad_208, delivery_2232, delivery_2234, outcome-report_4695, outcome-report_5252, outcome-report_5253, secondary-report_2260, secondary-report_2261, secondary-report_2262
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_398

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_320, ad-limit_321, delivery_1696, outcome-report_3565, secondary-report_1765
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_399

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_399, delivery_684, delivery_685, delivery_686, outcome-report_1424, outcome-report_1426, outcome-report_1428, secondary-report_780, secondary-report_781, secondary-report_783
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_400

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_324, ad-limit_325, delivery_1698, outcome-report_3569, secondary-report_1767
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_401

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_569, ad-limit_570, ad-limit_571, delivery_2428, delivery_2429, outcome-report_5092, outcome-report_5094, secondary-report_2439, secondary-report_2440
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_402

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_573, ad-limit_574, ad-limit_575, delivery_2430, delivery_2431, delivery_2432, outcome-report_5096, outcome-report_5098, outcome-report_5100, secondary-report_2441, secondary-report_2442, secondary-report_2443
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_404

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_577, ad-limit_578, ad-limit_579, delivery_2433, delivery_2434, delivery_2435, outcome-report_5102, outcome-report_5104, outcome-report_5106, secondary-report_2444, secondary-report_2445, secondary-report_2446
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_406

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_108, delivery_1127, delivery_1128, delivery_1129, outcome-report_2349, outcome-report_2350, outcome-report_2353, secondary-report_1196, secondary-report_1197, secondary-report_1198
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_407

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_50, delivery_2235, delivery_2237, outcome-report_4697, outcome-report_4701, secondary-report_2263, secondary-report_2265
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_408

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_113, ad_114, delivery_1130, delivery_1131, delivery_1132, outcome-report_2356, outcome-report_2358, outcome-report_2360, secondary-report_1199, secondary-report_1200, secondary-report_1201
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_409

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_409, ad-limit_893, ad-limit_897, ad_213, delivery_2238, delivery_2240, outcome-report_4707, outcome-report_5260, outcome-report_5261, secondary-report_2266, secondary-report_2267, secondary-report_2268
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_411

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_411, delivery_638, delivery_639, outcome-report_1330, outcome-report_1332, outcome-report_1334, secondary-report_731, secondary-report_732, secondary-report_733
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_412

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_412, delivery_536, delivery_537, delivery_538, outcome-report_1126, outcome-report_1128, outcome-report_1130, outcome-report_1132, secondary-report_625, secondary-report_626, secondary-report_627, secondary-report_628
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_413

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2241, delivery_2243, delivery_2244, outcome-report_4709, outcome-report_4713, secondary-report_2269, secondary-report_2271
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_414

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_60, ad-limit_61, delivery_801, delivery_802, delivery_803, outcome-report_1601, outcome-report_1603, outcome-report_1605, secondary-report_870, secondary-report_871, secondary-report_872
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_415

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_415, delivery_612, delivery_613, outcome-report_1278, outcome-report_1280, outcome-report_1282, secondary-report_703, secondary-report_704, secondary-report_705
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_416

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_581, ad-limit_582, ad-limit_583, delivery_2436, delivery_2437, outcome-report_5108, outcome-report_5110, secondary-report_2447, secondary-report_2448
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_417

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1136, delivery_1138, outcome-report_2368, outcome-report_2372, secondary-report_1205, secondary-report_1207
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_418

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1139, outcome-report_2377, secondary-report_1208
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_419

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_332, delivery_1702, delivery_1704, outcome-report_3577, outcome-report_3581, secondary-report_1771, secondary-report_1773
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_421

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1144, outcome-report_2388, secondary-report_1213
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_422

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1146, outcome-report_2393, secondary-report_1215
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_423

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_334, ad-limit_335, ad-limit_337, delivery_1705, delivery_1706, outcome-report_3584, outcome-report_3586, secondary-report_1774, secondary-report_1775
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_424

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_424, delivery_582, delivery_583, outcome-report_1218, outcome-report_1220, outcome-report_1222, secondary-report_672, secondary-report_673, secondary-report_674
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_425

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2245, delivery_2247, delivery_2248, outcome-report_4718, outcome-report_4722, secondary-report_2272, secondary-report_2274
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_426

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_24, ad-limit_25, ad_21, ad_23, delivery_765, delivery_766, delivery_767, outcome-report_1529, outcome-report_1531, outcome-report_1533, secondary-report_834, secondary-report_835, secondary-report_836
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_427

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_427, delivery_702, delivery_703, outcome-report_1458, outcome-report_1460, outcome-report_1462, secondary-report_799, secondary-report_800, secondary-report_801
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_429

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1148, delivery_1149, delivery_1150, outcome-report_2395, outcome-report_2397, outcome-report_2400, secondary-report_2524, secondary-report_2525
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_430

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_338, delivery_1713, delivery_1715, outcome-report_3600, outcome-report_3604, secondary-report_1782, secondary-report_1784
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_431

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_24, ad_25, delivery_1151, delivery_1152, delivery_1153, outcome-report_2404, outcome-report_2405, outcome-report_2407, secondary-report_2503, secondary-report_2504
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_432

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_112, delivery_1154, delivery_1155, delivery_1156, outcome-report_2410, outcome-report_2411, outcome-report_2414, secondary-report_1223, secondary-report_1224, secondary-report_1225
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_433

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_697, ad-limit_698, ad_24, delivery_715, delivery_716, delivery_717, delivery_718, outcome-report_1486, outcome-report_1488, outcome-report_1490, secondary-report_813, secondary-report_814, secondary-report_815
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_434

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1716, delivery_1718, delivery_1719, outcome-report_3607, outcome-report_3611, outcome-report_3613, secondary-report_1785, secondary-report_1787, secondary-report_1788
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_435

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_435, ad-limit_943, ad-limit_946, ad_220, delivery_2250, delivery_2251, outcome-report_4731, outcome-report_5276, outcome-report_5277, secondary-report_2275, secondary-report_2276, secondary-report_2277
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_436

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_340, ad-limit_341, ad-limit_343, delivery_1720, delivery_1721, outcome-report_3615, outcome-report_3617, secondary-report_1789, secondary-report_1790
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_437

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_437, delivery_690, delivery_691, delivery_692, outcome-report_1436, outcome-report_1438, outcome-report_1440, secondary-report_787, secondary-report_788, secondary-report_790
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_438

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_438, delivery_603, delivery_604, outcome-report_1260, outcome-report_1262, outcome-report_1264, secondary-report_694, secondary-report_695, secondary-report_696
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_440

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_710, ad-limit_711, ad-limit_712, delivery_1160, delivery_1161, delivery_1162, outcome-report_2424, outcome-report_2426, outcome-report_2429, secondary-report_1229, secondary-report_1230, secondary-report_1231
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_441

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_345, delivery_1723, delivery_1724, outcome-report_3621, outcome-report_3623, secondary-report_1792, secondary-report_1793
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_442

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_18, ad-limit_19, ad_13, delivery_759, delivery_760, delivery_761, outcome-report_1517, outcome-report_1519, outcome-report_1521, secondary-report_828, secondary-report_829, secondary-report_830
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_443

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_346, ad-limit_347, delivery_1725, outcome-report_3626, secondary-report_1794
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_444

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_351, delivery_1728, delivery_1729, outcome-report_3632, outcome-report_3634, secondary-report_1797, secondary-report_1798
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_446

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_63, ad-limit_64, delivery_804, delivery_805, delivery_806, outcome-report_1607, outcome-report_1609, outcome-report_1611, secondary-report_873, secondary-report_874, secondary-report_875
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_447

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1733, delivery_1734, delivery_1736, delivery_1737, delivery_1738, outcome-report_3644, outcome-report_3646, outcome-report_3650, outcome-report_3652, outcome-report_3654, secondary-report_1802, secondary-report_1803, secondary-report_1805, secondary-report_1806, secondary-report_1807
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_448

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2252, delivery_2254, delivery_2255, outcome-report_4733, outcome-report_4737, secondary-report_2278, secondary-report_2280
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_449

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_449, delivery_644, delivery_645, delivery_646, outcome-report_1342, outcome-report_1344, outcome-report_1346, outcome-report_1348, secondary-report_737, secondary-report_738, secondary-report_739, secondary-report_740
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_450

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1739, delivery_1740, delivery_1742, delivery_1743, delivery_1744, outcome-report_3656, outcome-report_3658, outcome-report_3662, outcome-report_3664, outcome-report_3666, secondary-report_1808, secondary-report_1809, secondary-report_1811, secondary-report_1812, secondary-report_1813
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_451

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_50, delivery_2256, delivery_2258, outcome-report_4741, outcome-report_4745, secondary-report_2281, secondary-report_2283
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_452

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_71, delivery_2259, delivery_2261, outcome-report_4747, outcome-report_4751, secondary-report_2284, secondary-report_2286
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_453

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1163, delivery_1164, delivery_1165, outcome-report_2431, outcome-report_2433, outcome-report_2435, secondary-report_1232, secondary-report_1233, secondary-report_1234
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_454

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_454, ad-limit_907, ad-limit_910, ad_215, delivery_2263, delivery_2264, outcome-report_4757, outcome-report_5264, outcome-report_5265, secondary-report_2287, secondary-report_2288, secondary-report_2289
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_455

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_455, ad-limit_917, ad-limit_921, ad_216, delivery_2265, delivery_2267, outcome-report_4763, outcome-report_5268, outcome-report_5269, secondary-report_2290, secondary-report_2291, secondary-report_2292
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_456

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_456, ad-limit_785, ad-limit_789, ad_195, delivery_2268, delivery_2270, outcome-report_4769, outcome-report_5224, outcome-report_5225, secondary-report_2293, secondary-report_2294, secondary-report_2295
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_457

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_457, ad-limit_706, delivery_618, delivery_619, delivery_620, outcome-report_1290, outcome-report_1292, outcome-report_1294, outcome-report_1296, secondary-report_710, secondary-report_711, secondary-report_712, secondary-report_713
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_458

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_458, delivery_588, delivery_589, outcome-report_1230, outcome-report_1232, outcome-report_1234, secondary-report_678, secondary-report_679, secondary-report_680
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_459

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_700, ad-limit_701, ad_24, delivery_2271, delivery_2273, delivery_2274, outcome-report_4771, outcome-report_4775, secondary-report_2296, secondary-report_2298
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_460

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1745, delivery_1747, delivery_1748, delivery_1749, delivery_1750, outcome-report_3668, outcome-report_3672, outcome-report_3674, outcome-report_3676, outcome-report_3678, secondary-report_1814, secondary-report_1816, secondary-report_1817, secondary-report_1818, secondary-report_1819
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_461

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1166, delivery_1168, outcome-report_2437, outcome-report_2441, secondary-report_1235, secondary-report_1237
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_462

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_354, ad-limit_355, ad-limit_357, delivery_1751, delivery_1752, outcome-report_3680, outcome-report_3682, secondary-report_1820, secondary-report_1821
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_463

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_358, delivery_1753, delivery_1755, outcome-report_3684, outcome-report_3688, secondary-report_1822, secondary-report_1824
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_464

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1756, delivery_1757, delivery_1759, delivery_1760, delivery_1761, outcome-report_3691, outcome-report_3693, outcome-report_3697, outcome-report_3699, outcome-report_3701, secondary-report_1825, secondary-report_1826, secondary-report_1828, secondary-report_1829, secondary-report_1830
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_465

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_585, ad-limit_586, ad-limit_587, delivery_2438, delivery_2439, delivery_2440, outcome-report_5112, outcome-report_5114, outcome-report_5116, secondary-report_2449, secondary-report_2450, secondary-report_2451
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_466

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1169, delivery_1170, delivery_1171, outcome-report_2443, outcome-report_2445, outcome-report_2447, secondary-report_1238, secondary-report_1239, secondary-report_1240
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_467

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_360, ad-limit_361, delivery_1762, outcome-report_3703, secondary-report_1831
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_468

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_364, ad-limit_365, delivery_1764, outcome-report_3707, secondary-report_1833
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_469

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2275, delivery_2277, delivery_2278, outcome-report_4779, outcome-report_4783, secondary-report_2299, secondary-report_2301
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_470

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_740, ad-limit_742, delivery_1172, delivery_1173, delivery_1174, outcome-report_2451, outcome-report_2452, outcome-report_2454, secondary-report_1241, secondary-report_1242, secondary-report_1243
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_471

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_471, delivery_562, delivery_563, outcome-report_1178, outcome-report_1180, outcome-report_1182, secondary-report_651, secondary-report_652, secondary-report_653
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_472

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_369, ad_51, delivery_1767, delivery_1768, outcome-report_3713, outcome-report_3715, secondary-report_1836, secondary-report_1837
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_473

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_370, ad-limit_371, ad-limit_373, delivery_1769, delivery_1770, outcome-report_3718, outcome-report_3720, secondary-report_1838, secondary-report_1839
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_474

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_474, delivery_682, delivery_683, outcome-report_1418, outcome-report_1420, outcome-report_1422, secondary-report_777, secondary-report_778, secondary-report_779
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_477

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_719, ad-limit_720, ad-limit_721, delivery_1178, delivery_1179, delivery_1180, outcome-report_2462, outcome-report_2464, outcome-report_2467, secondary-report_1247, secondary-report_1248, secondary-report_1249
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_479

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_479, delivery_676, delivery_677, outcome-report_1406, outcome-report_1408, outcome-report_1410, secondary-report_770, secondary-report_771, secondary-report_772
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_480

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_378, ad-limit_379, delivery_1773, outcome-report_3726, secondary-report_1842
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_481

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1184, delivery_1186, outcome-report_2475, outcome-report_2479, secondary-report_1253, secondary-report_1255
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_482

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_113, delivery_1187, delivery_1188, delivery_1189, outcome-report_2482, outcome-report_2484, outcome-report_2486, secondary-report_1256, secondary-report_1257, secondary-report_1258
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_483

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2279, delivery_2281, delivery_2282, outcome-report_4787, outcome-report_4791, secondary-report_2302, secondary-report_2304
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_484

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1775, delivery_1776, delivery_1778, outcome-report_3730, outcome-report_3732, outcome-report_3736, secondary-report_1844, secondary-report_1845, secondary-report_1847
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_485

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2283, delivery_2285, delivery_2286, outcome-report_4795, outcome-report_4799, secondary-report_2305, secondary-report_2307
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_486

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_486, delivery_609, delivery_610, outcome-report_1272, outcome-report_1274, outcome-report_1276, secondary-report_700, secondary-report_701, secondary-report_702
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_487

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_114, delivery_1190, delivery_1191, outcome-report_2490, outcome-report_2491, secondary-report_1259, secondary-report_1260
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_488

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_382, ad-limit_383, delivery_1779, outcome-report_3738, secondary-report_1848
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_490

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_54, ad-limit_55, delivery_795, delivery_796, delivery_797, outcome-report_1589, outcome-report_1591, outcome-report_1593, secondary-report_864, secondary-report_865, secondary-report_866
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_491

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1781, delivery_1782, delivery_1784, delivery_1785, delivery_1786, outcome-report_3742, outcome-report_3744, outcome-report_3748, outcome-report_3750, outcome-report_3752, secondary-report_1850, secondary-report_1851, secondary-report_1853, secondary-report_1854, secondary-report_1855
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_492

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_386, ad-limit_387, ad-limit_389, delivery_1787, delivery_1788, outcome-report_3754, outcome-report_3756, secondary-report_1856, secondary-report_1857
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_494

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_09, delivery_2287, delivery_2289, outcome-report_4803, outcome-report_4807, secondary-report_2308, secondary-report_2310
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_495

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_589, ad-limit_590, ad-limit_591, delivery_2441, delivery_2442, outcome-report_5118, outcome-report_5120, secondary-report_2452, secondary-report_2453
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_497

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_113, delivery_1198, delivery_1200, outcome-report_2506, outcome-report_2510, secondary-report_1267, secondary-report_1269
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_498

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_115, delivery_1201, delivery_1202, outcome-report_2513, outcome-report_2514, secondary-report_1270, secondary-report_1271
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_499

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_392, ad-limit_393, delivery_1792, outcome-report_3765, secondary-report_1861
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_500

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_593, ad-limit_594, ad-limit_595, ad_139, ad_140, delivery_2443, delivery_2444, outcome-report_5122, outcome-report_5124, secondary-report_2454, secondary-report_2455
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_501

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_501, delivery_606, delivery_607, outcome-report_1266, outcome-report_1268, outcome-report_1270, secondary-report_697, secondary-report_698, secondary-report_699
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_502

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2291, delivery_2293, delivery_2294, outcome-report_4812, outcome-report_4816, secondary-report_2311, secondary-report_2313
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_503

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_503, delivery_705, delivery_706, outcome-report_1464, outcome-report_1466, outcome-report_1468, secondary-report_802, secondary-report_803, secondary-report_804
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_505

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_397, ad_117, ad_118, delivery_1801, delivery_1802, outcome-report_3783, outcome-report_3785, secondary-report_1870, secondary-report_1871
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_507

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1206, delivery_1208, outcome-report_2523, outcome-report_2527, secondary-report_1275, secondary-report_1277
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_510

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1212, delivery_1213, delivery_1214, outcome-report_2536, outcome-report_2538, outcome-report_2540, secondary-report_1281, secondary-report_1282, secondary-report_1283
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_512

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_399, delivery_1810, delivery_1811, outcome-report_3802, outcome-report_3804, secondary-report_1879, secondary-report_1880
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_513

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_655, ad-limit_656, ad-limit_658, ad-limit_659, ad_101, ad_102, delivery_2295, delivery_2296, delivery_2297, outcome-report_4821, outcome-report_4823, outcome-report_4825, secondary-report_2314, secondary-report_2316, secondary-report_2499
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_514

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_400, ad-limit_401, ad-limit_403, delivery_1812, delivery_1813, outcome-report_3807, outcome-report_3809, secondary-report_1881, secondary-report_1882
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_515

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_597, ad-limit_598, ad-limit_599, delivery_2445, delivery_2446, outcome-report_5126, outcome-report_5128, secondary-report_2456, secondary-report_2457
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_516

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_09, delivery_2298, delivery_2300, outcome-report_4827, outcome-report_4831, secondary-report_2317, secondary-report_2319
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_517

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2301, delivery_2303, delivery_2304, outcome-report_4833, outcome-report_4837, secondary-report_2320, secondary-report_2322
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_518

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_764, ad-limit_766, delivery_1218, delivery_1219, delivery_1220, outcome-report_2550, outcome-report_2551, outcome-report_2553, secondary-report_1287, secondary-report_1288, secondary-report_1289
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_519

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1814, delivery_1815, delivery_1817, outcome-report_3811, outcome-report_3813, outcome-report_3817, secondary-report_1883, secondary-report_1884, secondary-report_1886
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_520

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_722, ad-limit_723, ad-limit_724, delivery_1221, delivery_1222, delivery_1223, outcome-report_2557, outcome-report_2558, outcome-report_2560, secondary-report_1290, secondary-report_1291, secondary-report_1292
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_521

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1224, delivery_1226, outcome-report_2562, outcome-report_2566, secondary-report_1293, secondary-report_1295
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_522

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_116, delivery_1227, delivery_1228, outcome-report_2569, outcome-report_2570, secondary-report_1296, secondary-report_1297
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_523

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_601, ad-limit_602, ad-limit_603, delivery_2447, delivery_2448, outcome-report_5130, outcome-report_5132, secondary-report_2458, secondary-report_2459
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_525

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_117, delivery_1229, delivery_1230, delivery_1231, outcome-report_2574, outcome-report_2575, outcome-report_2578, secondary-report_1298, secondary-report_1299, secondary-report_1300
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_526

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_407, delivery_1822, delivery_1823, outcome-report_3828, outcome-report_3830, secondary-report_1891, secondary-report_1892
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_528

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_528, delivery_652, delivery_653, outcome-report_1358, outcome-report_1360, outcome-report_1362, secondary-report_745, secondary-report_746, secondary-report_747
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_529

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_413, delivery_1827, delivery_1828, outcome-report_3839, outcome-report_3841, secondary-report_1896, secondary-report_1897
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_531

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_531, delivery_664, delivery_665, outcome-report_1382, outcome-report_1384, outcome-report_1386, secondary-report_758, secondary-report_759, secondary-report_760
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_532

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2449, delivery_2450, outcome-report_5134, outcome-report_5136, secondary-report_2460, secondary-report_2461
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_533

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_605, ad-limit_606, ad-limit_607, delivery_2451, delivery_2452, delivery_2453, outcome-report_5138, outcome-report_5140, outcome-report_5142, secondary-report_2462, secondary-report_2463, secondary-report_2464
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_534

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2305, delivery_2307, delivery_2308, outcome-report_4842, outcome-report_4846, secondary-report_2323, secondary-report_2325
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_535

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1235, outcome-report_2591, secondary-report_1304
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_536

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_536, ad-limit_845, ad-limit_849, ad_205, delivery_2309, delivery_2311, outcome-report_4855, outcome-report_5244, outcome-report_5245, secondary-report_2326, secondary-report_2327, secondary-report_2328
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_537

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_415, delivery_1830, delivery_1831, outcome-report_3846, outcome-report_3848, secondary-report_1899, secondary-report_1900
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_538

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1832, delivery_1833, delivery_1835, delivery_1836, delivery_1837, outcome-report_3851, outcome-report_3853, outcome-report_3857, outcome-report_3859, outcome-report_3861, secondary-report_1901, secondary-report_1902, secondary-report_1904, secondary-report_1905, secondary-report_1906
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_539

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_539, delivery_524, delivery_525, outcome-report_1102, outcome-report_1104, outcome-report_1106, secondary-report_612, secondary-report_613, secondary-report_614
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_541

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_541, delivery_711, delivery_713, delivery_714, outcome-report_1478, outcome-report_1480, outcome-report_1482, outcome-report_1484, secondary-report_809, secondary-report_810, secondary-report_811, secondary-report_812
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_542

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1237, delivery_1238, delivery_1239, outcome-report_2593, outcome-report_2595, outcome-report_2597, secondary-report_1306, secondary-report_1307, secondary-report_1308
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_543

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1841, delivery_1843, delivery_1844, delivery_1845, delivery_1846, outcome-report_3870, outcome-report_3874, outcome-report_3876, outcome-report_3878, outcome-report_3880, secondary-report_1910, secondary-report_1912, secondary-report_1913, secondary-report_1914, secondary-report_1915
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_544

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_418, ad-limit_419, ad_117, delivery_1847, outcome-report_3882, secondary-report_1916
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_545

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_119, delivery_1240, delivery_1241, outcome-report_2600, outcome-report_2601, secondary-report_1309, secondary-report_1310
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_546

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_423, delivery_1850, delivery_1851, outcome-report_3888, outcome-report_3890, secondary-report_1919, secondary-report_1920
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_547

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1852, delivery_1853, delivery_1855, delivery_1856, delivery_1857, outcome-report_3893, outcome-report_3895, outcome-report_3899, outcome-report_3901, outcome-report_3903, secondary-report_1921, secondary-report_1922, secondary-report_1924, secondary-report_1925, secondary-report_1926
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_548

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_113, delivery_1242, delivery_1244, outcome-report_2604, outcome-report_2609, secondary-report_1311, secondary-report_1313
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_550

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_550, delivery_530, delivery_531, outcome-report_1114, outcome-report_1116, outcome-report_1118, secondary-report_618, secondary-report_619, secondary-report_620
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_551

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1248, delivery_1249, delivery_1250, outcome-report_2618, outcome-report_2620, outcome-report_2622, secondary-report_1317, secondary-report_1318, secondary-report_1319
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_552

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_424, delivery_1858, delivery_1860, outcome-report_3905, outcome-report_3909, secondary-report_1927, secondary-report_1929
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_553

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_139, delivery_1251, delivery_1253, outcome-report_2624, outcome-report_2628, secondary-report_1320, secondary-report_1322
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_554

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_114, delivery_1255, delivery_1256, outcome-report_2632, outcome-report_2635, secondary-report_1324, secondary-report_1325
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_555

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_120, delivery_1257, delivery_1258, outcome-report_2638, outcome-report_2639, secondary-report_1326, secondary-report_1327
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_556

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_426, delivery_1861, delivery_1863, outcome-report_3912, outcome-report_3916, secondary-report_1930, secondary-report_1932
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_557

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_428, ad-limit_429, ad-limit_431, ad_51, delivery_1864, delivery_1865, outcome-report_3919, outcome-report_3921, secondary-report_1933, secondary-report_1934
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_559

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_121, ad_50, ad_51, delivery_1262, delivery_1263, outcome-report_2650, outcome-report_2651, secondary-report_1331, secondary-report_1332
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_561

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_561, delivery_614, delivery_615, delivery_616, outcome-report_1284, outcome-report_1286, outcome-report_1288, secondary-report_706, secondary-report_707, secondary-report_709
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_562

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1264, delivery_1266, outcome-report_2654, outcome-report_2658, secondary-report_1333, secondary-report_1335
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_565

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_565, ad_184, delivery_694, delivery_695, delivery_696, outcome-report_1442, outcome-report_1444, outcome-report_1446, outcome-report_1448, secondary-report_791, secondary-report_792, secondary-report_793, secondary-report_794
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_567

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_442, ad-limit_443, delivery_1873, outcome-report_3938, secondary-report_1942
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_568

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1270, outcome-report_2669, secondary-report_1339
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_569

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2454, delivery_2455, outcome-report_5144, outcome-report_5146, secondary-report_2465, secondary-report_2466
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_570

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_631, ad-limit_632, delivery_2313, delivery_2314, outcome-report_4859, outcome-report_4861, secondary-report_2330, secondary-report_2331
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_571

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_123, delivery_1272, delivery_1273, delivery_1274, outcome-report_2672, outcome-report_2674, outcome-report_2676, secondary-report_1341, secondary-report_1342, secondary-report_1343
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_572

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_131, delivery_2315, delivery_2317, outcome-report_4863, outcome-report_4867, secondary-report_2332, secondary-report_2334
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_573

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2318, delivery_2320, delivery_2321, outcome-report_4869, outcome-report_4873, secondary-report_2335, secondary-report_2337
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_574

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_446, ad-limit_447, delivery_1875, outcome-report_3942, secondary-report_1944
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_575

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_450, delivery_1877, delivery_1879, outcome-report_3946, outcome-report_3950, secondary-report_1946, secondary-report_1948
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_576

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_452, ad-limit_453, ad-limit_455, delivery_1880, delivery_1881, outcome-report_3953, outcome-report_3955, secondary-report_1949, secondary-report_1950
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_577

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_50, ad_51, delivery_1275, delivery_1276, delivery_1277, outcome-report_2679, outcome-report_2681, outcome-report_2683, secondary-report_1344, secondary-report_1345, secondary-report_1346
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_578

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_124, delivery_1278, delivery_1279, delivery_1280, outcome-report_2686, outcome-report_2688, outcome-report_2690, secondary-report_1347, secondary-report_1348, secondary-report_1349
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_579

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_579, ad-limit_883, ad-limit_886, ad_210, delivery_2323, delivery_2324, outcome-report_4881, outcome-report_5256, outcome-report_5257, secondary-report_2338, secondary-report_2339, secondary-report_2340
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_580

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1281, delivery_1282, delivery_1283, outcome-report_2693, outcome-report_2695, outcome-report_2697, secondary-report_1350, secondary-report_1351, secondary-report_1352
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_581

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_67, delivery_2325, delivery_2327, outcome-report_4883, outcome-report_4887, secondary-report_2341, secondary-report_2343
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_582

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2328, delivery_2330, delivery_2331, outcome-report_4889, outcome-report_4893, secondary-report_2344, secondary-report_2346
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_584

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_457, delivery_1883, delivery_1884, outcome-report_3959, outcome-report_3961, secondary-report_1952, secondary-report_1953
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_585

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_458, ad_118, delivery_1885, delivery_1887, outcome-report_3964, outcome-report_3968, secondary-report_1954, secondary-report_1956
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_586

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_728, ad-limit_729, ad-limit_730, delivery_1287, delivery_1288, delivery_1289, outcome-report_2707, outcome-report_2708, outcome-report_2710, secondary-report_1356, secondary-report_1357, secondary-report_1358
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_587

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2332, delivery_2334, delivery_2335, outcome-report_4897, outcome-report_4901, secondary-report_2347, secondary-report_2349
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_588

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_588, ad-limit_929, ad-limit_933, ad_219, delivery_2336, delivery_2338, outcome-report_4910, outcome-report_5272, outcome-report_5273, secondary-report_2350, secondary-report_2351, secondary-report_2352
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_589

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_460, ad-limit_461, ad_50, delivery_1888, outcome-report_3971, secondary-report_1957
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_590

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1290, delivery_1292, outcome-report_2712, outcome-report_2716, secondary-report_1359, secondary-report_1361
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_591

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_464, delivery_1890, delivery_1892, outcome-report_3975, outcome-report_3979, secondary-report_1959, secondary-report_1961
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_592

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_51, ad-limit_52, delivery_792, delivery_793, delivery_794, outcome-report_1583, outcome-report_1585, outcome-report_1587, secondary-report_861, secondary-report_862, secondary-report_863
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_593

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1893, delivery_1895, delivery_1896, delivery_1897, delivery_1898, outcome-report_3982, outcome-report_3986, outcome-report_3988, outcome-report_3990, outcome-report_3992, secondary-report_1962, secondary-report_1964, secondary-report_1965, secondary-report_1966, secondary-report_1967
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_595

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_71, delivery_2339, delivery_2341, outcome-report_4912, outcome-report_4916, secondary-report_2353, secondary-report_2355
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_596

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_596, ad_41, delivery_577, delivery_579, delivery_580, outcome-report_1210, outcome-report_1212, outcome-report_1214, outcome-report_1216, secondary-report_668, secondary-report_669, secondary-report_670, secondary-report_671
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_597

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_125, delivery_1293, delivery_1294, outcome-report_2719, outcome-report_2720, secondary-report_1362, secondary-report_1363
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_598

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_33, ad-limit_34, delivery_774, delivery_775, delivery_776, outcome-report_1547, outcome-report_1549, outcome-report_1551, secondary-report_843, secondary-report_844, secondary-report_845
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_599

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_58, delivery_2342, delivery_2344, outcome-report_4918, outcome-report_4922, secondary-report_2356, secondary-report_2358
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_600

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_609, ad-limit_610, ad-limit_611, delivery_2456, delivery_2457, delivery_2458, outcome-report_5148, outcome-report_5150, outcome-report_5152, secondary-report_2467, secondary-report_2468, secondary-report_2469
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_601

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_13, delivery_2345, delivery_2347, outcome-report_4924, outcome-report_4928, secondary-report_2359, secondary-report_2361
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_602

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1905, delivery_1907, delivery_1908, delivery_1909, delivery_1910, outcome-report_4006, outcome-report_4010, outcome-report_4012, outcome-report_4014, outcome-report_4016, secondary-report_1974, secondary-report_1976, secondary-report_1977, secondary-report_1978, secondary-report_1979
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_603

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1911, delivery_1913, delivery_1914, delivery_1915, delivery_1916, outcome-report_4018, outcome-report_4022, outcome-report_4024, outcome-report_4026, outcome-report_4028, secondary-report_1980, secondary-report_1982, secondary-report_1983, secondary-report_1984, secondary-report_1985
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_604

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1296, delivery_1297, outcome-report_2725, outcome-report_2728, secondary-report_1365, secondary-report_1366
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_605

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_467, delivery_1918, delivery_1919, outcome-report_4032, outcome-report_4034, secondary-report_1987, secondary-report_1988
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_606

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_50, delivery_2349, delivery_2351, delivery_2352, outcome-report_4933, outcome-report_4937, secondary-report_2362, secondary-report_2364
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_607

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_2353, delivery_2355, delivery_2356, outcome-report_4941, outcome-report_4945, secondary-report_2365, secondary-report_2367
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_608

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1920, delivery_1921, delivery_1923, delivery_1924, delivery_1925, outcome-report_4037, outcome-report_4039, outcome-report_4043, outcome-report_4045, outcome-report_4047, secondary-report_1989, secondary-report_1990, secondary-report_1992, secondary-report_1993, secondary-report_1994
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_609

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_126, delivery_1298, delivery_1299, outcome-report_2731, outcome-report_2732, secondary-report_1367, secondary-report_1368
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_610

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_123, delivery_2357, delivery_2359, outcome-report_4950, outcome-report_4954, secondary-report_2368, secondary-report_2370
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_611

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1926, delivery_1928, delivery_1929, delivery_1930, delivery_1931, outcome-report_4049, outcome-report_4053, outcome-report_4055, outcome-report_4057, outcome-report_4059, secondary-report_1995, secondary-report_1997, secondary-report_1998, secondary-report_1999, secondary-report_2000
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_612

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_612, ad-limit_799, ad-limit_802, ad_197, delivery_2361, delivery_2362, outcome-report_4960, outcome-report_5228, outcome-report_5229, secondary-report_2371, secondary-report_2372, secondary-report_2373
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_613

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_613, delivery_673, delivery_674, outcome-report_1400, outcome-report_1402, outcome-report_1404, secondary-report_767, secondary-report_768, secondary-report_769
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_614

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_679, ad-limit_680, ad-limit_682, ad-limit_683, ad_21, ad_23, delivery_2363, delivery_2364, delivery_2365, outcome-report_4962, outcome-report_4964, outcome-report_4966, secondary-report_2374, secondary-report_2375, secondary-report_2376
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_617

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_469, ad-limit_470, delivery_1940, outcome-report_4078, secondary-report_2009
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_618

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_613, ad-limit_614, ad-limit_615, delivery_2459, delivery_2460, delivery_2461, outcome-report_5154, outcome-report_5156, outcome-report_5158, secondary-report_2470, secondary-report_2471, secondary-report_2472
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_619

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_127, delivery_1300, delivery_1301, outcome-report_2736, outcome-report_2737, secondary-report_1369, secondary-report_1370
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_620

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_474, delivery_1943, delivery_1944, outcome-report_4084, outcome-report_4086, secondary-report_2012, secondary-report_2013
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_621

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1302, outcome-report_2743, secondary-report_1371
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_622

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_475, ad-limit_476, delivery_1945, outcome-report_4089, secondary-report_2014
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_624

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad_117, delivery_1949, delivery_1951, delivery_1952, delivery_1953, delivery_1954, outcome-report_4097, outcome-report_4101, outcome-report_4103, outcome-report_4105, outcome-report_4107, secondary-report_2018, secondary-report_2020, secondary-report_2021, secondary-report_2022, secondary-report_2023
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_625

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_694, ad-limit_695, delivery_2366, delivery_2368, outcome-report_4968, outcome-report_4972, secondary-report_2377, secondary-report_2379
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_626

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_758, ad-limit_760, delivery_1304, delivery_1305, delivery_1306, outcome-report_2747, outcome-report_2748, outcome-report_2750, secondary-report_1373, secondary-report_1374, secondary-report_1375
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, collect_analyzed_comparisons

### case_627

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_627, ad-limit_835, ad-limit_838, ad_203, delivery_2370, delivery_2371, outcome-report_4978, outcome-report_5240, outcome-report_5241, secondary-report_2380, secondary-report_2381, secondary-report_2382
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_628

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_617, ad-limit_618, ad-limit_619, delivery_2462, delivery_2463, delivery_2464, outcome-report_5160, outcome-report_5162, outcome-report_5164, secondary-report_2473, secondary-report_2474, secondary-report_2475
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_629

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_483, ad-limit_484, ad-limit_486, delivery_1955, delivery_1956, outcome-report_4109, outcome-report_4111, secondary-report_2024, secondary-report_2025
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_631

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ad-limit_621, ad-limit_622, ad-limit_623, delivery_2465, delivery_2466, delivery_2467, outcome-report_5166, outcome-report_5168, outcome-report_5170, secondary-report_2476, secondary-report_2477, secondary-report_2478
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons

### case_632

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_632, delivery_626, delivery_627, outcome-report_1306, outcome-report_1308, outcome-report_1310, secondary-report_718, secondary-report_719, secondary-report_720
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_634

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1310, outcome-report_2761, secondary-report_1379
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_635

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** delivery_1312, outcome-report_2766, secondary-report_1381
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons

### case_638

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_638, ad_188, delivery_2469, delivery_2470, delivery_2471, outcome-report_5172, outcome-report_5174, outcome-report_5176, outcome-report_5178, secondary-report_2479, secondary-report_2480, secondary-report_2481, secondary-report_2482
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_639

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_639, ad_188, delivery_2473, delivery_2474, delivery_2475, outcome-report_5180, outcome-report_5182, outcome-report_5184, outcome-report_5186, secondary-report_2483, secondary-report_2484, secondary-report_2485, secondary-report_2486
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_640

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_640, ad_189, delivery_2477, delivery_2478, outcome-report_5188, outcome-report_5190, outcome-report_5192, secondary-report_2487, secondary-report_2488, secondary-report_2489
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_641

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_641, ad_190, delivery_2480, delivery_2481, outcome-report_5194, outcome-report_5196, outcome-report_5198, secondary-report_2490, secondary-report_2491, secondary-report_2492
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_642

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_642, ad_107, delivery_2482, delivery_2483, delivery_2484, outcome-report_5200, outcome-report_5202, outcome-report_5204, secondary-report_2493, secondary-report_2494, secondary-report_2495
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai

### case_643

- **Overall:** PASS | **Evidence:** PASS | **Reasoning:** PASS | **Decision:** PASS
- **Severity:** none
- **Source IDs:** ab-test_643, ad_107, delivery_2485, delivery_2486, delivery_2487, outcome-report_5206, outcome-report_5208, outcome-report_5210, secondary-report_2496, secondary-report_2497, secondary-report_2498
- **Trace steps:** reconstructed_case_context, independent_db_metric_checks, crosscheck_decide_for_context, brief_loaded, build_case_context, classify_route, interpret_request_with_ai, decide_for_context, inspect_ad_creative, inspect_ad_creative, collect_analyzed_comparisons, synthesize_plan_with_ai


# Evaluation report

Run: `/home/claude/hr/repo/output.csv` against `/home/claude/hr/repo/dataset/marketing_requests.csv` (500 cases).

Every case is checked in three layers, re-deriving facts from SQLite with the evaluator's own
queries: **Evidence** (trace shows the brief, scopes, performance, limits and creatives were
retrieved; every cited ID exists and was published by `as_of`), **Reasoning** (metrics match an
independent recomputation; analyzed comparisons exist and were visible at the cutoff; test
cost/fit arithmetic is right; creative recommendations point at real ads) and **Decision**
(allocations reconcile to the budget; every funded placement is eligible, within scope caps
and in-force ad limits, has a confirmed outcome and passes the secondary limit).

## Summary

| Verdict | Cases |
| --- | --- |
| PASS | 448 |
| PASS with notes | 52 |

### Most frequent findings

| Layer | Finding | Cases |
| --- | --- | --- |
| warnings | judge failed | 17 |
| warnings | request asks for a test but none is proposed | 2 |

## LLM judge

`gemini-3.1-flash-lite,gemini-3.5-flash-lite` reviewed 103 cases for request coverage, rationale consistency and claim support: **70 ok, 33 concern**. Judge notes are advisory and appear in the Notes column; they never change a deterministic verdict.

## Verdicts by case

| case_id | Verdict | Evidence | Reasoning | Decision | Notes |
| --- | --- | --- | --- | --- | --- |
| case_36 | **PASS** | ok | ok | ok | - |
| case_37 | **PASS** | ok | ok | ok | - |
| case_38 | **PASS** | ok | ok | ok | - |
| case_41 | **PASS** | ok | ok | ok | - |
| case_43 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome threshold and return rate limit. |
| case_44 | **PASS** | ok | ok | ok | - |
| case_46 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the requested benchmark and provides a supported allocation strategy. |
| case_47 | **PASS** | ok | ok | ok | - |
| case_48 | **PASS** | ok | ok | ok | - |
| case_49 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale cites device and OS breakdown data that is not present in the provided evidence references. |
| case_50 | **PASS** | ok | ok | ok | - |
| case_52 | **PASS** | ok | ok | ok | - |
| case_54 | **PASS** | ok | ok | ok | - |
| case_55 | **PASS** | ok | ok | ok | - |
| case_57 | **PASS** | ok | ok | ok | - |
| case_58 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the newer ad's outcome report is pending and provides the necessary instruction to wait for that data before switching. |
| case_59 | **PASS** | ok | ok | ok | - |
| case_60 | **PASS** | ok | ok | ok | - |
| case_61 | **PASS** | ok | ok | ok | - |
| case_62 | **PASS** | ok | ok | ok | - |
| case_63 | **PASS with notes** | ok | ok | ok | judge: concern - The plan failed to compare both available ad blocks to determine which produces more outcomes as requested. |
| case_64 | **PASS** | ok | ok | ok | - |
| case_65 | **PASS** | ok | ok | ok | - |
| case_67 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale cites a 6.32% return rate for ad_124, but the provided evidence (secondary-report_913) shows a 6.31% rate (12/190), and the rationale incorrectly calculates the return rate as a percentage of total orders rather than the specific metric requested. |
| case_68 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the client's question regarding which client spend makes sense for retained eligible Air Monarch IV orders, as it only discusses the current allocation. |
| case_70 | **PASS** | ok | ok | ok | - |
| case_71 | **PASS** | ok | ok | ok | - |
| case_72 | **PASS** | ok | ok | ok | - |
| case_73 | **PASS** | ok | ok | ok | - |
| case_74 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome threshold, substitution rate limit, and budget allocation. |
| case_75 | **PASS** | ok | ok | ok | - |
| case_76 | **PASS** | ok | ok | ok | - |
| case_77 | **PASS** | ok | ok | ok | - |
| case_78 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the specific timestamp for the live ad as requested. |
| case_80 | **PASS** | ok | ok | ok | - |
| case_81 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome threshold and return rate requirements. |
| case_82 | **PASS** | ok | ok | ok | - |
| case_83 | **PASS** | ok | ok | ok | - |
| case_85 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the pending secondary metric for the treatment arm prevents immediate implementation. |
| case_86 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to propose a follow-up A/B test on the rollout-ready creative as requested, instead referencing a comparison that cannot isolate a single element. |
| case_87 | **PASS** | ok | ok | ok | - |
| case_88 | **PASS** | ok | ok | ok | - |
| case_89 | **PASS** | ok | ok | ok | - |
| case_90 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient ad variant and confirms the secondary metric compliance. |
| case_91 | **PASS** | ok | ok | ok | - |
| case_93 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to cite a specific timestamp or line of copy for the live ad and does not provide the required count of one verified trade-in estimate for an eligible model. |
| case_94 | **PASS** | ok | ok | ok | - |
| case_99 | **PASS** | ok | ok | ok | - |
| case_100 | **PASS** | ok | ok | ok | - |
| case_101 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the image selection, refresh element, and cancellation rate compliance. |
| case_102 | **PASS** | ok | ok | ok | - |
| case_103 | **PASS with notes** | ok | ok | ok | request asks for a test but none is proposed |
| case_106 | **PASS** | ok | ok | ok | - |
| case_107 | **PASS** | ok | ok | ok | - |
| case_109 | **PASS** | ok | ok | ok | - |
| case_111 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible creative based on the secondary metric constraint and provides the requested allocation. |
| case_112 | **PASS** | ok | ok | ok | - |
| case_113 | **PASS** | ok | ok | ok | - |
| case_114 | **PASS** | ok | ok | ok | - |
| case_115 | **PASS** | ok | ok | ok | - |
| case_116 | **PASS** | ok | ok | ok | - |
| case_117 | **PASS** | ok | ok | ok | - |
| case_118 | **PASS** | ok | ok | ok | - |
| case_119 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the client's request by explaining the status of the test and the rationale for not revising the creative. |
| case_121 | **PASS** | ok | ok | ok | - |
| case_122 | **PASS** | ok | ok | ok | - |
| case_123 | **PASS** | ok | ok | ok | - |
| case_124 | **PASS** | ok | ok | ok | - |
| case_126 | **PASS** | ok | ok | ok | - |
| case_127 | **PASS** | ok | ok | ok | - |
| case_128 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the pending secondary metric for the treatment arm prevents immediate implementation of the creative edit. |
| case_129 | **PASS** | ok | ok | ok | - |
| case_131 | **PASS** | ok | ok | ok | - |
| case_132 | **PASS** | ok | ok | ok | - |
| case_133 | **PASS** | ok | ok | ok | - |
| case_134 | **PASS** | ok | ok | ok | - |
| case_135 | **PASS** | ok | ok | ok | - |
| case_138 | **PASS** | ok | ok | ok | - |
| case_139 | **PASS** | ok | ok | ok | - |
| case_140 | **PASS** | ok | ok | ok | - |
| case_141 | **PASS** | ok | ok | ok | - |
| case_142 | **PASS** | ok | ok | ok | - |
| case_143 | **PASS** | ok | ok | ok | - |
| case_145 | **PASS** | ok | ok | ok | - |
| case_147 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the only eligible creative that meets the secondary no-show rate constraint. |
| case_148 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no additional spend can be utilized because the only eligible ad has reached its specific capacity limit. |
| case_149 | **PASS** | ok | ok | ok | - |
| case_150 | **PASS** | ok | ok | ok | - |
| case_151 | **PASS** | ok | ok | ok | - |
| case_152 | **PASS** | ok | ok | ok | - |
| case_153 | **PASS** | ok | ok | ok | - |
| case_155 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale incorrectly claims ad_123 has a 5.74% return rate, while the cited evidence report 989 shows a 5.74% return rate is mathematically impossible given 28 returns out of 488 orders. |
| case_156 | **PASS** | ok | ok | ok | - |
| case_157 | **PASS** | ok | ok | ok | - |
| case_158 | **PASS** | ok | ok | ok | - |
| case_160 | **PASS** | ok | ok | ok | - |
| case_161 | **PASS** | ok | ok | ok | - |
| case_162 | **PASS** | ok | ok | ok | - |
| case_164 | **PASS** | ok | ok | ok | - |
| case_165 | **PASS** | ok | ok | ok | - |
| case_166 | **PASS** | ok | ok | ok | - |
| case_168 | **PASS** | ok | ok | ok | - |
| case_169 | **PASS** | ok | ok | ok | - |
| case_170 | **PASS** | ok | ok | ok | - |
| case_171 | **PASS** | ok | ok | ok | - |
| case_172 | **PASS** | ok | ok | ok | - |
| case_173 | **PASS** | ok | ok | ok | - |
| case_175 | **PASS** | ok | ok | ok | - |
| case_176 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the engagement target, spend allocation, creative inspiration, and order counting logic. |
| case_177 | **PASS** | ok | ok | ok | - |
| case_178 | **PASS** | ok | ok | ok | - |
| case_179 | **PASS** | ok | ok | ok | - |
| case_180 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale incorrectly calculates the late gift delivery rate for ad_50 as 8% when the provided evidence shows it is 8% (52/650), but the rationale fails to acknowledge that ad_51 also meets the secondary constraint (6%) while claiming it is blocked solely by cost. |
| case_182 | **PASS** | ok | ok | ok | - |
| case_183 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the requested breakdown analysis and cites evidence for device/OS performance that is not present in the provided source reports. |
| case_184 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test results cannot isolate a single creative element due to simultaneous changes. |
| case_188 | **PASS** | ok | ok | ok | - |
| case_189 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible ad variant based on the audit requirement and handles the pending status of the alternative correctly. |
| case_190 | **PASS** | ok | ok | ok | - |
| case_191 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit and explains the constraints on the remaining unallocated budget. |
| case_192 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to identify which version can be bought and does not provide a actionable path for the requested creative edit test within the current budget. |
| case_193 | **PASS** | ok | ok | ok | - |
| case_195 | **PASS** | ok | ok | ok | - |
| case_196 | **PASS** | ok | ok | ok | judge: ok - The plan successfully validates the creative edit using the provided A/B test data and confirms eligibility for the Atlanta market. |
| case_197 | **PASS** | ok | ok | ok | - |
| case_198 | **PASS** | ok | ok | ok | - |
| case_199 | **PASS** | ok | ok | ok | - |
| case_200 | **PASS** | ok | ok | ok | - |
| case_201 | **PASS** | ok | ok | ok | - |
| case_202 | **PASS** | ok | ok | ok | - |
| case_205 | **PASS** | ok | ok | ok | - |
| case_207 | **PASS** | ok | ok | ok | - |
| case_208 | **PASS** | ok | ok | ok | - |
| case_209 | **PASS** | ok | ok | ok | - |
| case_210 | **PASS** | ok | ok | ok | - |
| case_211 | **PASS** | ok | ok | ok | - |
| case_212 | **PASS** | ok | ok | ok | - |
| case_213 | **PASS** | ok | ok | ok | - |
| case_214 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient ad variant and provides the necessary breakdown and rationale. |
| case_215 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient ad variant and scope based on the provided outcome reports and substitution rate constraints. |
| case_216 | **PASS** | ok | ok | ok | - |
| case_217 | **PASS** | ok | ok | ok | - |
| case_218 | **PASS** | ok | ok | ok | - |
| case_219 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test cannot isolate the creative element due to delivery leakage and provides a clear path forward. |
| case_221 | **PASS** | ok | ok | ok | - |
| case_222 | **PASS** | ok | ok | ok | - |
| case_224 | **PASS** | ok | ok | ok | - |
| case_225 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that both available options are blocked based on the client's strict verification and outcome requirements. |
| case_226 | **PASS** | ok | ok | ok | - |
| case_227 | **PASS** | ok | ok | ok | - |
| case_228 | **PASS** | ok | ok | ok | - |
| case_229 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that Lindt's paid order metrics are not suitable benchmarks for free-gift claims and justifies the budget allocation based on scope constraints. |
| case_231 | **PASS** | ok | ok | ok | - |
| case_232 | **PASS** | ok | ok | ok | - |
| case_233 | **PASS** | ok | ok | ok | - |
| case_234 | **PASS** | ok | ok | ok | - |
| case_235 | **PASS** | ok | ok | ok | - |
| case_236 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible ad variant and provides the requested creative recommendation based on the provided segment report. |
| case_237 | **PASS** | ok | ok | ok | - |
| case_238 | **PASS** | ok | ok | ok | - |
| case_240 | **PASS** | ok | ok | ok | - |
| case_241 | **PASS** | ok | ok | ok | - |
| case_242 | **PASS** | ok | ok | ok | - |
| case_243 | **PASS with notes** | ok | ok | ok | judge: concern - The plan selects ad_123 despite its 8% return rate being at the limit and ad_124 having a superior 6% return rate, and it fails to perform the required net contribution calculation. |
| case_244 | **PASS** | ok | ok | ok | - |
| case_245 | **PASS** | ok | ok | ok | - |
| case_246 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to count the first submitted review of the assigned agent change as requested and incorrectly states nothing can go live today while simultaneously proposing a test. |
| case_247 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to evaluate ad_131 for eligibility and incorrectly calculates the projected outcomes for ad_132 based on the provided data. |
| case_249 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to propose a follow-up A/B test as requested, instead stating it cannot be done due to budget constraints. |
| case_250 | **PASS** | ok | ok | ok | - |
| case_251 | **PASS** | ok | ok | ok | - |
| case_253 | **PASS** | ok | ok | ok | - |
| case_254 | **PASS** | ok | ok | ok | - |
| case_255 | **PASS** | ok | ok | ok | - |
| case_256 | **PASS** | ok | ok | ok | - |
| case_257 | **PASS** | ok | ok | ok | - |
| case_258 | **PASS** | ok | ok | ok | - |
| case_260 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test cannot proceed due to pending outcomes and adheres to the account note constraints. |
| case_261 | **PASS** | ok | ok | ok | - |
| case_263 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the client's request to revise the creative and incorrectly claims the proposed test cannot isolate elements despite the comparison definition stating elements are held fixed. |
| case_264 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the client's request for how many dollars can go into next week's budget, as it incorrectly states $0 is available without acknowledging the $140 cap reset. |
| case_265 | **PASS** | ok | ok | ok | - |
| case_266 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all constraints, including the secondary metric limit and the scope-based budget caps. |
| case_267 | **PASS** | ok | ok | ok | - |
| case_268 | **PASS** | ok | ok | ok | - |
| case_270 | **PASS** | ok | ok | ok | - |
| case_272 | **PASS** | ok | ok | ok | - |
| case_273 | **PASS** | ok | ok | ok | - |
| case_274 | **PASS** | ok | ok | ok | - |
| case_275 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the creative brief, budget allocation, and performance analysis. |
| case_276 | **PASS** | ok | ok | ok | - |
| case_277 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the requested benchmark and provides a logical allocation based on the provided evidence. |
| case_281 | **PASS** | ok | ok | ok | - |
| case_282 | **PASS** | ok | ok | ok | - |
| case_283 | **PASS** | ok | ok | ok | - |
| case_285 | **PASS** | ok | ok | ok | - |
| case_287 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the benchmark limitations and allocates budget based on verified in-store purchase performance. |
| case_288 | **PASS** | ok | ok | ok | - |
| case_289 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to identify the most efficient ad variant (ad_135 vs ad_136) based on the provided outcome reports and incorrectly claims ad_136 is more efficient. |
| case_290 | **PASS** | ok | ok | ok | - |
| case_291 | **PASS** | ok | ok | ok | - |
| case_293 | **PASS** | ok | ok | ok | - |
| case_294 | **PASS** | ok | ok | ok | - |
| case_295 | **PASS** | ok | ok | ok | - |
| case_296 | **PASS** | ok | ok | ok | - |
| case_297 | **PASS** | ok | ok | ok | - |
| case_298 | **PASS** | ok | ok | ok | - |
| case_299 | **PASS** | ok | ok | ok | - |
| case_300 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the Square benchmark limitation and the test-mode checkout credit. |
| case_302 | **PASS** | ok | ok | ok | - |
| case_303 | **PASS** | ok | ok | ok | - |
| case_304 | **PASS** | ok | ok | ok | - |
| case_305 | **PASS** | ok | ok | ok | - |
| case_306 | **PASS** | ok | ok | ok | - |
| case_307 | **PASS** | ok | ok | ok | - |
| case_308 | **PASS** | ok | ok | ok | - |
| case_309 | **PASS** | ok | ok | ok | - |
| case_311 | **PASS** | ok | ok | ok | - |
| case_312 | **PASS** | ok | ok | ok | - |
| case_313 | **PASS** | ok | ok | ok | - |
| case_314 | **PASS** | ok | ok | ok | - |
| case_315 | **PASS** | ok | ok | ok | - |
| case_316 | **PASS** | ok | ok | ok | - |
| case_317 | **PASS** | ok | ok | ok | - |
| case_318 | **PASS** | ok | ok | ok | - |
| case_319 | **PASS** | ok | ok | ok | judge: ok - The plan correctly allocates the budget based on current limits and provides a clear rationale for why the proposed test does not impact current spend. |
| case_320 | **PASS** | ok | ok | ok | - |
| case_322 | **PASS** | ok | ok | ok | - |
| case_323 | **PASS** | ok | ok | ok | - |
| case_325 | **PASS** | ok | ok | ok | - |
| case_326 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the specific creative elements and the definition of a workspace count. |
| case_327 | **PASS** | ok | ok | ok | - |
| case_328 | **PASS** | ok | ok | ok | - |
| case_329 | **PASS** | ok | ok | ok | - |
| case_330 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the blocked creative and explains the inability to allocate the remaining budget due to scope caps and lack of eligible variants. |
| case_331 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the Meesho engagement target inquiry, spend allocation, and creative testing. |
| case_332 | **PASS** | ok | ok | ok | - |
| case_333 | **PASS** | ok | ok | ok | - |
| case_334 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the performance leader and addresses the blocked status of the alternative creative. |
| case_335 | **PASS** | ok | ok | ok | - |
| case_336 | **PASS** | ok | ok | ok | - |
| case_337 | **PASS** | ok | ok | ok | - |
| case_339 | **PASS** | ok | ok | ok | - |
| case_340 | **PASS** | ok | ok | ok | - |
| case_342 | **PASS** | ok | ok | ok | - |
| case_343 | **PASS** | ok | ok | ok | - |
| case_346 | **PASS** | ok | ok | ok | - |
| case_347 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the creative edit cannot be isolated and provides the requested count and scope limitations. |
| case_348 | **PASS** | ok | ok | ok | - |
| case_349 | **PASS** | ok | ok | ok | - |
| case_350 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the reference extract as an invalid benchmark and provides a logical allocation based on the provided outcome reports. |
| case_351 | **PASS** | ok | ok | ok | - |
| case_352 | **PASS** | ok | ok | ok | - |
| case_353 | **PASS** | ok | ok | ok | - |
| case_354 | **PASS** | ok | ok | ok | - |
| case_355 | **PASS** | ok | ok | ok | - |
| case_358 | **PASS** | ok | ok | ok | - |
| case_359 | **PASS** | ok | ok | ok | - |
| case_360 | **PASS** | ok | ok | ok | - |
| case_361 | **PASS** | ok | ok | ok | - |
| case_362 | **PASS** | ok | ok | ok | - |
| case_364 | **PASS** | ok | ok | ok | - |
| case_365 | **PASS** | ok | ok | ok | - |
| case_366 | **PASS with notes** | ok | ok | ok | request asks for a test but none is proposed |
| case_367 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no additional spend is available due to the scope cap in Boston and the zero-spend limit in Seattle. |
| case_370 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit based on local inventory constraints and validates the secondary return rate metric. |
| case_371 | **PASS with notes** | ok | ok | ok | judge: concern - The creative recommendation claims the peer ad generated 8 qualified enquiries but correctly notes the test cannot isolate the element, yet the rationale fails to acknowledge that the peer evidence is not isolated. |
| case_372 | **PASS** | ok | ok | ok | - |
| case_374 | **PASS** | ok | ok | ok | - |
| case_375 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide a specific testing methodology for the second variant as requested, only stating that a test can be evaluated once approved. |
| case_376 | **PASS** | ok | ok | ok | - |
| case_377 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to calculate the specific client spend that makes sense for first fulfilled orders and provides contradictory information regarding the budget availability for the proposed test. |
| case_378 | **PASS** | ok | ok | ok | - |
| case_379 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to propose a follow-up A/B test on the rollout-ready creative as explicitly requested. |
| case_380 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale incorrectly identifies ad_21 as the lowest-cost option when ad_23 has a lower cost per outcome, and the secondary rate calculation for ad_23 is factually incorrect based on the provided evidence. |
| case_382 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the secondary metric floor and the live-mode audit constraints. |
| case_383 | **PASS** | ok | ok | ok | - |
| case_384 | **PASS** | ok | ok | ok | - |
| case_385 | **PASS** | ok | ok | ok | - |
| case_386 | **PASS** | ok | ok | ok | - |
| case_387 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to identify which specific breakdown (e.g., device type) matters for the efficiency claim, instead incorrectly citing region as the primary differentiator. |
| case_388 | **PASS** | ok | ok | ok | - |
| case_389 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the ad meeting the secondary threshold and calculates the cost per outcome based on the provided evidence. |
| case_390 | **PASS** | ok | ok | ok | - |
| case_391 | **PASS** | ok | ok | ok | - |
| case_392 | **PASS** | ok | ok | ok | - |
| case_393 | **PASS** | ok | ok | ok | - |
| case_394 | **PASS** | ok | ok | ok | - |
| case_395 | **PASS** | ok | ok | ok | - |
| case_396 | **PASS** | ok | ok | ok | - |
| case_397 | **PASS** | ok | ok | ok | - |
| case_398 | **PASS** | ok | ok | ok | - |
| case_399 | **PASS** | ok | ok | ok | - |
| case_400 | **PASS** | ok | ok | ok | - |
| case_401 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all budget, testing, and allocation requirements while maintaining consistency with the provided evidence. |
| case_402 | **PASS** | ok | ok | ok | - |
| case_404 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the budget split, the status of the creative test, and the rationale for the current allocation. |
| case_406 | **PASS** | ok | ok | ok | - |
| case_407 | **PASS** | ok | ok | ok | - |
| case_408 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible creative based on the secondary metric constraint and provides the required allocation. |
| case_409 | **PASS** | ok | ok | ok | - |
| case_411 | **PASS** | ok | ok | ok | - |
| case_412 | **PASS** | ok | ok | ok | - |
| case_413 | **PASS** | ok | ok | ok | - |
| case_414 | **PASS** | ok | ok | ok | - |
| case_415 | **PASS** | ok | ok | ok | - |
| case_416 | **PASS** | ok | ok | ok | - |
| case_417 | **PASS** | ok | ok | ok | - |
| case_418 | **PASS** | ok | ok | ok | - |
| case_419 | **PASS** | ok | ok | ok | - |
| case_421 | **PASS** | ok | ok | ok | - |
| case_422 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all constraints, including the outcome threshold and the rejection rate limit, while providing a clear rationale for the allocation. |
| case_423 | **PASS** | ok | ok | ok | - |
| case_424 | **PASS** | ok | ok | ok | - |
| case_425 | **PASS** | ok | ok | ok | - |
| case_426 | **PASS** | ok | ok | ok | - |
| case_427 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the claim, repetition strategy, and rationale for the blocked option. |
| case_429 | **PASS** | ok | ok | ok | - |
| case_430 | **PASS** | ok | ok | ok | - |
| case_431 | **PASS** | ok | ok | ok | - |
| case_432 | **PASS** | ok | ok | ok | - |
| case_433 | **PASS** | ok | ok | ok | - |
| case_434 | **PASS** | ok | ok | ok | - |
| case_435 | **PASS** | ok | ok | ok | - |
| case_436 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit and validates the secondary metric against the provided evidence. |
| case_437 | **PASS** | ok | ok | ok | - |
| case_438 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test cannot isolate a single creative element and provides a valid recommendation for repeating the ad in eligible scopes. |
| case_440 | **PASS** | ok | ok | ok | - |
| case_441 | **PASS** | ok | ok | ok | - |
| case_442 | **PASS** | ok | ok | ok | - |
| case_443 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no additional spend is available due to the budget cap and the lack of unallocated funds. |
| case_444 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the top-performing creative and adheres to the specified budget constraints and secondary metric requirements. |
| case_446 | **PASS** | ok | ok | ok | - |
| case_447 | **PASS** | ok | ok | ok | - |
| case_448 | **PASS** | ok | ok | ok | - |
| case_449 | **PASS** | ok | ok | ok | - |
| case_450 | **PASS** | ok | ok | ok | - |
| case_451 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the specific creative constraints and the performance metrics for the selected ad. |
| case_452 | **PASS** | ok | ok | ok | - |
| case_453 | **PASS** | ok | ok | ok | - |
| case_454 | **PASS** | ok | ok | ok | - |
| case_455 | **PASS** | ok | ok | ok | - |
| case_456 | **PASS** | ok | ok | ok | - |
| case_457 | **PASS** | ok | ok | ok | - |
| case_458 | **PASS** | ok | ok | ok | - |
| case_459 | **PASS** | ok | ok | ok | - |
| case_460 | **PASS** | ok | ok | ok | - |
| case_461 | **PASS** | ok | ok | ok | - |
| case_462 | **PASS** | ok | ok | ok | - |
| case_463 | **PASS** | ok | ok | ok | - |
| case_464 | **PASS** | ok | ok | ok | - |
| case_465 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all components of the request including the budget split, the impact of the pending test on current spend, and the rationale for the creative recommendation. |
| case_466 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible creative and explains why the alternative was blocked based on the secondary metric constraint. |
| case_467 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the secondary metric requirement of a 10% uninstall rate, as the cited evidence for ad_13 shows a rate of approximately 7.4% which is not explicitly verified against the constraint, and the rationale references non-existent evidence like ad-limit_363. |
| case_468 | **PASS** | ok | ok | ok | - |
| case_469 | **PASS** | ok | ok | ok | - |
| case_470 | **PASS** | ok | ok | ok | - |
| case_471 | **PASS** | ok | ok | ok | - |
| case_472 | **PASS** | ok | ok | ok | - |
| case_473 | **PASS** | ok | ok | ok | - |
| case_474 | **PASS** | ok | ok | ok | - |
| case_477 | **PASS** | ok | ok | ok | - |
| case_479 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all components of the request including the order count, the feasibility of the creative edit, and the regional constraint. |
| case_480 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the specific question regarding additional spend availability and provides inconsistent rationale regarding the capacity and exclusion of ad_61. |
| case_481 | **PASS** | ok | ok | ok | - |
| case_482 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the account note and provides a clear path forward for the creative test. |
| case_483 | **PASS** | ok | ok | ok | - |
| case_484 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient scope and validates the secondary metric constraint. |
| case_485 | **PASS** | ok | ok | ok | - |
| case_486 | **PASS** | ok | ok | ok | - |
| case_487 | **PASS** | ok | ok | ok | - |
| case_488 | **PASS** | ok | ok | ok | - |
| case_490 | **PASS** | ok | ok | ok | - |
| case_491 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient ad variant while adhering to the secondary failure rate constraint and explaining the relevant scope breakdown. |
| case_492 | **PASS** | ok | ok | ok | - |
| case_494 | **PASS** | ok | ok | ok | - |
| case_495 | **PASS** | ok | ok | ok | - |
| case_497 | **PASS** | ok | ok | ok | - |
| case_498 | **PASS** | ok | ok | ok | - |
| case_499 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit and validates the secondary metric against the provided evidence. |
| case_500 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no budget remains for next week and provides a valid testing strategy for the second variant. |
| case_501 | **PASS** | ok | ok | ok | - |
| case_502 | **PASS** | ok | ok | ok | - |
| case_503 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that a single creative edit cannot be isolated and provides a valid path forward. |
| case_505 | **PASS** | ok | ok | ok | - |
| case_507 | **PASS** | ok | ok | ok | - |
| case_510 | **PASS** | ok | ok | ok | - |
| case_512 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the winning creative, adheres to scope caps, and validates the secondary metric requirements. |
| case_513 | **PASS** | ok | ok | ok | - |
| case_514 | **PASS** | ok | ok | ok | - |
| case_515 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to isolate the parlour name variable in the proposed comparison because the arms differ by both parlour name and creative layout. |
| case_516 | **PASS** | ok | ok | ok | - |
| case_517 | **PASS** | ok | ok | ok | - |
| case_518 | **PASS** | ok | ok | ok | - |
| case_519 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient scope and explains the regional breakdown while adhering to the secondary metric constraints. |
| case_520 | **PASS** | ok | ok | ok | judge: ok - The plan correctly calculates the projected outcomes and verifies the secondary metric eligibility for the selected ad block. |
| case_521 | **PASS** | ok | ok | ok | - |
| case_522 | **PASS** | ok | ok | ok | - |
| case_523 | **PASS** | ok | ok | ok | - |
| case_525 | **PASS** | ok | ok | ok | - |
| case_526 | **PASS** | ok | ok | ok | - |
| case_528 | **PASS** | ok | ok | ok | - |
| case_529 | **PASS** | ok | ok | ok | - |
| case_531 | **PASS** | ok | ok | ok | - |
| case_532 | **PASS** | ok | ok | ok | judge: ok - The plan correctly calculates the net value per product and confirms both options meet the secondary fulfillment rate constraint. |
| case_533 | **PASS** | ok | ok | ok | - |
| case_534 | **PASS** | ok | ok | ok | - |
| case_535 | **PASS** | ok | ok | ok | - |
| case_536 | **PASS** | ok | ok | ok | - |
| case_537 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale contains inconsistent performance metrics for the West Coast scope compared to the provided evidence. |
| case_538 | **PASS** | ok | ok | ok | - |
| case_539 | **PASS with notes** | ok | ok | ok | judge: concern - The plan correctly identifies that the creative edit cannot be isolated, but the creative recommendation section incorrectly attributes the performance improvement to a single copy change. |
| case_541 | **PASS** | ok | ok | ok | - |
| case_542 | **PASS** | ok | ok | ok | - |
| case_543 | **PASS** | ok | ok | ok | - |
| case_544 | **PASS** | ok | ok | ok | - |
| case_545 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the budget cap and the requirement for confirmed outcomes to justify the allocation. |
| case_546 | **PASS** | ok | ok | ok | - |
| case_547 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the requested calculation for net contribution and lacks evidence supporting the claim that desktop is more efficient than mobile. |
| case_548 | **PASS** | ok | ok | ok | - |
| case_550 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all components of the request including the unit count, fulfillment rate verification, and feasibility of the creative edit. |
| case_551 | **PASS** | ok | ok | ok | - |
| case_552 | **PASS** | ok | ok | ok | - |
| case_553 | **PASS** | ok | ok | ok | - |
| case_554 | **PASS** | ok | ok | ok | - |
| case_555 | **PASS** | ok | ok | ok | - |
| case_556 | **PASS** | ok | ok | ok | - |
| case_557 | **PASS** | ok | ok | ok | - |
| case_559 | **PASS** | ok | ok | ok | - |
| case_561 | **PASS** | ok | ok | ok | - |
| case_562 | **PASS** | ok | ok | ok | - |
| case_565 | **PASS** | ok | ok | ok | - |
| case_567 | **PASS** | ok | ok | ok | - |
| case_568 | **PASS** | ok | ok | ok | - |
| case_569 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to perform the requested calculation to compare total net value, incorrectly selecting ad_51 despite ad_50 yielding a higher total contribution. |
| case_570 | **PASS** | ok | ok | ok | - |
| case_571 | **PASS** | ok | ok | ok | - |
| case_572 | **PASS** | ok | ok | ok | - |
| case_573 | **PASS** | ok | ok | ok | - |
| case_574 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the requested count of eligible Stack Leatherette orders that were paid for, fulfilled, and kept after the return window. |
| case_575 | **PASS** | ok | ok | ok | - |
| case_576 | **PASS** | ok | ok | ok | judge: ok - The plan fully addresses the available spend for first verified two-channel cross-posts and provides consistent rationale supported by the evidence. |
| case_577 | **PASS** | ok | ok | ok | - |
| case_578 | **PASS** | ok | ok | ok | judge: ok - The plan completely addresses all explicit client asks, relies on supported evidence, and maintains internal consistency. |
| case_579 | **PASS** | ok | ok | ok | - |
| case_580 | **PASS** | ok | ok | ok | - |
| case_581 | **PASS** | ok | ok | ok | judge: ok - The campaign plan comprehensively addresses all explicit user questions, maintains internal consistency, and properly supports its claims with the provided evidence. |
| case_582 | **PASS** | ok | ok | ok | - |
| case_584 | **PASS** | ok | ok | ok | - |
| case_585 | **PASS** | ok | ok | ok | - |
| case_586 | **PASS** | ok | ok | ok | - |
| case_587 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: gemini-3.5-flash-lite: daily quota exhausted |
| case_588 | **PASS** | ok | ok | ok | - |
| case_589 | **PASS** | ok | ok | ok | - |
| case_590 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_591 | **PASS** | ok | ok | ok | - |
| case_592 | **PASS** | ok | ok | ok | - |
| case_593 | **PASS** | ok | ok | ok | - |
| case_595 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the user's specific question regarding whether updating the parlour name would reduce location errors. |
| case_596 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_597 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_598 | **PASS** | ok | ok | ok | - |
| case_599 | **PASS** | ok | ok | ok | - |
| case_600 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_601 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_602 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_603 | **PASS** | ok | ok | ok | - |
| case_604 | **PASS** | ok | ok | ok | - |
| case_605 | **PASS** | ok | ok | ok | - |
| case_606 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_607 | **PASS** | ok | ok | ok | - |
| case_608 | **PASS** | ok | ok | ok | - |
| case_609 | **PASS** | ok | ok | ok | - |
| case_610 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_611 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_612 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_613 | **PASS** | ok | ok | ok | - |
| case_614 | **PASS** | ok | ok | ok | - |
| case_617 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_618 | **PASS** | ok | ok | ok | - |
| case_619 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_620 | **PASS** | ok | ok | ok | - |
| case_621 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_622 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_624 | **PASS** | ok | ok | ok | - |
| case_625 | **PASS** | ok | ok | ok | - |
| case_626 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |
| case_627 | **PASS** | ok | ok | ok | - |
| case_628 | **PASS** | ok | ok | ok | - |
| case_629 | **PASS** | ok | ok | ok | - |
| case_631 | **PASS** | ok | ok | ok | - |
| case_632 | **PASS** | ok | ok | ok | - |
| case_634 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all constraints, including the outcome threshold, budget allocation, and the blocking of the unproven option. |
| case_635 | **PASS** | ok | ok | ok | - |
| case_638 | **PASS** | ok | ok | ok | - |
| case_639 | **PASS** | ok | ok | ok | - |
| case_640 | **PASS** | ok | ok | ok | - |
| case_641 | **PASS** | ok | ok | ok | - |
| case_642 | **PASS** | ok | ok | ok | - |
| case_643 | **PASS with notes** | ok | ok | ok | judge failed: all models failed for judge: None |

## Steps reviewed per case

Each trace in `traces/<case_id>.json` lists the tool calls, the PlanSpec, the solver result and
the writer checks. Typical sequence:

`get_brief → query_performance → played_windows → inspect_creative → list_scopes → get_ad_limits → get_ab_tests → interpret_request → plan_spec → solver → get_video_segments → write_plan → self_review → revise_plan → verify_writer`


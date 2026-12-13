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
| PASS | 455 |
| PASS with notes | 45 |

### Most frequent findings

| Layer | Finding | Cases |
| --- | --- | --- |
| warnings | request asks for a test but none is proposed | 4 |
| warnings | request asks about creative detail but no creative recommend | 1 |

## LLM judge

`gemini-3.1-flash-lite,gemini-3.5-flash-lite` reviewed 120 cases for request coverage, rationale consistency and claim support: **80 ok, 40 concern**. Judge notes are advisory and appear in the Notes column; they never change a deterministic verdict.

## Verdicts by case

| case_id | Verdict | Evidence | Reasoning | Decision | Notes |
| --- | --- | --- | --- | --- | --- |
| case_36 | **PASS** | ok | ok | ok | - |
| case_37 | **PASS** | ok | ok | ok | - |
| case_38 | **PASS** | ok | ok | ok | - |
| case_41 | **PASS** | ok | ok | ok | - |
| case_43 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the minimum outcome threshold and the return rate limit. |
| case_44 | **PASS** | ok | ok | ok | - |
| case_46 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the requested benchmark and provides a compliant allocation based on the provided evidence. |
| case_47 | **PASS** | ok | ok | ok | - |
| case_48 | **PASS** | ok | ok | ok | - |
| case_49 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the device breakdown requirement and provides inaccurate calculations for the secondary metric and cost per outcome. |
| case_50 | **PASS** | ok | ok | ok | - |
| case_52 | **PASS** | ok | ok | ok | - |
| case_54 | **PASS** | ok | ok | ok | - |
| case_55 | **PASS** | ok | ok | ok | - |
| case_57 | **PASS** | ok | ok | ok | - |
| case_58 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the need to wait for pending outcome reports before switching to the new ad variant. |
| case_59 | **PASS** | ok | ok | ok | - |
| case_60 | **PASS** | ok | ok | ok | - |
| case_61 | **PASS** | ok | ok | ok | - |
| case_62 | **PASS** | ok | ok | ok | - |
| case_63 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to calculate the projected outcomes for ad_29 as requested and relies on unsupported projections instead of the required formula. |
| case_64 | **PASS** | ok | ok | ok | - |
| case_65 | **PASS** | ok | ok | ok | - |
| case_67 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the discrepancy between orders placed and final outcomes while justifying the allocation based on the specified return rate and net value criteria. |
| case_68 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide a calculation for the retained eligible Air Monarch IV order spend and incorrectly references an ineligible scope for blocking ad_93. |
| case_70 | **PASS** | ok | ok | ok | - |
| case_71 | **PASS** | ok | ok | ok | - |
| case_72 | **PASS** | ok | ok | ok | - |
| case_73 | **PASS** | ok | ok | ok | - |
| case_74 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome threshold, substitution rate limit, and budget allocation. |
| case_75 | **PASS** | ok | ok | ok | - |
| case_76 | **PASS** | ok | ok | ok | - |
| case_77 | **PASS** | ok | ok | ok | - |
| case_78 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to cite the specific timestamp, image detail, or line of copy required for the go-live decision. |
| case_80 | **PASS** | ok | ok | ok | - |
| case_81 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome threshold and return rate limit, while justifying the allocation based on performance data. |
| case_82 | **PASS** | ok | ok | ok | - |
| case_83 | **PASS** | ok | ok | ok | - |
| case_85 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the creative edit cannot be applied yet due to the pending secondary metric report. |
| case_86 | **PASS with notes** | ok | ok | ok | judge: concern - The plan failed to propose the required follow-up A/B test on the rollout-ready creative. |
| case_87 | **PASS** | ok | ok | ok | - |
| case_88 | **PASS** | ok | ok | ok | - |
| case_89 | **PASS** | ok | ok | ok | - |
| case_90 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the calculation of net fulfilled units and the secondary metric constraint. |
| case_91 | **PASS** | ok | ok | ok | - |
| case_93 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the required verified trade-in estimate count for an eligible model and condition. |
| case_94 | **PASS** | ok | ok | ok | - |
| case_99 | **PASS** | ok | ok | ok | - |
| case_100 | **PASS** | ok | ok | ok | - |
| case_101 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to identify a visual element for the refresh and provides contradictory rationale by recommending ad_101 while the creative recommendation suggests ad_102. |
| case_102 | **PASS** | ok | ok | ok | - |
| case_103 | **PASS with notes** | ok | ok | ok | request asks for a test but none is proposed |
| case_106 | **PASS** | ok | ok | ok | - |
| case_107 | **PASS** | ok | ok | ok | - |
| case_109 | **PASS** | ok | ok | ok | - |
| case_111 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the only eligible creative that meets the secondary failure rate constraint. |
| case_112 | **PASS** | ok | ok | ok | - |
| case_113 | **PASS** | ok | ok | ok | - |
| case_114 | **PASS** | ok | ok | ok | - |
| case_115 | **PASS** | ok | ok | ok | - |
| case_116 | **PASS** | ok | ok | ok | - |
| case_117 | **PASS** | ok | ok | ok | - |
| case_118 | **PASS** | ok | ok | ok | - |
| case_119 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the account note regarding the zero-count cohort and provides a clear path for the creative test. |
| case_121 | **PASS** | ok | ok | ok | - |
| case_122 | **PASS** | ok | ok | ok | - |
| case_123 | **PASS** | ok | ok | ok | - |
| case_124 | **PASS** | ok | ok | ok | - |
| case_126 | **PASS** | ok | ok | ok | - |
| case_127 | **PASS** | ok | ok | ok | - |
| case_128 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the creative edit cannot be applied yet due to the pending secondary metric. |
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
| case_148 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit for ad_47 and explains why the remaining unallocated budget cannot be utilized. |
| case_149 | **PASS** | ok | ok | ok | - |
| case_150 | **PASS** | ok | ok | ok | - |
| case_151 | **PASS** | ok | ok | ok | - |
| case_152 | **PASS** | ok | ok | ok | - |
| case_153 | **PASS** | ok | ok | ok | - |
| case_155 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the discrepancy between placed and fulfilled orders and justifies the allocation based on the specified return rate and net value metrics. |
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
| case_176 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the engagement target, spend allocation, creative suggestion, and order counting logic. |
| case_177 | **PASS** | ok | ok | ok | - |
| case_178 | **PASS** | ok | ok | ok | - |
| case_179 | **PASS** | ok | ok | ok | - |
| case_180 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the creative with the highest net contribution while adhering to the specified late delivery rate constraint. |
| case_182 | **PASS** | ok | ok | ok | - |
| case_183 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to explain which breakdown matters for the specific metric requested and relies on unsupported claims regarding device performance not present in the evidence. |
| case_184 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to identify where the creative edit can be repeated and incorrectly attributes the performance improvement to a single edit despite the test varying two elements simultaneously. |
| case_188 | **PASS** | ok | ok | ok | - |
| case_189 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the pending status of the alternative ad and selects the compliant option based on the audited secondary metric. |
| case_190 | **PASS** | ok | ok | ok | - |
| case_191 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the requested count of paid, fulfilled Soundgear Clips orders that customers keep through the return window. |
| case_192 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to propose a follow-up A/B test that fits within the available $150 budget. |
| case_193 | **PASS** | ok | ok | ok | - |
| case_195 | **PASS** | ok | ok | ok | - |
| case_196 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses the A/B test review and confirms the feasibility of applying the creative edit in Atlanta. |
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
| case_215 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient ad variant and scope while adhering to all constraints. |
| case_216 | **PASS** | ok | ok | ok | - |
| case_217 | **PASS** | ok | ok | ok | - |
| case_218 | **PASS** | ok | ok | ok | - |
| case_219 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test results are inconclusive due to scope contamination and proposes a valid path forward. |
| case_221 | **PASS** | ok | ok | ok | - |
| case_222 | **PASS** | ok | ok | ok | - |
| case_224 | **PASS** | ok | ok | ok | - |
| case_225 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no options meet the criteria for immediate funding based on the provided evidence. |
| case_226 | **PASS** | ok | ok | ok | - |
| case_227 | **PASS** | ok | ok | ok | - |
| case_228 | **PASS** | ok | ok | ok | - |
| case_229 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all constraints and correctly identifies that the Lindt benchmark is not directly comparable for free-gift claim targets. |
| case_231 | **PASS** | ok | ok | ok | - |
| case_232 | **PASS** | ok | ok | ok | - |
| case_233 | **PASS** | ok | ok | ok | - |
| case_234 | **PASS** | ok | ok | ok | - |
| case_235 | **PASS** | ok | ok | ok | - |
| case_236 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible ad variant and provides the requested creative recommendation based on the video segment report. |
| case_237 | **PASS** | ok | ok | ok | - |
| case_238 | **PASS** | ok | ok | ok | - |
| case_240 | **PASS** | ok | ok | ok | - |
| case_241 | **PASS** | ok | ok | ok | - |
| case_242 | **PASS** | ok | ok | ok | - |
| case_243 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale incorrectly claims ad_123 has an 8% return rate when the evidence report 1063 shows a 46/575 return rate, which is 8%, but the rationale fails to acknowledge that ad_124 is the only variant that clearly meets the secondary constraint based on the provided evidence. |
| case_244 | **PASS** | ok | ok | ok | - |
| case_245 | **PASS** | ok | ok | ok | - |
| case_246 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to identify any creative that can go live today, leaving the user's request for a specific timestamp or copy line unfulfilled. |
| case_247 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to calculate the projected outcomes for the available blocks and selects an ad that does not meet the secondary failure rate eligibility criteria. |
| case_249 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to propose a follow-up A/B test as requested, citing a lack of budget instead of providing a design. |
| case_250 | **PASS** | ok | ok | ok | - |
| case_251 | **PASS** | ok | ok | ok | - |
| case_253 | **PASS** | ok | ok | ok | - |
| case_254 | **PASS** | ok | ok | ok | - |
| case_255 | **PASS** | ok | ok | ok | - |
| case_256 | **PASS** | ok | ok | ok | - |
| case_257 | **PASS** | ok | ok | ok | - |
| case_258 | **PASS** | ok | ok | ok | - |
| case_260 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test for ad_46 should not be recommended because the outcome count is pending rather than zero. |
| case_261 | **PASS** | ok | ok | ok | - |
| case_263 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test for ad_58 must be deferred due to the zero settled count and pending outcomes. |
| case_264 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no budget remains for next week and provides a valid testing strategy for the finance-specific copy. |
| case_265 | **PASS** | ok | ok | ok | - |
| case_266 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all allocation requirements, budget constraints, and performance metrics while correctly identifying the unallocated budget. |
| case_267 | **PASS** | ok | ok | ok | - |
| case_268 | **PASS** | ok | ok | ok | - |
| case_270 | **PASS** | ok | ok | ok | - |
| case_272 | **PASS** | ok | ok | ok | - |
| case_273 | **PASS** | ok | ok | ok | - |
| case_274 | **PASS** | ok | ok | ok | - |
| case_275 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the creative brief, budget allocation, and performance analysis. |
| case_276 | **PASS** | ok | ok | ok | - |
| case_277 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the requested count of the first assigned workflow after an attributed new install based on the reference extract. |
| case_281 | **PASS** | ok | ok | ok | - |
| case_282 | **PASS** | ok | ok | ok | - |
| case_283 | **PASS** | ok | ok | ok | - |
| case_285 | **PASS** | ok | ok | ok | - |
| case_287 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the benchmark limitations and justifies the allocation based on the provided outcome reports. |
| case_288 | **PASS** | ok | ok | ok | - |
| case_289 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient allocation and explains the device breakdown while adhering to all constraints. |
| case_290 | **PASS** | ok | ok | ok | - |
| case_291 | **PASS** | ok | ok | ok | - |
| case_293 | **PASS** | ok | ok | ok | - |
| case_294 | **PASS** | ok | ok | ok | - |
| case_295 | **PASS** | ok | ok | ok | - |
| case_296 | **PASS** | ok | ok | ok | - |
| case_297 | **PASS** | ok | ok | ok | - |
| case_298 | **PASS** | ok | ok | ok | - |
| case_299 | **PASS** | ok | ok | ok | - |
| case_300 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all constraints, including the invalidity of the Square benchmark and the budget allocation. |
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
| case_319 | **PASS** | ok | ok | ok | judge: ok - The plan correctly allocates the budget, addresses the test status, and justifies the exclusion of the proposed creative based on the secondary metric limit. |
| case_320 | **PASS** | ok | ok | ok | - |
| case_322 | **PASS** | ok | ok | ok | - |
| case_323 | **PASS** | ok | ok | ok | - |
| case_325 | **PASS** | ok | ok | ok | - |
| case_326 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the specific creative elements and status visibility needed for placement approval. |
| case_327 | **PASS** | ok | ok | ok | - |
| case_328 | **PASS** | ok | ok | ok | - |
| case_329 | **PASS** | ok | ok | ok | - |
| case_330 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the only eligible creative and explains why the remaining budget cannot be allocated. |
| case_331 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all constraints, provides a valid rationale for excluding the Meesho benchmark, and includes a supported creative recommendation. |
| case_332 | **PASS** | ok | ok | ok | - |
| case_333 | **PASS** | ok | ok | ok | - |
| case_334 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the blocked status of the high-performing creative and allocates the remaining budget to the only eligible variant. |
| case_335 | **PASS** | ok | ok | ok | - |
| case_336 | **PASS** | ok | ok | ok | - |
| case_337 | **PASS** | ok | ok | ok | - |
| case_339 | **PASS** | ok | ok | ok | - |
| case_340 | **PASS** | ok | ok | ok | - |
| case_342 | **PASS** | ok | ok | ok | - |
| case_343 | **PASS** | ok | ok | ok | - |
| case_346 | **PASS** | ok | ok | ok | - |
| case_347 | **PASS with notes** | ok | ok | ok | judge: concern - The plan incorrectly attributes performance gains to both the opening line and the CTA, despite the test varying both simultaneously, and fails to provide the requested count of first completed trade-in estimates. |
| case_348 | **PASS** | ok | ok | ok | - |
| case_349 | **PASS** | ok | ok | ok | - |
| case_350 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the reference extract and provides a logical allocation based on the provided outcome reports. |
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
| case_367 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limitations and justifies the allocation based on the provided operational constraints and performance metrics. |
| case_370 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit and validates the return rate against the secondary objective. |
| case_371 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the benchmark and provides all requested calculations and creative justifications. |
| case_372 | **PASS** | ok | ok | ok | - |
| case_374 | **PASS** | ok | ok | ok | - |
| case_375 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to specify the exact dollar amount for next week's budget and does not provide a concrete testing methodology for the second variant beyond a general reference to the decision rule. |
| case_376 | **PASS** | ok | ok | ok | - |
| case_377 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the engagement target, spend analysis, creative suggestion, and attribution definition. |
| case_378 | **PASS** | ok | ok | ok | - |
| case_379 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to propose a follow-up A/B test on the rollout-ready creative as explicitly requested. |
| case_380 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible ad variant based on the secondary metric threshold and provides the required calculations. |
| case_382 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the ad variant that meets the secondary metric floor while adhering to the budget and scope constraints. |
| case_383 | **PASS** | ok | ok | ok | - |
| case_384 | **PASS** | ok | ok | ok | - |
| case_385 | **PASS** | ok | ok | ok | - |
| case_386 | **PASS** | ok | ok | ok | - |
| case_387 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to explain why the mobile iOS breakdown is relevant and lacks evidence supporting that specific segment. |
| case_388 | **PASS** | ok | ok | ok | - |
| case_389 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the ad that meets the secondary metric threshold while calculating the cost per outcome. |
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
| case_401 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the specific creative question regarding whether the sizing guide should show its audience more explicitly. |
| case_402 | **PASS** | ok | ok | ok | - |
| case_404 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the budget split, the status of the creative test, and the exclusion of the blocked ad variant. |
| case_406 | **PASS** | ok | ok | ok | - |
| case_407 | **PASS** | ok | ok | ok | - |
| case_408 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible creative based on the secondary metric constraint and allocates the budget accordingly. |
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
| case_422 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome minimum, rejection rate limit, and budget allocation. |
| case_423 | **PASS** | ok | ok | ok | - |
| case_424 | **PASS** | ok | ok | ok | - |
| case_425 | **PASS** | ok | ok | ok | - |
| case_426 | **PASS** | ok | ok | ok | - |
| case_427 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the specific claim, repetition strategy, and explanation for the blocked option. |
| case_429 | **PASS** | ok | ok | ok | - |
| case_430 | **PASS** | ok | ok | ok | - |
| case_431 | **PASS** | ok | ok | ok | - |
| case_432 | **PASS** | ok | ok | ok | - |
| case_433 | **PASS** | ok | ok | ok | - |
| case_434 | **PASS** | ok | ok | ok | - |
| case_435 | **PASS** | ok | ok | ok | - |
| case_436 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit and explains why the remaining budget cannot be utilized. |
| case_437 | **PASS** | ok | ok | ok | - |
| case_438 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to isolate the impact of the creative edit because the test varied both the opening line and the CTA simultaneously. |
| case_440 | **PASS** | ok | ok | ok | - |
| case_441 | **PASS** | ok | ok | ok | - |
| case_442 | **PASS** | ok | ok | ok | - |
| case_443 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no additional spend is available for eligible attributed first app opens based on the provided budget and operational constraints. |
| case_444 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the winning creative and explains the budget allocation constraints. |
| case_446 | **PASS** | ok | ok | ok | - |
| case_447 | **PASS** | ok | ok | ok | - |
| case_448 | **PASS** | ok | ok | ok | - |
| case_449 | **PASS** | ok | ok | ok | - |
| case_450 | **PASS** | ok | ok | ok | - |
| case_451 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the creative constraints, the delivery promise test, and the specific metric tracking. |
| case_452 | **PASS** | ok | ok | ok | - |
| case_453 | **PASS** | ok | ok | ok | - |
| case_454 | **PASS with notes** | ok | ok | ok | request asks about creative detail but no creative recommendation was made |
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
| case_465 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the budget split, the impact of the pending test, and the exclusion of the underperforming ad variant. |
| case_466 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the only eligible creative that meets the secondary constraint and allocates the budget accordingly. |
| case_467 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no additional spend is available due to operational constraints and budget exhaustion. |
| case_468 | **PASS** | ok | ok | ok | - |
| case_469 | **PASS** | ok | ok | ok | - |
| case_470 | **PASS** | ok | ok | ok | - |
| case_471 | **PASS** | ok | ok | ok | - |
| case_472 | **PASS** | ok | ok | ok | - |
| case_473 | **PASS** | ok | ok | ok | - |
| case_474 | **PASS** | ok | ok | ok | - |
| case_477 | **PASS** | ok | ok | ok | - |
| case_479 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all components of the request including the count of retained orders and the feasibility of the creative edit. |
| case_480 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no additional spend is available and explains the constraints on the Pacific scope. |
| case_481 | **PASS** | ok | ok | ok | - |
| case_482 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the creative revision request and follows the conditional logic for the test based on the zero-outcome status of ad_102. |
| case_483 | **PASS** | ok | ok | ok | - |
| case_484 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the request for an explanation of which breakdown matters, as it incorrectly cites mobile OS instead of the required placement or area breakdown. |
| case_485 | **PASS** | ok | ok | ok | - |
| case_486 | **PASS** | ok | ok | ok | - |
| case_487 | **PASS** | ok | ok | ok | - |
| case_488 | **PASS** | ok | ok | ok | - |
| case_490 | **PASS** | ok | ok | ok | - |
| case_491 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to explain which specific breakdown matters for the efficiency calculation as requested. |
| case_492 | **PASS** | ok | ok | ok | - |
| case_494 | **PASS** | ok | ok | ok | - |
| case_495 | **PASS** | ok | ok | ok | - |
| case_497 | **PASS** | ok | ok | ok | - |
| case_498 | **PASS** | ok | ok | ok | - |
| case_499 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit and validates the return rate against the secondary metric. |
| case_500 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the current shared cap is fully exhausted and provides a valid testing framework for the second variant. |
| case_501 | **PASS** | ok | ok | ok | - |
| case_502 | **PASS** | ok | ok | ok | - |
| case_503 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to isolate the impact of the single creative edit as requested, and it does not explain why other options were blocked. |
| case_505 | **PASS** | ok | ok | ok | - |
| case_507 | **PASS** | ok | ok | ok | - |
| case_510 | **PASS** | ok | ok | ok | - |
| case_512 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the secondary metric requirement for the Chicago market, where the late gift fulfillment rate for ad_11 is 3.45%, but the plan does not explicitly confirm this meets the 6% threshold. |
| case_513 | **PASS** | ok | ok | ok | - |
| case_514 | **PASS** | ok | ok | ok | - |
| case_515 | **PASS** | ok | ok | ok | judge: ok - The plan addresses the budget allocation, the future funding window, and the testing methodology for the parlour name variant. |
| case_516 | **PASS** | ok | ok | ok | - |
| case_517 | **PASS** | ok | ok | ok | - |
| case_518 | **PASS** | ok | ok | ok | - |
| case_519 | **PASS with notes** | ok | ok | ok | judge: concern - The plan claims the failed guide delivery rate for scope_984 is 6.35%, but the provided evidence (secondary-report_1883) indicates a rate of 6.35% (12/189), which is mathematically correct, but the rationale fails to acknowledge that the secondary-report_1884 for the same ad in the US shows a higher failure rate of 5.55% (19/342) which is also within limits, and the comparison between scopes is not fully supported by the provided evidence. |
| case_520 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to verify the secondary metric eligibility for ad_13, which has an uninstall rate of 7.89% but is incorrectly compared against ad_12's ineligible rate, and the calculation logic is inconsistent with the provided evidence. |
| case_521 | **PASS** | ok | ok | ok | - |
| case_522 | **PASS** | ok | ok | ok | - |
| case_523 | **PASS** | ok | ok | ok | - |
| case_525 | **PASS** | ok | ok | ok | - |
| case_526 | **PASS** | ok | ok | ok | - |
| case_528 | **PASS** | ok | ok | ok | - |
| case_529 | **PASS** | ok | ok | ok | - |
| case_531 | **PASS** | ok | ok | ok | - |
| case_532 | **PASS** | ok | ok | ok | judge: ok - The plan correctly calculates the net value contribution using the provided unit values and confirms both options meet the secondary fulfillment rate constraint. |
| case_533 | **PASS with notes** | ok | ok | ok | request asks for a test but none is proposed |
| case_534 | **PASS** | ok | ok | ok | - |
| case_535 | **PASS** | ok | ok | ok | - |
| case_536 | **PASS** | ok | ok | ok | - |
| case_537 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the winning creative and adheres to the regional spending caps while explaining the unallocated budget. |
| case_538 | **PASS** | ok | ok | ok | - |
| case_539 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the attribution of the creative edit and the explanation for the blocked option. |
| case_541 | **PASS** | ok | ok | ok | - |
| case_542 | **PASS** | ok | ok | ok | - |
| case_543 | **PASS** | ok | ok | ok | - |
| case_544 | **PASS** | ok | ok | ok | - |
| case_545 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to allocate the full $130 budget as requested, leaving $65 unallocated without explanation for why the remaining funds cannot be deployed. |
| case_546 | **PASS** | ok | ok | ok | - |
| case_547 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the required breakdown analysis and relies on unsupported cost-per-outcome calculations that do not align with the provided evidence. |
| case_548 | **PASS** | ok | ok | ok | - |
| case_550 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the specific count of net fulfilled featured Apple units as requested, instead only providing the total count of qualifying outcomes. |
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
| case_569 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale fails to perform the requested calculation of total value, which reveals that ad_50 would actually generate a higher total contribution than ad_51. |
| case_570 | **PASS** | ok | ok | ok | - |
| case_571 | **PASS** | ok | ok | ok | - |
| case_572 | **PASS** | ok | ok | ok | - |
| case_573 | **PASS** | ok | ok | ok | - |
| case_574 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to calculate the count of eligible retained orders as requested and incorrectly reports the return rate for ad_33. |
| case_575 | **PASS** | ok | ok | ok | - |
| case_576 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limitations and confirms that no additional budget can be allocated due to local capacity constraints. |
| case_577 | **PASS** | ok | ok | ok | - |
| case_578 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the account note regarding ad_107 and provides a clear path for the remaining budget. |
| case_579 | **PASS** | ok | ok | ok | - |
| case_580 | **PASS** | ok | ok | ok | - |
| case_581 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the specific creative ordering and the fulfillment-based outcome tracking. |
| case_582 | **PASS** | ok | ok | ok | - |
| case_584 | **PASS** | ok | ok | ok | - |
| case_585 | **PASS** | ok | ok | ok | - |
| case_586 | **PASS** | ok | ok | ok | - |
| case_587 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the requested benchmark and provides a data-backed allocation strategy. |
| case_588 | **PASS** | ok | ok | ok | - |
| case_589 | **PASS** | ok | ok | ok | - |
| case_590 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible creative based on the specified performance constraints and budget requirements. |
| case_591 | **PASS** | ok | ok | ok | - |
| case_592 | **PASS** | ok | ok | ok | - |
| case_593 | **PASS** | ok | ok | ok | - |
| case_595 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the user's specific question regarding whether showing the correct parlour name first would reduce location errors. |
| case_596 | **PASS with notes** | ok | ok | ok | judge: concern - The plan allocates budget to the underperforming ad_41 instead of the winning ad_156 variant despite the rationale acknowledging ad_156's superior performance. |
| case_597 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spending cap and pending status of alternative options while meeting the minimum outcome requirement. |
| case_598 | **PASS** | ok | ok | ok | - |
| case_599 | **PASS** | ok | ok | ok | - |
| case_600 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the budget split, the impact of the pending test on current spend, and the exclusion of ad_164. |
| case_601 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that Dunkin' metrics are not a valid benchmark for the client's campaign and addresses all other requirements. |
| case_602 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient ad variant and validates the secondary metric constraints. |
| case_603 | **PASS** | ok | ok | ok | - |
| case_604 | **PASS** | ok | ok | ok | - |
| case_605 | **PASS** | ok | ok | ok | - |
| case_606 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the reference extract and provides a logical allocation based on the available performance data. |
| case_607 | **PASS** | ok | ok | ok | - |
| case_608 | **PASS** | ok | ok | ok | - |
| case_609 | **PASS** | ok | ok | ok | - |
| case_610 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the SKU availability change and the justification for the selected ad variant. |
| case_611 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to explain which breakdown matters for the requested delivery efficiency, as the rationale mentions mobile devices which are not supported by the provided evidence. |
| case_612 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to reconcile the account terms regarding the seven-day transfer window and does not explicitly cite the specific timestamp or image detail for the live ad as requested. |
| case_613 | **PASS** | ok | ok | ok | - |
| case_614 | **PASS** | ok | ok | ok | - |
| case_617 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit and confirms the secondary metric requirement is met. |
| case_618 | **PASS with notes** | ok | ok | ok | request asks for a test but none is proposed |
| case_619 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the full $160 budget request, leaving $80 unallocated without explaining why the remaining funds cannot be applied to other eligible options. |
| case_620 | **PASS** | ok | ok | ok | - |
| case_621 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome threshold and the secondary failure rate limit. |
| case_622 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the secondary metric requirement of a seven-day uninstall rate of 10% or less, which ad_97 currently exceeds. |
| case_624 | **PASS** | ok | ok | ok | - |
| case_625 | **PASS** | ok | ok | ok | - |
| case_626 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to calculate the per-order incentive as requested and provides inconsistent net value calculations for the ad variants. |
| case_627 | **PASS** | ok | ok | ok | - |
| case_628 | **PASS** | ok | ok | ok | - |
| case_629 | **PASS** | ok | ok | ok | - |
| case_631 | **PASS** | ok | ok | ok | - |
| case_632 | **PASS** | ok | ok | ok | - |
| case_634 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the outcome threshold, invalid rate limit, and budget allocation. |
| case_635 | **PASS** | ok | ok | ok | - |
| case_638 | **PASS** | ok | ok | ok | - |
| case_639 | **PASS** | ok | ok | ok | - |
| case_640 | **PASS** | ok | ok | ok | - |
| case_641 | **PASS** | ok | ok | ok | - |
| case_642 | **PASS** | ok | ok | ok | - |
| case_643 | **PASS** | ok | ok | ok | judge: ok - The plan correctly calculates the worst-case misrouting rate and identifies the tolerance for additional misroutes based on the provided audit data. |

## Steps reviewed per case

Each trace in `traces/<case_id>.json` lists the tool calls, the PlanSpec, the solver result and
the writer checks. Typical sequence:

`get_brief → query_performance → played_windows → inspect_creative → list_scopes → get_ad_limits → get_ab_tests → interpret_request → plan_spec → solver → get_video_segments → write_plan → verify_writer`


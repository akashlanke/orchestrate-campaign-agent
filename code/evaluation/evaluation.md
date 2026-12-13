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
| PASS | 452 |
| PASS with notes | 48 |

### Most frequent findings

| Layer | Finding | Cases |
| --- | --- | --- |
| warnings | request asks for a test but none is proposed | 3 |
| warnings | request asks about creative detail but no creative recommend | 1 |

## LLM judge

`gemini-3.1-flash-lite,gemini-3.5-flash-lite` reviewed 120 cases for request coverage, rationale consistency and claim support: **75 ok, 45 concern**. Judge notes are advisory and appear in the Notes column; they never change a deterministic verdict.

## Verdicts by case

| case_id | Verdict | Evidence | Reasoning | Decision | Notes |
| --- | --- | --- | --- | --- | --- |
| case_36 | **PASS** | ok | ok | ok | - |
| case_37 | **PASS** | ok | ok | ok | - |
| case_38 | **PASS** | ok | ok | ok | - |
| case_41 | **PASS** | ok | ok | ok | - |
| case_43 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome threshold and return rate limit. |
| case_44 | **PASS** | ok | ok | ok | - |
| case_46 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the requested benchmark and provides a compliant allocation strategy. |
| case_47 | **PASS** | ok | ok | ok | - |
| case_48 | **PASS** | ok | ok | ok | - |
| case_49 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide evidence for the device-level breakdown claims and the secondary metric calculation does not match the provided report data. |
| case_50 | **PASS** | ok | ok | ok | - |
| case_52 | **PASS** | ok | ok | ok | - |
| case_54 | **PASS** | ok | ok | ok | - |
| case_55 | **PASS** | ok | ok | ok | - |
| case_57 | **PASS** | ok | ok | ok | - |
| case_58 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the pending status of the newer ad and provides a clear path for future comparison. |
| case_59 | **PASS** | ok | ok | ok | - |
| case_60 | **PASS** | ok | ok | ok | - |
| case_61 | **PASS** | ok | ok | ok | - |
| case_62 | **PASS** | ok | ok | ok | - |
| case_63 | **PASS with notes** | ok | ok | ok | judge: concern - The plan failed to compare both available ad blocks to determine which produces more outcomes, incorrectly selecting ad_28 without evaluating ad_29. |
| case_64 | **PASS** | ok | ok | ok | - |
| case_65 | **PASS** | ok | ok | ok | - |
| case_67 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses the discrepancy between order counts and final outcomes while justifying the budget allocation based on the specified return rate and net value criteria. |
| case_68 | **PASS with notes** | ok | ok | ok | request asks about creative detail but no creative recommendation was made<br>judge: concern - The plan fails to provide a creative suggestion from the peer data and incorrectly calculates the return rate and cost per outcome for ad_92. |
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
| case_81 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome threshold and return rate requirements. |
| case_82 | **PASS** | ok | ok | ok | - |
| case_83 | **PASS** | ok | ok | ok | - |
| case_85 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the pending secondary metric for the treatment arm prevents immediate implementation. |
| case_86 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to propose a specific follow-up A/B test on the rollout-ready creative as requested. |
| case_87 | **PASS** | ok | ok | ok | - |
| case_88 | **PASS** | ok | ok | ok | - |
| case_89 | **PASS** | ok | ok | ok | - |
| case_90 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient ad variant and provides the required breakdown and fulfillment calculations. |
| case_91 | **PASS** | ok | ok | ok | - |
| case_93 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the specific timestamp or line of copy for the live ad as requested. |
| case_94 | **PASS** | ok | ok | ok | - |
| case_99 | **PASS** | ok | ok | ok | - |
| case_100 | **PASS** | ok | ok | ok | - |
| case_101 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale recommends funding ad_101 while the creative recommendations propose using ad_102, and the cancellation rate calculation for ad_102 (5.88%) exceeds the 5.17% rate cited in the rationale. |
| case_102 | **PASS** | ok | ok | ok | - |
| case_103 | **PASS with notes** | ok | ok | ok | request asks for a test but none is proposed |
| case_106 | **PASS** | ok | ok | ok | - |
| case_107 | **PASS** | ok | ok | ok | - |
| case_109 | **PASS** | ok | ok | ok | - |
| case_111 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible creative and justifies the allocation based on the secondary metric constraints. |
| case_112 | **PASS** | ok | ok | ok | - |
| case_113 | **PASS** | ok | ok | ok | - |
| case_114 | **PASS** | ok | ok | ok | - |
| case_115 | **PASS** | ok | ok | ok | - |
| case_116 | **PASS** | ok | ok | ok | - |
| case_117 | **PASS** | ok | ok | ok | - |
| case_118 | **PASS** | ok | ok | ok | - |
| case_119 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the creative revision, the status of the test, and adheres to the account note conditions. |
| case_121 | **PASS** | ok | ok | ok | - |
| case_122 | **PASS** | ok | ok | ok | - |
| case_123 | **PASS** | ok | ok | ok | - |
| case_124 | **PASS** | ok | ok | ok | - |
| case_126 | **PASS** | ok | ok | ok | - |
| case_127 | **PASS** | ok | ok | ok | - |
| case_128 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the secondary metric for the treatment arm is pending, which blocks the implementation of the creative edit per the decision rule. |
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
| case_148 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale claims $60 can be allocated but then contradicts itself by stating only $35 of room remains in the scope. |
| case_149 | **PASS** | ok | ok | ok | - |
| case_150 | **PASS** | ok | ok | ok | - |
| case_151 | **PASS** | ok | ok | ok | - |
| case_152 | **PASS** | ok | ok | ok | - |
| case_153 | **PASS** | ok | ok | ok | - |
| case_155 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale incorrectly calculates the return rate for ad_123 as 5.74% when the provided evidence reports a 5.74% return rate for ad_124, while ad_123 actually has a 5.74% return rate based on the provided data. |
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
| case_176 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the engagement target, spend allocation, creative citation, and return rate logic. |
| case_177 | **PASS** | ok | ok | ok | - |
| case_178 | **PASS** | ok | ok | ok | - |
| case_179 | **PASS** | ok | ok | ok | - |
| case_180 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale incorrectly calculates the late gift delivery rate for ad_50 as 8% when the provided evidence shows it is 8% (52/650) and fails to address the specific request to count paid, fulfilled orders. |
| case_182 | **PASS** | ok | ok | ok | - |
| case_183 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the requested breakdown analysis and cites device/OS data that is not present in the provided evidence. |
| case_184 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the user's request to count one attended test drive per eligible business, focusing instead on total outcomes. |
| case_188 | **PASS** | ok | ok | ok | - |
| case_189 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible ad variant based on the audit requirement and handles the pending status of the alternative correctly. |
| case_190 | **PASS** | ok | ok | ok | - |
| case_191 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the secondary metric requirement regarding the return rate limit of 10% for the proposed spend. |
| case_192 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to identify a buyable version for the California placement and does not provide a viable path to go live today as requested. |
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
| case_215 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale claims the comparison identifies eligible desktop users, but the evidence provided does not contain information regarding device type. |
| case_216 | **PASS** | ok | ok | ok | - |
| case_217 | **PASS** | ok | ok | ok | - |
| case_218 | **PASS** | ok | ok | ok | - |
| case_219 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test cannot isolate the creative element due to delivery leakage and proposes a compliant path forward. |
| case_221 | **PASS** | ok | ok | ok | - |
| case_222 | **PASS** | ok | ok | ok | - |
| case_224 | **PASS** | ok | ok | ok | - |
| case_225 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no placements meet the criteria for immediate funding based on the provided evidence. |
| case_226 | **PASS** | ok | ok | ok | - |
| case_227 | **PASS** | ok | ok | ok | - |
| case_228 | **PASS** | ok | ok | ok | - |
| case_229 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all components of the request including the Lindt engagement target limitation, spend justification, and creative citation. |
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
| case_243 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale incorrectly claims ad_123 meets the 8% return rate limit when the evidence shows a 8% return rate (46/575) is actually 8%, but the calculation of the return rate for ad_123 is mathematically inconsistent with the provided report data. |
| case_244 | **PASS** | ok | ok | ok | - |
| case_245 | **PASS** | ok | ok | ok | - |
| case_246 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to identify what can go live today and does not provide the required specific timestamp or copy citation for a live-ready asset. |
| case_247 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to calculate the projected outcomes for the available blocks and selects an ad that does not meet the secondary failure rate eligibility criteria. |
| case_249 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to propose a follow-up A/B test as requested, citing a lack of budget instead of designing the test. |
| case_250 | **PASS** | ok | ok | ok | - |
| case_251 | **PASS** | ok | ok | ok | - |
| case_253 | **PASS** | ok | ok | ok | - |
| case_254 | **PASS** | ok | ok | ok | - |
| case_255 | **PASS** | ok | ok | ok | - |
| case_256 | **PASS** | ok | ok | ok | - |
| case_257 | **PASS** | ok | ok | ok | - |
| case_258 | **PASS** | ok | ok | ok | - |
| case_260 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the client's request by explaining the status of ad_46 and the allocation constraints for ad_47. |
| case_261 | **PASS** | ok | ok | ok | - |
| case_263 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the commitment, the test status, and the creative revision request based on the provided evidence. |
| case_264 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the test proposal for the second variant correctly, as the proposed comparison holds audience and placement fixed despite the evidence showing the variants are currently restricted to different geographic scopes. |
| case_265 | **PASS** | ok | ok | ok | - |
| case_266 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the budget constraints and secondary metric thresholds. |
| case_267 | **PASS** | ok | ok | ok | - |
| case_268 | **PASS** | ok | ok | ok | - |
| case_270 | **PASS** | ok | ok | ok | - |
| case_272 | **PASS** | ok | ok | ok | - |
| case_273 | **PASS** | ok | ok | ok | - |
| case_274 | **PASS** | ok | ok | ok | - |
| case_275 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the requested spend recommendation for the current ads as a separate, distinct section. |
| case_276 | **PASS** | ok | ok | ok | - |
| case_277 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that delivery_2139 is not a valid benchmark and addresses all components of the request. |
| case_281 | **PASS** | ok | ok | ok | - |
| case_282 | **PASS** | ok | ok | ok | - |
| case_283 | **PASS** | ok | ok | ok | - |
| case_285 | **PASS** | ok | ok | ok | - |
| case_287 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the requested benchmark and provides a data-backed allocation strategy. |
| case_288 | **PASS** | ok | ok | ok | - |
| case_289 | **PASS with notes** | ok | ok | ok | judge: concern - The rationale incorrectly claims ad_136 is more efficient than ad_135, as the provided evidence shows ad_135 has a lower cost per outcome. |
| case_290 | **PASS** | ok | ok | ok | - |
| case_291 | **PASS** | ok | ok | ok | - |
| case_293 | **PASS** | ok | ok | ok | - |
| case_294 | **PASS** | ok | ok | ok | - |
| case_295 | **PASS** | ok | ok | ok | - |
| case_296 | **PASS** | ok | ok | ok | - |
| case_297 | **PASS** | ok | ok | ok | - |
| case_298 | **PASS** | ok | ok | ok | - |
| case_299 | **PASS** | ok | ok | ok | - |
| case_300 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all constraints, including the invalidity of the Square benchmark and the exclusion of the second ad variant. |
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
| case_319 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all budget, allocation, and testing questions with consistent rationale supported by the provided evidence. |
| case_320 | **PASS** | ok | ok | ok | - |
| case_322 | **PASS** | ok | ok | ok | - |
| case_323 | **PASS** | ok | ok | ok | - |
| case_325 | **PASS** | ok | ok | ok | - |
| case_326 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the specific creative elements needed for placement approval and the rationale for excluding other options. |
| case_327 | **PASS** | ok | ok | ok | - |
| case_328 | **PASS** | ok | ok | ok | - |
| case_329 | **PASS** | ok | ok | ok | - |
| case_330 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the budget constraints and the lack of eligible creative variants for the remaining available scope. |
| case_331 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the Meesho engagement target question, budget allocation, and creative testing. |
| case_332 | **PASS** | ok | ok | ok | - |
| case_333 | **PASS** | ok | ok | ok | - |
| case_334 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the performance leader, accounts for the blocked creative, and explains the inability to utilize remaining budget. |
| case_335 | **PASS** | ok | ok | ok | - |
| case_336 | **PASS** | ok | ok | ok | - |
| case_337 | **PASS** | ok | ok | ok | - |
| case_339 | **PASS** | ok | ok | ok | - |
| case_340 | **PASS** | ok | ok | ok | - |
| case_342 | **PASS** | ok | ok | ok | - |
| case_343 | **PASS** | ok | ok | ok | - |
| case_346 | **PASS** | ok | ok | ok | - |
| case_347 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test cannot isolate a single creative element and provides a valid rationale for the combined edit. |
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
| case_367 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit for the Boston scope and accounts for the operational block on the Seattle placement. |
| case_370 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit and explains why the remaining budget cannot be utilized. |
| case_371 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide a specific client spend calculation for the Kangoo E-Tech test drives and incorrectly attributes the success of ad_78 to a single element despite acknowledging multiple changes. |
| case_372 | **PASS** | ok | ok | ok | - |
| case_374 | **PASS** | ok | ok | ok | - |
| case_375 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to calculate the next week's budget correctly based on the provided shared cap and does not isolate the creative elements in the proposed comparison. |
| case_376 | **PASS** | ok | ok | ok | - |
| case_377 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide a specific client spend recommendation for first fulfilled orders as requested. |
| case_378 | **PASS** | ok | ok | ok | - |
| case_379 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to propose the required follow-up A/B test on the rollout-ready creative. |
| case_380 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible ad variant based on the secondary metric threshold and allocates the budget accordingly. |
| case_382 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the specific audit thresholds and the exclusion of underperforming variants. |
| case_383 | **PASS** | ok | ok | ok | - |
| case_384 | **PASS** | ok | ok | ok | - |
| case_385 | **PASS** | ok | ok | ok | - |
| case_386 | **PASS** | ok | ok | ok | - |
| case_387 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to explain which breakdown matters for the efficiency of the delivery as requested, instead focusing on region eligibility. |
| case_388 | **PASS** | ok | ok | ok | - |
| case_389 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the only eligible ad that meets the 75% secondary threshold. |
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
| case_401 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no budget remains for next week and outlines a valid testing strategy for the creative variants. |
| case_402 | **PASS** | ok | ok | ok | - |
| case_404 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the budget split, the status of the creative test, and the rationale for the current allocation. |
| case_406 | **PASS** | ok | ok | ok | - |
| case_407 | **PASS** | ok | ok | ok | - |
| case_408 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the compliant creative and provides the necessary rationale based on the provided reports. |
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
| case_427 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including the specific claim, repetition strategy, and rationale for the blocked option. |
| case_429 | **PASS** | ok | ok | ok | - |
| case_430 | **PASS** | ok | ok | ok | - |
| case_431 | **PASS** | ok | ok | ok | - |
| case_432 | **PASS** | ok | ok | ok | - |
| case_433 | **PASS** | ok | ok | ok | - |
| case_434 | **PASS** | ok | ok | ok | - |
| case_435 | **PASS** | ok | ok | ok | - |
| case_436 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the spend limit for the eligible scope and validates the secondary metric against the provided evidence. |
| case_437 | **PASS** | ok | ok | ok | - |
| case_438 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the test cannot isolate a single creative element and provides a valid recommendation for repeating the ad in eligible scopes. |
| case_440 | **PASS** | ok | ok | ok | - |
| case_441 | **PASS** | ok | ok | ok | - |
| case_442 | **PASS** | ok | ok | ok | - |
| case_443 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no additional spend is available and provides the requested calculation for the eligible first app opens. |
| case_444 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the winning creative, respects all scope caps, and addresses the secondary metric requirements. |
| case_446 | **PASS** | ok | ok | ok | - |
| case_447 | **PASS** | ok | ok | ok | - |
| case_448 | **PASS** | ok | ok | ok | - |
| case_449 | **PASS** | ok | ok | ok | - |
| case_450 | **PASS** | ok | ok | ok | - |
| case_451 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the specific creative constraints, the delivery promise inquiry, and the metric definition. |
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
| case_465 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the budget split, the impact of the pending test on current spend, and the secondary metric constraints. |
| case_466 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the only eligible creative that meets the secondary fulfillment rate constraint. |
| case_467 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the secondary metric requirement correctly, as the cited uninstall rate of 7.41% contradicts the evidence report showing a 7.4% rate (54/729) which is actually 7.407% and the rationale incorrectly claims Boston's capacity is $65.0 without evidence. |
| case_468 | **PASS** | ok | ok | ok | - |
| case_469 | **PASS** | ok | ok | ok | - |
| case_470 | **PASS** | ok | ok | ok | - |
| case_471 | **PASS with notes** | ok | ok | ok | request asks for a test but none is proposed |
| case_472 | **PASS** | ok | ok | ok | - |
| case_473 | **PASS** | ok | ok | ok | - |
| case_474 | **PASS** | ok | ok | ok | - |
| case_477 | **PASS** | ok | ok | ok | - |
| case_479 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the specific count of paid, fulfilled Soundgear Clips orders that customers kept through the return window as requested. |
| case_480 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to identify that the failure rate for ad_58 is 8.75% (28/320) and incorrectly claims the spend activates 76 outcomes, while also failing to address the specific question regarding additional spend availability. |
| case_481 | **PASS** | ok | ok | ok | - |
| case_482 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses the account note by proposing a follow-up test for ad_102 given its zero-outcome status. |
| case_483 | **PASS** | ok | ok | ok | - |
| case_484 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to explain why the mobile OS breakdown is the relevant factor for the requested eligible attributed first app opens. |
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
| case_499 | **PASS with notes** | ok | ok | ok | judge: concern - The plan claims a 7.94% return rate for ad_41, but the cited evidence report 1861 shows a 7.936% rate which is rounded incorrectly and lacks clear attribution to the specific $160 spend increment. |
| case_500 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that the budget is fully allocated and provides a valid testing framework for the second variant. |
| case_501 | **PASS** | ok | ok | ok | - |
| case_502 | **PASS** | ok | ok | ok | - |
| case_503 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to isolate the impact of the single creative edit as requested, instead attributing performance to both the copy change and the CTA change. |
| case_505 | **PASS** | ok | ok | ok | - |
| case_507 | **PASS** | ok | ok | ok | - |
| case_510 | **PASS** | ok | ok | ok | - |
| case_512 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the secondary metric constraint for ad_11 in the Twin Cities, which has a late gift fulfillment rate of 3.7% (incorrectly calculated) and ignores the superior performance of ad_09. |
| case_513 | **PASS** | ok | ok | ok | - |
| case_514 | **PASS** | ok | ok | ok | - |
| case_515 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no budget remains for rollover and outlines the testing strategy for the parlour name variant. |
| case_516 | **PASS** | ok | ok | ok | - |
| case_517 | **PASS** | ok | ok | ok | - |
| case_518 | **PASS** | ok | ok | ok | - |
| case_519 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient scope and explains the regional breakdown while adhering to the secondary metric constraints. |
| case_520 | **PASS** | ok | ok | ok | judge: ok - The plan correctly calculates the projected outcomes and adheres to all constraints including the secondary metric threshold and the indivisible booking requirement. |
| case_521 | **PASS** | ok | ok | ok | - |
| case_522 | **PASS** | ok | ok | ok | - |
| case_523 | **PASS** | ok | ok | ok | - |
| case_525 | **PASS** | ok | ok | ok | - |
| case_526 | **PASS** | ok | ok | ok | - |
| case_528 | **PASS** | ok | ok | ok | - |
| case_529 | **PASS** | ok | ok | ok | - |
| case_531 | **PASS** | ok | ok | ok | - |
| case_532 | **PASS** | ok | ok | ok | judge: ok - The plan correctly calculates the net contribution for both products and selects the one with the higher total value while adhering to the secondary metric constraint. |
| case_533 | **PASS** | ok | ok | ok | - |
| case_534 | **PASS** | ok | ok | ok | - |
| case_535 | **PASS** | ok | ok | ok | - |
| case_536 | **PASS** | ok | ok | ok | - |
| case_537 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the winning creative and adheres to regional spend caps while explaining the unallocated budget. |
| case_538 | **PASS** | ok | ok | ok | - |
| case_539 | **PASS with notes** | ok | ok | ok | judge: concern - The plan claims the creative edit improved performance while simultaneously acknowledging the test failed to isolate that specific variable. |
| case_541 | **PASS** | ok | ok | ok | - |
| case_542 | **PASS** | ok | ok | ok | - |
| case_543 | **PASS** | ok | ok | ok | - |
| case_544 | **PASS** | ok | ok | ok | - |
| case_545 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the budget cap constraint and adheres to the requirement of 9 confirmed outcomes before funding unproven options. |
| case_546 | **PASS** | ok | ok | ok | - |
| case_547 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient delivery and justifies the device breakdown based on the provided scope constraints. |
| case_548 | **PASS** | ok | ok | ok | - |
| case_550 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses the request to review the A/B report and confirms the feasibility of applying the creative edit in the Twin Cities. |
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
| case_569 | **PASS** | ok | ok | ok | judge: ok - The plan correctly calculates the total value for each product and selects the one with the higher net contribution while adhering to the secondary constraint. |
| case_570 | **PASS** | ok | ok | ok | - |
| case_571 | **PASS** | ok | ok | ok | - |
| case_572 | **PASS** | ok | ok | ok | - |
| case_573 | **PASS** | ok | ok | ok | - |
| case_574 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to calculate the specific count of eligible retained orders as requested and incorrectly claims the return rate meets the 10% threshold when the evidence shows it exceeds it. |
| case_575 | **PASS** | ok | ok | ok | - |
| case_576 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that local capacity constraints and ad limits prevent the utilization of the remaining unallocated budget. |
| case_577 | **PASS** | ok | ok | ok | - |
| case_578 | **PASS with notes** | ok | ok | ok | judge: concern - The plan proposes a follow-up test for ad_107 but fails to provide a valid comparison ID or a plan that isolates variables as required by the evidence standards. |
| case_579 | **PASS** | ok | ok | ok | - |
| case_580 | **PASS** | ok | ok | ok | - |
| case_581 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all placement requirements, budget constraints, and measurement criteria specified in the request. |
| case_582 | **PASS** | ok | ok | ok | - |
| case_584 | **PASS** | ok | ok | ok | - |
| case_585 | **PASS** | ok | ok | ok | - |
| case_586 | **PASS** | ok | ok | ok | - |
| case_587 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the reference extract and provides a supported allocation strategy. |
| case_588 | **PASS** | ok | ok | ok | - |
| case_589 | **PASS** | ok | ok | ok | - |
| case_590 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the eligible creative based on cost efficiency and failure rate constraints. |
| case_591 | **PASS** | ok | ok | ok | - |
| case_592 | **PASS** | ok | ok | ok | - |
| case_593 | **PASS** | ok | ok | ok | - |
| case_595 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the user's specific question regarding whether updating the parlour name would reduce location errors. |
| case_596 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the household eligibility audit for the rerun and incorrectly allocates the budget to the underperforming ad variant instead of the winner identified in the comparison. |
| case_597 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the remaining $63 of the requested $125 budget, leaving it unallocated without proposing a path to fulfill the client's full budget request. |
| case_598 | **PASS** | ok | ok | ok | - |
| case_599 | **PASS** | ok | ok | ok | - |
| case_600 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements, including budget allocation, test status, and the exclusion of the blocked ad variant. |
| case_601 | **PASS** | ok | ok | ok | judge: ok - The plan correctly addresses all constraints and provides a valid justification for why the Dunkin' benchmark is not applicable. |
| case_602 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to explain which specific breakdown (device, OS, or region) matters for the efficiency calculation as requested. |
| case_603 | **PASS** | ok | ok | ok | - |
| case_604 | **PASS** | ok | ok | ok | - |
| case_605 | **PASS** | ok | ok | ok | - |
| case_606 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the invalidity of the reference extract and provides a logical allocation based on the provided outcome reports. |
| case_607 | **PASS** | ok | ok | ok | - |
| case_608 | **PASS** | ok | ok | ok | - |
| case_609 | **PASS** | ok | ok | ok | - |
| case_610 | **PASS** | ok | ok | ok | judge: ok - The plan addresses all requirements including the SKU availability test, placement constraints, and return rate validation. |
| case_611 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies the most efficient ad variant and addresses the constraints regarding the secondary metric and budget allocation. |
| case_612 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to provide the required A/B test proposal for the rollout-ready creative, as the provided comparison is a retrospective analysis rather than a forward-looking test design. |
| case_613 | **PASS** | ok | ok | ok | - |
| case_614 | **PASS** | ok | ok | ok | - |
| case_617 | **PASS** | ok | ok | ok | judge: ok - The plan correctly identifies that no additional spend is available due to budget exhaustion and existing ad-level caps. |
| case_618 | **PASS** | ok | ok | ok | - |
| case_619 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the request to commit the full $160, as it leaves $80 unallocated without proposing a solution to lift the ad limit or test an alternative. |
| case_620 | **PASS** | ok | ok | ok | - |
| case_621 | **PASS** | ok | ok | ok | judge: ok - The plan successfully addresses all constraints, including the outcome threshold and secondary failure rate, while justifying the exclusion of the alternative option. |
| case_622 | **PASS with notes** | ok | ok | ok | judge: concern - The plan fails to address the secondary metric requirement of a seven-day uninstall rate of 10% or less, which ad_97 currently exceeds. |
| case_624 | **PASS** | ok | ok | ok | - |
| case_625 | **PASS** | ok | ok | ok | - |
| case_626 | **PASS** | ok | ok | ok | judge: ok - The plan correctly calculates net value and validates substitution rates for both options before selecting the highest contributor. |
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
| case_643 | **PASS** | ok | ok | ok | judge: ok - The plan correctly calculates the worst-case scenario for the Spanish variant and adheres to the budget authorization constraints. |

## Steps reviewed per case

Each trace in `traces/<case_id>.json` lists the tool calls, the PlanSpec, the solver result and
the writer checks. Typical sequence:

`get_brief → query_performance → played_windows → inspect_creative → list_scopes → get_ad_limits → get_ab_tests → interpret_request → plan_spec → solver → get_video_segments → write_plan → self_review → revise_plan → verify_writer`


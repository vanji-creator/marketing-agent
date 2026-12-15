# Token usage report

Full run behind `output.csv`: 500 requests. Provider: Sarvam AI (Token Factory API).

Token counts come from the API response of every call. Cost uses Sarvam's published rupee prices, so the invoice may differ slightly. Output tokens include reasoning.

| Model | Calls | Input tokens | Cached input | Output tokens | Total tokens | Cost (INR) |
|---|---:|---:|---:|---:|---:|---:|
| deepseekv4.1-flash-1017 | 458 | 3,786,500 | 3,257,344 | 610,025 | 4,396,525 | 41.77 |
| glm5.3-flash | 3,147 | 18,657,935 | 13,231,872 | 1,139,947 | 19,797,882 | 157.63 |
| **Planning total** | 3,605 | 22,444,435 | 16,489,216 | 1,749,972 | 24,194,407 | 199.40 |

## Average per request

- Calls: 7.2
- Input tokens: 44,889
- Output tokens: 3,500
- Total tokens: 48,389
- Cost: INR 0.399

## What the calls were for

- first plans: 500 runs
- second opinions on creative cases: 68 runs
- checks of the explanation when both models fund the same ads: 56 runs
- decisions between two differing plans: 2 runs

## One-time creative reading

88 image and video files were read once with glm5.3-flash and reused by every case: 89 calls, 340,131 input tokens, 60,165 output tokens, INR 7.02. This is not in the table above.

## Replaced plans

All 500 cases were planned in one full run. 174 of them were then planned again with improved checks. The tables above count only the plans in `output.csv`. The plans they replaced used:

| Model | Calls | Input tokens | Cached input | Output tokens | Total tokens | Cost (INR) |
|---|---:|---:|---:|---:|---:|---:|
| deepseekv4.1-flash-1017 | 421 | 3,385,552 | 2,866,176 | 616,762 | 4,002,314 | 41.91 |
| glm5.3-flash | 1,152 | 6,956,388 | 4,944,384 | 494,892 | 7,451,280 | 61.79 |
| **Planning total with replaced plans** | 5,178 | 32,786,375 | 24,299,776 | 2,861,626 | 35,648,001 | 303.11 |

That is 71,296 tokens and INR 0.606 per request.

Replanned cases: case_41, case_44, case_47, case_48, case_52, case_59, case_61, case_64, case_71, case_75, case_77, case_78, case_80, case_82, case_83, case_85, case_86, case_89, case_93, case_100, case_101, case_109, case_112, case_119, case_123, case_126, case_127, case_128, case_131, case_132, case_134, case_143, case_145, case_150, case_157, case_158, case_161, case_162, case_165, case_166, case_170, case_171, case_172, case_176, case_184, case_188, case_190, case_192, case_196, case_205, case_210, case_216, case_219, case_222, case_224, case_228, case_229, case_235, case_237, case_241, case_242, case_244, case_245, case_249, case_250, case_251, case_257, case_260, case_264, case_267, case_268, case_276, case_281, case_282, case_283, case_285, case_291, case_293, case_300, case_302, case_303, case_305, case_313, case_317, case_318, case_319, case_320, case_326, case_331, case_337, case_343, case_346, case_347, case_355, case_359, case_364, case_371, case_376, case_377, case_379, case_383, case_386, case_388, case_391, case_393, case_394, case_397, case_399, case_402, case_406, case_407, case_409, case_411, case_412, case_424, case_427, case_432, case_435, case_437, case_438, case_449, case_451, case_452, case_454, case_455, case_456, case_457, case_470, case_471, case_474, case_479, case_482, case_486, case_494, case_495, case_500, case_501, case_503, case_513, case_515, case_516, case_518, case_523, case_525, case_528, case_531, case_532, case_536, case_539, case_541, case_561, case_568, case_569, case_571, case_572, case_578, case_579, case_581, case_588, case_595, case_599, case_610, case_612, case_613, case_618, case_626, case_628, case_631, case_638, case_639, case_640, case_641, case_642, case_643.

Prices used (INR per 1M tokens: input, cached input, output):

- deepseekv4.1-flash-1017: 14, 0.25, 55
- glm5.3-flash: 13.5, 2.5, 45

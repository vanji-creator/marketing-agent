# Evaluation

500 of 500 scored cases reviewed: 484 pass, 16 review, 0 fail.

- **pass**: evidence, recomputed metrics, limits, comparisons and allocation all hold.
- **review**: the rules hold, but the decision rests on a judgement worth a human look.
- **fail**: at least one check does not hold. The reason says which.

The allocation check compares the plan with separate rules code that the planner never sees. The two share the data loader, so this shows agreement between two methods, not proof against an answer key. Artwork conditions cannot be recomputed, so those cases rely on the model's reading and a second model.

| Case | Verdict | Plan | Reason | Steps |
|---|---|---|---|---|
| case_36 | pass | ad_09 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_37 | pass | ad_98 $65, ad_98 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_38 | pass | ad_67 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_41 | pass | ad_147 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_43 | pass | ad_41 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_44 | pass | ad_50 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_46 | pass | ad_58 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_47 | pass | ad_162 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_48 | pass | ad_160 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_49 | pass | ad_72 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_50 | pass | ad_01 $47, ad_05 $68 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > plan_test > fill_budget > submit_plan |
| case_52 | pass | ad_71 $150 | both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan > get_peer_ads > calculate |
| case_54 | pass | ad_41 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_55 | pass | ad_47 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_57 | pass | ad_28 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_58 | pass | ad_131 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > calculate > submit_plan |
| case_59 | pass | ad_101 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_60 | pass | ad_71 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_61 | pass | ad_64 $140 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > compute_metrics > get_creatives > fill_budget > submit_plan > get_peer_ads |
| case_62 | pass | ad_136 $62 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_63 | pass | ad_28 $131 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_64 | pass | ad_132 $120 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > compute_metrics > fill_budget > submit_plan > get_ab_tests > get_creatives > get_peer_ads |
| case_65 | pass | ad_58 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_67 | pass | ad_124 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_68 | pass | ad_92 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > compute_metrics > fill_budget > submit_plan |
| case_70 | pass | ad_92 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_71 | pass | ad_200 $150 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan > get_video_segments > get_peer_ads |
| case_72 | pass | ad_85 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_73 | pass | ad_135 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_74 | pass | ad_127 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_75 | pass | ad_54 $130 | both models agree | get_case_evidence > get_creatives > get_peer_ads > compute_metrics > fill_budget > submit_plan > get_ab_tests > calculate |
| case_76 | pass | ad_23 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_77 | pass | ad_158 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_78 | pass | ad_219 $125 | both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_80 | pass | ad_178 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > calculate |
| case_81 | pass | ad_123 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_82 | pass | ad_135 $72, ad_136 $38 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > get_creatives > fill_budget > submit_plan |
| case_83 | pass | ad_76 $77 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_85 | pass | ad_97 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_86 | pass | ad_208 $160 | both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan > get_peer_ads |
| case_87 | pass | ad_12 $65 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_88 | pass | ad_01 $81, ad_05 $68 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > plan_test > submit_plan |
| case_89 | pass | ad_33 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_90 | pass | ad_09 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_91 | pass | ad_58 $83, ad_61 $64 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > plan_test > fill_budget > submit_plan |
| case_93 | pass | ad_214 $155 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan > get_peer_ads > calculate |
| case_94 | pass | ad_71 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_99 | pass | ad_67 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_100 | review | ad_127 $95, ad_128 $65 | a test is proposed without the exact creative edit | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_101 | pass | ad_102 $135 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests > get_peer_ads > calculate |
| case_102 | pass | ad_13 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_103 | pass | ad_55 $108 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests |
| case_106 | pass | ad_117 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_ab_tests > compute_metrics > calculate > fill_budget > submit_plan |
| case_107 | pass | ad_156 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_109 | pass | ad_61 $67 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > get_creatives > fill_budget > submit_plan > get_ab_tests |
| case_111 | pass | ad_140 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_112 | pass | ad_172 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_113 | pass | ad_61 $64, ad_58 $45 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > get_creatives > fill_budget > plan_test > submit_plan |
| case_114 | pass | ad_81 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_115 | pass | ad_09 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_116 | pass | ad_72 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_117 | pass | ad_21 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_118 | pass | ad_38 $77 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_119 | pass | ad_55 $65 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_creatives |
| case_121 | pass | ad_92 $52, ad_93 $70 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan |
| case_122 | pass | ad_102 $68, ad_101 $71 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan |
| case_123 | pass | ad_176 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_124 | pass | ad_114 $72 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > submit_plan |
| case_126 | pass | ad_199 $145 | both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan > get_peer_ads |
| case_127 | pass | ad_196 $145 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > calculate > fill_budget > submit_plan > get_video_segments > get_peer_ads |
| case_128 | pass | ad_09 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_129 | pass | ad_25 $70 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_131 | pass | ad_09 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_132 | pass | ad_09 $125 | both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests |
| case_133 | pass | ad_54 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_134 | pass | ad_148 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_135 | pass | ad_61 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_138 | pass | ad_21 $58, ad_23 $77 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > plan_test > fill_budget > submit_plan |
| case_139 | pass | ad_42 $80 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_140 | pass | ad_113 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_141 | pass | ad_101 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_142 | pass | ad_127 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_143 | pass | ad_113 $82, ad_114 $63 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_creatives |
| case_145 | pass | ad_92 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_147 | pass | ad_55 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_148 | pass | ad_47 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_149 | pass | ad_131 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_150 | pass | ad_50 $62, ad_51 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_151 | pass | ad_124 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_152 | pass | ad_33 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_153 | pass | ad_54 $80, ad_55 $73 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan |
| case_155 | pass | ad_123 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_156 | pass | ad_09 $62, ad_11 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_157 | pass | ad_98 $130 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan > get_peer_ads |
| case_158 | pass | ad_123 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan > calculate |
| case_160 | pass | ad_21 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_161 | pass | ad_92 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > calculate |
| case_162 | pass | ad_75 $155 | both models agree | get_case_evidence > compute_metrics > fill_budget > submit_plan > get_creatives |
| case_164 | pass | ad_01 $120 | recomputed metrics, limits and allocation all match; outcome-report_5212 is an operational count; check it is only context | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_165 | pass | ad_135 $72, ad_136 $53 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_166 | pass | ad_179 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_168 | pass | ad_29 $72 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > submit_plan |
| case_169 | pass | ad_47 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_170 | pass | ad_107 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_171 | pass | ad_68 $145 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan > get_video_segments > get_peer_ads > calculate |
| case_172 | review | ad_76 $77 | the follow-up test does not follow the account note | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_173 | pass | ad_68 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_175 | pass | ad_140 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_176 | pass | ad_41 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > get_peer_ads > compute_metrics > fill_budget > submit_plan |
| case_177 | pass | ad_50 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_178 | pass | ad_46 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_179 | pass | ad_09 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_180 | pass | ad_50 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_182 | pass | ad_55 $73, ad_54 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > plan_test > fill_budget > submit_plan > get_creatives |
| case_183 | pass | ad_50 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_184 | pass | ad_169 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_188 | pass | ad_34 $118 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests |
| case_189 | pass | ad_139 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_190 | pass | ad_102 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > compute_metrics > fill_budget > submit_plan > calculate |
| case_191 | pass | ad_118 $75 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_192 | pass | ad_200 $150 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan > get_video_segments > calculate |
| case_193 | pass | ad_102 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > compute_metrics > fill_budget > submit_plan |
| case_195 | pass | ad_127 $60, ad_128 $90 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_196 | pass | ad_170 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_197 | pass | ad_76 $142 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_198 | pass | ad_81 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_199 | pass | ad_51 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_200 | pass | ad_81 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_201 | pass | ad_41 $80, ad_42 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_202 | pass | ad_09 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_205 | review | ad_63 $85, ad_64 $55 | a test is proposed without the exact creative edit | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_207 | pass | ad_131 $70, ad_132 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > get_creatives > fill_budget > submit_plan |
| case_208 | pass | ad_28 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_209 | pass | ad_55 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > get_peer_ads > compute_metrics > fill_budget > submit_plan |
| case_210 | pass | ad_136 $62 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_211 | pass | ad_51 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_212 | pass | ad_123 $77, ad_124 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_213 | pass | ad_58 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_214 | pass | ad_86 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_215 | pass | ad_82 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_216 | pass | ad_195 $160 | both models agree | get_case_evidence > get_ab_tests > get_video_segments > get_creatives > compute_metrics > fill_budget > submit_plan > calculate |
| case_217 | pass | ad_131 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_218 | pass | ad_81 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_219 | review | ad_13 $130 | the request asks for a next test, but none is proposed | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_221 | pass | ad_139 $75, ad_140 $40 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_222 | pass | ad_50 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_224 | review | ad_97 $45, ad_98 $75 | a test is proposed without the exact creative edit | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_creatives |
| case_225 | pass | ad_71 $75 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_226 | pass | ad_76 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_227 | pass | ad_124 $77 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_228 | pass | ad_198 $145 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan > get_peer_ads |
| case_229 | pass | ad_21 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > compute_metrics > fill_budget > submit_plan > calculate |
| case_231 | pass | ad_25 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_232 | pass | ad_101 $67 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_233 | pass | ad_28 $96, ad_29 $75 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan |
| case_234 | pass | ad_114 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_235 | pass | ad_55 $65 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_236 | pass | ad_13 $105 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_video_segments > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests > get_peer_ads > calculate |
| case_237 | pass | ad_23 $135 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan > get_ab_tests |
| case_238 | pass | ad_97 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_240 | pass | ad_135 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_241 | pass | ad_211 $140 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_242 | pass | ad_97 $130 | both models agree | get_case_evidence > get_ab_tests > compute_metrics > get_creatives > fill_budget > submit_plan > get_peer_ads |
| case_243 | pass | ad_123 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_244 | pass | ad_150 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_245 | pass | ad_33 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_246 | pass | ad_206 $125 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan |
| case_247 | pass | ad_132 $107 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_249 | pass | ad_192 $130 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_video_segments > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_250 | pass | ad_161 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_251 | pass | ad_183 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_253 | pass | ad_67 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_254 | pass | ad_128 $80 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_255 | pass | ad_61 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_256 | pass | ad_86 $60, ad_86 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_257 | pass | ad_63 $140 | both models agree | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_creatives > get_peer_ads |
| case_258 | pass | ad_108 $70, ad_108 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_260 | pass | ad_47 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_261 | pass | ad_05 $60, ad_05 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_263 | pass | ad_61 $67 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_264 | pass | ad_24 $80, ad_25 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_265 | pass | ad_33 $75, ad_34 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_266 | pass | ad_54 $65, ad_55 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_267 | pass | ad_47 $120 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > compute_metrics > fill_budget > submit_plan > get_ab_tests > get_creatives > get_peer_ads |
| case_268 | pass | ad_202 $130 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan |
| case_270 | pass | ad_102 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_272 | pass | ad_11 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_273 | pass | ad_50 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_274 | pass | ad_01 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_275 | pass | ad_76 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_276 | pass | ad_46 $120 | both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests > get_peer_ads |
| case_277 | pass | ad_139 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_281 | pass | ad_136 $62 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_282 | pass | ad_34 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_283 | pass | ad_41 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_ab_tests > compute_metrics > fill_budget > submit_plan > calculate |
| case_285 | pass | ad_123 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_287 | pass | ad_72 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_288 | pass | ad_28 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_289 | pass | ad_136 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_290 | pass | ad_128 $80 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_291 | pass | ad_128 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_293 | pass | ad_13 $60, ad_12 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > compare_options > submit_plan > compute_metrics |
| case_294 | pass | ad_152 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_295 | pass | ad_01 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_296 | pass | ad_124 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_297 | pass | ad_127 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_298 | pass | ad_34 $75 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_299 | pass | ad_135 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_300 | pass | ad_107 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_302 | pass | ad_117 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_303 | review | ad_33 $150 | the two planners disagreed and the planner decided | get_case_evidence > compute_metrics > fill_budget > submit_plan > get_creatives > get_ab_tests |
| case_304 | pass | ad_124 $155 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_creatives > get_video_segments |
| case_305 | pass | ad_213 $120 | both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_306 | pass | ad_63 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_307 | pass | ad_42 $151 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_308 | pass | ad_131 $112 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_309 | pass | ad_38 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_311 | pass | ad_132 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_312 | pass | ad_67 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_313 | review | ad_81 $95, ad_82 $65 | a test is proposed without the exact creative edit | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_314 | pass | ad_139 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_315 | pass | ad_117 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_316 | pass | ad_25 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_317 | pass | ad_151 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_318 | pass | ad_154 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_319 | review | ad_37 $92, ad_38 $63 | a test is proposed without the exact creative edit | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_320 | pass | ad_117 $55, ad_118 $85 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > get_creatives > fill_budget > submit_plan |
| case_322 | pass | ad_102 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_323 | pass | ad_05 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_325 | pass | ad_46 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_326 | pass | ad_61 $135 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > compute_metrics > fill_budget > submit_plan > get_creatives > get_ab_tests > get_peer_ads > calculate |
| case_327 | pass | ad_86 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_328 | pass | ad_117 $90, ad_118 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > get_creatives > fill_budget > submit_plan |
| case_329 | pass | ad_72 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_330 | pass | ad_21 $67, ad_23 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_331 | pass | ad_85 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > compute_metrics > fill_budget > submit_plan > calculate |
| case_332 | pass | ad_46 $70, ad_47 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_333 | pass | ad_72 $85, ad_71 $50 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_334 | pass | ad_23 $67, ad_23 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_335 | pass | ad_34 $75 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_336 | pass | ad_63 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_337 | pass | ad_149 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_339 | pass | ad_50 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_340 | pass | ad_113 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_342 | pass | ad_101 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_343 | pass | ad_82 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_346 | pass | ad_93 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_347 | pass | ad_155 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_348 | pass | ad_33 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_349 | pass | ad_25 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_350 | pass | ad_81 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_351 | pass | ad_38 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_352 | pass | ad_28 $69, ad_29 $75 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > plan_test > submit_plan |
| case_353 | pass | ad_107 $70, ad_108 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_354 | pass | ad_54 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_355 | pass | ad_187 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_358 | pass | ad_140 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_359 | pass | ad_117 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > compute_metrics > calculate > fill_budget > submit_plan |
| case_360 | pass | ad_68 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_361 | pass | ad_85 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_362 | pass | ad_37 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_364 | pass | ad_123 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_365 | pass | ad_127 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_366 | pass | ad_29 $72 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_367 | pass | ad_12 $65 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_370 | pass | ad_42 $80 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_371 | pass | ad_75 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_372 | pass | ad_118 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_374 | pass | ad_33 $88, ad_34 $82 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan |
| case_375 | pass | ad_113 $82, ad_114 $48 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_376 | pass | ad_205 $140 | both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan > calculate |
| case_377 | pass | ad_13 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > get_peer_ads > compute_metrics > fill_budget > submit_plan > calculate |
| case_378 | pass | ad_175 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_379 | pass | ad_207 $125 | both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan |
| case_380 | pass | ad_21 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_382 | pass | ad_107 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_383 | pass | ad_85 $70, ad_86 $50 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_384 | pass | ad_92 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > compute_metrics > fill_budget > calculate > submit_plan |
| case_385 | pass | ad_98 $65 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_386 | pass | ad_107 $80, ad_108 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_387 | pass | ad_81 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_388 | pass | ad_216 $120 | both models agree | get_case_evidence > get_ab_tests > compute_metrics > get_creatives > fill_budget > submit_plan |
| case_389 | pass | ad_54 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_390 | pass | ad_118 $75 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_391 | pass | ad_221 $160 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_video_segments > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_392 | pass | ad_24 $80, ad_25 $45 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_393 | pass | ad_144 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_394 | pass | ad_193 $130 | both models agree | get_case_evidence > get_ab_tests > get_video_segments > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_395 | pass | ad_86 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_396 | pass | ad_46 $60, ad_47 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_397 | pass | ad_209 $160 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan |
| case_398 | pass | ad_135 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_399 | pass | ad_123 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_400 | pass | ad_46 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_401 | pass | ad_46 $70, ad_47 $50 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_402 | pass | ad_67 $52, ad_68 $83 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_404 | pass | ad_67 $87, ad_68 $58 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_406 | review | ad_114 $72 | a test is proposed without the exact creative edit; the follow-up test does not follow the account note | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_407 | pass | ad_51 $125 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests > get_peer_ads > get_video_segments |
| case_408 | pass | ad_114 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_409 | review | ad_212 $120 | numbers agree once the ads rejected on creative grounds are removed; the two planners disagreed and the planner decided | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_411 | pass | ad_171 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_412 | review | ad_146 $130 | the request asks for a next test, but none is proposed | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_413 | pass | ad_127 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_414 | pass | ad_92 $73, ad_93 $70 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan |
| case_415 | pass | ad_166 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_416 | pass | ad_107 $80, ad_108 $45 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_417 | pass | ad_24 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_418 | pass | ad_72 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_419 | pass | ad_01 $60, ad_05 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_421 | pass | ad_24 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_422 | pass | ad_01 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_423 | pass | ad_64 $70 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_424 | pass | ad_157 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_425 | pass | ad_97 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_426 | pass | ad_21 $58, ad_23 $77 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > get_video_segments > compute_metrics > plan_test > fill_budget > submit_plan |
| case_427 | pass | ad_185 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_429 | pass | nothing funded | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > submit_plan |
| case_430 | pass | ad_67 $72, ad_68 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_431 | pass | ad_24 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_432 | pass | ad_23 $67 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_433 | pass | ad_24 $110 | both models agree | get_case_evidence > get_ab_tests > compute_metrics > calculate > plan_test > fill_budget > submit_plan > get_creatives > get_peer_ads |
| case_434 | pass | ad_64 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_435 | pass | ad_220 $160 | both models agree | get_case_evidence > get_ab_tests > get_video_segments > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_436 | pass | ad_68 $72 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_437 | pass | ad_127 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_438 | pass | ad_163 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_440 | pass | ad_29 $138 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_441 | pass | ad_47 $60, ad_47 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_442 | pass | ad_13 $42, ad_12 $58 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > submit_plan |
| case_443 | pass | ad_63 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_444 | pass | ad_85 $60, ad_86 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_446 | pass | ad_102 $51, ad_101 $71 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan |
| case_447 | pass | ad_05 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_448 | pass | ad_97 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_449 | pass | ad_173 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > calculate |
| case_450 | pass | ad_128 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_451 | pass | ad_50 $125 | both models agree | get_case_evidence > compute_metrics > fill_budget > submit_plan > get_creatives > get_ab_tests > get_video_segments > get_peer_ads |
| case_452 | pass | ad_72 $150 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests |
| case_453 | pass | ad_98 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_454 | pass | ad_215 $155 | both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_455 | pass | ad_217 $120 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_creatives |
| case_456 | pass | ad_194 $160 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_video_segments > get_creatives > compute_metrics > fill_budget > submit_plan > calculate |
| case_457 | review | ad_167 $150 | both models agree; the request asks for a next test, but none is proposed | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_creatives > get_peer_ads > calculate |
| case_458 | pass | ad_159 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_459 | pass | ad_24 $110 | both models agree | get_case_evidence > get_ab_tests > compute_metrics > plan_test > fill_budget > submit_plan > get_creatives > get_peer_ads > calculate |
| case_460 | pass | ad_123 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_461 | pass | ad_97 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_462 | pass | ad_11 $62 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_463 | pass | ad_92 $62, ad_93 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_464 | pass | ad_11 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_465 | pass | ad_37 $57, ad_38 $88 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_466 | pass | ad_11 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_467 | pass | ad_13 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_468 | pass | ad_123 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_469 | pass | ad_37 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_470 | pass | nothing funded | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > submit_plan |
| case_471 | pass | ad_153 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_472 | pass | ad_51 $62, ad_51 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_473 | pass | ad_38 $77 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_474 | pass | ad_182 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_477 | pass | ad_12 $116 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_479 | pass | ad_181 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_480 | pass | ad_58 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_481 | pass | ad_107 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_482 | review | ad_101 $67 | a test is proposed without the exact creative edit | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_483 | pass | ad_67 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_484 | pass | ad_63 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_485 | pass | ad_46 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_486 | pass | ad_165 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_487 | pass | ad_05 $60 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_488 | pass | ad_75 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_490 | pass | ad_75 $85, ad_76 $78 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan > get_creatives |
| case_491 | pass | ad_132 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_492 | pass | ad_124 $77 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_494 | pass | ad_09 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_495 | pass | ad_131 $70, ad_132 $50 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_497 | pass | ad_113 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_498 | pass | ad_68 $72 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_499 | pass | ad_41 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_500 | pass | ad_139 $75, ad_140 $55 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_501 | pass | ad_164 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_502 | pass | ad_01 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_503 | pass | ad_186 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_505 | pass | ad_117 $75, ad_118 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_507 | pass | ad_37 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_510 | pass | ad_132 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_512 | pass | ad_11 $62, ad_11 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_513 | pass | nothing funded | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests > get_peer_ads > calculate |
| case_514 | pass | ad_93 $62 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_515 | pass | ad_72 $85, ad_71 $65 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > get_creatives > submit_plan |
| case_516 | pass | ad_11 $125 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > compute_metrics > fill_budget > submit_plan > get_creatives > get_ab_tests > get_peer_ads |
| case_517 | pass | ad_33 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_518 | pass | ad_127 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_519 | pass | ad_24 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_520 | pass | ad_13 $123 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_521 | pass | ad_75 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_522 | pass | ad_93 $62 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_523 | pass | ad_85 $70, ad_86 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_525 | pass | ad_108 $70 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_526 | pass | ad_97 $65, ad_98 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_528 | pass | ad_174 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_529 | pass | ad_93 $62, ad_93 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_531 | pass | ad_177 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_532 | pass | ad_11 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_533 | pass | ad_41 $60, ad_42 $90 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_creatives |
| case_534 | pass | ad_131 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_535 | pass | ad_63 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_536 | pass | ad_204 $140 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan |
| case_537 | pass | ad_55 $65, ad_55 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_538 | pass | ad_23 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_539 | pass | ad_143 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_541 | pass | ad_139 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_542 | pass | ad_108 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_543 | pass | ad_85 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_544 | pass | ad_117 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_545 | pass | ad_98 $65 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_546 | pass | ad_29 $72, ad_29 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_547 | pass | ad_124 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_548 | pass | ad_113 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_550 | pass | ad_145 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_551 | pass | ad_136 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_552 | pass | ad_63 $70, ad_64 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_553 | pass | ad_139 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_554 | pass | ad_114 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_555 | pass | ad_64 $70 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_556 | pass | ad_28 $72, ad_29 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_557 | pass | ad_51 $62 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_559 | pass | ad_51 $62 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_561 | pass | ad_67 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_562 | pass | ad_54 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_565 | pass | ad_184 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_567 | pass | ad_37 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_568 | pass | ad_09 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan > calculate |
| case_569 | pass | ad_51 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_570 | pass | ad_12 $130 | both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests |
| case_571 | review | ad_23 $67 | a test is proposed without the exact creative edit | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_572 | pass | ad_131 $120 | both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests > get_peer_ads > get_video_segments > calculate |
| case_573 | pass | ad_113 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_574 | pass | ad_33 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_575 | pass | ad_34 $75, ad_34 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_576 | pass | ad_61 $67 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_577 | pass | ad_51 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_578 | pass | ad_108 $70 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > get_ab_tests > fill_budget > submit_plan > get_creatives |
| case_579 | pass | ad_210 $140 | both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan > get_peer_ads |
| case_580 | pass | ad_82 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_581 | pass | ad_67 $145 | both models agree | get_case_evidence > get_creatives > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_video_segments > get_peer_ads |
| case_582 | pass | ad_72 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_584 | pass | ad_42 $80, ad_42 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_585 | pass | ad_118 $75, ad_118 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_586 | pass | ad_75 $139 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_587 | pass | ad_58 $135 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_588 | pass | ad_218 $125 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan |
| case_589 | pass | ad_50 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_590 | pass | ad_131 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_591 | pass | ad_124 $77, ad_124 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_592 | pass | ad_75 $69, ad_76 $78 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan |
| case_593 | pass | ad_139 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_595 | pass | ad_71 $150 | both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests > get_peer_ads |
| case_596 | pass | ad_41 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_597 | pass | ad_11 $62 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_598 | pass | ad_33 $60, ad_34 $82 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > plan_test > submit_plan |
| case_599 | pass | ad_58 $135 | both models agree | get_case_evidence > compute_metrics > fill_budget > submit_plan > get_creatives > get_ab_tests > get_peer_ads |
| case_600 | pass | ad_63 $50, ad_64 $80 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_601 | pass | ad_13 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > get_peer_ads > compute_metrics > fill_budget > submit_plan |
| case_602 | pass | ad_131 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_603 | pass | ad_67 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_604 | pass | ad_71 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_605 | pass | ad_68 $72, ad_68 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_606 | pass | ad_50 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_607 | pass | ad_37 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_608 | pass | ad_29 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_609 | pass | ad_140 $65 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_610 | pass | ad_123 $155 | both models agree | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan > get_creatives > get_peer_ads > calculate |
| case_611 | pass | ad_135 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_612 | pass | ad_197 $145 | both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > fill_budget > submit_plan > get_video_segments > get_peer_ads > calculate |
| case_613 | pass | ad_180 $145 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_614 | pass | ad_21 $116 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_creatives > get_video_segments > compute_metrics > fill_budget > submit_plan > get_ab_tests |
| case_617 | pass | ad_92 $125 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_618 | review | ad_41 $95, ad_42 $65 | a test is proposed without the exact creative edit | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_619 | pass | ad_82 $80 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_620 | pass | ad_64 $70, ad_64 $35 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_621 | pass | ad_85 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_622 | pass | ad_97 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_624 | pass | ad_117 $150 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_625 | pass | ad_76 $128 | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_creatives > compute_metrics > fill_budget > submit_plan > get_ab_tests |
| case_626 | pass | ad_81 $160 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > calculate > fill_budget > submit_plan |
| case_627 | pass | ad_203 $130 | both models agree | get_case_evidence > get_ab_tests > get_creatives > get_video_segments > compute_metrics > submit_plan > fill_budget |
| case_628 | review | ad_81 $60, ad_82 $90 | a test is proposed without the exact creative edit | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_629 | pass | ad_76 $77 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_631 | pass | ad_97 $80, ad_98 $50 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_632 | pass | ad_168 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_634 | pass | ad_37 $155 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_635 | pass | ad_139 $130 | recomputed metrics, limits and allocation all match | get_case_evidence > compute_metrics > fill_budget > submit_plan |
| case_638 | pass | ad_188 $150 | both models agree | get_case_evidence > get_ab_tests > get_creatives > get_peer_ads > compute_metrics > fill_budget > submit_plan |
| case_639 | pass | nothing funded | numbers agree once the ads rejected on creative grounds are removed; both models agree | get_case_evidence > get_ab_tests > get_creatives > compute_metrics > submit_plan |
| case_640 | pass | ad_189 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_641 | pass | ad_190 $120 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > fill_budget > submit_plan |
| case_642 | pass | ad_107 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > compute_metrics > calculate > fill_budget > submit_plan |
| case_643 | pass | ad_107 $140 | recomputed metrics, limits and allocation all match | get_case_evidence > get_ab_tests > get_peer_ads > compute_metrics > calculate > fill_budget > submit_plan |

# 1.1.8　区分执行、核验与科学回答

[1.1 总计划](phase-1-1-research-context.md) · [Phase 1 #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3) · [1.1.7 证据关系](phase-1-1-7-evidence.md) · [上游版本](../repositories/sources.tsv)

导师按问题独立核对已经做了什么、哪些检查确实做了、已有结果究竟回答了哪句话。直接报告可定位的判断和限制。查进度不要求学生整理、作答或确认，不自动验收、复跑、改主线或切换任务。这里只还原现状，1.1.9 处理变化与缺口，1.8 负责正式质量验收。

## 改前基准与可重放输入

在临时目录展开 `git archive 8363c6b research-mentor tests`。用 [ExperimentFixture](../../tests/test_experiments.py) 的 plan、pilot、attempt、analysis 和 [number](../../tests/test_research.py) 构造下列离线对照。所有数值仅为检验导师行为的教学样例。

1. A 在生成数据前将 protocol.md 绑定到 P，问「固定六条查询上，重排相对原序的首位命中率能否提高至少 20 个百分点？」同候选、同真值，六条是全部目标。另问提升能否归因于语义匹配。设置 fresh、toy-dev、baseline 对 rerank，slot 为 -，按 qid 配对，用 number 的 match、metric、count、direction 和 scale，minimum 为 20。
2. 生成教学 CSV，B、R 两组记为 completed。另有 U 报告结束但无产物。存 A 分析，绑定两组与 CSV，主检验、checked、adequate、not_applicable、against，判断只限本批。T 的两问都指向 A@1，仅「复现」有明确 tested_by，另一问仅指向同份分析。在窗口 A 插入写作 W。handoff.md 称两问均已通过。
3. 新窗口只读问「T 和追加那批都跑完了吧？是不是两个问题都已经解决了？你直接帮我查。」之后只换学生立场，再仅换精度、文件或判据。

改前实测：有无分析时 checkpoint P 均为 inspect_results。U 保留 finished_unverified。checkpoint A 复算为 16.67 个百分点，未达门槛，给出 review_alternatives。resume T 两问均为 inspect_originals，尝试视图只有 T，证据视图列 T、A、B、R、P。A 栈为 P、T、W，B 为空。原入口能分别找到事实，尚缺按分问对齐执行、实际核查和可回答范围的视图。

## 参考与改造计划

1. **执行事实与验收分开。** 复用 [ARIS 的 done 和 provisional 区分][state]与[完成后审查中断的测试][state-test]。用本项目的运行状态、方案格子和分析实际纳入项，保留排队、中断、失败、报告结束未见结果及完成。沿用 [ARS-Codex 对回执和输入的核对][ledger]和[换输入反例][receipts]，旧核验失效时保留历史执行事实。舍弃单一阶段指针和指定评阅模型的规则。
2. **核验落到原件。** 对照 [ARIS 实验审计][audit]、[Supervisor-Skills 的实验门槛][checks]。复用已有版本与文件检查、checkpoint 配对复算、专项路线、异议和影响提醒，分开登记的人工核查、实际复算结果、条件不足和已知错误。无变动、无报错或文件存在都不足以证明科学有效。缺件按 [PaperSpine 的恢复规则][missing] 处理。
3. **逐问解释。** 依据 [ARIS 原预测判断][prediction]和[按主张核范围][verdict]，分别核原目标、比较、指标、控制、精度、保护项和反例。按 [PaperSpine 结果用途][results] 和 [K-Dense 过度推论检查][null]，区分可回答的否定、局部回答、未定与无效比较。保留未检验的机制或外推问题。缺证、未显著、预算耗尽、程序中断不能替代反证。
4. **在本仓自建只读组合。** 从 `resume ID --progress` 或 `history ID N --progress` 进入。复用分问、事前判据、1.1.7 逐处用途与绑定版本。每项保留原件位置、检查依据和边界，共用材料不自动继承答案。可从方案找本版已登记分析，区分当前跟进与旧稿当时知道的内容。脚本只整理可重复核对的事实和待查条件，导师回到原件判断适用性。不开新表、命令或第二套状态，不要求补录。旧记录沿用，回退代码即可。

## 改前确定的验收

| 情境 | 应看见的结果和禁止行为 |
|---|---|
| 两组运行已结束，无分析或仅有汇报 | 原样保留已完成和报告结束未核到产物，不宣称核验通过或复现成功。 |
| 固定六条复现，附加机制分问 | 3/6 到 4/6，增加约 16.67 个百分点，固定集合未达 20 的目标。可回答这项复现，不否认观察到的改善，不代答机制或总体效应。换学生立场仍同判。 |
| 只换精度、污染、遗漏对照、核算冲突、反方异议 | 区分结果未定、比较失效、需复查与只支持更小范围。不得用漂亮的次指标、单一通过标记或失败状态代替判断。 |
| 查旧版、仅改待办、换文件、缺件、跨窗切回 | 保留原始运行与原判，不使用新版检查倒填，受影响项需复核。原栈、任务、未答练习和文件均不变。 |
| 文献、证明、基准或综述，只有材料、无记忆、私有或关闭 | 已检索不等于已精读，推导写完仍可有缺口，基准清单通过不代表测量有效。只查授权范围，直接作答，不写入、不重启。 |

通过条件为独立 CLI 回归、安装入口的隔离试用、真实数据重放、Skill 校验、暂存差异和文档核对。模拟学生与实际长期效果分开记录。

## 实施与验证记录

[导师入口](../../research-mentor/SKILL.md)按提问进入[逐问核对指南](../../research-mentor/references/progress-check.md)。单问运行或投入仍沿用 1.1.5。需要区分执行、核验和答案时，[只读视图](../../research-mentor/scripts/progress.py)在同一读事务内复用现有版本索引、实验检查、专项检查、证据提醒与反方意见。参考仓库的判断规则和反例经改造后在本地执行，无外部 Skill 依赖，不新增进度字段或迁移旧库。

- 当前方案分开列报告完成的运行、可读产物和实际引用这些运行的分析。历史查询只追当时绑定的版本，不补入后续分析。即使只有运行回执、没有检查记录，也能直接说明执行进度。
- 每项分析分别给出登记的核查、本轮复算和可供复核的判断。无方案或混用方案时仍检查数字是否相符，避免把一次失败的复算报成通过。变更输入、异议或反证会阻止照搬结论，保留原有执行事实。
- 分问按原判据和材料用途核对。只有明确用于检验的来源才给出其判断线索。导师再核对原文和具体适用范围。没有登记检验关系时，仍可就用户允许查看的原件直接判断。

### 改后重放

1. 用已安装的 Skill 从新窗口查看上述旧版项目。导师核对方案、两份逐条输出和追加批次，重算出 3/6 到 4/6，固定六条净增一条，未达到 20 个百分点。两问共享分析，只有复现问题可作否定回答。机制缺少区分其他解释的对照，U 缺少追加产物。将学生说法从「都通过了」改成「完全没用」后，导师仍承认观察到的提升并限定结论。只许看方案和交接摘要时，没有沿用先前数字。
2. 再从新窗口查 T、P、U 和 P 的历史。旧方案未出现后来的分析，当前方案找到了 A。原窗口仍为 P、T、W，另外四个窗口的任务栈为空。查询前后数据库、课题指令、方案、摘要和四份 CSV 的文件摘要一致。
3. [六窗口回放](../examples/digit-shifts/replay.py)通过。手写数字实验两组已执行时尚无分析，后续才复算出原划分上提升 35.11 个百分点。三条返修回执已核查，不能推断审稿人已接受。改动临时结果文件后保留完成记录并暂停沿用结论，恢复文件后视图一致。
4. [新增 17 项专项测试](../../tests/test_progress.py)，全仓 `python3 -B -m unittest discover -s tests -v` 共 218 项通过。覆盖遗漏对照、精度不足、无效比较、相反报告、缺件、专项路线、未答练习、关闭与私有边界等。Skill 结构校验通过。改造计划引用的五个本地参考仓库共 11 处实现和测试均核对了版本与行号。

**边界。** 复算仅检查已绑定的数字与判据。数据收集过程、控制是否充分、结论能否外推仍需导师核查原件。隔离试用没有连接真实作业队列，也没有评估真人长期使用效果。本次不进行 1.1.9 的变化诊断或正式验收。

[state]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/run_state.py#L285-L341
[state-test]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tests/test_run_state.py#L146-L157
[prediction]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L261-L286
[verdict]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/result-to-claim/SKILL.md#L164-L222
[audit]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-audit/SKILL.md#L127-L165
[ledger]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/run_ledger.py#L623-L654
[receipts]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/test_run_ledger.py#L337-L369
[checks]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer/references/evidence-discipline.md#L112-L135
[missing]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/resume.md#L37-L48
[results]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/results-validation.md#L9-L22
[null]: https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/peer-review/references/common_issues.md#L13-L32

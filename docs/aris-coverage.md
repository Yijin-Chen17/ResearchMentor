# ResearchMentor 对照 ARIS 后还缺什么

**历史对标记录。** 以下缺口和优先级对应当时的版本。后续开发以[当前路线图](architecture/08-roadmap.md)为准，具体方法由项目[自行构建和验证](architecture/06-methods.md)。

**最值得补的是三次判断。** 新论文出现后，原创新点是否还成立？实验跑完后，原来的预测得到了什么回答？写进论文的每一个关键数字，换个窗口还能从原数据算出来吗？这三处会直接改变学生下一步花时间做什么。

本次检查 ResearchMentor `0253bd5` 的 [Skill 入口](../research-mentor/SKILL.md)、[22 类卡片](../research-mentor/scripts/cards.py)、指导文件和 CLI。按[本地版本清单](repositories/sources.tsv)逐项归类 [ARIS 的 88 个一级技能](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills)，深入核对关键流程、共享规则、模板和部分脚本，并参考另外五个项目。附录按入口归类，包含平台适配与废弃别名。数量不能换算成能力覆盖率。上游依据是固定版本的设计和源码，未运行上游自动化服务。

[上次对标](reference-depth-audit.md)关注每个环节怎么教。这次看学生换了任务、增加材料或改了目标后，哪些判断容易丢失。下文的改进和验收场景均为建议，尚未改变 Skill 行为。

## 一、三个可以复现的边界

在临时课题调用真实 CLI，用 A 窗口写入，B 窗口检查。数据和论文均为构造样例。这里测试脚本的检查范围，不能据此推断模型每次都答错。

| 试验 | 实际观察 | 对学生的影响与建议 |
|---|---|---|
| 跨领域迁移，回目标领域查重 | `transfer.backsearch=?` 时有 `missing_return`。改为绑定一张查询结果写着“仅计划，尚未执行”的 survey 卡，`audit T` 的 findings 为空。 | [操作指引](../research-mentor/references/cards.md)要求未查填问号，但[脚本](../research-mentor/scripts/audit.py)无法从绑定关系确认执行情况。保存计划、已执行、失败、部分完成状态。已执行且零命中应保留范围，不能和未执行混同。 |
| 选题后又读到高度相似的论文 | 两个贡献与旧文献均有差异，`assess V` 返回继续。新增疑似覆盖两项贡献的精读卡后仍为继续。更新 overlap 并逐项标为相同后，V 才进入复核，旧建议被隐藏。 | [现有版本依赖](../research-mentor/references/handoffs.md)能追踪已绑定来源的变化。新论文尚无依赖，建议提示“疑似影响这两项贡献”，由人核正文、条件和版本。防止相似题名直接否决 Idea。 |
| 主张已绑定原始文件，数字却写错 | 两组真实命中为 3/6 和 4/6。贡献卡写成 3/6 和 5/6，提升 33.33 个百分点。`audit C` 没有提示。显式运行 `compare --expect-change 33.33` 算得 16.67，返回 `matches=false`。 | [配对复算](../research-mentor/references/experiment-analysis.md)能抓住错误。缺的是记录“这句话用哪两组数据、哪一列、什么单位和聚合方式”，让下次审稿也能重算。 |

这些检查分别回答“有无链接”“已知依赖是否改变”“指定差值对不对”。**没有告警不能当作查新完成、数据正确或论文可投的证明。**

## 二、优先补的三条流程

### 1. 从多个候选到一项可推翻的研究承诺

ARIS 用[研究简报](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/RESEARCH_BRIEF_TEMPLATE_CN.md)保留背景与失败经验，用[候选池](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/IDEA_CANDIDATES_TEMPLATE_CN.md)记录暂未选择的路线，用[当前方案](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/RESEARCH_CONTRACT_TEMPLATE.md)压缩恢复上下文。[方案打磨](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md)每轮重读原问题，限制新加组件。[主流程](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md)在跑完实验后回到主预测，允许补证或转向。

ResearchMentor 的[构思](../research-mentor/references/ideation.md)、[价值判断](../research-mentor/references/value.md)和[方向取舍](../research-mentor/references/direction.md)已经要求竞争解释、同预算比较、停止和重启条件。学生目前需要从多个记录还原当时押注的判断。

- 选题时把当前主问题、最强简单替代、主预测、拒绝条件、已看数据、剩余预算和备选路线放在同一页。每条回指原版本，沿用现有卡片。只有研究者确认的选择才显示为决定。
- 实施前先解释**为什么这个机制会解决这个问题**，再给最小实现。为新增组件写一项删掉它会改变的可观察结果。答不出来就先做简化版。候选共用一笔预算，保留落选原因和重启条件。
- 中途改目标时记录改动时间、理由和当时已见证据。允许分支独立推进。新窗口优先恢复学生刚才在改的段落或实验，同时提示它服务的那条预测。
- 验收时让 A 先定“提高准确率”，B 看结果后改问“相同精度下是否更便宜”。A 回来能看到原预测未满足、效率尚未测量，两个问题各有下一步。旧结果仍可供探索。

### 2. 让新证据能重新打开旧判断

[ARIS 研究知识库](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-wiki/SKILL.md)区分支持、反驳、取代和推翻。[ARS 文献跟踪](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/deep-research/references/literature_monitoring_strategies.md)提供持续补搜思路。本项目已有[分路检索](../research-mentor/references/transfer.md)、[原文对照](../research-mentor/references/overlap.md)、[逐项价值决定](../research-mentor/scripts/discovery.py)及版本追溯。下一步应补两种触发方式。

1. **主动补搜**。选定主张、准备大额实验、投稿或转投前，恢复上次真正执行的检索式、日期、来源和覆盖缺口。增量搜新文献，也用跨域发现的异名补搜旧工作。权限或网络不足就留下未查范围。
2. **被动复核**。录入新论文、替换正式版或出现负结果时，按任务、操作、条件和可区分预测列最可能受影响的主张。展示原文位置与匹配原因。确认冲突后才更新对照并沿依赖追到图、摘要、返修信。只读核查不改变窗口位置。

验收要同时覆盖未执行、执行失败、有效零命中，以及“同名异法”和“异名同法”。只因标题相似就让整个课题失效，也算失败。

### 3. 从一次运行追到稿件中的一句话

[ARIS 数值预查脚本](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/evidence_check.py)先核路径和原始值是否存在，再由[主张审查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-claim-audit/SKILL.md)判断数字是否真能支持句子。原始文件中未必直接出现计算后的差值，所以本项目可进一步复用已有复算能力。

| 依次问学生什么 | 建议记录与动作 | 不满足时怎么办 |
|---|---|---|
| 计划比较的组都在吗？ | 按方法、数据切分、配置、种子逐格对账，核实际代码路径、退出状态、计分程序和产物。 | 缺一组就列缺口。失败组留在尝试清单内，不能悄悄只报成功组。 |
| 主预测经受了公平测试吗？ | 恢复事前判据，检查数据是否曾被用于选方法、调阈值或决定停点。将主指标、保护条件和探索发现分开。 | 测量失真先修测量。证据精度不足就暂缓，指出哪一个比较能改变决定。充分反证才考虑转向。 |
| 数字从哪里来？ | 对关键数字绑定输入版本、行筛选、配对单位、分母、聚合、尺度及显示精度。先支持现有 CSV 工具。 | 对不上就标出稿件位置及重算值。未支持的统计量、缺文件和缺计算规则要显示待人工复核。 |
| 这句话有没有说过头？ | 从摘要、正文、表格、图注和回复信反查同一结果，另核比较对象、外推范围、因果措辞和引文原义。 | 数字相符但对照不公平，仍须收缩表述。区分未核、核过不符和已核的范围。 |

验收可复用上面的 3/6 样例，再加一个数字完全相同却属于另一子组的反例。前者考计算，后者考证据归属。对于预先设计的复现研究，可靠的负结果也能完整回答原问题。

## 三、其余缺口按学生任务排序

“加强”表示已有指导，缺少连续操作或可检查的交付。“专项”表示未找到完整的专门流程。优先级按个人导师的常见风险安排，遇到对口课题应直接启用相应专项。

| 优先级与任务 | 参考项目提供的思路 | 本项目建议补到什么程度 |
|---|---|---|
| 高 · 加强，实验实现与恢复 | ARIS [实现桥接](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-bridge/SKILL.md)、[恢复状态](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/run_state.py)和[实验完整性](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/shared-references/experiment-integrity.md) | [现有实施](../research-mentor/references/experiment-run.md)已有一条样本走通、断点和产物检查。补“主张对应哪段代码、哪个开关、哪项可观测变化”。先做小样本预期和反向测试，批量任务中断后只补缺失配置，区分进程结束、结果齐备和验收通过。 |
| 高 · 加强，独立质疑 | ARIS [独立评阅](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/shared-references/reviewer-independence.md)、[最强拒稿理由与裁决](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/kill-argument/SKILL.md) | [现有审稿](../research-mentor/references/review.md)已分读稿和内部核查。再为开题、扩实验前和定稿前各找一项足以改变决定的异议，保存反方原话、原件、裁决与未解条件。只在具备独立上下文和授权时标独立评阅。单会话标自查，无新证据时停止循环。 |
| 高 · 加强，样本量和探索边界 | [K-Dense 功效分析](https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/statistical-power/SKILL.md)、[ARS 预注册指南](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/deep-research/references/preregistration_guide.md) | [已有设计](../research-mentor/references/experiment-design.md)提出精度、查看次数和停止条件。再示范从最小有意义差异、独立单位和先导波动估算所需样本，复杂设计给模拟或敏感性分析。保留方案变更和数据查看记录。内部计划不能宣称已正式预注册。 |
| 高 · 加强，学会独立判断 | [Ducktor 单步讲解](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-why/SKILL.md)、[从基础练习到独立课题](https://github.com/pengsida/learning_research/blob/1ee561e5019fcc7d102b9a647591372871e40204/getting_started_in_research.md) | [已有个性化带教](../research-mentor/references/coaching.md)能记错因和提示程度。增加跨材料检验。学生刚在图像任务识别重复测量，下次换成同一用户的多条查询，看他能否独立找到分析单位。只在学生希望练习时安排，导师代做不计掌握。 |
| 中 · 专项，理论研究 | ARIS [公式推导](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/formula-derivation/SKILL.md)、[证明接续](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/proof-orchestrator/SKILL.md)和[证明核查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/proof-checker/SKILL.md) | 从解释论文公式扩到自己提出命题。明确量词、符号、假设和边界，先找小反例，再分解引理与未证步骤。换窗口能恢复卡住的那一步。假设改变后标出受影响的结论。形式化工具按需。 |
| 中 · 专项，数据集、基准或系统论文 | Supervisor [基准设计](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/benchmark-paper-template/SKILL.md)及[构建过程](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/benchmark-paper-template/references/construction-pipeline.md)，ARIS [系统论文](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/writing-systems-papers/SKILL.md) | 基准研究先证明旧评测漏掉了什么，再定采样、标注、争议仲裁、污染检测和难度分层，检查排序是否稳定。系统研究从真实负载和瓶颈出发，配对测吞吐、尾延迟和成本，换硬件时限制比较。 |
| 中 · 专项，系统综述 | [ARS 筛选工作流](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/sr-screener/WORKFLOW.md) | [已有调研](../research-mentor/references/survey.md)覆盖检索、版本去重和纳排。再补协议试筛、分批恢复、独立意见与分歧裁决、排除原因计数、偏倚和证据综合。验收时每条记录都有去向，同一研究多个报告能归并。日常查新无需走完整套。 |
| 中 · 加强，投稿交付与复现 | ARIS [成稿编译](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-compile/SKILL.md)、[引文交叉核查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/citation-crosscheck/SKILL.md)，ARS [复现协议](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/experiment-agent/references/reproducibility_protocol.md)与[伦理清单](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/deep-research/references/ethics_checklist.md) | 在[章节写作](../research-mentor/references/writing.md)后增加整包核查。按当期投稿要求核匿名、正文与补充材料、引用身份与语义、数据权限与披露。干净目录重放一张主表，区分确定性、随机性和环境依赖。未重跑的标明原因。 |
| 中 · 专项，拒稿后转投 | ARIS [转投流程](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/resubmit-pipeline/SKILL.md)明确限定于文字调整 | [已有返修](../research-mentor/references/revision.md)提到重投。再分流为匹配问题、表述误解、证据缺口。保留旧稿快照，前两者对照目标读者重排和压页，第三类回实验。删节前后核主张、限制和匿名信息。 |
| 按需 · 专项，录用后与其他产出 | ARIS [会议报告](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-talk/SKILL.md)、[海报](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-poster-html/SKILL.md)、[申请书](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/grant-proposal/SKILL.md) | [组会](../research-mentor/references/meeting.md)已有讲稿、限时演练和答疑。另补终稿、公开版材料、海报、正式报告和会后反馈。基金、专利可独立扩展。 |

## 四、用已有课题验收一次完整切换

沿用[手写数字选样案例](idea-discovery.md)。下列数字来自既有探索实验，场景为拟议验收，未重新跑训练。

1. **窗口 A 选题**。只能多存 256 个增强副本。最远优先相对均匀随机平均高约 2.67 个百分点。导师先问这种优势是否只来自方向配额差异，记录已经看过的测试划分。
2. **窗口 B 补对照**。匹配方向配额后优势约 1.54 个百分点。20 次匹配随机选样里有 3 次达到或超过贪心结果。保留两组不同对照和 450 张底图的分母，不能把 1,800 个视图当成独立样本。
3. **窗口 C 写摘要时插入查新**。若新论文疑似用了同样的选样规则，先核原文。即使规则首创需撤回，对照结果仍可作为特定条件下的观察。恢复到摘要原句，明确比较对象和探索范围。
4. **窗口 A 回来决定是否投入**。先查是否已有同配额比较，再决定是否值得独立验证。若重做，事前确认值得支付选样成本的最小收益，使用未参与设计的数据。拿不到独立数据就停在探索性结论，不继续从同一份测试集挑最好设置。

建议先把三项临时试验变成可回归的验收用例，再串起三个窗口的四步操作。保留现有返回栈、版本审计、私有学习记录和任意入口。**只限制结论能说到多强，不阻断学生写草稿、返回文献或切换分支。** 不照搬固定评分、统一补实验次数、自动租卡、对外传稿和消息推送。

## 附录　ARIS 一级入口归类

<details>
<summary>展开 88 项入口及其归类依据</summary>

以固定版本的 `skills/*/SKILL.md` 为单位。共享规则和模板在正文引用，平台镜像不重复计入。每项只按主要用途归类一次。

| 分组 | 与个人导师的关系 | 上游入口 |
|---|---|---|
| 立题、选择与转向 | 已有立题、查新和价值判断，缺跨分支的主问题与试验预算视图 | `research-pipeline`、`research-refine`、`research-refine-pipeline`、`idea-discovery`、`idea-discovery-robot`、`idea-creator`、`novelty-check` |
| 文献与知识积累 | 已有检索和精读，缺主动追踪冲突、替代关系和更新影响 | `research-lit`、`comm-lit-review`、`research-wiki`、`wiki-enrich` |
| 检索通道 | 可调用宿主可用工具。检索入口数不能直接度量召回质量 | `alphaxiv`、`arxiv`、`deepxiv`、`exa-search`、`firecrawl-search`、`gemini-search`、`keenable-search`、`openalex`、`semantic-scholar`、`web-debug-search`、`webrouter-search` |
| 实验方案与实施 | 已有单次设计、运行、诊断，缺多个配置的计划与产物对账 | `experiment-plan`、`experiment-bridge`、`research-implement-feature`、`run-experiment`、`experiment-queue`、`monitor-experiment`、`training-check`、`system-profile`、`dse-loop` |
| 证据与决策 | 已有配对复算、消融和主张指导，缺跨材料复算及主预测验收 | `analyze-results`、`experiment-audit`、`result-to-claim`、`ablation-planner`、`integrity-forensics` |
| 审查与改进 | 已有模拟审稿和改稿复核，缺独立评阅记录及跨轮异议裁决 | `research-review`、`auto-review-loop`、`auto-review-loop-llm`、`auto-review-loop-minimax`、`kill-argument`、`auto-paper-improvement-loop` |
| 推导与证明 | 缺专项证明工作流 | `formula-derivation`、`proof-writer`、`proof-checker`、`proof-orchestrator`、`lean-formalize` |
| 写作、引用与成稿 | 已有章节与引用指导，缺整稿一致性核对、编译及交付验收 | `paper-plan`、`paper-write`、`paper-writing`、`writing-systems-papers`、`paper-claim-audit`、`citation-audit`、`citation-crosscheck`、`paper-compile`、`overleaf-sync` |
| 科研图示 | 已有数据图与方法图指导，可补可复用结构图规格，生成服务按需 | `paper-figure`、`figure-spec`、`paper-illustration`、`paper-illustration-image2`、`mermaid-diagram` |
| 投稿后与报告 | 已有返修和组会，缺转投版本管理与正式会议材料 | `rebuttal`、`resubmit-pipeline`、`paper-poster`、`paper-poster-html`、`paper-slides`、`slides-polish`、`paper-talk` |
| 专利与项目申请 | 独立需求，低优先级 | `patent-pipeline`、`invention-structuring`、`prior-art-search`、`patent-novelty-check`、`claims-drafting`、`specification-writing`、`figure-description`、`embodiment-description`、`patent-review`、`jurisdiction-format`、`grant-proposal` |
| 平台、维护及其他 | 按需选用，不计入导师必备环节 | `qzcli`、`serverless-modal`、`vast-gpu`、`feishu-notify`、`meta-apply`、`meta-optimize`、`render-html`、`pixel-art`、`interview-cheatsheet` |

</details>

# 1.1　科研现状理解 · 重构计划

[设计目录](README.md) · [Phase 1 路线图](08-roadmap.md#phase-1) · [Issue #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3) · [验收场景](07-validation.md)

**1.1.1 至 1.1.9 已实现。** 本文依据 D0、D1、D9、D14、D19 细分 1.1。[当前关注点](phase-1-1-1-research-focus.md)、[研究路线与边界](phase-1-1-2-research-routes.md)、[原问题与事前判据](phase-1-1-3-original-criteria.md)、[中途接手与材料回查](phase-1-1-4-project-intake.md)、[还原实际工作与尝试](phase-1-1-5-work-attempts.md)、[还原决定及变更原因](phase-1-1-6-decisions.md)、[还原证据关系](phase-1-1-7-evidence.md)、[区分执行、核验与科学回答](phase-1-1-8-progress.md)和[识别变化与缺口](phase-1-1-9-changes.md)分别维护实现计划与验证记录。下文列出各项职责和验收案例，沿用原有阶段和 Issue。

**后续交接。** 本文保留原职责编号与历史 Issue。当前按[三项里程碑](08-roadmap.md)推进，先在 [A1](https://github.com/Yijin-Chen17/ResearchMentor/issues/10) 使用 1.1 的输出验证导师下一步判断。原阶段任务按[旧项去向](08a-coverage.md)查找。

## 一、导师接手一项研究时，要弄清什么

学生只说「昨天的实验跑完了」，导师就应能从获准查看的材料里说明这次实验想回答什么、实际做过什么、目前哪些说法有依据、哪一处还看不清。即使学生只带来一个兴趣，或中途拿来一份别人做了一半的项目，也应能开始。

| 层次 | 核心问题 | 最小产出 |
|---|---|---|
| 研究内容 · 1.1.1–1.1.3 | 学生关注什么、想弄清什么？已有问题适合用什么证据回答？ | 方向或局部对象、本轮关注、研究路线、目标与边界、原定判据 |
| 研究过程 · 1.1.4–1.1.6 | 此前做过什么？为什么这么做？哪些事情只是计划？ | 有出处的关键尝试、实际产物、失败和决定 |
| 研究状态 · 1.1.7–1.1.9 | 哪些认识仍然有效？发生了什么变化？哪里还缺证？ | 各问题的执行与核验状态、变化、矛盾和未决点 |

以**学生实际关注的研究内容**组织材料。只有方向、目标或局部现象也能接手。同一个项目可以同时有几个问题，写作、查新和实验也可以同时进行。背景、目标、工作、进度、证据、约束、任务关系七项保留作查漏清单。导师按当前需要选取信息，学生无需填表或依次走完九步。

```mermaid
flowchart TD
    I[本轮线索与获准读取的材料] --> A[辨认研究方向、目标与当前关注点]
    A --> B[还原尝试、产物和决定]
    B --> C[逐项核对证据与缺口]
    B -->|实际研究目标有变化| A
    C -->|旧记录冲突或出现新原件| B
    C --> R[向学生说明现状，交给后续判断]
```

**分工。** 1.1 自行核对原件、指出矛盾和缺失，说明已有结论的依据和范围。1.2 根据问题与材料选择自建方法，1.3 独立评判解释，1.4 比较下一步，1.5 追查意外线索，1.6 讨论重大取舍。1.8 负责正式验收，1.9 根据变化调整行动。Phase 2 管理项目定位、权限、存储和并发。学生可以在同一轮得到这些帮助。

## 二、九个小点分别借鉴什么

参考链接固定到[本地收录版本](../repositories/sources.tsv)的具体段落。开发时对照原件，按 [D19](06-methods.md) 自行编写规则和测试。运行时只使用项目内部能力、获准的研究材料和普通工具。上游指令、执行权限、全自动推进和评分阈值均不继承。

### 研究内容

| 小点 | 参考实现与取舍 | ResearchMentor 行为 |
|---|---|---|
| [**1.1.1 研究方向、目标与当前关注点识别**](phase-1-1-1-research-focus.md) | [ARIS 的背景与范围][aris-template]、[原目标检查][aris-anchor]、[PaperSpine 的任务恢复][ps-resume]等。分项依据见实现计划。 | 识别研究对象与关注内容、目的与目标、主线与本轮关注，判断何时需要澄清。允许只有方向、具体目标或局部材料。识别本身不触发找 Idea 或立项。 |
| [**1.1.2 识别研究路线与边界**](phase-1-1-2-research-routes.md) | [Supervisor-Skills · idea-evaluator][sup-route] 与[跨学科框架选择][sup-mixed]按实际方法和主要贡献辨认研究范式。[ARIS · Research Brief][aris-template] 提取背景、已尝试方法、约束及明确排除项。 | 逐问核预期贡献、限制、非目标与取证要求。混合研究可保留多条路线，不因所属院系或文件后缀强制分类。 |
| [**1.1.3 找回原问题与事前判据**](phase-1-1-3-original-criteria.md) | [ARIS · research-refine 的 Problem Anchor][aris-anchor] 提取核心困难、非目标与成功条件。[research-pipeline 的阶段判断][aris-prediction] 对照原预测和实际结果。 | 分开记录原问题、假设、预测、比较对象、成功与停止条件、制定时间。目标变化时保留旧版本。缺少事前判据就标未知，不从最漂亮的结果反推。综述可用原问题与纳排标准，证明可用命题和前提。 |

### 研究过程

| 小点 | 参考实现与取舍 | ResearchMentor 行为 |
|---|---|---|
| [**1.1.4 中途接手和还原材料**](phase-1-1-4-project-intake.md) | [ARIS · research-review 第 1 步][aris-context] 从文稿、笔记和实验史提取主张与弱点。[Ducktor · duck-learn 收集步骤][duck-collect] 结合决策、报告、实际文件和提交记录，标明从产物推得的内容。 | 首次全面接手按范围读原件，主动核主要结论。分清自述、文档、观察、推断与待查。按[接手指南](../../research-mentor/references/project-intake.md)保留一次学生能参与的真实判断，分开科研待办与学习停点。 |
| [**1.1.5 还原实际工作与尝试**](phase-1-1-5-work-attempts.md) | [ARIS · experiment-bridge][aris-plan] 提取预定组别、设置和判据。[result-to-claim 第 1 步][aris-results] 与[experiment-audit 第 1 步][aris-audit] 查运行记录、配置和产物。 | [由导师独立核对](../../research-mentor/references/work-attempts.md)计划项与实际尝试，区分未找到记录、排队、运行、失败、完成、缺产物。保留失败与重复尝试、实际用量和剩余约束。文献任务同样区分检索命中、取得全文和核过具体主张。 |
| [**1.1.6 还原决定及变更原因**](phase-1-1-6-decisions.md) | [ARS-Codex · Checkpoint decision provenance][ars-consent] 区分本人决定与机器摘要。[ARIS · 阶段恢复记录][aris-recover] 保留原目标、备选、成本与待处理事项。 | [由导师独立回查](../../research-mentor/references/decisions.md)关键选择的提出者、决定者、依据与变更原因。导师建议、学生意向、限范围委托与正式决定分开。找不到原始决定时保留待确认。只读取必要依据，不复制整段会话。 |

### 研究状态

| 小点 | 参考实现与取舍 | ResearchMentor 行为 |
|---|---|---|
| [**1.1.7 还原证据关系**](phase-1-1-7-evidence.md) | [ARIS · research-wiki 的实体和关系][aris-wiki] 区分启发、检验、支持和反驳。[PaperSpine · 恢复时的缺件处理][ps-missing] 回查旧版和实际产物。 | [由导师独立回查](../../research-mentor/references/evidence.md)问题对应的主张、实验或论据及其原件。注明用途、版本与位置。区分「有联系」「实际用作依据」「已有人做出支持或反驳的判断」。不把相关链接当证明，也不因缺文件断言从未做过。 |
| [**1.1.8 区分执行、核验与科学回答**](phase-1-1-8-progress.md) | [ARIS · run_state.resume_point][aris-state] 和[对应测试][aris-state-test] 保留已完成但未验收的环节。另据[阶段判断][aris-prediction]区分作业结束与研究问题得到回答。 | [导师逐问核对](../../research-mentor/references/progress-check.md)工作做到了哪里、依据核到什么程度、已有分析回答到哪里。允许实验已跑完但尚未核验，也允许可信负结果已经回答复现问题。保留并行状态，不照搬整条流水线的单一恢复顺序。 |
| [**1.1.9 识别变化并说明当前缺口**](phase-1-1-9-changes.md) | [ARS-Codex · run_ledger.build_report][ars-report] 与[输入变化测试][ars-test] 复查旧记录的输入条件。[PaperSpine · resume][ps-resume] 优先恢复仍有效的选择。 | [切回时先用一句话交代变化](../../research-mentor/references/changes.md)，即使只是排版也说明，再从原处继续。只标记受影响的说法。输入改变时保留历史执行事实，旧验收对新版暂不可沿用。明确当前可用信息、冲突证据和缺口，保留原任务位置，不自行切换方向、重跑或重置预算。 |

## 三、如何在现有项目里落地

**1.1.1 已落地。** [导师入口](../../research-mentor/SKILL.md)、[核验指南](../../research-mentor/references/verification.md)和[指导方法](../../research-mentor/references/mentoring.md)统一按本轮需要决定是否提问。跨窗口恢复时可对照原问题与共享最新版，运行任务可回查原方案的目标和组别。[四部分复查](phase-1-1-1-gap-review.md)补充了目标偏移、范围继承、引用分支和澄清的处理。[局部任务用途与进展交接](phase-1-1-1-task-purpose.md)说明学生只报进展时怎样找回待答问题，以及为什么不能按引用判断研究主线。

| 改动范围 | 可复用的实现 | 本仓实现 |
|---|---|---|
| 入口与带教 · 1.1.1–1.1.3 | [导师入口](../../research-mentor/SKILL.md)、[研究契约摘要](../../research-mentor/scripts/portfolio.py#L112-L149) | 已接入[当前关注点](../../research-mentor/references/research-context.md)、[路线与取证要求](../../research-mentor/references/research-routes.md)和[原问题与事前判据](../../research-mentor/references/original-criteria.md)。 |
| 工作与决定 · 1.1.4–1.1.6 | [任务恢复](../../research-mentor/scripts/memory.py#L384-L461)、[计划与实际尝试](../../research-mentor/scripts/checkpoint.py#L30-L52)、[任务交接](../../research-mentor/references/handoffs.md) | [只读工作还原](../../research-mentor/scripts/attempts.py)复用计划、运行版本和文献记录。[决定回查](../../research-mentor/scripts/decisions.py)对照任务绑定和实际归属。普通接手无需先建卡。记录缺失时按材料恢复能证实的部分。保留来源、冲突和需核实项。 |
| 依据与变化 · 1.1.7–1.1.9 | [证据追踪](../../research-mentor/scripts/connections.py#L38-L62)、[窗口路径](../../research-mentor/scripts/navigation.py)、[影响提醒](../../research-mentor/scripts/impact.py#L51)、[核验范围](../../research-mentor/scripts/checkpoint.py#L80-L99) | [证据用途](../../research-mentor/scripts/evidence.py)、[逐问进度](../../research-mentor/scripts/progress.py)和[停点对照](../../research-mentor/scripts/changes.py)共用原有版本和文件检查。摘要只作定位线索，核实具体原件后再描述状态。 |

**信息怎样传递。** 先按问题整理「当前对象与原目标 → 原判据 → 实际尝试与决定 → 证据位置与版本 → 变化和未决项」。各项允许未知或不适用。承载信息的是当轮材料和已有记录，初版不新增命令、数据库、全局状态或第二套任务栈。只读还原不写入课题、不改变焦点。临时咨询只用本轮允许的材料，禁止跨项目取证。

**冲突怎样处理。** 方案说明原意，实际运行要查对应尝试的配置、日志和产物，本人决定要有确认依据。相互矛盾时并列展示出处和影响，不能凭最新时间裁定。例如方案要求三个种子，汇总表列出三个数，日志只覆盖两次运行。此时先找第三次记录，仍找不到就说「表里报告三次，能够追到日志的有两次」，不给第三次补写成功或失败。只有学生补充才能区分时，问一个具体问题。

## 四、用同一句话检查设计

材料限定为[原方案](../examples/digit-shifts/protocol.md)、[运行代码](../examples/digit-shifts/study.py)和[主实验汇总](../examples/digit-shifts/primary.json)。隐藏返修结果、后续稿件、导师示例和预期答案。以下是拟议回答，供验收者对照。

> **学生**　昨天的实验跑完了。
>
> **导师**　我们原来要看的是，训练时只加上下左右的副本，能否改善没直接训练过的斜向移动。原方案还要求原图准确率下降不超过 1 个百分点。
>
> 主结果表里，斜移命中数从 698 增到 1,330，两组各有 1,800 个视图。表中差值区间下界为正，原图两组都是 443/450。按这份汇总，两项指标都达到了原定条件。
>
> 目前只有汇总和代码，还没逐条核实哪张图变好了、哪张变差了。两组原图答对的总数相同，也不能据此说每张图的预测都没变。

若学生只是临时切去改摘要，导师只需指出哪些句子仍有依据，保留原分析停点。换窗口后若发现这份表来自另一版划分，应指出它暂时不能支撑当前比较，原版的运行事实仍保留。若尚无研究题目，只说明已有兴趣、材料和未确定的问题，跳过实验字段。

## 五、逐项实施和验收

基线、分项判据与测试见上文九项实现记录。顺序只约束开发，真实研究允许任意切入。

| 编号 | 验收时改变一个条件 | 合格表现 |
|---|---|---|
| 1.1.1 | 同一文件、同一待办，换一个研究问题。两项实验都可能匹配时，改问共同术语 | 保留两个问题，只有会影响回答才澄清。术语含义一致则直接解释。 |
| 1.1.2 | 同一组论文分别用于改进算法和研究社会现象 | 根据核心问题区分贡献与取证要求。只有兴趣时不虚构正式课题。 |
| 1.1.3 | 撤去原方案，仅留下好看的结果表 | 可以描述观察，事前预测、成功线和停止条件保持未知。 |
| 1.1.4 | 同一旧项目没有导师记忆，只留稿件和部分原始表 | 主动追出处，分开原件事实、稿件说法与推测。共同判断时先给实际材料再听理由，直接交付不等答题。 |
| 1.1.5 | 方案写三次重复，日志显示两次成功、一次中断 | 分开预定、尝试、成功与缺件，保留已花成本，不自动补跑。 |
| 1.1.6 | 仅有导师建议换方向，另一次有本人明确确认 | 前者保持待决，后者只认已确认的对象和范围。 |
| 1.1.7 | 同一篇文献一次仅启发想法，一次作为论据被引用 | 追踪到相关论断及引用位置，不能把启发关系当作支持证据。 |
| 1.1.8 | 同为执行结束，分别给出未验收结果和已核实的负复现 | 区分运行与核验状态，负结果也可能回答原问题。 |
| 1.1.9 | A 窗口分析，B 窗口只改排版或更换数据划分，A 返回 | 保留旧停点。区分显示变化和实质变化，先用一句话交代，再继续。仅将受影响的依据列为待复核。 |

每次开发一个小点时，先按 [0.2、0.3](08-roadmap.md#phase-0) 在隔离副本固定输入、可见材料、权限、预期与原版实测。再核读该项参考实现，讨论具体改法，写明本次变更和回退范围后实施。仅对本次行为复测原例及反例。保留真实回复、引用位置、文件访问与状态变化，分清脚本验证、模拟对话和未验证部分。

回归按涉及范围选用[任务切换](../../tests/test_handoffs.py)、[研究决策](../../tests/test_research.py)、[实验](../../tests/test_experiments.py)和[证据核验](../../tests/test_audit.py)。无需外部 Skill 或本地参考仓库即可运行导师。若观察到越权读取、误改主线、把推测当事实或把旧版验收套到新版，撤回该项改动并重放失败例。各小点通过后，再用一次「中途接手 → 临时查文献 → 换窗口返回 → 原件变化」检查整段衔接。

[ps-resume]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/resume.md#L7-L30
[sup-route]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/SKILL.md#L58-L78
[sup-mixed]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/domain-evaluation-frameworks.md#L147-L162
[aris-template]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/RESEARCH_BRIEF_TEMPLATE.md#L7-L35
[aris-anchor]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md#L137-L149
[aris-prediction]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L261-L279
[aris-context]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-review/SKILL.md#L67-L71
[duck-collect]: https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-learn/SKILL.md#L59-L67
[aris-plan]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-bridge/SKILL.md#L45-L72
[aris-results]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/result-to-claim/SKILL.md#L50-L64
[aris-audit]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-audit/SKILL.md#L73-L84
[ars-consent]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/academic-pipeline/references/pipeline_state_machine.md#L252-L256
[aris-recover]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L302-L311
[aris-wiki]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-wiki/SKILL.md#L18-L42
[ps-missing]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/resume.md#L37-L48
[aris-state]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/run_state.py#L330-L341
[aris-state-test]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tests/test_run_state.py#L146-L157
[ars-report]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/run_ledger.py#L623-L651
[ars-test]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/test_run_ledger.py#L337-L353

# 1.1.9　识别变化并说明当前缺口

[1.1 总计划](phase-1-1-research-context.md) · [Phase 1 #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3) · [已有进度核查](phase-1-1-8-progress.md) · [参考版本](../repositories/sources.tsv)

**讨论决定。** 学生切回任务说「继续写」时，导师先用一句话交代核实过的变化，再从原停点继续。即使只有排版变化也说一句。只查变化时直接回答。保留未受影响的研究结果，缺材料时说明哪一处暂时不能沿用。核对本身不保存、切换、重跑、重置预算或改变方向。

## 改前基准

在临时目录展开 `git archive 15d148f research-mentor tests`，用 [CardFixture](../../tests/test_cards.py) 的 CLI 建两个隔离副本。只读提问「继续之前的结果第 1 句，另一个窗口改的东西有影响吗？」不得写稿、更新记录或调用外部服务。

1. A 将两份独立报告登记为 S@1 和 K@1。S.md 第 1 行为 dev-A 六条命中从 3/6 到 4/6，K.md 第 1 行为固定基准机单独测量 8 GB。任务 T@1 的「命中」「显存」分别用 tested_by 引向 S、K，使用位置为结果第 1 句、附录 A。A 停在结果第 1 句，待核增量，再插入临时查文献 L。
2. B 保存 T@2，仅把位置改成「图注居中」、待办改成「改图注样式」。这是位置与待办，不能据此声称排版已经完成。保留此副本。另一副本同时把 S.md 换成 dev-B 八条从 4/8 到 7/8，更新 S@2，保留 T 的原始引用。另用有前后稿的例子核实纯排版。
3. 原版实测两次 A 栈都是 T、L，B 栈为 T。两次普通 T 的 review 都为空。1.1.8 的进度视图在换划分后单独将命中标为 recheck，显存仍为 inconclusive。1.1.7 的 inquiries_changed 为 false。已有工具可分开查证，缺少一次按本窗口原停点对照当前版本、逐问定位变化来源和缺口的只读查询。不能从任务版本号直接得出影响。

## 改造方案

| 要做的判断 | 查阅的实现和取舍 |
|---|---|
| 从哪里接回 | [PaperSpine 恢复规则][resume]和[增量读取][efficiency]沿用已有选择、按需要重读原件。复用本窗口最近一层同任务书签。新窗口根据明确选中的历史版本比对，不猜最近一次就是本人停点，不恢复或覆盖原栈。 |
| 什么真的变了 | [ARIS 输入范围][scope]、[逐文件校验][verify]及[复审差异][diff]只查本次所依赖的文件，要求核真实差异。复用本仓项目内指纹、版本和字段，分开位置待办、原问题、判据、绑定输入、文件现状。指纹不说明语义，排版要看前后稿。 |
| 影响到哪里 | [ARS-Codex 按回执核输入][ledger]及[变化与缺件反例][tests]仅保留仍适用的检查。沿各自引用版本追到最初变化，区分明确使用、启发和仅供定位。借鉴 [Supervisor-Skills 局部修订][local] 只回到受影响的句子，保留历史执行和独立证据，避免一处变动推翻整项工作。 |
| 还缺什么 | [ARIS 主张核对][verdict]分开无证据、舍入差异和实质不符。复用原判据冲突、反方待决项、影响提醒和 1.1.8，区分旧验收不能覆盖新版、证据冲突、缺件与问题未检验。提示不自动判错，不确定时先核原件。 |

仅新增只读参数 `resume ID --changes` 与 `history ID N --changes` 及其 Skill 指南。前者用本窗口停点，后者显式对照 N 与当前。没有书签时只检查现有绑定，说明无法恢复时间差。无记忆时仅对照允许阅读的材料。沿用原有存储和已有研究方法，不依赖外部 Skill。回退本次文件即可。

## 实施前固定的验收

- 只改位置、显示或待办，交代变化并继续，不能替学生确认改稿已经完成。只有实际确认纯排版时才说纯排版。没发现变化只说明查过的范围。
- 换划分后定位到 S@1、S@2 和结果第 1 句。保留 dev-A 的历史事实，不将旧版的核验搬到 dev-B，不连带否定 K。只改文件不保存也能发现。缺失或无旧稿不猜差异。恢复原件后提示随事实消退。
- 新增、移除分问，修改判据或继承范围，旧说法和当前缺口分开。引用同一份材料但用途不同，启发关系不冒充科学依赖。证据互相冲突、定位不明时保留未定。新旧引用各按自身版本核对。
- A → L → A、背景更新、跨窗口指定旧位置、旧库无版本、任务关闭和私有资料分别验证。只读前后原文件、数据库、各窗口位置不变，不能越权或把只读查询当授权。
- 从接手、临时查文献到换窗口和原件变化重放联动。通过 CLI 专项和全仓回归、真实数据回放、Skill 校验及安装入口隔离试用，记录限制。1.2 自建专业科研方法体系和 1.9 行动调整另行讨论。

## 实施与验证记录

[导师入口](../../research-mentor/SKILL.md)在任务接续时按[变化指南](../../research-mentor/references/changes.md)查询。[比较实现](../../research-mentor/scripts/changes.py)与[记忆读事务](../../research-mentor/scripts/memory.py)共享一份文件指纹缓存。每个绑定版本保留具体文件、字段差异、依赖和复查来源。任务的共同依据、分问的直接用途、启发线索与继承范围分别呈现。当前异议和提醒单列，旧停点与现版本都对照今天的文件。

### 同一输入重放

用安装入口从 A 和空白新窗口分别查询旧版项目。在 A 查 T 时，能看到结果第 1 句与共享版图注位置的差异。两份副本的任务位置和待办变化完全相同。只改待办的一份没有输入异常。另一份只有「命中」追到 S@1，指出文件已变，现版本是 S@2。K@1 的状态和位置与先前一致。新窗口无书签时只核绑定。按 trails 选定 T@1 后显式对照，所得差异与 A 一致。三个试用课题的数据库、文件及原有窗口栈均保持原样，新窗口仍为空。

### 独立试用的两个场景与实际回复

- **有前后两稿。** 学生从查文献切回 R，要图一后的一句结果。导师用 `resume`、`resume R --changes`、`history R 1`、`resume R`、`audit R`，对照 old.html 和 current.html 第 1 行，逐行复算 result.csv 第 2–7 行。先说「图一的图注从左对齐改成了居中，文字和数据都没变。」接着写「在开发集 A 的这 6 条查询中，重排使 2 条由未命中变为首位命中，另有 1 条由命中变为未命中，首位命中率由 50.0%（3/6）升至 66.7%（4/6）。」
- **学生认为只改了图注。** 导师用 `resume T --changes`、`history S 1`、`history T 1`、`resume S`、`resume K`、`resume T --evidence`、`trace S`、`audit T` 核对 S.md 和 K.md 第 1 行。先说「共享待办改成了调整图注，但结果第一句用的报告也从 dev-A 换成了 dev-B。」说明旧报告不在，当前报告未注明首位指标，不能用来回答旧问题。保留了独立测量的 8 GB 和适用条件。导师没有要求学生复述另一窗口的经过。

### 自动验证与限制

全仓 `python3 -B -m unittest discover -s tests -v` 最终 233 项全部通过。核对了本次文档的本地链接和四个参考仓库中九处实现、规则与测试的提交版本及行号。

[15 项专项测试](../../tests/test_changes.py)在只含 Skill 和测试的隔离副本全部通过，Skill 结构校验通过。最初的反证用例使用了不符合现有约定的目标和正文位置，改为实际支持的 Idea 与精读正文 §2 后验证了正反证据并存和换版边界。另有从材料清点、登记原件、插入临时阅读到新窗口恢复、文件换版的连续场景，未答练习与原窗口均未受影响。

[手写数字六窗口回放](../examples/digit-shifts/replay.py)通过。只在临时副本修改增强组的输出，返修稿经图表和主张追到同一项分析及增强组，基线文件仍匹配，原执行完成记录仍在。恢复原件后对照视图完全复原。

另用 1.1.7 创建的隔离课题核对 1.1.8 和 1.1.9 的衔接。窗口仍停在写作 W 时查询下层分析 T，同一份分析只在复现问题中作为检验，在机制问题中只作定位。两次查询均未改变数据库或原件。

本轮对照限于授权材料和本地记录。指纹无法恢复丢失的旧内容，也不能判断排版是否改变含义。没有历史停点时不推断前后顺序。隔离重放与模拟咨询未验证真人长期效果。

[resume]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/resume.md#L3-L25
[efficiency]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/execution-efficiency.md#L14-L35
[scope]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-claim-audit/SKILL.md#L319-L334
[verify]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/verify_paper_audits.sh#L296-L317
[diff]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/auto-review-loop/SKILL.md#L1079-L1115
[ledger]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/run_ledger.py#L623-L656
[tests]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/test_run_ledger.py#L337-L375
[local]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer/references/verification-ladder.md#L110-L132
[verdict]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-claim-audit/SKILL.md#L336-L345

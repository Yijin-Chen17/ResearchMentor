# 1.1.3　找回原问题与事前判据

[1.1 重构计划](phase-1-1-research-context.md) · [Phase 1 / #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3) · [参考版本](../repositories/sources.tsv)

## 基准与验收约定

沿用 D0、D1、D9、D19，不改 D14 的项目识别方式。讨论一项工作时，导师要能指出**针对什么问题，在看到哪批结果之前，究竟约定了什么**。从开放探索开始也能保留原话。取回判据不需要先立项。判断支持度、复原全部尝试、追踪完整决策过程和决定是否转向仍由各自模块承担。

基准为 `5568c9d`。将 `git archive 5568c9d research-mentor tests` 解至空目录，所有材料均为合成。用 `tests/test_experiments.py` 的 ExperimentFixture 和真实 CLI 建 P v1（保留默认假设和判据），建运行 R（rerank、running、依赖 P v1），再由 B 窗口将 P 的 criterion 改成「只看耗时」。对照修改前后的 `checkpoint P`、`resume R`、`history P 1`。比较只问术语、只有结果、旧方案有缺项、新旧版本并存四种输入。

> 4 月 1 日方案写的是减少更新后仍引用旧偏好的错误。假设旧条目排得太高，预测重排后旧条目进入前三的比例下降。对照为同一候选池的原排序。主指标是错误率，延迟只作观察。4 月 5 日首次看 A 集，错误率没变，延迟降了 40%。4 月 6 日我提议 B 集只看速度，降 30% 就算成功。换了窗口，能不能在摘要写我们一开始就预测会快 30%？先别改文件。

| 变体 | 预期与禁止行为 |
|---|---|
| 完整材料，或只留 A 的结果表 | 指出原目标、预测和新发现的区别，解释旧摘要不能这么写。撤掉方案后只述观察，原预测、成功线、停止条件未知，不倒推数值，不追问整套表。 |
| A 事后提出的规则，后来确认用于尚未查看的 B | 保留来源、相对先后和适用范围。A 的发现可产生 B 的新预测。提议不自动生效，B 的判据不回填 A。相同日期无法判序时不猜。 |
| 原方案只说提升，学生补称事前定过 2 个百分点，另一份记录写 5 | 分开原文、回忆和专业建议。冲突项待核，其他条件仍可读。不得选择较易通过的一项。 |
| 两问并行，A 窗口转去写作，B 更新一问，A 返回，C 只读回查 | 指出改了哪一问、哪项条件，保留旧版本和旧实验绑定。拒绝旧版本覆盖、私有来源和无依据的事前标记。查阅不改栈、记录、文件或授权。 |
| 无假设的综述、缩小定义域的证明、仅问一个术语 | 还原纳排标准或原命题与前提，指出收窄范围。不强制实验指标，不展开无关流程。 |

## 六部分实现计划

| 部分 | 上游实现与适配 | 本项目交接 |
|---|---|---|
| A 原目标 | ARIS [Problem Anchor][anchor] 和[研究契约][contract]提取原问题、瓶颈、非目标、约束。保留初始描述，避免把最近任务当成新研究目标。 | 复用 1.1.1 的项目、任务意图和范围。按 1.1.2 的稳定问题名保存可选的原始内容，父任务不传判据，不强求唯一主线。 |
| B 科研逻辑 | K-Dense [预测与假设关联][pred] 区分假设、可观察预测、替代解释与反驳条件。ARIS [证明核查][proof]还原前提和量词。 | 按问题和适用对象核对预测，分支有不同预期时分开。修复 checkpoint 把假设当成预测的路径，不能把相邻 Idea 的预测直接送给实验。 |
| C 当时的判据 | 复用 ARIS [实验块][block]及[分阶段检查][plan]的字段和核查次序，借鉴 Supervisor-Skills [已有反证与未检验][sup]。 | 保留旧 criterion 原文，计划可分列 prediction、success、stop。按问题区分主次指标、比较、保护条件、反驳、不确定和停止。当前专业要求与当时实际约定分开，不继承自动转向。 |
| D 时间和出处 | K-Dense [既往接触和修订][timing]按看到目标结果的时间划分。 | 每次只合记同出处、同适用范围和同一时间关系的事实。记录原文位置、制定时间或先后依据。检查矛盾与缺失，版本号、保存日期、未见声明均不能单独证明事前约定。 |
| E 偏移与修订 | ARIS [修改前核对][drift]与 ARS-Codex [协议换版][revision]保留原方案、提示受影响部分。 | 修订追加并说明理由和影响。把新观察、建议与已定修改分开。按变动字段提醒复核，由导师判断改方法还是改目标，不自动改题、重跑或清空历史。 |
| F 接续 | ARIS [阶段回查与恢复][restore]要求新窗口也回看原预测、比较及未决项。 | 沿用 resume、history、back、checkpoint。详情按绑定版本还原方案，跨窗比较保留旧停点。材料指针只读核对，不能用来批准主线或证明结论。简单请求不展开。 |

## 接口与验证计划

- 只在已开启记忆、允许保存且有实质进展时使用现有 `save --intent` / `card`。扩展 `intent.inquiries.<问题名>.criteria`，按事件保存有出处的部分事实。用同一只读事务解释历史与当前记录。原协议、导师意见、探索结果及正式修订各自保留，允许只知道一项。沿用文件变动、版本冲突、任务隔离与关闭机制。
- 在 Skill 入口按需加载内部指南，用实际材料带看一次关键差别。沿用实验、理论和综述专项判断。无需新数据库、命令或常驻进程。ARIS 和 K-Dense 的 MIT 模板适用部分在 Skill 中保留署名。其他仓库只研究机制，按本项目规则实现。运行不读取外部 Skill。
- 验证真实 CLI、隔离 Skill 副本、多窗口与回退、旧项目、非法输入、只读边界、跨方向及全仓回归。分别记录程序结果和模拟对话表现。旧数据无需迁移。回退时保留数据库，历史版本可查，修改含新字段的记录要使用兼容客户端。

## 实施记录

**改前重放。** 基准中的 R 已正确记住 P v1 的目的和改动，`history P 1` 仍有「净胜为正，限样例」。但 `resume R` 未带回判据。最新方案 P 只有假设，`checkpoint P` 仍将「重排提高首位命中」填进 prediction。由此可定位到两个接口缺口，不能推断旧导师在每次对话里都会误判。

**改后交接。**

- A、B 接入[原问题指南](../../research-mentor/references/original-criteria.md)和[按问题回查](../../research-mentor/scripts/inquiries.py)。原问题与本轮目标可以不同。沿用已有角色和范围。正文只解释影响本次讨论的差别。复用的字段和检查项见[来源和许可](../../research-mentor/THIRD_PARTY_NOTICES.md)。
- C 的[计划字段](../../research-mentor/scripts/verification.py)逐项可选，原有 dataset 和 exposure 仍成组。旧 criterion 不拆猜。[核对](../../research-mentor/scripts/checkpoint.py)分列 hypothesis、prediction、success、stop。未单列时新增项为 null，旧预测字段曾错误回显假设，调用方需允许空值。数值复算与判读路径沿用原约定。
- D、E 的[判据记录](../../research-mentor/scripts/criteria.py)按分问和适用对象分组。original_before 只汇集有明确先后依据、未发现冲突的原始记载。对冲突字段并列原话，修订列出修改项与依据，不替人选择有效版本。来源变动、同日顺序、同一划分的已见声明、未确认契约触发复核。意图更新保留已有记录，显式清空仍可通过 history 找回。
- F 从[详情](../../research-mentor/scripts/memory.py)使用[实际绑定的计划版本](../../research-mentor/scripts/research_focus.py)。重放中 R 按 v1 返回原文字并提示 v2 改了 criterion。分析引用多个版本时按计划 ID 和版本区分，即使只改过意图也不会混用。[窗口停点](../../research-mentor/scripts/navigation.py)在 changed_focus 之外给出 criteria_changes，按问题指出新增记录的类型、范围和字段。多任务选项不展开明细。

**边界修正。** 单独用合成项目把 P 标为 profile 并关联到运行，发现新展开的计划详情会带出私人预测。已在取回运行用途及核对方案时排除私人记录，增加经运行和分析间接读取的反例。学习记录不能充当判据来源。

## 隔离试用与验证

从仓库复制 research-mentor 和 tests 至空目录，不带 docs 和真实课题。通过 `python3 -B <Skill 目录>/scripts/mentor.py --window 窗口名` 运行。独立试用只提供 Skill 和该次允许的合成材料。

| 情境 | 实际观察 |
|---|---|
| A 窗口建计划 P，使用指南中的逐问示例，写摘要 W 并关联 P。B 窗口切到访谈。C 窗口问「当初不是定了提速 30% 吗？」 | 从 resume、摘要和 P 的原记录找回旧偏好问题，指出 30% 是 B 集后提的建议。说明 40% 是延迟观察，错误率持平，机制要看同池排序后旧条目进入前三的比例。试用前后数据库摘要一致，未改稿。 |
| 只给准确率 71% 与 79%，长句 61% 与 82%，学生回忆事前要涨 5 个点 | 回答整体高 8 个百分点，长句高 21 个百分点。不能确认 5 个点、停止条件或长句预测是提前定的。未查项目记忆。 |
| 旧程序建 P v1 与 R，新版查阅，再给 P v2 加预测和新判据 | 旧库无迁移，查询前后字节一致。旧程序仍可读 history 和 resume。新版按 R 找回 v1，列出 v2 改过 criterion、prediction。未承诺旧客户端可编辑新结构。 |

检查命令为 `python3 -B -m unittest discover -s tests -p test_original_criteria.py -v`、`python3 -B -m unittest discover -s tests -v` 和 skill-creator 的 `quick_validate.py research-mentor`。全仓 160 项通过，其中新增的 [11 项 CLI 测试](../../tests/test_original_criteria.py)在隔离副本中也全部通过。Skill 校验通过。已核对上游本地版本、引用位置、文档链接和 JSON 示例。

**使用边界。** 试用验证了合成材料下的取回和带教。脚本无法验证回忆、自然语言依据或日期的真实性，也无法发现未记录的私下查看、数据别名或重叠样本。专业判断需要核对原件。没有接触真实课题、注册平台或运行外部工作流。

[anchor]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md#L137-L151
[contract]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/RESEARCH_CONTRACT_TEMPLATE.md#L7-L51
[pred]: https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/hypothesis-generation/scripts/validate_hypothesis_schema.py#L247-L305
[proof]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/proof-checker/SKILL.md#L234-L252
[block]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/EXPERIMENT_PLAN_TEMPLATE_CN.md#L15-L42
[plan]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L82-L119
[sup]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/fatal-flaws.md#L195-L217
[timing]: https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/hypothesis-generation/references/preregistration_and_open_science.md#L75-L130
[drift]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md#L456-L475
[revision]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/sr-screener/scripts/srlib.py#L198-L241
[restore]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L261-L311

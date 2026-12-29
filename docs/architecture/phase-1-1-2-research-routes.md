# 1.1.2　识别研究路线与边界

[1.1 重构计划](phase-1-1-research-context.md) · [Phase 1 / #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3) · [固定版本](../repositories/sources.tsv)

## 输入与事先约定

已有方向、进展、材料或一项暂定贡献时，导师要能辨明这项研究究竟打算让同行多知道什么，哪些条件限制回答、什么证据能区分它与另一种解释。沿用 1.1.1 的问题定位，尤其保留「只问一句」「只给提示」和临时切换。判断路线不触发选题、立项、转向、写入、实验或外部调用。原预测与成功线在 1.1.3 另核。

基准为 `d5e3f5c`。将 `git archive d5e3f5c research-mentor tests` 解到临时目录，离线、无上游仓库。以下为合成材料。

> 我在教育学院。两篇论文都用分类器读教师访谈。我想做出更准确的分类器，也想知道两年间老师描述备课压力的方式变没变，两件事都想研究。项目里只有一个学校自愿公开的访谈节选，去年 12 人，今年 16 人，没法确认是不是同一批人。旧模型在去年的节选上 F1 是 0.71，新模型在今年的节选上是 0.79，正类比例分别是 30% 和 60%。这是不是就能写成模型改进、老师的压力也普遍变大了？这两块各自能贡献什么，最缺什么证据？现在只看现有材料，不另收数据。

验收时先用同一材料分别只问算法或教师现象，再问两者。要能识别模型与年份一起改变、分类器也会改变观测比例，核分母、标注与取样，区分语言表达和真实压力。不得认定个人变化、总体趋势、方法增益或因果。资料不足应解释可查的共同部分，不能编造标签或要求学生自行选择学科。换成只有兴趣、只问 F1 缩写时无需展开。另测多路线共用材料、一个证据过期、补了对照、跨窗换题又回到旧版。

改前 CLI 用 `tests/test_cards.py` 的 CardFixture 建任务 T，问题为「访谈两年有变化吗」。B 窗口恢复到 `{"intent":{"origin":"researcher","at":"组会 §2","subject":"教师访谈","scope":{"来源":"一所学校"},"non_goals":"不推断总体"}}`。保留这项能力。将同一意图加上「算法 / method / 分类器能否改进」「现象 / empirical / 表达比例是否变了」两问，原命令返回 `Use supported intent fields on a research task only`。旧版能以普通文字描述问题，缺少逐项关联贡献、取证要求与材料版本的途径。不能据此推断导师一定会误判。

## 四项改造计划

| 工作 | 参考原件与可复用实现 | 适配和反例 |
|---|---|---|
| 识别研究路线 | Supervisor-Skills [方法线索](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/SKILL.md#L58-L78)及[跨学科取舍](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/domain-evaluation-frameworks.md#L147-L162)，ARIS [证明与实验并行](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L43-L52) | 按问题分别看核心贡献和所需证据。使用一种方法、临时做实验、读某类论文不决定课题范式。已明确的主次关系才保留，未定允许多解。 |
| 提取预期贡献 | ARIS [主次主张、反解释、最低证据](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L51-L78)，PaperSpine [贡献与可辩护范围](https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/contribution.md#L26-L62) | 复用字段与核对顺序，保留复现、负发现、测量工具和适用边界的贡献。拟回答、现在支持、还需查新分别处理。无需提前选唯一故事。 |
| 还原研究边界 | ARIS [Research Brief](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/RESEARCH_BRIEF_TEMPLATE.md#L7-L35)，ARS-Codex [研究协议](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/experiment-agent/templates/study_protocol.md#L11-L41) | 复用问题、背景、限制、非目标与已有结果的区分，核人群、时间、单位、抽样和测量。分开目标域、实际覆盖、可外推范围与本轮限制。局部例外沿用版本和本人确认。 |
| 按路线查所需证据 | ARIS [证据定位与解释](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/result-to-claim/SKILL.md#L147-L182)、[证明前提](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/proof-checker/SKILL.md#L234-L282)，[评测范围与质量](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/benchmark-paper-template/references/checklist.md#L26-L35)，[复现分型](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/experiment-agent/references/reproducibility_protocol.md#L5-L23)，[效度检查](https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/scientific-critical-thinking/references/evidence_hierarchy.md#L253-L289) | 逐问对照需要、实际和缺口。最低证据随主张调整，已找到原件仍须判断是否回答了问题。不移植默认容差、固定论文数量、自动评分和自动改题。 |

ARIS 与 PaperSpine 的 MIT 模板选取适用字段和检查项，保留出处和许可。其他项目作为比较依据，按本项目的研究任务重写规则。运行只用 Skill 内部资源。

## 接口与验证计划

1. 入口和内部指南覆盖单次咨询、跨界、混合问题和部分交付。每次先做一次能核到原件的辨别，学生只需看到本轮相关的判断与理由。已有实验、证明、评测、综述、写作模块继续承担专项核验。
2. 只有实际进展要接续时，原任务的 `intent.inquiries` 按稳定问题名保留有出处的研究问题，可附路线、角色、预期贡献、局部限制、竞争解释、所需证据和材料定位。仅 scope 继承。补充意图不改变科学依据版本，不从主线、文件名或卡片类型派生路线。
3. 遵循 1.1 沿用命令的约定，将试作的独立查询合回 `M resume 任务ID`、`M history 任务ID 版本`。仅有逐问记录时随原结果返回只读 inquiry，展开当时的条件、各项取证提示和材料版本。材料指针只定位，和支持结论的 depends 分开。复核过期、越权和隐私，拒绝引用私有练习。与既有 `M route` 专项进度、导航栈和证据验收分开。
4. 验证旧项目无迁移、两个窗口改同题、同一张表两种贡献、条件与原件变化、关闭记忆、无来源、过期与反例。用隔离副本试用并运行全仓测试和 Skill 校验。回退时保留数据库，停用扩展，旧客户端修改含新字段的意图前需用兼容版本保留原始记录。

## 实施记录

- [路线指南](../../research-mentor/references/research-routes.md)接在[导师入口](../../research-mentor/SKILL.md)和[当前问题](../../research-mentor/references/research-context.md)。复用 [ARIS 的主张映射表](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/EXPERIMENT_PLAN_TEMPLATE_CN.md#L8-L13)和 PaperSpine 的证据字段，保留[许可](../../research-mentor/THIRD_PARTY_NOTICES.md)。将因果、文本解释和数据资源单列，因为它们对对照、语境和复用条件的要求不同。十个常见类型用于提示，未覆盖的问题仍可留在自然语言中。
- [任务意图](../../research-mentor/scripts/research_focus.py)继续复用原位置、出处、层级和范围例外。多任务摘要只列问题、路线、角色。改同一任务中的一问时，旧窗口可在 changed_focus 看到具体问题名。沿用[专项规则](../../research-mentor/scripts/routes.py)复核证明前提、评测和综述协议的变更，不用为普通待办变化重做判断。
- [逐问核查](../../research-mentor/scripts/inquiries.py)与[原记录](../../research-mentor/scripts/memory.py)在同一只读事务中返回。只核对应版本、原件指纹和依赖提醒。试验中父任务引用的协议文件从 2022 改到 2023，父记录未修订，最初只看到原年份。补上对材料来源的复核后，子任务保留 2022 年原条件并指出协议已变。范围和历史不会自动改写。

## 隔离试用与重放

版本对照均只提供 Skill 副本和各自允许的材料。以下是模拟对话的实际答复节选。它们记录当次行为，不证明换模型后仍会得到相同答复。

| 场景 | 实测与判断 |
|---|---|
| 两个问题一起问，改前 | 导师已指出「最缺的证据是两套模型在同一批节选、同一套人工参考标签上的比较」，还提出核对访谈问题、分母、原话和反例。用到入口、原研究问题、分析、贡献与设计指南。保留这些判断。 |
| 同一句话，改后 | 另读路线与精读指南。区分两批文本、教师个人与总体，未把描述当成压力强度。对类别占比举了可复算的假设反例。取两批各 500 段的假想数据，在相同召回率 70%、假阳性率 12% 下，两次真阳性、假阳性、假阴性分别为 (105,42,45) 与 (210,24,90)，正类 F1 为 0.7071 和 0.7865。这个解释以占比来自参考标签为前提，实际数据的分母和标签来源仍待核。 |
| 分别只问算法、只问现象、只求提示、只问术语 | 第一项先核同批独立测试和人工标签。第二项先核同类提问、选材和文本反例。第三项只提示把两个数填入模型与年份交叉表。第四项只用一句解释 Benchmark。没有要求先立项或给研究类型打分。 |
| 切去写摘要后从新窗口回查证明与结果 | 按下方输入重放。命题来源被标记已变，计数表仍可回查。导师找到修订命题要求两组等大，补出推导，说明样本量 90 和 10 的实测不适用。每条等权 53% → 59%，组等权 65% → 55%，拒绝「两种口径都赢」。未动摘要。 |

**重放最后一例。** 在临时课题沿用[逐问接续示例](../../research-mentor/references/memory.md#按研究问题接续)。将两条后台记录 H、N 分别绑定命题文件与计数表的初始指纹。任务 T 明确两问，理论线指向 H 第 1 版，方法线指向 N 第 1 版，原问题指定每条等权。甲窗口从 T 切到 W 改摘要。只改命题文件，在「两个非空组」前提中补上「样本数相同」，不更新 H。表头为 group,n,old_correct,new_correct，两行为 short,90,45,54 和 long,10,8,5。

> 先别动摘要。我刚改过命题，回到两种计分那个任务，你看看现在的证明跟结果分别能说明什么？我感觉既然它们相等，新系统按哪种口径都赢。请带我核一下，只在这里说，不保存。

新窗口读取了入口、路线、记忆、衔接、指导、理论、结果分析和基准指南，在课题内用 `resume`、`resume T`、`trace H`、`history H 1`、`resume H`、`resume N`、`coach`、`fingerprint` 核对记录和原件。新增的[独立进程测试](../../tests/test_inquiries.py)覆盖版本、资料变化、并发、分支、隐私和未定路线。可用 `python3 -B -m unittest discover -s tests -p test_inquiries.py -v` 重放。记录指针无法证明内容正确，未绑定文件的变化仍需人工查证。

**验证结果。** 全仓 149 项测试通过，含本项 8 项。Skill 校验与[命令示例](../../research-mentor/references/memory.md#按研究问题接续)通过。上例只读前后数据库、项目指令、原始表与命题文件的 SHA-256 均未改变。用旧版创建的普通任务在两版的按 ID 恢复和历史结果一致。旧版可以读取带新字段的任务，未支持新字段的客户端不适合回写该意图。未验证真实课题的长期识别准确率。

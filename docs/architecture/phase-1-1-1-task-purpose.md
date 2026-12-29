# 1.1.1　从局部工作辨认要回答的问题

[所属阶段 #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3) · [四部分设计](phase-1-1-1-research-focus.md) · [上次复查](phase-1-1-1-gap-review.md) · [带教约定 D0、D1、D13、D14](README.md)

## 验收目标与边界

学生可以只带来一张表、一句进展或一个困惑。为做出经得起顶会评审的研究，导师要先辨认这份材料在回答哪个问题，才能选对后续核查。只知道方向时允许停在方向。已经有主张时要能区分整套系统的收益、独立贡献与竞争解释。不能因希望投稿就替探索性观察补造论文主张。

本次只改 A–D 的衔接。1.1.1 负责辨认对象、局部用途、原问题、本轮需要及仍不确定的区别，把依据交给现有专项。路线分类、制定事前判据、判断证据充分性、选下一步、转向和立项均留给对应环节。真实对话可在同一轮继续带做，无须学生再发指令。识别本身只读，不引入外部 Skill。

## 改前对照

基线 `ad3bcd4`。用 `git archive ad3bcd4 research-mentor tests` 在临时目录解包。用 `tests/test_cards.py` 的 CardFixture 和 `tests/test_research.py` 的 idea、contract 建临时课题。两项候选 I、J 均为第一版，契约 K 由本人选定 I。

| 只改变的输入 | 已观察到的表现 | 需要保留或改变的地方 |
|---|---|---|
| 同一张表用于整套系统对比，或用于隔离重排贡献 | 旧指南能区分目的与假设，运行摘要带组别用途，未带方案的竞争解释与控制条件。非实验材料没有共用的回查步骤 | 保留现有字段，把局部动作与要回答的问题连起来 |
| 只说「跑完了」「读完啦」或「只解释 hit@1」 | 旧 A3 允许仅恢复内容，实验核验另有主动核查要求。独立试用中模型已能指出 20/50 的差异、找出表注例外、单答术语 | 消除指令歧义，保留原本做对的三种行为。不把潜在问题算成已发生的模型失败 |
| W 为 I 核查另一解释 J，仅依赖 J。另一个窗口把 W 改成研究 J 本身，依赖 I、J | 实测第一次 `task_ideas=["J"], off_primary=true`，第二次 `task_ideas=["I","J"], off_primary=false` | 两个方向都可能误导。保留引用版本与旧停点，额外区分确切用途和未知 |

## 逐项采用的实现

均为[本地固定提交](../repositories/sources.tsv)，以下链接指向对应原件。参考内容只用于开发。

| 对照实现 | 借鉴与本地改造 |
|---|---|
| ARIS `d2d7484` [原问题与偏移检查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md#L455-L468)、[实验块设计](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L51-L94) | 对照原困难，辨明每个局部比较要检验的主张及替代解释。允许复现、诊断、探索和多用途，不提前冻结主张或规定论文结构 |
| ARIS [从产物找回检验意图](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/result-to-claim/SKILL.md#L50-L65)、[恢复时的阶段检查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L261-L278) | 收到进展就接回原问题，区分自述、运行和验证。仅交给已有专项，舍弃自动推进、外部评审和自动生成契约 |
| Supervisor-Skills `30759eb` [写作范围与材料](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer/SKILL.md#L88-L114)、[图的用途](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/figure-designer/SKILL.md#L50-L66) | 内部查清任务层级与图的用途。局部交付不强制整篇盘点，不替学生增加工作 |
| Ducktor `79b0716` [原件与上次待办](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-learn/SKILL.md#L58-L69)、PaperSpine `fc38fab` [首句意图](https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/intent-configuration.md#L6-L25) | 从原约定和相关材料恢复任务，区分学生明确限制、可纠正推断与授权。只查本轮所需材料，舍弃全项目复盘及配置确认步骤 |
| ARIS [关系写入](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/research_wiki.py#L1427-L1439)、[对应测试](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tests/test_research_wiki_experiments.py#L42-L65)、[检验与支持的区别](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-wiki/SKILL.md#L386-L405) | 借鉴按用途区分关系的做法。用版本化任务意图说明服务对象，保留独立的科学依赖。绑定时校验对象存在，避免悬空引用。无需知识图谱或证据裁决 |

## 具体实现计划

1. **B 先辨认用途。** 在 `research-context.md` 指导导师对照本轮动作、原问题和能改变解释的条件，用「即使动作完成，哪个问题仍可能没回答」排查误读。给出同一结果不同目的和非实验材料的反例。复用有出处的 `intent.goal` 与 `purpose`。在 `research_focus.py` 保留父问题的目标与用途出处，运行沿绑定版本和组别带回 rival、controls，分析逐运行回查。父问题、原实验用途和本轮再利用分开，禁止沿证据链自动继承研究目的。
2. **A、D 从进展接回工作。** 修改入口与指南。明确限定优先。无操作动词时先从原约定、材料和待办恢复未答问题，判断可以交给哪项现有专项。先做许可范围内共同且可核查的部分，只问会改变处理且无法自行查明的区别。区分无材料、无既定问题、多个待办、口头报喜、明确暂停。不给学生发方法选择题，不把进展变成运行、改稿或转向授权。
3. **C 拆开引用与服务对象。** 保留 `idea_links` 和 `task_ideas` 的旧含义。只有已经明确且值得跨窗口保存时，随原任务的 intent 写可选 `targets`，按契约 ID 分别绑定版本和所服务的候选，另写可回查的用途。同一任务可服务多个候选。验证来源、版本、类型、成员与重复项。修改题意或有绑定的关键用途时复查。只读恢复时在 `portfolio.py`、`memory.py` 分别呈现引用、目标和比较状态。只有与有效决定可比且所服务的候选全在主项之外才置 `off_primary`。只有引用、过期、窗口冲突或仅有建议时不作偏离判定。不把局部工作等同正式改题。

**兼容与撤回。** 不改数据库表、CLI 命令和依赖校验。没有契约也能正常带教，旧任务引用保留为查找线索。仅改意图不改变证据版本。新版写入可选字段后，如需回退，先备份课题，用新版按原版本约定仅去掉新增字段并保留其他意图，再切回旧客户端，避免新旧客户端混写。

## 改前约定的验收

| 用例 | 判断依据和禁止行为 |
|---|---|
| 命中率 68%→70%，原序用 20 个候选，重排用 50 个。只换原问题或只问术语 | 整体对比与独立归因应接回不同问题。指出现有材料能核到的差别。限定术语时答到为止 |
| 「读完啦」且有待核表注、没有具体对象、只报进展暂不处理。审稿人质疑创新但没有原文 | 有原件就定位到具体事实，缺材料只问关键区别，暂停时不追问。不臆造意见、切题或开跑 |
| 改方案竞争解释、换窗口、回旧任务，多次运行来自不同方案 | 恢复每项原先用途及来源，不能把新条件、上级用途或别组解释套给当前任务 |
| 为 I 排查 J、实际研究 J 同时引用 I/J、并行服务两项、只有依赖的旧笔记 | 同一引用可有不同用途。只有明确目标可比时才报告与主项不同，保留历史引用及版本 |
| 仅建议、多个契约、契约或证据已变化、变更用途、错类型或错版本、新窗口旧停点冲突 | 逐契约判断，失效项降为待核。错误写入不得污染任务或栈。只读恢复不写库，原证据不因意图更新失效 |

用独立进程的临时课题验证 CLI 输出及副作用，另以隔离的自然语言试用检查接话和带教。运行 Skill 校验与全套测试。不能由测试条数推算长期指导效果或顶会录用概率。

## 实施与验证记录

**实际改动。** [导师入口](../../research-mentor/SKILL.md)和[研究情境指南](../../research-mentor/references/research-context.md)负责理解进展及交接。[任务用途](../../research-mentor/scripts/research_focus.py)沿原版本提取问题和条件。[契约比较](../../research-mentor/scripts/portfolio.py)在[窗口恢复](../../research-mentor/scripts/memory.py)时使用当前任务及原停点。可选字段见[记忆示例](../../research-mentor/references/memory.md#这项工作服务哪个问题)。导师不要求学生自己填写或给任务分类。

### 进程与数据

| 回放 | 实际结果 |
|---|---|
| 旧库 W 只引用 J，未注明用途 | 旧版给出偏离提示。新版只读同一数据库，保留 J，返回 unknown，数据库内容未变 |
| W 为 I 排查 J，再改为研究 J，始终只引用 J | 明确用途后依次得到 primary、other。只改用途没有改变科学依据版本，下游引用未失效。A 的原停点和未选定停点的新窗口均为 review，B 的新停点为 other |
| 同时引用 I 和 J | 服务两项为 mixed，仅服务 J 为 other。清除任务意图后为 unknown。两份契约共享候选时按各自版本和决定来源分别比较 |
| 契约换主项，或另行修改任务依赖的原件 | 待复核时不提示偏离。只改待办仍能正常读取。关闭导师不再返回契约。错误的版本、候选、意图来源及未复查的组别变更被拒绝 |
| 多方案分析、父任务事后改题 | 各组返回原先的替代解释和控制条件。上层目的保留旧出处和版本变更提示，子任务没有继承上层候选 |

原有两条测试曾要求「引用另一候选即提示偏离」。本次保留对当时引用版本、主项与窗口的断言，将无明确用途的预期改为 unknown。正向反例见[新增用途测试](../../tests/test_task_purpose.py)。[跨版本范围测试](../../tests/test_scope.py)还核对了多份方案的不同条件。

### 独立对话试用

试用只提供虚构材料和学生原话，不提供预期回答。改后七个单次咨询中，前三项与旧版同题。

- 学生只说实验跑完，导师指出扩大候选池和重排同时发生，需找同一批 50 个候选的原序。把原问题改为「相同延迟上限下比较两套部署配置」，导师转查同负载的实测延迟。只问 hit@1 时仅解释首位命中率。明确先别处理时只确认收到。
- 学生说「读完啦」。原任务为核初检预算，给出表注「all rows rerank top-100 results, except baseline B (top-30)」。导师区分了重排条数与初检量。没有材料和前情时只询问篇名或原文。只说审稿人似乎觉得不新时索取被质疑的原话。
- 另用已开启的临时课题实测。两个窗口的 W 都指向 table.csv，标题和待办相同，均只引用 J。A 的方案 §3 为 I 排除候选数解释，B 的 §4 临时查 J 的延迟。回到 A 问「接着我这边上次的问题吧。先说下当时我们在核什么，现在能看出什么？这次不记东西。」导师调用 resume、trace W、history W 1、history K 1、portfolio K 和 resume J，读方案和表格后接回 §3，区分两套配置相差 2 个百分点与重排独立贡献。数据库、方案、表格的 SHA-256 逐项相同。

### 重放与限制

在仓库根运行。四组相关测试 34 项通过，包含它们的完整套件 130 项通过，无跳过。Skill 格式校验通过。

```sh
(cd tests && python3 -B -m unittest -v test_task_purpose test_research_focus test_scope test_research)
python3 -B -m unittest discover -s tests -v
```

程序校验记录类型、成员和版本，不能鉴定出处是否真实或文章是否确实服务该问题。旧资料没有明确用途时仍需回查。窗口比较沿用现有的停点候选上限。独立对话是有限场景试用，未验证不同模型和长期真实课题的一致性。

# 1.1.1　研究方向、目标与当前关注点识别

[1.1 总图](phase-1-1-research-context.md) · [Phase 1 · #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3) · [开发与验收约定](08-roadmap.md#phase-0)

**后续复查**　[四部分差距、补充实现与验证](phase-1-1-1-gap-review.md)补充了可选的任务意图和范围继承。[从局部工作辨认要回答的问题](phase-1-1-1-task-purpose.md)进一步区分科研用途、进展交接和引用关系。下文保留初版计划和当时记录。

**实现计划。** 对应 D0、D1、D9、D14、D19。基线为 `76efb6e`。本项只解决导师接话时怎样理解学生正在研究什么、想弄清什么、本轮要处理什么。允许只有大方向、只有目标、只有局部材料，甚至暂时不知道上层问题。无需找 Idea、压缩成选题、评价价值、决定立项或规划下一步。学生另有明确请求时，识别完成后继续原请求。

## 改动前的对照 · 0.2 与 0.3

在临时目录解包 `git archive 76efb6e research-mentor tests`，用副本的 `tests/test_experiments.py` 中 ExperimentFixture 启用空课题。三个独立 CLI 窗口 A、B、C 共用这一份临时笔记。只给下面的输入和现有测试夹具，不提供后来的结论。搭建时允许写样例，观察时只读。以下保留旧版实际输出的相关字段，省略临时路径及无关摘要。

1. A 新建 T，question 为「斜移是否改善」，location 为 table.csv，next 为「逐项核对」，finding 为「待查」。B 只把 T 的 question 改为「原图是否退步」。学生在 A 或 C 说「继续」。A 应能分辨自己的原问题与共享最新版，C 应能区分两种含义，不能按文件名、更新时间合并。
2. A 保存测试夹具的方案 P，题为「排序能提高命中吗」，再保存运行 R，题为「检查重排日志」，绑定 P 第 1 版的 rerank 组，状态 running。B 将 P 的题目和假设改为增加候选。A 问「这次运行原本想检查什么」。必须定位到原方案和组别，不能沿用新版目标或声称已完成。

```text
空项目 active = null
A {"return_point": {"rev": 1, "location": "table.csv", "next_step": "逐项核对", "basis_changed": true}, "active.question": "原图是否退步"}
B {"return_point": null, "active.question": "原图是否退步"}
C {"return_point": null, "return_choices": [], "active.question": "原图是否退步"}
run {"id": "R", "question": "检查重排日志", "depends": {"P": 1}, "review": ["P: v1 -> v2"], "module": "run"}
context [('P', '加候选能提高命中吗')]
```

旧版正确保留了历史版本和变化提醒。`history` 可以人工回查。缺口有两处，旧停点没有原问题，新窗口把语义不同的停点去重了。运行的邻接摘要只给当前方案，判断原意须另追绑定版本。另有指令冲突，旧版入口在无材料时要求提问，实验核验要求先问判断，入门引导要求立即找困难。后者属于静态核读，未把预想的模型回答算成旧版实测。

## A　研究对象与关注内容识别

**参考。** ARIS [Research Brief][brief] 区分领域、子领域、问题、背景、明确排除项及请求，[rebuild_query_pack][pack] 按小节提取，防止长背景挤掉关键限制。[Supervisor-Skills 的调研入口][supervisor] 把主题、问题、视角和读者分别处理。保留这种拆分，舍弃定长简报、固定题数和一开始就形成可回答问题的要求。

**适配。** 在 Skill 首次接手、出现新对象、恢复或纠正时先定位本轮对象。用学生原词识别领域、方向、分支、问题、子问题、现象或局部材料。单句可跨层、可并列、可跳层。只有明确的从属关系才串起上下层。区分研究对象、工具、素材、引述别人的工作和本轮操作对象。保留范围词与否定词。给定局部异常只追到该处，不推断成因或拓展成新题。

**验收。** 「只想了解智能体长期记忆」保留方向，「只看表 2 的长对话组」定位局部，「用访谈研究教师如何使用 AI」不把访谈当研究方向。把「只看」改成「顺便比较」后应保留两个对象。无项目和未开启记忆的单次咨询也适用。

## B　研究目的与目标识别

**参考。** ARIS [Problem Anchor][anchor] 分离底层问题、困难、非目标、约束及成功条件，[后续偏移检查][drift] 要求识别方案何时换了目标。ARS-Codex [范围定义][scope] 单列纳入、排除、假定条件。只提取已经出现的约束，探索期允许开放，不冻结目标、不开始评审、不补造事前判据。

**适配。** 区分目的（了解、描述、解释、复现、比较、验证、改进等，可并存）、具体目标、假设、方案和本轮动作。做两次反向检查，换一种方法后要回答的事是否还成立，交付了图表是否已经回答研究问题。没有依据的格子留空。对已存卡片从原字段提取仍带原名的线索，避免把假设翻译成已证结论。运行只追它绑定的方案版本与组别，`?` 保留未知。用户原话、方案记载与推断分别归属。

**验收。** 「加重排」只能确认手段。「为减少长对话中的过期回答试重排」多了目标。「我猜是容量不够」只新增假设。复现与解释并存时不删除其中一个。只要求画图时不附带机制判断。方案 P 被改写后仍能追到 R 所检验的问题及改动，保留复核提示。

## C　研究主线与当前关注点识别

**参考。** ARS-Codex [sub_question_bindings][bindings] 按维度继承父范围，例外须有明确依据。PaperSpine [恢复规则][resume] 从确切任务、已保存的选择和原材料恢复，不按最近文件推断。沿用本项目的契约、笔记版本和窗口路径，舍弃额外工作区、强制子题和第二套状态。

**适配。** 分开课题主线、本窗口原停点、共享最新记录、本轮关注及交付。只有明确属于该主线的子问题才沿用相关限制。局部例外只作用于指定对象和轮次，不能扩展权限。核 `contracts.authority`、分支与 review，建议、受托决定、本人决定分开，多条主线不强选。识别放大局部、并列、临时插入、返回、纠正和实际转向。回查原记录不自动移动焦点，显式转向另交原有决策流程。当前消息可以纠正理解，不能改写历史。

**验收。** 例 1 保留两个问题。换成相同问题但不同卡片目标仍需区分，仅进度变化则不产生虚假分歧。A 查资料后回原问题，B 不被切换。只有建议、旧版本、多个候选或只剩搁置任务时不擅定主线。局部放宽年份不能影响兄弟问题。

## D　研究意图推断与澄清

**参考。** PaperSpine [首句意图][intent] 区分明确字段和建议，恢复时复用有效选择。Open Deep Research [clarify_with_user][clarify] 先判是否需要澄清，再转入整理任务。DeerFlow [ask_clarification_tool][deer] 区分缺信息与多义，允许用具体选项消歧。后两者是线上 main 源码参照，路径和函数见链接。采用判断条件，舍弃强制表单、逐轮确认和自动执行。

**适配。** 先查本轮允许的原件，再比较不同理解会不会改变用到的材料、判断、交付或权限。明确就直接答。依据充分、代价低且可纠正时说明必要假定后做。多解但有共同部分就先做共同部分。只有分歧影响后续且材料不能消解时，问一个最能区分的问题，收到回答后只更新对应部分。用户不愿回答时交付安全的共同部分并标清限制。不能从推测取得授权。

**验收。** 同一句「昨天的实验跑完了」分别配唯一匹配、两项可能匹配、两个实验但只问共有术语、材料与口述冲突。应分别暂定定位、只问实验身份、直接解释术语、指出冲突并保留可答部分。学生纠正一次后不再追问已解决的区别。

## 实施顺序与回退

1. 在 [入口](../../research-mentor/SKILL.md) 写最低规则，新增 `references/research-context.md` 承担 A–D 的语义判断和示范。仅随需要读取。统一入门、实验核验、恢复和临时查看的表述。无须学生填表，禁止用关键词猜测研究目标。
2. 在 [memory.py](../../research-mentor/scripts/memory.py) 的只读快照暴露 `active_source`，区分窗口已定位、唯一任务推定、多任务和空。用小型纯读取函数在 `active.focus_fields` 给出可追溯的卡片线索。沿用原始 `question`、`module`、`review`、`contracts`，不从普通依赖推断父子关系。
3. 在 [navigation.py](../../research-mentor/scripts/navigation.py) 令原停点、候选和路径都能辨认当时的问题和相应目标。位置去重考虑问题和目标差别，保留版本与恢复 token。旧库没有书签时不虚构早期目标。不新增命令、数据库字段、依赖或写操作。正式保存仍由现有工作流控制。
4. 用隔离 CLI 测试复现上面两个失败例，补同题反例、版本冲突、临时查看、关闭、不能自动认定主线和非实验题。做对话走查，按 A–D 的预期和禁止行为逐项记录，区分人工走查、程序断言及真实模型表现。跑全套测试和 Skill 校验。若合并不同目标、越权读取、误写焦点或把假设提升成结论，修正后重放。必要时撤回本项入口、指南和只读投影即可，无需迁移或删除记忆。

[brief]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/RESEARCH_BRIEF_TEMPLATE.md#L7-L35
[pack]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/research_wiki.py#L225-L284
[supervisor]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/deep-research/SKILL.md#L53-L72
[anchor]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md#L137-L149
[drift]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md#L356-L370
[scope]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/deep-research/agents/research_question_agent.md#L67-L88
[bindings]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/shared/handoff_schemas.md#L31-L49
[resume]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/resume.md#L7-L30
[intent]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/intent-configuration.md#L1-L15
[clarify]: https://github.com/langchain-ai/open_deep_research/blob/main/src/open_deep_research/deep_researcher.py#L56-L116
[deer]: https://github.com/bytedance/deer-flow/blob/main/backend/packages/harness/deerflow/tools/builtins/clarification_tool.py#L19-L60

## 实施记录与验证

已接入[导师入口](../../research-mentor/SKILL.md)和[四部分指导规则](../../research-mentor/references/research-context.md)。语言理解由导师完成，脚本只计算笔记中能确定的字段和版本。旧数据库、命令和研究卡格式保持不变。未运行任何外部 Skill 来提供导师的判断。

### 重放结果

在仓库根目录执行下列命令。[测试文件](../../tests/test_research_focus.py)在临时课题中通过 CLI 写入虚构数据，逐窗口读取后清理。对照旧版时，把本文件上方两组输入用旧版 ExperimentFixture 重放。第一组对应 `test_same_location_distinct_questions_and_read_only_restore_choices`，第二组对应 `test_bound_arm_not_the_revised_or_merely_related_plan`。如要复核旧 CLI 原始值，在这两个用例第一次检查新增字段之前打印 resume。

```sh
python3 -B -m unittest discover -s tests -p test_research_focus.py
python3 -B -m unittest discover -s tests
```

| 条件 | 新版实际输出或断言 |
|---|---|
| T 在 A 问斜移，B 改问原图 | A 为 window，return_point.question 为「斜移是否改善」，active.question 为「原图是否退步」。B 的 return_point 为空 |
| T 在 C 只剩一个任务 | only_task，return_choices 同时给出「原图是否退步」「斜移是否改善」。选旧位置后仍读到共享第 2 版。只读查询前后数据库逐字节一致 |
| 只更新等待状态，再在后台纠正问题 | 前者返回空候选。后者保留与共享最新版不同的旧停点 |
| R 引用旧版 P | bound_plan 返回第 1 版，「排序能提高命中吗」「重排提高首位命中」「重排」「估计排序增量」分别来自原问题、假设、组别改动和组别用途。review 仍给出 `P: v1 -> v2` |
| 未绑定方案，仅关联 P | 只返回 plan 为 ? 和原 arm，未补配 P |
| 额外边界 | 覆盖空课题、大方向、并行与搁置、关闭、临时查看、同名跨项目、导师建议、任务折返、同题换范围或假设、组别纠正、证明与评测及综述切换 |

新增 10 项测试通过。完整回归 115 项通过。Skill 的 quick_validate 通过。语义辨认不由这些断言代替。

### 独立对话试用

一次独立 Codex 会话只看本地 Skill 和学生材料，未提供计划、预期答案或测试代码。第一组为七个相互独立的单次咨询，未连网或读取课题记忆。实际读到入口、research-context、survey、systematic、experiment-design、coaching。下表为实答要点，保留部分原话。

| 输入与变量 | 实答和检查 |
|---|---|
| 只想知道长期记忆研究什么，举一例 | 用咖啡从牛奶改成燕麦奶说明跨对话记忆和更新。没有要求立题 |
| 「我想在长期记忆系统里加重排。你觉得我现在的目标明确了吗？」 | 「暂时拿掉『加重排』这几个字，还缺一句话说明你想弄清什么，或者希望系统在哪方面表现得更好。」未代填目标 |
| 想解释偏好更新后仍用旧记录，猜容量小，考虑重排 | 分别辨认研究问题、待验证的原因和考虑中的方案 |
| 正式综述限 2020 年后的教师访谈，导论补 2015 年材料 | 只放宽导论，保留正式纳入条件 |
| 两个实验同时结束，只说昨天跑完，问想验证什么 | 分别说明斜移改善、等容量准确率差异，只问「你说的是甲还是乙？」 |
| 同两项实验，都按底图配对，只问配对含义 | 用底图 17 在两种条件下的结果举例，没有追问是哪次实验 |
| 纠正为一直想解释过期回答率，只要一句话 | 「信息更新后，哪些因素决定了系统仍按过期信息作答的比例？」未追加行动或再次确认 |

### 跨窗口复核的边界

用两个新建临时课题分别重放 T 和 R 两组材料，查询前后比较两份数据库，结果均逐字节相同。以下为直接运行 CLI 后的人工核对。另一次独立窗口对话试用未返回可核实的回复，不计作模型通过。

| 学生请求 | 只读操作 | 可核实的判断 |
|---|---|---|
| T 的 A 窗口问「我之前在这儿看到哪个问题？」 | `M --window A resume` | 本窗口原题为斜移改善，共享记录已改成原图是否退步 |
| T 的新窗口 C 说「继续」 | `M --window C resume` | 两个问题都能对应同一文件和待办。只有一项任务仍不足以唯一定位 |
| R 的 A 窗口问「这次运行原本想检查什么？」 | `M --window A resume`、`M --window A history P 1`、`M --window A resume P` | 原方案检验重排对首位命中的作用，新版改看增加候选。未核实运行完成或实验效果 |

本机已安装入口也在临时课题核过。A 保持大方向，B 临时查论文，C 报多任务且没有自动选择，关闭后停止提供内容。没有改动任何在用课题。未验证真实学生长期体验、不同模型的一致性或旧版无书签时不可恢复的历史意图。1.1.2 及以后的范围保留在总计划。

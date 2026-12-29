# 1.1.1　四部分差距复查

[原实现计划](phase-1-1-1-research-focus.md) · [1.1 总图](phase-1-1-research-context.md) · [Phase 1 · #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3)

## 改动前的口径和范围

基线 `6fcc2a6`。只检查导师能否辨认方向、目标、主线和当前请求。每行的已有项和待补项按**能单独举出反例的一种行为**计数。已有规则但在换窗口后无法还原、或只靠人工翻阅才能消除已知误导的，列为待补。数字描述下列具体检查点，不代表仓库总体成熟度、模型准确率或上游也实现了这里的全部场景。

| 部分 | 已有行为 | 本轮需要补的行为 | 原有 / 选取 |
|---|---|---|---|
| A 对象与关注内容 | A1 接受任意粒度。A2 分清研究对象、工具和论文观点 | A3 长材料中保留视角、对象和排除项及其出处。A4 同名同版资料可按来源区分 | 2 / 4 |
| B 目的与目标 | B1 分开目的、方案、假设和动作。B2 运行可回原方案和组别 | B3 检查代理指标是否偷换目标。B4 方案只改控制条件或判据仍能辨认。B5 分析汇总能追到多次运行各自的原意 | 2 / 5 |
| C 主线与当前关注 | C1 区分窗口、共享版和临时任务。C2 分开建议、本人和受托决定 | C3 局部范围例外跨窗口不污染兄弟任务。C4 父范围变化后保留旧限制并提示复核。C5 沿实际绑定版本判断分支，排除候选池造成的假关联 | 2 / 5 |
| D 意图与澄清 | D1 能直接回答或有共同答案时先答。D2 阻塞时只问关键区别，接受纠正 | D3 在历史停点标出具体差异，多项任务同名时给出可区分线索。D4 用原请求和澄清答案消解缩写、代词和省略，防止重复问或丢失限制 | 2 / 4 |

## 逐项依据与取舍

### A　先找上下文里最容易丢失的内容

ARIS [rebuild_query_pack][pack] 按标题单独取问题、约束、方向和非目标，并在没有匹配标题时回到正文。[Supervisor-Skills][sup] 分开主题、角度与目标读者。原指南保留了粒度，但对很长的材料和同名原件缺少检查。先核目录、目标段、排除段与修订处，回查原句，标明是谁的范围。普通任务有实质进展时可随原记录保存有出处的意图。精读补 source。放弃固定题数、全目录扫描和只截正文开头，避免把背景或同名论文当成当前对象。

### B　对照原目标看变化落在哪一层

ARIS [Problem Anchor][anchor] 保留瓶颈、非目标、限制与成功条件，[Anchor Check][check] 在改法出现后检查还在解决什么。将问题改写前后并列，区分最终目标与代理指标、局部诊断与实际改题。按原文保留已有控制条件、组别用途和判据。分析仅沿 analysis → run → plan 的绑定版本查用途。缺方案保留未知，不从结果反推目标。不给探索问题强加成功线，也不启动审稿循环。

### C　分清范围继承和证据引用

ARS-Codex [研究问题说明][rq] 和 [E4 核对][e4] 逐维继承父范围，有批准才替换对应维度。无上层依据时留空，偏离提示只用于复核。PaperSpine [任务恢复][resume] 核同一任务、版本和绑定输入。沿用任务已有版本，用明确的父任务版本表达范围关系。局部例外附确认出处，同时保留父问题，父范围更新不改历史。另行修复契约摘要跟随最新依赖的误判。引用某次取舍不代表正在研究所有候选。普通关联、研究范围和证据引用互不推导。

### D　让同一句短回复能接回正确的问题

[PaperSpine][intent] 区分陈述与建议，改变时只重查受影响项。[Open Deep Research][clarify] 利用已有回答，保留原请求中已知偏好，未说明的维度保持开放。[DeerFlow][deer] 区分缺信息、多义和风险确认。恢复时告诉导师区别在哪个字段，答复只补相应缺口，必要时回到同一版图注或定义。舍弃遇缩写必问、无条件追问一整套表单及把目标确认视为执行授权。线上来源按 main 对照，本地仓库用固定提交。

## 0.2 和 0.3　隔离副本重放

使用 `git archive 6fcc2a6 research-mentor tests` 解包到临时目录。用 ExperimentFixture 在临时课题中建样例，观察时只执行 resume。以下为实际返回值节选。未运行旧版对话的部分只作指令审阅。

- A　用 CardTests.reading() 新建 T，B 窗口只把 alpha.md 改为 beta.md。C 窗口 `return_choices = []`，两份同名资料合并。
- B　用 ExperimentFixture.plan() 新建 P，B 只改 criterion。A 的旧停点给出 `basis_changed = true`，focus_fields 只有 hypothesis、unit、split、metric，没有具体变动项。
- C　已确认候选 I。W 引用 A 第 1 版，A 第 1 版引用 I，后改为引用 J。旧摘要为 `review = ["A: v1 -> v2"], task_ideas = ["J"], off_primary = true`。改为只引用契约 K 后给出 `task_ideas = ["I","J"]`。
- D　新窗口多任务返回 `multiple_tasks`，含 focus_fields 的任务选项为 `[]`。这是摘要缺失，完整记录仍可逐条读。

## 实施与验收约定

1. 保留原命令、SQLite 表和普通任务兼容。允许在原有 save 和 card 正常保存实质进展时附加可选 intent，既有任务无须补录。只读识别、临时例外、推断、单次咨询不写。任务意图只用于定位，不充当证据、主线授权或验收结论。
2. 任务范围用明确的版本、维度、例外出处核对，拒绝自指、无效父任务和无依据的覆盖。窗口旧记录与共享新版分别还原。仅进度变化不提示换题。实际改题仍按原任务和研究契约流程处理。
3. 复测原例并加入同源、同范围、未绑定、不同版本、并列、无权限、仅状态变化等反例。验证旧课题、关闭开关、只读无写入和完整套件。语义判断另行试用，不按测试条数换算教学质量。回退时保留原笔记和版本，旧版能读原字段，但旧写入程序不会保留新增可选字段，须先备份并避免混用写入版本。

[pack]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/research_wiki.py#L225-L293
[sup]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/deep-research/SKILL.md#L53-L75
[anchor]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md#L137-L149
[check]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md#L459-L475
[rq]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/deep-research/agents/research_question_agent.md#L67-L88
[e4]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/academic-pipeline/references/claim_verification_protocol.md#L99-L107
[resume]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/resume.md#L37-L64
[intent]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/intent-configuration.md#L17-L61
[clarify]: https://github.com/langchain-ai/open_deep_research/blob/main/src/open_deep_research/prompts.py#L9-L62
[deer]: https://github.com/bytedance/deer-flow/blob/main/backend/packages/harness/deerflow/tools/builtins/clarification_tool.py#L19-L60

## 改后验证

原有 8 项行为继续保留。本轮对 10 处缺口做了实现和反例验证。语义判断的依据是样例试用，程序检查的依据是版本数据、CLI 返回值和状态变化。

| 编号 | 新行为与复测结果 |
|---|---|
| A3 | [接手规则](../../research-mentor/references/research-context.md)优先核对象、限定、读者与修订，任务可带有出处的意图。独立试用从重复背景之后的修订说明找到了初次使用者、判断错误原因、工业设计学生和不评估自动纠错四项内容 |
| A4 | 原例 C 窗口得到 alpha.md 和 beta.md 两个位置，旧记录 changed_focus 为 source |
| B3 | 面对「命中率升了，能否说过期回答减少」，导师给出仍可能回答旧偏好的反例，保留原目标 |
| B4 | 改前后的判据均可找回，原例旧停点 changed_focus 为 criterion。只换控制条件也能区分 |
| B5 | [范围与目标提取](../../research-mentor/scripts/research_focus.py)在两份方案及两次运行被修订后仍列出原组别、角色、各自假设。未知方案未补配。结果和命令未混入组别目的 |
| C3 | 三层任务在局部放宽年份，新分支只补地区。兄弟任务保留原年份和对象。缺批准出处、错维度、循环引用和跨类型引用均被拒绝 |
| C4 | 父任务仅改待办不报警。范围修改后，旧任务保留绑定条件并指出新版本。真实 CLI 试用前后，临时课题的数据库内容逐字节相同 |
| C5 | [分支追溯](../../research-mentor/scripts/portfolio.py)重放 W → A 第 1 版 → I 后返回 `task_ideas = ["I"], off_primary = false`，保留 `A: v1 -> v2`。只引用 K 时返回空数组。相同问题换分支保留两个停点 |
| D3 | [停点比较](../../research-mentor/scripts/navigation.py)给出具体变化项。原例 A、P、T、W 均能在 options 查看范围摘要。仅更新意图可以显出 goal 和具体范围维度，不产生证据变化 |
| D4 | 已知旧选项次序时，学生说「第二个」后按原顺序核对表 2 的 AP。看不到原顺序时，导师只追问两项实际问题的区别 |

### 重放方式

在仓库根运行下列命令。新增 [8 项临时项目测试](../../tests/test_scope.py)通过，包含原有测试的全仓回归共 123 项通过。Skill 格式校验通过。

```sh
python3 -B -m unittest discover -s tests -p test_scope.py
python3 -B -m unittest discover -s tests
```

**对话试用。** 独立 Codex 会话未获得验收答案。先试对象与读者、代理指标、已知和未知选项顺序、历史范围五个咨询。再给临时课题 A 窗口、B 更新后的主方案及一份长讲义。试用实际调用 resume、history S 1、resume S 和读取讲义。导师找回了旧版成人样本限制及新版的变化，但将「场景不限线上线下」说成了「用的是线上和线下两种场景」，措辞可能误报实际采集。补充「允许范围与实际覆盖分开」后，改以本科生访谈、讨论段获准扩展到研究生且无样本清单复测。实答为「目前无法确认实际访谈了哪些群体」，没有声称两组均已覆盖。

**适用边界。** 仅补 1.1.1。新增字段的[写入和回查约定](../../research-mentor/references/memory.md#保存任务意图)沿用现有笔记。程序按同名维度和所记出处核查，无法鉴定批准真伪、自动识别同义维度或从缺失记录还原意图。需导师回查原话。没有跨项目共享这些范围。样例不验证长期学习效果。

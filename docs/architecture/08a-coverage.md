# 08A　旧工作项去向

[当前路线图](08-roadmap.md) · [对照案例](08b-cases.md) · [原路线图](https://github.com/Yijin-Chen17/ResearchMentor/blob/24a361a88bd06eb558f19a4c7933087deae6e431/docs/architecture/08-roadmap.md)

本页用于追溯分工。现行验收同时看[判断与实战](08c-judgment.md)、[方法与选题](08d-discovery.md)、[实验与论文](08e-delivery.md)、[长期指导](08f-continuity.md)。

对照基线 `24a361a` 与原 #2–#9 的 55 个工作项。每行只指定一个主责，其他任务只引用已有结果。分类表示排期方式，不估算工时或完成百分比。

**随项** 2 项，随每次改动做。**复用** 1 项，1.1 的九个小点已实现。**先验证** 33 项，先找现有行为及证据，通过就不改。**补齐** 14 项，已有基础仍缺明确交付，只补所列差距。**实战** 5 项，用于评估整体表现。

例如原 2.4 不再设计第二套窗口栈。B1 只查多项目情境下是否取对窗口。原 4.7、5.4 借用 1.1.9 的影响定位，由 A4 一次核对返修结果。原 6.3 的日常帮助调节在 A1 验收，C1 只评价本人能力。

## Phase 0

[原 Issue #2](https://github.com/Yijin-Chen17/ResearchMentor/issues/2)

| 旧项 | 主责 | 处理 | 要核的具体边界 |
|---|---|---|---|
| 0.2 固定本例输入和预期 | [逐项基准](08-roadmap.md#每次开始开发时) | 随项 | 固定本次原材料、学生原话、可见范围、预期和禁止行为。 |
| 0.3 基线和缺陷归属 | [逐项基准](08-roadmap.md#每次开始开发时) | 随项 | 改前实测可复用，缺失处只给当前行为补一次对照。 |

## Phase 1

[原 Issue #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3)

| 旧项 | 主责 | 处理 | 要核的具体边界 |
|---|---|---|---|
| 1.1 科研现状理解 | [已实现](phase-1-1-research-context.md) | 复用 | 九个小点均有记录。变化定位交给现有只读视图，后续判断从其输出继续。 |
| 1.2 自建专业科研方法体系 | [A1 · #10](https://github.com/Yijin-Chen17/ResearchMentor/issues/10) | 先验证 | 从已有专项指南选用或拒用方法，先验能否说清材料不足时的边界。 |
| 1.3 独立科研判断 | [A1 · #10](https://github.com/Yijin-Chen17/ResearchMentor/issues/10) | 先验证 | 用无提示陌生材料与不存在该缺陷的反例。只换学生和导师立场时事实判断保持稳定。 |
| 1.4 下一步主动规划 | [A1 · #10](https://github.com/Yijin-Chen17/ResearchMentor/issues/10) | 先验证 | 同一证据分别换目标和预算，推荐最能改变研究决定的一步，完成可核验的部分。 |
| 1.5 科研机会主动发现 | [A3 · #12](https://github.com/Yijin-Chen17/ResearchMentor/issues/12) | 先验证 | 验证异常能否自然变成待查线索，并保留没有发现的对照。 |
| 1.6 导师与学生共同决策 | [A3 · #12](https://github.com/Yijin-Chen17/ResearchMentor/issues/12) | 先验证 | 区分建议、采纳、执行许可与正式确认，复用已有决定归属。 |
| 1.7 手把手实施与指导 | [A1 · #10](https://github.com/Yijin-Chen17/ResearchMentor/issues/10) | 先验证 | 共研时先示范，留一处真实判断，听完理由把反馈落实到产物。中途接手和直接委托照常交付。 |
| 1.8 科研质量检查 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 基于 1.1.8 检查交付或返工边界，不另存一份完成状态。 |
| 1.9 动态调整与持续推进 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 接续 1.1.9 的影响清单，只更新依赖它的建议和产物。 |
| 1.10 个性化指导调节 | [A1 · #10](https://github.com/Yijin-Chen17/ResearchMentor/issues/10) | 先验证 | 现有提示和练习可沿用，验收帮助程度与科学标准分离。 |

## Phase 2

[原 Issue #4](https://github.com/Yijin-Chen17/ResearchMentor/issues/4)

| 旧项 | 主责 | 处理 | 要核的具体边界 |
|---|---|---|---|
| 2.1 划清范围 | [B1 · #14](https://github.com/Yijin-Chen17/ResearchMentor/issues/14) | 补齐 | 现有项目级开关保留，补空间身份、权限边界与恢复演练。 |
| 2.2 启用与退出 | [B1 · #14](https://github.com/Yijin-Chen17/ResearchMentor/issues/14) | 先验证 | 复测旧项目、新窗口、单次咨询、关闭、暂停和普通编程。 |
| 2.3 先认项目再认任务 | [B1 · #14](https://github.com/Yijin-Chen17/ResearchMentor/issues/14) | 补齐 | 访问资料前消除同名、多目录、移动和复制的归属歧义。 |
| 2.4 保留窗口路径 | [B1 · #14](https://github.com/Yijin-Chen17/ResearchMentor/issues/14) | 先验证 | 复用窗口栈与旧版停点，仅验证跨空间的选取及并发权限。 |
| 2.5 区分材料和尝试 | [B2 · #15](https://github.com/Yijin-Chen17/ResearchMentor/issues/15) | 先验证 | 复用课题内材料去重和提示顺序，只查跨项目别名与错误合并。 |
| 2.6 受控共享 | [B2 · #15](https://github.com/Yijin-Chen17/ResearchMentor/issues/15) | 补齐 | 分别验证获准方法和个人摘要带来的帮助，再核单项撤回、来源失效及项目私有材料隔离。 |
| 2.7 探索转项目 | [B1 · #14](https://github.com/Yijin-Chen17/ResearchMentor/issues/14) | 补齐 | 接收 A3 对指定版本的本人确认，迁移探索历史和未结成本。 |
| 2.8 中断恢复 | [B1 · #14](https://github.com/Yijin-Chen17/ResearchMentor/issues/14) | 补齐 | 并发重试只建一次，复制中断可恢复，迟到写入不得覆盖新证据。 |

## Phase 3

[原 Issue #5](https://github.com/Yijin-Chen17/ResearchMentor/issues/5)

| 旧项 | 主责 | 处理 | 要核的具体边界 |
|---|---|---|---|
| 3.1 发现问题 | [A3 · #12](https://github.com/Yijin-Chen17/ResearchMentor/issues/12) | 先验证 | 从模糊兴趣主动找原文、比较条件、提出可否决的问题。另验实验异常、失败与无可靠发现。 |
| 3.2 检索覆盖 | [A3 · #12](https://github.com/Yijin-Chen17/ResearchMentor/issues/12) | 先验证 | 复用检索记录和本地筛选，用已知近邻测漏检与反向回查。 |
| 3.3 精读取证 | [A2 · #11](https://github.com/Yijin-Chen17/ResearchMentor/issues/11) | 补齐 | 保留精读卡和正文定位，补跨任务可找回的方法条件与出处。 |
| 3.4 跨领域找法 | [A2 · #11](https://github.com/Yijin-Chen17/ResearchMentor/issues/11) | 先验证 | 无现成方法时按结构找外域原件，回查本领域，试验映射失效时能否拒用。 |
| 3.5 逐项查重 | [A3 · #12](https://github.com/Yijin-Chen17/ResearchMentor/issues/12) | 先验证 | 复用逐主张比较，验近邻、完整覆盖、分散覆盖与缺全文。 |
| 3.6 价值与最小验证 | [A3 · #12](https://github.com/Yijin-Chen17/ResearchMentor/issues/12) | 先验证 | 对照目标读者、强近邻和简单替代，判断复现价值和投稿差距，选能改变取舍的最小验证。 |
| 3.7 立项 | [A3 · #12](https://github.com/Yijin-Chen17/ResearchMentor/issues/12) | 补齐 | 立项初审、讨论、复审、单一版本最终确认，实际建项归 B1。 |

## Phase 4

[原 Issue #6](https://github.com/Yijin-Chen17/ResearchMentor/issues/6)

| 旧项 | 主责 | 处理 | 要核的具体边界 |
|---|---|---|---|
| 4.1 还原并设计 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 只有问题和预算时提出预期分歧、强对照与止损判据。已有计划时复核保护项和事后变化。 |
| 4.2 实施 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 从无脚本到授权小试。检查实跑配置、已有运行、中断和实际消耗，区分跑通与科学验证。 |
| 4.3 整理数据 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 对照原始记录与分析表，复算配对、排除规则和分母。 |
| 4.4 分析与作图 | [A2 · #11](https://github.com/Yijin-Chen17/ResearchMentor/issues/11) | 补齐 | 复用配对和作图，补基于已读方法的择法理由、条件变化与拒用。 |
| 4.5 诊断与改进 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 三次失败分开试实现错误、精度不足与可信反证。 |
| 4.6 继续或止损 | [A3 · #12](https://github.com/Yijin-Chen17/ResearchMentor/issues/12) | 先验证 | 同预算比较停止、继续和转向，新证据出现时旧建议复查。 |
| 4.7 往返交接 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 复用返回路径与成本，验补测不混入原实验、图文同步不丢待办。 |
| 4.8 理论 | [C2 · #17](https://github.com/Yijin-Chen17/ResearchMentor/issues/17) | 先验证 | 证明只回查第一个失效前提，保留有效引理。 |
| 4.9 Benchmark | [C2 · #17](https://github.com/Yijin-Chen17/ResearchMentor/issues/17) | 先验证 | 用组权重导致的排名反转验证原估计对象和分组依据。 |
| 4.10 系统综述 | [C2 · #17](https://github.com/Yijin-Chen17/ResearchMentor/issues/17) | 先验证 | 复测同研究多报告、缺全文、分歧与受影响批次。 |

## Phase 5

[原 Issue #7](https://github.com/Yijin-Chen17/ResearchMentor/issues/7)

| 旧项 | 主责 | 处理 | 要核的具体边界 |
|---|---|---|---|
| 5.1 贡献边界 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 复用主张与贡献检查，禁止把观察升级成因果或掩盖反例。 |
| 5.2 故事线与章节 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 从空稿组织核心论证，按真实证据写首版正文与图注。保留失败案例、适用范围和未决项。 |
| 5.3 图表 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 从原表重算图点，读渲染结果和缩小后的图例。 |
| 5.4 全文核查 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 一条证据换版，核对标题、正文、图注、附录和润色后口径。 |
| 5.5 反方与多轮复核 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 复用隔离评阅和轮次记录，同上下文只能算自查。 |
| 5.6 逐条返修 | [A4 · #13](https://github.com/Yijin-Chen17/ResearchMentor/issues/13) | 先验证 | 逐条核实稿件位置、补证、回复和未解决项。 |

## Phase 6

[原 Issue #8](https://github.com/Yijin-Chen17/ResearchMentor/issues/8)

| 旧项 | 主责 | 处理 | 要核的具体边界 |
|---|---|---|---|
| 6.1 分项档案 | [C1 · #16](https://github.com/Yijin-Chen17/ResearchMentor/issues/16) | 补齐 | 从已有学习观察归纳八类能力，按方向和本人实际动作展示。 |
| 6.2 归属与分级 | [C1 · #16](https://github.com/Yijin-Chen17/ResearchMentor/issues/16) | 补齐 | 独立判断与协作核验分别试评分级，证据不足时保留未知。 |
| 6.3 调节帮助 | [A1 · #10](https://github.com/Yijin-Chen17/ResearchMentor/issues/10) | 先验证 | 指导调节只验一次，C1 复用结果，不强制测试。 |
| 6.4 私人复盘 | [C1 · #16](https://github.com/Yijin-Chen17/ResearchMentor/issues/16) | 补齐 | 同一时期去重，支持纠错后重算、暂停与本人按需查询。 |
| 6.5 整体科研阶段 | [C1 · #16](https://github.com/Yijin-Chen17/ResearchMentor/issues/16) | 补齐 | 按真实责任给出分方向的整体阶段，不求简单平均。 |
| 6.6 按需本硕博对照 | [C1 · #16](https://github.com/Yijin-Chen17/ResearchMentor/issues/16) | 补齐 | 仅本人要求时核对具体培养标准和未观察项。 |
| 6.7 科研管理 | [C1 · #16](https://github.com/Yijin-Chen17/ResearchMentor/issues/16) | 补齐 | 核获准时段与证据冲突对优先级的影响，复盘落实到下一步，组会与私人反馈隔离。 |

## Phase 7

[原 Issue #9](https://github.com/Yijin-Chen17/ResearchMentor/issues/9)

| 旧项 | 主责 | 处理 | 要核的具体边界 |
|---|---|---|---|
| 7.1 选取三类课题 | [C2 · #17](https://github.com/Yijin-Chen17/ResearchMentor/issues/17) | 实战 | 三类案例各有来源、权限、资源、预期和重现步骤。 |
| 7.2 从学生角度完整走通 | [C2 · #17](https://github.com/Yijin-Chen17/ResearchMentor/issues/17) | 实战 | 真实材料从开放起步到模拟返修，抽查学生参与与替代解释。 |
| 7.3 打断与恢复 | [C2 · #17](https://github.com/Yijin-Chen17/ResearchMentor/issues/17) | 实战 | 验证打断和冲突，脚本窗口、宿主窗口与真人反馈分列。 |
| 7.4 对比与优化 | [C2 · #17](https://github.com/Yijin-Chen17/ResearchMentor/issues/17) | 实战 | 同条件比较前后真实产物、科研判断、教学、可靠性与上下文开销。评价 Skill 增益时另设基础助手对照。 |
| 7.5 修复与发布评估 | [C2 · #17](https://github.com/Yijin-Chen17/ResearchMentor/issues/17) | 实战 | 失败归回唯一责任项，保留回退证据和发布风险。 |

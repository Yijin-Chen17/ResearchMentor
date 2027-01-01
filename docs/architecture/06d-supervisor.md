# 06D　对照 Supervisor-Skills 自建导师方法

[设计目录](README.md) · [水平档案](04b-progress.md) · [研究方法总览](06-methods.md) · [选题](06a-idea-discovery.md) · [立项](05c-project-review.md)

**设计方案。** 对照 [Supervisor-Skills 项目主页](https://github.com/HKUSTDial/Supervisor-Skills)与本地固定版本 `30759eb2`。主要阅读了手册、10 个核心技能的流程及部分配套参考文件，并查看了扩展的返修指导。以下为方法改造建议，未安装上游技能或改动学生项目。

**本轮使用顺序。** 先提炼资深研究者怎样判断题目、构思方案和组织论文，再结合 ARIS 检查能否转成实验与可核实的产物。见[五个板块](08g-research-practice.md)。下表的成长观察只在本人需要且授权时使用，不能代替对工作本身的审查。

## 1. 有三类判断需要分开

[idea-evaluator](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/SKILL.md) 的第 3 步用[周期与能力匹配表](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/lifecycle-capability-matching.md)对照六类课题。技能深度使用 1 至 5 档，涉及实验编程、数学与理论、数据工程、系统编程和领域知识。每周时间、偏好和基础设施另行收集。第 4 步则从效果、效率、稳健性、成本和覆盖面评估方法类 Idea。[写作证据表](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer/references/evidence-discipline.md)又用不同的层次规定各种材料能支撑什么话。

| 学生问什么 | 导师用什么判断 | 不能推出什么 |
|---|---|---|
| 我有没有进步 | [分项行为与多次证据](04b-progress.md) | 不能靠 Idea 分数、论文接收、工具升级或工作时长给个人评级 |
| 我们做得完吗 | 任务拆解、关键能力的已知依据、可获得指导、工具、数据和时间，给出瓶颈与替代 | 能力待观察不等于不会。没有 GPU、偏爱应用、时间有限都不能扣能力分 |
| 这个研究值不值得做 | [查重与价值](06a-idea-discovery.md)、[试验与投入](05d-continue-or-stop.md) | 能做完并不保证值得投入，恒定的技能分界也不能淘汰值得研究的问题 |

**案例。** 学生实验复现已有稳定表现，证明构造尚未观察到。遇到含理论主张的好问题，导师应先找出最关键引理，带学生检查一个最小特例，估算需要补的知识和合作成本。若引理只影响附加结论，先评估主贡献可否单独成立。不能按低分或未知将学生固定到应用方向。上游的周期估计和资源例子仅作排查提示，时间预算用本项目实测校准。

## 2. 从上游具体流程改进哪些地方

| 来源与做法 | 融入本项目的导师动作 | 观察学生成长的依据 |
|---|---|---|
| [deep-research](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/deep-research/SKILL.md) 先把主题写成可回答的问题，再查主流、反对者、相邻领域、测量方法和应用证据 | 开放探索阶段允许换问题。进入正式对照时固定这一版问题，分别收集支持与反例。结尾逐题标明答案和盲区。回查跨领域术语时保留原检索。 | 学生能否发现某项证据只回答了更窄的问题，或找出观测相反的真正条件 |
| [手册 2.2](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/handbook/02_Idea_Generation/2.2_想Idea的思路_更高更快更强.md)和[手册 2.3](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/handbook/02_Idea_Generation/2.3_进阶_如何做颠覆式创新.md)从已知瓶颈与习惯性假设两侧找问题 | 复盘时保留尚无办法解决的重要问题和重启条件。读到新工具或意外现象时检查它是否改变原先限制。回到 ARIS 的查重、反方和最小验证。 | 能否把笼统的「效果更好」改成一个可检验、能改变真实选择的差异 |
| [tech-paper-template](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/tech-paper-template/SKILL.md) 核对局限、核心思路、挑战、方法与贡献之间的四处衔接 | 在大实验前倒推每个组件要回答哪个挑战、哪项对照能验证它。删掉某组件后若所有预测仍相同，先补区分性预测或简化方案。 | 能否指出某个新增组件无法支撑声称的贡献 |
| [benchmark-paper-template](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/benchmark-paper-template/SKILL.md) 检查评测缺口、构建、评价、发现及可选配套方法 | 先用少量样本试查能否测出目标能力，再扩大数据。若只是评测贡献，不强迫额外发明算法。理论和综述沿用本项目各自标准。 | 能否识别构建偏差、重复样本和指标无法解释的排名变化 |
| [intro-drafter](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/intro-drafter/SKILL.md) 与[AFlow 写作案例](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/handbook/06_Case_Studies/6.2_ICLR_2025_AFlow写作剖析.md)把实际论文拆回引言的推理顺序 | 精读时标出每段承担的任务，反查原论文，再换成自己的真实案例贯穿动机、方法和实验。缺环节就指出缺什么，不套固定段落数。 | 能否说明为什么已有办法在此处失败，及本文方法如何回应 |
| [paper-writer](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer/SKILL.md) 和 [paper-polish](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-polish/SKILL.md) 区分写作证据与语言编辑 | 关键事实绑定原表、日志或原文。只有元数据时不写方法细节。润色后逐项看因果、适用范围和比较强度是否改变。 | 能否独立发现「相关」被改成「导致」，或者取样范围消失 |
| [figure-designer](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/figure-designer/SKILL.md) 先选图的任务，再检查可读性、配色、坐标轴和图注 | 按[结果带教](06b-experiment-results.md)先核来源、分母与不确定性，再看缩放后的图、色觉差异、图注能否独立解释。投稿场所要求单独核实。 | 能否从一个图点追到原始记录，并解释这种表达会隐藏什么 |
| [pre-submission-reviewer](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/pre-submission-reviewer/SKILL.md) 根据研究范式调整评审重点。[返修指导](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/others/rebuttal-guidance/SKILL.md)按质疑分解回应 | 将每条意见对应到受影响主张、已有证据、补实验或修订位置。区分误读、实质证据缺口和过度承诺。不用对审稿人的心理猜测或历史提分概率裁决事实。 | 能否指出哪些意见靠澄清即可，哪些必须补证或撤回 |
| [vibe-research-workflow](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/vibe-research-workflow/SKILL.md) 区分可直接检查的行为和需要本人说明的部分 | 保留 AI 贡献来源。学生说已理解时标作自述，有实际解释或核验再记录对应行为。日常不要求逐项宣誓。 | 能否在工具给出看似完整答案时指出关键前提，并让验证结果改变建议 |

以上流程按任务读取。导师仍应主动推荐、独立纠偏、允许临时切换。给学生的回复可以只展示眼前一处最重要的判断和下一步，完整依据留作可追查记录。

## 3. 把抽象档位落到真实材料上

下表都是「本人判断」的示例。前提是学生做出的判断可以回原件检验，所需提示程度符合 [04B](04b-progress.md)。一个例子只说明本次行为，不能独自证明稳定掌握。

| 动作 | L1 示范后理解 | L2 提示后完成 | L3 独立完成 | L4 迁移与修正 |
|---|---|---|---|---|
| 文献查重 | 能解释导师指出的重合步骤 | 提醒查看更新顺序后找出异同 | 主动找最近原文并构造一个区分输入 | 识别跨领域异名同机制，验证映射并纠正原查新结论 |
| 发现与筛选 Idea | 能解释一个异常为何值得看 | 提醒控制条件后提出判别问题 | 主动提出竞争解释和结果不同的验证 | 在新问题中发现旧评价目标失效，提出并验证更合适的目标 |
| 失败诊断 | 能解释一处缓存错误的影响 | 提示核对输入后定位到错误版本 | 主动构造最小失败与正常对照并核实修复 | 在不同执行环境识别旧检查盲区，用新检查发现并验证同类问题 |
| 论文主张 | 能解释一句夸大的原因 | 提醒核对证据后收缩范围 | 主动撤回无依据的机制解释并给出可支持的版本 | 在新研究范式下重判证据允许的结论，修正跨章节推论并核对原件 |
| 返修决策 | 能解释审稿人的具体疑点 | 提示后找到原表能回答的部分 | 自主区分需澄清与需补证的质疑，给出可验证修订 | 面对相互矛盾的意见，识别共同假设并验证一项能同时回应的改法 |

**AI 协作核验另记。** 以查重为例，按示范定位 AI 引文、借助清单核验版本、主动要求提供算法原文并发现误判、为跨领域异名设计独立回查且验证旧检索遗漏，分别是四种观察。若重合点完全由导师找到，学生仍可能展示了很好的复核能力。把两者分开才能解释下一次应减少哪一种帮助。

## 4. 对应板块可选的三个案例

1. **成长评估（Phase 6）**　在现有项目里挑两次实验比较和一次论文修改，先验证水平判断能否区分学生、导师与工具的贡献。先做人工复核，再试自动汇总。
2. **选题评审（Phase 3）**　研究计划加一张很短的对照表，列出关键问题、预计贡献、最强替代、所需验证、关键瓶颈和可用支持。未知项明确保留，避免把缺资料变成对个人的低评价。
3. **论文返修（Phase 5）**　从真实图表或审稿意见往回追一次。让同一个例子连接文献差异、实验判据和论文结论，核对一处上游变化能否只影响对应的下游判断。换窗口时沿用已有任务路径，不平行创建新的科研流程。

# 10　科研场景与能力地图

[架构](09-architecture.md) · [方法接入](11-method-integration.md) · [扩展性检查](12-extension-review.md) · [开发路线](08-roadmap.md)

## 怎么用这张图

从「学生手上有什么、要做什么决定」找一行，沿主入口看实际方法。相邻任务共用同一份依据。每行只指定一个主责，其他入口通过[工作衔接](../../research-mentor/references/handoffs.md)接回。编号用于追踪，顺序不约束科研。后续在同组追加新编号，拆项时注明旧去向。场景可以横跨几个模块。先验证会改变成果的一处。

**基准为 `0a0843b`。** 对照安装目录的 50 份指南、[十类研究问题](../../research-mentor/scripts/inquiries.py)、[三条带状态的专项](../../research-mentor/scripts/routes.py)、[已有案例](08b-cases.md)与本地固定版上游。覆盖范围以计算机科研及相邻研究方法为主。下表评估的是方法和交接是否写清，未对每行做真实模型验证。

B05 接入后共 12 类 75 个场景，45 个有专门流程，26 个可以处理一部分，4 个缺完整流程。优先读 B05 的贡献判断、D02 的数据清洗、F01 的代码接手。容易被原来五个板块漏掉的工作可直接看 J 的发表后处理和 K 的交流协作。

- **专门** 有具体核查办法与交付入口。右栏是必须保留的边界或待测反例。
- **局部** 有能直接复用的步骤。右栏指出缺的操作或可复验产物。
- **待建** 尚无相应的完整工作流程。链接只指向目前能安全帮到的位置，不代表已有专项能力。仅有规划或能识别名词不能提升到「专门」。

**与原来五个板块的关系。** 选题与品味主要看 A、B，方法设计看 C、D，整套实验看 D、E，实施与迭代看 F、G、H，成稿与评审看 I、J。K、L 贯穿其间。理论、评测、综述、解释性研究等路线由证据标准决定。任何板块均可新增方法。扩展到新的成果类型时，先看是否真需要另一个工作入口。

**[B05 实测](b05-validation.md)。** 用同一份正向结果分别要求核数、判断论文贡献、决定下一笔投入。只改需求时，证据不能变，下一步可以变。[已知例与相邻反例](08g-research-practice.md#第一项)用于校准。遇到不可靠数据先回 D 或 G，遇到高重合先回 B04。未确认缺口前不把下表排成几十项开发任务。

## A　进入领域与理解文献

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| A01 | 刚进入陌生领域，不懂大家在比什么 | 专门 | [术语、导读、典型任务和第一张要读的图](../../research-mentor/references/survey.md) | 只求入门时别急着立项 |
| A02 | 搜到的都是同一小圈工作 | 专门 | [按机制拆词、跨域找法再回查移植](../../research-mentor/references/transfer.md) | 区分外领域启发和本领域已有实现 |
| A03 | 一篇论文看不懂，公式和结果对不上 | 专门 | [把一个主张追到原式、原表或代码](../../research-mentor/references/reading.md) | 只有摘要就不能补原件 |
| A04 | 两篇论文结论相反 | 专门 | [定义、设置与分母的逐项对照](../../research-mentor/references/reading.md) | 口径改变后冲突可能消失 |
| A05 | 需要可复查的系统综述 | 专门 | [协议、筛选分歧和按独立研究综合](../../research-mentor/references/systematic.md) | 多篇报告不一定是多份证据 |
| A06 | 领域一周多篇新工作，旧综述该改哪里 | 局部 | [按新证据回查受影响的主张](../../research-mentor/references/impact.md) | 已有影响追踪，缺持续更新的检索覆盖与去重验收 |

## B　问题发现、科研品味与选题取舍

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| B01 | 只有兴趣，没有题目 | 专门 | [用真实约束提出能被否定的问题](../../research-mentor/references/ideation.md) | 可没有值得追的候选 |
| B02 | 失败或异常可能是新 Idea | 专门 | [排除测量假象，单列新预测](../../research-mentor/references/ideation.md) | 不能改写原假设或把已见异常当确认 |
| B03 | 几个方向都能做，选哪个 | 专门 | [同一资源下的取舍与放弃理由](../../research-mentor/references/portfolio.md) | 用户偏好和学术判断分别保留 |
| B04 | 新论文与正在做的工作高度相似 | 专门 | [逐主张对应操作、条件与差异](../../research-mentor/references/overlap.md) | 摘要命中不足以判撞题 |
| B05 | 有提升，能否写成顶会方法贡献 | 专门 | [方法增量、替代方案与投入建议](../../research-mentor/references/value.md#已有结果的贡献判断) | [隔离试验](b05-validation.md)只验判断与交接。真实竞争力须核同类原文，不能凭涨幅判录用 |
| B06 | 值得从探索正式立项吗 | 专门 | [初审、讨论、复审和唯一方案确认](../../research-mentor/references/proposals.md) | 试一下不等于批准立项 |
| B07 | 赶热点还有没有时间做出贡献 | 局部 | [比较剩余资源、风险与转向条件](../../research-mentor/references/direction.md) | 缺同类工作的更新速度与关键依赖实证，不能套统一期限 |

## C　技术方案、解释与理论

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| C01 | 方法和研究目标混在一起 | 专门 | [分开问题、手段、非目标与当前交付](../../research-mentor/references/research-context.md) | 问题可大可小，明确方向无需自动找题 |
| C02 | 反复失败，该改哪里，想加的模块能否解决 | 专门 | [从实际可见信息推导操作、代价与反例](../../research-mentor/references/method-design.md) | [隔离试用](c02-validation.md)区分数据缺失、接口限制与资源分配。可行性和独立贡献分别核 |
| C03 | 跨领域方法能否搬过来 | 专门 | [核原件、适用单位和目标域试算](../../research-mentor/references/methods.md) | 只借有依据的操作，阈值需重新论证 |
| C04 | 理论推导有跳步或猜想似乎不对 | 专门 | [前提、证明依赖和最小边界例](../../research-mentor/references/theory.md) | 有限算例不能代替证明 |
| C05 | 表面效果相同，究竟哪个机制在起作用 | 局部 | [两种解释的不同预测与可观察中间量](../../research-mentor/references/research-routes.md) | 缺复杂干预下替代路径的系统排除演练 |
| C06 | 系统加速是否值得额外内存和维护 | 局部 | [拆出操作成本、瓶颈与可比条件](../../research-mentor/references/method-design.md) | 缺多负载下的实测成本与质量取舍模板 |

## D　数据、标注与评测

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| D01 | 旧数据是否能用于新的任务 | 局部 | [来源、许可线索与适用范围](../../research-mentor/references/research-routes.md) | 缺逐来源授权及衍生物清单，不能代用户作许可判定 |
| D02 | 拿到散乱原始数据，清洗会不会改变结论 | 局部 | [核键、分母、缺失和原始行](../../research-mentor/references/experiment-analysis.md) | 缺跨表清洗前后行数对账、排除与可逆重放 |
| D03 | 构建 Benchmark，旧榜单漏测什么 | 专门 | [盲区样例、能力划分与排名敏感性](../../research-mentor/references/benchmark.md) | 新题更多不证明测到新能力 |
| D04 | 参考答案有分歧或样本重复 | 专门 | [小样标注、裁决记录与实体隔离](../../research-mentor/references/benchmark.md) | 核标签依据，未知污染单列 |
| D05 | 指标能否代表真实使用价值 | 局部 | [把排名变化对到实际损失](../../research-mentor/references/benchmark.md) | 缺跨群体的构念效度与可靠性验证 |
| D06 | 准备对外发布数据和代码 | 局部 | [按版本整理数据说明和已核边界](../../research-mentor/references/benchmark.md) | 缺脱敏复检、可发布文件清单与干净环境复建，发布另需授权 |

## E　实验设计与证据规划

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| E01 | 整篇论文究竟需要做哪些实验 | 专门 | [主张对应必要证据、顺序、成本和删减](../../research-mentor/references/study-design.md) | 辅助阳性不能补主项 |
| E02 | 先跑哪一组最划算 | 专门 | [强基线、控制项和三种改判分支](../../research-mentor/references/experiment-design.md) | 条件不公平先改对照 |
| E03 | 如何安排消融与交互对照 | 专门 | [组件去留、廉价替代与交叉比较](../../research-mentor/references/method-design.md) | 去掉组件也改容量时不能独立归因 |
| E04 | 要多少样本或随机种子 | 局部 | [确定独立单位、目标幅度和预算](../../research-mentor/references/experiment-design.md) | 缺复杂依赖设计下的事前功效和敏感性计算 |
| E05 | 做过实验后才发现需要判据 | 专门 | [按版本还原原约定、修订与未知](../../research-mentor/references/original-criteria.md) | 不从观察到的结果倒填成功线 |
| E06 | 观察数据能否支持因果解释 | 局部 | [处理、时序、混杂与识别前提](../../research-mentor/references/research-routes.md) | 缺专门的识别策略选择与反驳检查 |
| E07 | 访谈、文本或混合证据怎样设计 | 局部 | [检查语境、材料选择、反例与竞争解读](../../research-mentor/references/research-routes.md) | 缺采样、编码一致性及定量定性证据冲突的完整流程 |

## F　代码、复现与运行

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| F01 | 接手开源实现，从哪读起 | 局部 | [核实际入口、关键路径和版本](../../research-mentor/references/project-intake.md) | 缺论文步骤到具体函数、配置覆盖与测试的完整对应表 |
| F02 | 复现原论文，结果有偏差 | 专门 | [对齐原环境、数据、种子和评价器](../../research-mentor/references/experiment-run.md) | 换设置后的失配不能直接反驳原文 |
| F03 | 在原代码上增加自己的方法 | 专门 | [最小开关、关闭复现和新分支测试](../../research-mentor/references/experiment-run.md) | 检查缓存、标签泄漏和实际运行路径 |
| F04 | 小试正确，能否扩大运行 | 专门 | [计分负例、耗时估算与正式运行条件](../../research-mentor/references/experiment-run.md) | 小试通过不自动获得资源授权 |
| F05 | 训练中断、已有任务还在排队 | 专门 | [按运行 ID 对账尝试、状态和剩余预算](../../research-mentor/references/work-attempts.md) | 先查原任务，不能重复启动 |
| F06 | 训练曲线异常，要等、停还是重试 | 局部 | [区分配置、实现、环境与测量问题](../../research-mentor/references/failure-diagnosis.md) | 缺针对早期波动及多次重启的信号校准，不擅停任务 |
| F07 | 复现包换机器能否完整再跑 | 局部 | [核命令、依赖、版本与原始产物](../../research-mentor/references/experiment-run.md) | 缺独立环境从零复建及可交接的复现清单 |

## G　结果分析、统计与失败诊断

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| G01 | 实验跑完，带我完整看一遍 | 专门 | [全组主表、原始行复算和重点异常](../../research-mentor/references/experiment-analysis.md) | 未返回、失败、漏纳入分别列 |
| G02 | 平均提升却有重要样本退步 | 专门 | [配对得失、分层、换权与反例](../../research-mentor/references/experiment-analysis.md) | 改变统计单位可能改变选择 |
| G03 | 要做显著性检验、报告不确定性区间 | 局部 | [核统计单位、依赖与效应幅度](../../research-mentor/references/experiment-analysis.md) | 缺多重比较、复杂重复测量和模型诊断的具体分支 |
| G04 | 为什么结果好得可疑或一直失败 | 专门 | [首处分叉、负对照与最省成本的复查](../../research-mentor/references/failure-diagnosis.md) | 先区分测量失真、实现故障和可信反证 |
| G05 | 实验做齐了吗，主结论成立了吗 | 专门 | [逐项核原判据、版本、缺失与漏纳入](../../research-mentor/references/verification.md) | 成功退出、结果可信、科学支持三者分开 |
| G06 | 现有负结果值得追加一批吗 | 专门 | [对照目标幅度、精度和剩余资源](../../research-mentor/references/improvement.md) | 不能把仍未分清写成无效 |

## H　方向修正和持续推进

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| H01 | 反复失败，是否应该止损 | 专门 | [比较继续、简化、缩题、暂停与替代](../../research-mentor/references/direction.md) | 已投入的成本不证明值得再投 |
| H02 | 学生坚持原判断，导师发现反例 | 专门 | [核双方前提，保留能改变建议的证据](../../research-mentor/references/judgment.md) | 目标归用户，事实不随偏好更改 |
| H03 | 独立反方质疑和多轮修改 | 专门 | [隔离审查、裁决与逐条复验](../../research-mentor/references/panel.md) | 缺独立条件时只报告自查 |
| H04 | 另一窗口改了关键数据或论断 | 专门 | [从原停点定位变化与受影响的产物](../../research-mentor/references/changes.md) | 只查变化不改焦点，格式变化也要说明 |
| H05 | 一篇完成后如何发展下一篇 | 局部 | [从剩余反例重新定义问题和验证](../../research-mentor/references/ideation.md) | 缺新旧贡献逐项边界、复用披露与独立性检查 |

## I　论文、图表与投稿判断

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| I01 | 怎样提炼真正能写的贡献 | 专门 | [原句、依据、反例与可保留措辞](../../research-mentor/references/claims.md) | 机制、新颖性、效果分别核 |
| I02 | 从一组结果写成论文 | 专门 | [故事线、各节正文与术语一致性](../../research-mentor/references/writing.md) | 实际完整交稿质量仍要用陌生材料验证 |
| I03 | 选图、做图或改图注 | 专门 | [从问题选图、生成、检查成图与点值](../../research-mentor/references/figures.md) | 方法图与结果图的验收不同 |
| I04 | 润色、翻译、压缩页数 | 局部 | [保留术语、引用键、定量条件与作者声音](../../research-mentor/references/writing.md) | 缺逐句双语语义复核和版面回归 |
| I05 | 引文是真的吗，是否支持这句话 | 局部 | [核原文版本、引用位置和使用关系](../../research-mentor/references/evidence.md) | 缺全文参考文献与正文批量一致性检查 |
| I06 | 该投哪个会议或轨道 | 局部 | [核目标读者、竞争工作和当期要求](../../research-mentor/references/expertise.md) | 缺多会场同口径对照，不能虚构规则或录用概率 |
| I07 | 投稿前要做哪些检查 | 局部 | [模拟审稿、核证据与最强异议](../../research-mentor/references/review.md) | 缺按当期规则检查编译、匿名、声明及附件的完整交付 |

## J　审稿意见、转投与发表后

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| J01 | 收到意见，怎么答、改哪句 | 专门 | [按编号回到原稿、证据、修订与回复](../../research-mentor/references/revision.md) | 反驳与补做明确区分，不编已完成实验 |
| J02 | 返修中补实验后原结论变了 | 专门 | [回原意见核对全稿、图表和回复](../../research-mentor/references/handoffs.md) | 不能只换摘要数字 |
| J03 | 拒稿后换会，禁止新增实验 | 局部 | [按旧质疑和原件收缩承诺](../../research-mentor/references/revision.md) | 缺双版本对照、目标模板迁移与旧异议保留检查 |
| J04 | 录用后核对终稿和补充材料 | 待建 | [先核关键承诺与材料一致性](../../research-mentor/references/writing.md) | 缺终稿、作者确认及版本冻结流程 |
| J05 | 发表后发现错误或需要澄清 | 待建 | [先圈出受影响的结果与引用](../../research-mentor/references/impact.md) | 缺更正范围分级及可追溯的修订方案，不代发声明 |

## K　学术沟通与协作

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| K01 | 明天组会，怎样讲清进展 | 专门 | [按时长交讲稿、图和预期追问](../../research-mentor/references/meeting.md) | 划清已核事实、待决问题与私下评价 |
| K02 | 做大会口头报告或答辩 | 局部 | [按听众和时间安排叙述与答疑](../../research-mentor/references/meeting.md) | 缺整套幻灯片到论文的核查与讲演排练 |
| K03 | 制作科研海报 | 待建 | [先核主图与一句话结论](../../research-mentor/references/figures.md) | 缺远距阅读、版面层次和输出检查 |
| K04 | 开题报告或经费申请 | 局部 | [核研究价值、里程碑和关键风险](../../research-mentor/references/proposals.md) | 立项判断不能代替申请书，缺实际征集要求与预算依据核验 |
| K05 | 多人合作分工、交接与贡献争议 | 局部 | [还原决定来源及已确认分工](../../research-mentor/references/decisions.md) | 缺按实际产物核贡献与合作确认，不能自行决定署名 |
| K06 | 以受邀审稿人身份评阅未公开稿件 | 待建 | [先辨别作者自查和受托评阅范围](../../research-mentor/references/review.md) | 需核可用材料与保密要求，不能假设允许向 AI 分享或代提交 |

## L　项目连续性与现场带教

| 编号 | 研究者此刻遇到什么 | 覆盖 | 主入口与应交付的东西 | 必须区分或还缺什么 |
|---|---|---|---|---|
| L01 | 中途接手乱文件、找回原决定 | 专门 | [定位课题、原问题、旧判据和停点](../../research-mentor/references/continuity.md) | 恢复摘要不能取代原始证据 |
| L02 | 写作中插入核算，再回原段 | 专门 | [同一返回路径，绑定证据版本](../../research-mentor/references/handoffs.md) | 短查不切主线，正式切换保留返回点 |
| L03 | 只想练一步，之后又赶交付 | 专门 | [按同方向同动作示范或直接交付](../../research-mentor/references/mentoring.md) | 本人未独立完成不能据此升级熟练度 |
| L04 | 复盘本周进展和下次投入 | 专门 | [核里程碑、成本和重开条件](../../research-mentor/references/progress.md) | 不承诺后台提醒 |
| L05 | 跨研究方向或项目复用经验 | 局部 | [在当前项目核方法来源和迁移假设](../../research-mentor/references/methods.md) | 跨项目共享和撤回仍依赖 B1、B2，课题数据隔离 |
| L06 | 长期成长、本硕博水平参照 | 局部 | [限定具体方向和实际独立完成的动作](../../research-mentor/references/coaching.md) | 长期水平校准仍留 C1，个人评级不决定工作价值 |
| L07 | 关闭后只想做一次咨询 | 专门 | [尊重开关与只读范围](../../research-mentor/references/memory.md) | 不因自动匹配初始化，单次咨询不读写课题记录 |

## 如何确定范围和遗漏

在[本地固定版本](../repositories/sources.tsv)中按实际行为检查入口、失败分支和产物。下列是开发对照，运行时不读取。上游把一项工作命名为 Skill 并不足以让它成为本项目的独立模块。

| 关注的场景 | 核到的具体上游机制 | 采用的判断与舍弃的假设 |
|---|---|---|
| A、B | Supervisor [综述质量检查与跨学科证据](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/deep-research/SKILL.md#L123-L177)、[早期质疑与真实检索](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/SKILL.md#L80-L112) | 综述缺关键证据时定向补查，选题先核可否推翻。保留不完整和未知，拒绝把固定分数或工时当作价值。 |
| C、D | Supervisor [限制到方法的四处衔接](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/tech-paper-template/SKILL.md#L96-L117)、[评测盲区](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/benchmark-paper-template/references/gap-analysis.md#L23-L68) | 从贡献反推操作，盲区需有实际后果。不能由此代替数据生产、清洗与发布管理。 |
| E、G | K-Dense [规划效应与敏感性](https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/statistical-power/SKILL.md#L57-L69)、[统计工作步骤](https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/statistical-analysis/SKILL.md#L54-L65) | 事前样本量和事后不确定性分开。按目标、依赖、缺失与检验范围判断，不照搬示范阈值或自动选检验。 |
| E、F | ARIS [必要比较和删减](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L51-L121)、[小试与环境故障](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-bridge/SKILL.md#L187-L209)、[不确定的训练信号](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/training-check/SKILL.md#L69-L80) | 先核能否开跑，把环境、代码、测量和方向失败分开。异常触发核查，不搬自动停机、调度和外部评审权限。 |
| G、H | ARIS [返回主判断](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/result-to-claim/SKILL.md#L39-L53)、[原预测与改判](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L261-L311) | 证据检查交回原问题，事后发现另立预测。正式改题仍交本人决定。 |
| I、J | ARIS [转投范围与退出条件](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/resubmit-pipeline/SKILL.md#L27-L47)、ARS [稿件、声明与返修审计](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/MODE_REGISTRY.md#L23-L41) | 回复、核回复、转投和终稿各有不同的目标版本。保留原稿，并区分禁止追加与确实欠缺的证据。 |
| K | ARIS [演讲的内容边界](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-talk/SKILL.md#L41-L55)、[申请输入](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/grant-proposal/SKILL.md#L208-L225) | 演讲内容需追原稿。申请依据具体征集要求。组会与课题确认各只能复用部分方法。 |
| L 和未列工作 | Ducktor [相邻任务与缺项处理](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck/SKILL.md#L102-L110)、Supervisor [实际工作与作者核验](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/vibe-research-workflow/SKILL.md#L76-L103) | 优先按要交的东西选方法。缺流程仍完成可核部分。学生保留对科学主张的知情与决定权，导师主动提方案。不给用户增加命令选择或强制答题。 |

## 从空缺回到开发

1. 先在[原验收案例](08b-cases.md)和[五个实战板块](08g-research-practice.md)找已有交付。旧例只校准已见范围。只在决定或证据标准实质不同的地方新增场景。
2. 对每一处缺口找最小反例。比如 F01 可给出配置被命令行覆盖的仓库，D02 可给出重复键造成行数翻倍的合并，J03 可给出一条要求补跑但明确禁止追加的意见。若导师仍推荐错误操作，再按[接入规范](11-method-integration.md)补对应步骤。
3. 先检验 B05 怎样把贡献判断交给 C02 和 E02。第二批候选优先看会污染多个下游判断的 D02 和 F01。K、J 等按真实需求展开。这里没有提前决定新模块数量，也不把申请、发表或长期档案设为所有研究的必经步骤。

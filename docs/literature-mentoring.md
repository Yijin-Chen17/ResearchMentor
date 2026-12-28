# 带读案例与验收记录

[使用说明](../README.md) · [专业指导入口](../research-mentor/SKILL.md) · [研究卡](../research-mentor/references/cards.md)

## 从两篇论文里找一个可以验证的问题

读者想知道「模型在长上下文里为什么会漏掉中间的证据」。下面是一次小范围带读，使用两篇论文的指定位置。它只演示方法，未覆盖整个研究方向。

### 先改一次检索词

先用 `site:aclanthology.org "Lost in the Middle" Liu` 定位种子论文。再试 `site:aclanthology.org "position bias" "multi-document question answering"`。看到只讨论指令顺序的结果，先放到旁边，因为这里关心回答问题所需文档的位置。继续以 `site:aclanthology.org "Found in the Middle" calibration` 找到讨论干预的论文。这些步骤来自联网测试，结果范围受平台和检索日期影响。

### 读图时先固定一个条件

先看 [Lost in the Middle，图 5](https://aclanthology.org/2024.tacl-1.9.pdf#page=5)。选一个模型和固定的文档总数。沿横轴找答案所在文档靠前、居中和靠后时的表现。作者观察到，在所测多文档问答情境下，位置在中间时表现往往更差。注意[图 3 与图 4](https://aclanthology.org/2024.tacl-1.9.pdf#page=4)分别改变了什么。不能把文档更多的效果和改变目标文档位置的效果混为一谈。

再看 [Found in the Middle，图 5](https://aclanthology.org/2024.findings-acl.890.pdf#page=8)。先在该论文内部固定同一模型和文档数，比较标准与校准方法。再问「干预提高了整体表现，是否也缩小了位置差距？」两篇的绝对数值不直接作差，先核查设置。阅读范围为图注及相关正文，未复现实验。

### 带着学生算一遍

以下三列数字是教学用假设值，与论文实测结果无关。先算标准方法首尾均值为 79%，比中间高 19 个百分点。

| 教学样例 | 开头 | 中间 | 结尾 |
|---|---:|---:|---:|
| 标准方法 | 80% | 60% | 78% |
| 干预后 | 84% | 64% | 82% |

**轮到你。** 干预后的三处准确率都提高了，首尾均值与中间的差距变了吗？每处上升和位置差距缩小分别需要什么证据？

<details>
<summary>作答后展开反馈</summary>

首尾均值变成 83%，与中间仍相差 19 个百分点。若只回答「提高了 4 个百分点」，你算对了每处的前后变化。下一步再算一次同一方法内部的位置差。这个例子里整体提高，按所选定义衡量的位置差没有缩小。三点的描述性对比也不能证明所有位置上的规律。

</details>

### 把直觉变成可以被推翻的想法

可以尝试检验「在文档数与候选内容相同的情况下，校准给中间位置带来的收益是否大于两端平均收益」。竞争解释是它对所有位置的改善相同。如果只有论文汇总表，先检查位置拆分、比较协议与精度，能算多少算多少。若有同一批查询在各位置的配对记录，再估计差异和不确定性。缺少细分数据时保留缺口。

回到查新时，把「提出位置校准」和「对某一条件下的位置差作新的检验」拆开。第二篇已研究位置校准，第一条笼统的首创表述站不住。第二条要逐项核对作者的图表、附录和后续工作是否已报告或足以直接推出同一结果。换个统计口径不能自动构成新贡献。以上是训练用候选问题，尚未完成领域查新。

## 设计从哪里来

选用的上游文件通过[版本清单](repositories/sources.tsv)定位。按科研场景重写指导与脚本，未引入上游运行时。以下是影响实现的主要取舍。

| 参考材料 | 落到导师行为的做法 |
|---|---|
| Supervisor-Skills 的[检索策略](repositories/HKUSTDial/Supervisor-Skills/skills/deep-research/references/search-strategy.md)、[引文核验](repositories/HKUSTDial/Supervisor-Skills/skills/deep-research/references/citation-protocol.md)、[综合方法](repositories/HKUSTDial/Supervisor-Skills/skills/deep-research/references/synthesis-framework.md)，ARIS 的[文献工作流](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/research-lit/SKILL.md) | 兼顾检索覆盖和证据可用性。未确认条目保留为线索，不能支撑正式主张。按问题合并发现，分类空白要先查是否漏检。 |
| [PRISMA-S 检索报告条目](https://jmla.pitt.edu/ojs/jmla/article/download/962/1281?inline=1)、[Bates 的检索模型](https://pages.gseis.ucla.edu/faculty/bates/berrypicking.html) | 保留日期、平台、实际检索式、筛选、去重和盲点。基础调研卡只取必要信息，不能代替完整系统综述报告。 |
| [Keshav 的三轮阅读法](https://cs.uwaterloo.ca/~brecht/courses/Perf-Eval-Shared/readings/keshav-paper-reading.pdf)、nature-skills 的[阅读工作流](repositories/Yuan1z0825/nature-skills/skills/nature-paper-card/static/core/workflow.md)、[证据定位](repositories/Yuan1z0825/nature-skills/skills/nature-paper-card/references/evidence-and-provenance.md)、[方法论文](repositories/Yuan1z0825/nature-skills/skills/nature-paper-card/static/fragments/paper_type/methods.md) | 先定位要判断的主张，再读关键证据和纸面重建。摘要、正文节选和全文分开记录，遇到数字冲突不代替作者选择。 |
| [ARS 追问协议](repositories/Imbad0202/academic-research-skills-codex/skills/academic-research-suite/ars/deep-research/references/socratic_mode_protocol.md)、[彭思达的科研训练](repositories/pengsida/learning_research/getting_advanced_in_research.md)、[Ducktor 关于消融的经验](repositories/HKUSTDial/Ducktor/cards/R02.md) | 用示范、尝试、具体纠错和再练习衔接个人指导，阶段不固定。优先让学生发现改变了几个因素。 |
| [Stanford 访谈中 Fischbach 的选题方法](https://news.stanford.edu/stories/2024/10/ten-tips-for-picking-and-solving-the-next-great-problem)、[Orchestra 研究构思](repositories/Orchestra-Research/AI-Research-SKILLs/21-research-ideation/brainstorming-research-ideas/SKILL.md)、[K-Dense 假设生成](repositories/K-Dense-AI/scientific-agent-skills/skills/hypothesis-generation/SKILL.md)、[论文启发的想法检查](repositories/Yuan1z0825/nature-skills/skills/nature-paper-card/references/research-idea-gates.md) | 从观察、张力和失效条件中找问题。先写竞争解释及各自预测，再考虑方法。资源不足时给可验证的小问题和停止条件。 |
| [ARIS 构思](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/idea-creator/SKILL.md)、[查新](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/novelty-check/SKILL.md)、Supervisor-Skills 的[风险检查](repositories/HKUSTDial/Supervisor-Skills/skills/idea-evaluator/references/fatal-flaws.md)和[可行性评估](repositories/HKUSTDial/Supervisor-Skills/skills/idea-evaluator/references/lifecycle-capability-matching.md) | 不用总分决定生死。查新要能定位到具体原文，分别判断机制、组合、条件和发现。避免把某个方向竞争激烈当成已经重复。 |

## 验收记录

2026-12-28，在临时目录运行 Codex CLI，独立会话关闭内置记忆读取。所有虚构练习材料仅用于测试。

- **离线调研和重合判断。** 用两份课堂研究材料，Alpha 提供方法与结果节选，Beta 仅有摘要。导师通过操作同义词找到 Alpha，识别无并列且班级人数为 4 的倍数时，降序前 25% 与升序末四分之一选中同一组人。发现正文 9 个百分点与表中 70% 减 64% 的冲突，并指出班级分配与练习次数混杂。只凭 Beta 摘要不能确定年级差异是否已有结论。保存了一张调研卡、两张精读卡和一张对照卡。
- **跨会话找想法。** 限制只能用原有资料，导师建议先查相对增幅与百分点的口径，复算出 6/64 为 9.375%。保留了另有调整后结果这一竞争解释，未把数值接近当成作者误标的证明。想法卡绑定 Alpha 的精读版本，原有年级问题保留。
- **纠错与再练。** 另开只读会话，模拟学生把相对增幅吻合当成反馈有效的证明。导师先指出原文是否误标仍未解决，再让学生自己从表 2 找出两项妨碍归因的因素，按要求没有提前揭晓练习答案。
- **联网检索。** 在另一份空项目实际检索两篇 ACL Anthology 论文，生成调研卡和两张阅读卡。另行核对了上方两篇论文的图 5 与图注。
- **自动化检查。** [研究卡测试](../tests/test_cards.py)覆盖重复文献标识、空结果、来源层级、主张定位、想法字段、旧版兼容、任务切换与材料变动。测试发现并修复了旧证据未核实却能原样重提卡片的问题。当前的文件指纹只能提示变化，不能自动判定科学事实。程序检查结构和版本关系，研究质量仍需回看原文及专业判断。

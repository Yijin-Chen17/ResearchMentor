# 参考项目的细节如何落到带教中

审查基线为 `178f42c`。对照[本地快照](repositories/sources.tsv)中与各环节有关的具体文件。下表的链接分两列，第一列是改造后的带教步骤，第二列是上游固定版本。各行选取一个代表性参照。原有实现已有研究卡、版本控制、对照实验与论文返修流程，这一轮关注学生遇到边界情况时能否独立判断下一步。

检查时问四件事。学生能打开哪一处原件？导师能现场示范哪一步？出现相反证据时怎样改判？下个窗口如何验证已经完成？上游固定检索次数、模型调用、计时阈值和强制提问没有照搬。按实际材料启用对应检查。

| 板块 | 参考细节 | 基线缺口 | 补充动作与验收 |
|---|---|---|---|
| [调研](../research-mentor/references/survey.md) | [ARS 分阶段判据](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/sr-screener/references/decision_rules.md) | 提了纳排标准，缺信息时容易误排 | 拿不到全文单列，12 条导出追至 3 份报告、2 项研究，保留分歧与改判原因。 |
| [精读](../research-mentor/references/reading.md) | [Nature Paper Xray 公式与附录](https://github.com/Yuan1z0825/nature-skills/blob/6ea4342e58661a1947bf598a93a4076214a8d8e8/skills/nature-paper-xray/SKILL.md) | 缺沿符号演算和跨版本比对 | 拆求和轴和权重。用 matrix 看原文位置、同源版本与过期材料。 |
| [构思](../research-mentor/references/ideation.md) | [Supervisor 假设检查](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/paradigm-first-principles.md) | 换场景后默认前提未必成立 | 写出原假设合理的条件，分开上下文缺失和参考争议两种预测。 |
| [查新](../research-mentor/references/overlap.md) | [ARIS 逐主张查新](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/novelty-check/SKILL.md) | 一个名称挟带规则和发现两项首创 | 按触发、组合和发现各自定位，找一条能让两种规则作不同决定的输入。 |
| [实验设计](../research-mentor/references/experiment-design.md) | [K-Dense 分配与分层](https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/experimental-design/references/randomization_and_blocking.md) | 分组、人员与顺序可能混杂 | 确定分配和分析单位，说明对照与消融顺序，先定保护条件。 |
| [实施](../research-mentor/references/experiment-run.md) | [ARIS 评估完整性](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-audit/SKILL.md) | 配置存在仍可能未调用 | 从实际输入追到计分，隔离副本改错一条，检查应有的分数下降。 |
| [结果分析](../research-mentor/references/experiment-analysis.md) | [ARIS 数值预查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/result-to-claim/SKILL.md) | 逐条均值可能掩盖反向结果 | 按 ID 核组别，独立复算分组差、两种权重和稿件显示精度。 |
| [失败诊断](../research-mentor/references/failure-diagnosis.md) | [ARS 停滞判别](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/experiment-agent/references/stall_detection_protocol.md) | 日志沉默和真实停滞难分 | 区分输出、资源和指标信号。相同产物先核共享文件中的筛选条件。 |
| [下一轮](../research-mentor/references/improvement.md) | [ARIS 消融预测](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/ablation-planner/SKILL.md) | 修测量与改方法容易混在一起 | 先查参考与截断，再用等长替代隔离作用，保留不改变的选择。 |
| [贡献](../research-mentor/references/claims.md) | [ARIS 主张与结果](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/result-to-claim/SKILL.md) | 观察、外推和解释可能一起升级 | 为每句标出可用的证据、反例、保留句和待补检查。 |
| [写作](../research-mentor/references/writing.md) | [ARIS 引文三层核查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/citation-audit/SKILL.md) | 真实文献未必支持整个复句 | 拆开每条主张，核身份、元数据与原文，再逆向检查论证段。 |
| [图表](../research-mentor/references/figures.md) | [Supervisor 图表独立可读](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/figure-designer/references/experimental-results.md) | 聚合结果与子组容易被读成独立实验 | 分两个面板，显示分母与共同尺度，实际版面遮住正文复查。 |
| [模拟审稿](../research-mentor/references/review.md) | [Supervisor 逻辑检查](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/pre-submission-reviewer/references/logic-and-structure.md) | 稿外记录可能混入读者意见 | 分开读稿与内部查错，分清解释过度和计量单位两条意见。 |
| [返修](../research-mentor/references/revision.md) | [ARIS 限字与逐项回复](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/rebuttal/SKILL.md) | 核到改稿句子仍可能遗漏原诉求 | 用 receipts 按原编号对齐验收条件，处理冲突要求、保留理由及合稿回退。 |
| [个性化](../research-mentor/references/coaching.md) | [Ducktor 判断归属](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-learn/SKILL.md) | 旧错反复出现的提示缺后续纠正证据 | 按具体错因回看例子与后续独立尝试，核是否真的练到同一难点。 |
| [进度与复盘](../research-mentor/references/progress.md) | [Ducktor 承诺核对](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-learn/SKILL.md) | 临时任务插入会把原目标冲掉 | 两晚预算示例区分材料到达、判断改变和实际交付，留下退路。 |
| [组会](../research-mentor/references/meeting.md) | [ARIS 讲稿和答疑](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-talk/SKILL.md) | 压缩时间时反例容易被删 | 演练一分钟，保留样本分母、反例和邀请组里决定的事项。 |
| [方向](../research-mentor/references/direction.md) | [Supervisor 资源匹配](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/lifecycle-capability-matching.md) | 容易把一次局部失败上升为全局止损 | 按可用材料和机会成本分为暂停、缩题或停止，写明重启条件。 |
| [跨窗口衔接](../research-mentor/references/handoffs.md) | [Supervisor 来源和结论关系](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/deep-research/references/synthesis-framework.md) | 当前依赖图无法还原旧稿所见的证据 | 本项目扩展为 audit 读当时版本、trace 查当前影响，两者均不切换焦点。 |

## 可重复的验收

从仓库根目录运行 `python3 -B -m unittest discover -s tests -p test_audit.py -v`。用临时项目检查以下情形。样例中的参考标签与输出均为构造数据。

- 同一 DOI 的不同写法、arXiv 的两个版本保留独立行，提示同源。原件改变后隐藏旧观察。不同数据库编号下的同一研究仍需人工识别。
- 读[旧标签](../research-mentor/assets/slices/original.csv)和[新标签](../research-mentor/assets/slices/revised.csv)，逐条从标签重算命中，再用 ID 对齐。t1、t2 改对，t8 翻错。短文本 3/6 到 5/6，长文本 2/2 到 1/2，按条与按类等权分别变化 +12.50 和 −8.33 个百分点。核对显示精度与负差恰好处于舍入中点的情况。
- 原稿绑定 C 第一版，C 后续改引别的记录。核查必须返回旧来源，标记待重看，不把导航关系当成证据。交换返修回复的顺序后仍能按原编号找验收条件。
- 两次相同偏差后再独立完成两次，保留可追溯的后续尝试。实际掌握程度需让研究者在不同材料上解释判断。

这些检查无法验证未绑定的外部证据、论文论断的语义、实际审稿人的态度或长期学习效果。分组计算只描述对齐记录。教学表没有原始文本，无法判断 t8 为什么翻错。单次演示不得写成研究成果。

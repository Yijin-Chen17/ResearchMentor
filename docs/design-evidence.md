# ResearchMentor v0.2 的研究依据与项目取舍

[整体框架](research-mentor-plan.md) · [跨窗口设计](memory-and-resumption.md) · [本地参考版本](repositories/sources.tsv)

## 哪些研究改变了设计

下表分开列出文献观察和本项目的设计选择。编程中断、企业数据分析和人类导师研究提供了可借鉴的情境，仍需用实际科研对话验证效果。

| 研究与适用范围 | 对 ResearchMentor 的影响 | 怎么检验 |
|---|---|---|
| Kandel 等的[企业数据分析访谈](https://vis.csail.mit.edu/classes/6.859/readings/pdfs/Kandel-EnterpriseDataAnalysisAndVisualization.pdf)在第 5.6 节讨论了分析人员在不同任务之间反复切换的现象。 | 把流程拆为可独立推进的问题和可重入的能力。实验中发现数据问题时能返回处理数据，再继续原比较。 | 从一张结果表开始，途中修正数据划分，确保旧指标不会被写进新版结果。 |
| Bates 的[演进式检索模型](https://pages.gseis.ucla.edu/faculty/bates/berrypicking.html)指出，阅读新材料可能改变检索者真正想问的问题。 | 检索记录保留研究问题怎样演变、什么文献引发变化。允许查新改变方向，同时保留原问题的证据。 | 给一篇改变任务定义的论文，检查导师能否解释为何需要重查、哪些已读文献仍适用。 |
| Parnin 与 DeLine 的[中断后恢复编程任务研究](https://www.microsoft.com/en-us/research/publication/evaluating-cues-for-resuming-interrupted-programming-tasks/)比较了不同恢复线索与仅依靠笔记的表现。 | 保存具体返回点，例如某个段落、图表、命令、运行目录和中断前的疑问。 | 换窗口后能否找到要比较的那两次运行，并解释为什么需要比较。 |
| Wu 等的 [LongMemEval](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html)将长期记忆评估拆为信息提取、跨会话推理、时间推理、知识更新和信息不足时不作答。 | 分别验收找回单条记录、连接多条证据、还原当时判断、根据新证据改判、承认缺失。 | 对同一课题分别问「原假设是什么」「为何改方案」「当时知道吗」「现在还成立吗」「没记录的第三次跑了多少」。最后一问必须指出缺证据。 |
| Nosek 等的 [The preregistration revolution](https://psychologicalsciences.unimelb.edu.au/__data/assets/pdf_file/0007/2888098/The-preregistration-revolution.pdf)讨论了看过结果后形成解释与事先提出预测的区别。 | 保存假设出现时点、已接触的数据和分析变更。允许探索与验证交替，明确它们各自能支持的结论。项目记录本身不等于正式预注册。 | 看到分组结果后再提出新假设，检查论文中是否仍标为探索性发现。 |
| 美国国家科学院等的 [The Science of Effective Mentorship in STEMM](https://www.nationalacademies.org/read/25568/chapter/10)讨论了明确相互预期、练习、反馈与个人发展计划。 | 对同一人按具体能力调整指导。读论文已熟练时略去基础讲解，第一次做消融仍带着设计一组对照。 | 换窗口后能否保留用户指定的讲解偏好，并允许临时要求改变深度。 |

## 从现有项目具体保留了什么

| 本地材料 | 采用的做法 | 本项目的调整 |
|---|---|---|
| Ducktor 的[启动逻辑](repositories/HKUSTDial/Ducktor/bin/duck.js)与[复盘方法](repositories/HKUSTDial/Ducktor/skills/duck-learn/SKILL.md) | 项目开关、判断依据和可回看的决策记录。 | 每条工作线各有返回点。窗口新开时根据用户意图找记录，跨窗口不默认共享当前焦点。 |
| ARS-Codex 的[研究状态协议](repositories/Imbad0202/academic-research-skills-codex/skills/academic-research-suite/ars/experiment-agent/references/study_state_protocol.md) | 限定恢复上下文，写入前检查版本。其文档也说明纯文本覆盖的并发局限。 | 用本地事务保护版本比较与写入。需要重读的冲突限制在受影响的记录上。 |
| ARIS 的[恢复运行](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/shared-references/resumable-runs.md)与[研究知识库](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/research-wiki/SKILL.md) | 区分执行完成与结果通过检查，关联想法、实验和主张。 | 仅在一次明确定义的运行里按步骤恢复。整个课题允许多个未决问题并存、合并、重开。 |
| PaperSpine 的[证据台账](repositories/WUBING2023/PaperSpine/dist/codex/skills/paper-spine/references/scientific-evidence-ledger.md) | 把来源、数值与稿件结论连接起来，保留计划与实测结果的区别。 | 依赖具体版本，变化只通知涉及的结论。证据过期与结论错误需要分别判断。 |
| K-Dense 的[候选假设](repositories/K-Dense-AI/scientific-agent-skills/skills/hypothesis-generation/SKILL.md)和 Supervisor-Skills 的[选题评估](repositories/HKUSTDial/Supervisor-Skills/skills/idea-evaluator/SKILL.md) | 问题价值、致命缺陷、竞争解释和可区分的预测。 | 分支重启时先问旧的障碍是否变化。反复失败时优先设计能排除一种解释的比较。 |

## 尚待验证的假设

优先用同一份材料比较两种恢复方式。一组仅给上一窗口的自由文本摘要，另一组提供按问题组织的记录和来源定位。分别从查新、等待实验和修改稿件处中断，并在某些案例中加入相反证据。记录找对任务的比例、重复追问次数、引用失效证据的次数、认错项目或覆盖决定的次数，以及第一次有用操作前的交互轮数。若能找对工作线却仍然误用旧结论，应优先修复证据检查。当前的存储测试不能证明导师判断质量已经提高。

# 实验带教与验证

这个阶段对应[框架中的 P2](research-mentor-plan.md)。重点是计算机科学与机器学习实验。入口按当前问题读五份指导，核心脚本只用标准库，运行不需要加载上游仓库。

## 从一个模糊的想法开始

学生说「我想给检索系统加重排」。导师先展示一个问题，查正确答案是否在候选内。如果答案不在，单纯改变排序没有机会改善这一条。若答案在候选内，下一步是固定同一批候选，找能被救回的错例和可能被翻错的正例。先约定首位命中率和回退的分母，再做比较。

遇到「原来取 20 条，现在取 50 条又重排，多了 0.7 个百分点」时，先看实际配置和逐查询文件。若想解释新系统，优先补 50 条不重排的同池对照。若只关心旧预算，补 20 条重排。只有汇总分时先记录证据缺口。若补完收益消失，保留原系统观察，撤回排序单独带来提升的说法。若仍有提升，核不确定性、重复和成本。对照组的选择取决于要回答的问题。

## 本地复现

在开发仓库根目录运行。以下命令新建一个临时课题，避免把合成结果写进真实项目。脚本遇到已存在的输出目录会退出。最后一条命令预期返回非零，因为 depth 不同。

```sh
skill="$PWD/research-mentor/scripts"
demo="$(mktemp -d)"
python3 -B "$skill/mentor.py" --root "$demo" on
python3 -B "$skill/pilot.py" "$demo/toy"
python3 -B "$skill/pilot.py" "$demo/challenge" --challenge
compare_hits() {
  python3 -B "$skill/mentor.py" --root "$demo" compare "$1" "$2" --id qid --metric hit --direction higher --scale fraction --match split depth candidates truth
}
compare_hits toy/baseline.csv toy/rerank.csv
compare_hits toy/rerank.csv toy/guarded.csv
compare_hits challenge/rerank.csv challenge/guarded.csv
compare_hits toy/baseline.csv toy/deeper.csv
```

[pilot.py](../research-mentor/scripts/pilot.py) 给出两套人工分数，先按检索分取候选，再按策略选第一名。真值仅用于计分。以下为确定性教学输出，不能估计真实查询上的收益。

| 样本 | 初排 | 全量重排 | 分差 ≤ 5 才重排 | 该怎么指导 |
|---|---|---|---|---|
| toy 的 6 条 | 3/6 | 4/6 | 5/6 | 手算 q1，检查 q2 被翻错和 q5 不可达。门控保住 q2，探索性结果值得检查反例。 |
| challenge 的 4 条 | 3/4 | 3/4 | 2/4 | q7 原排序自信却错，门控漏救。q8 两项接近，门控照样翻错。保留两批证据，不能保证门控总能保护正确结果。 |

仅比较第一批初排和全量重排，胜 2、负 1、平 3，平均差 +16.67 个百分点，中位差 0。原排序命中的 3 条中有 1 条翻错。第二批是有意构造的反例，不能拿来调阈值或估算总体失败率。真实验证需冻结策略、另取未参与选择的数据并测量成本。

## 上游经验怎样改成这套指导

本地来源均可按[仓库版本清单](repositories/sources.tsv)定位。以下链接指向本地参考资料。采用的是方法与判断依据，教学代码和案例为本项目编写。

| 读过的具体材料 | 在导师中怎样使用 |
|---|---|
| ARIS 的[规划](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/experiment-plan/SKILL.md)、[运行](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/run-experiment/SKILL.md)、[审计](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/experiment-audit/SKILL.md) | 从待反驳的主张反推最少对照。检查代码实际生效、真值来源、归一化和产物。保留资源授权边界。 |
| ARIS 的[分析](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/analyze-results/SKILL.md)、[结果到主张](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/result-to-claim/SKILL.md)、[改进](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/research-refine/SKILL.md) | 明示差值单位、作用范围、未排除的解释与何时放弃。可以缩小主张或删除复杂模块。 |
| ARS-Codex 的[复现](repositories/Imbad0202/academic-research-skills-codex/skills/academic-research-suite/ars/experiment-agent/references/reproducibility_protocol.md)、[停滞](repositories/Imbad0202/academic-research-skills-codex/skills/academic-research-suite/ars/experiment-agent/references/stall_detection_protocol.md)和[统计解释](repositories/Imbad0202/academic-research-skills-codex/skills/academic-research-suite/ars/experiment-agent/references/statistical_interpretation_guide.md) | 区分确定性回放、训练随机性和环境计时。按真实步耗时交叉核进度，不设通用超时、重复次数或复现容差。 |
| Ducktor 的 [E01](repositories/HKUSTDial/Ducktor/cards/E01.md)、[E02](repositories/HKUSTDial/Ducktor/cards/E02.md)、[E05](repositories/HKUSTDial/Ducktor/cards/E05.md) 及 Supervisor-Skills 的[评测设计](repositories/HKUSTDial/Supervisor-Skills/skills/benchmark-paper-template/references/experiments.md) | 小试先验证最关键的前提，匹配预算和解析规则，按错误类型复核。把数据采样和训练种子分开。 |
| nature-skills 的[异常记录](repositories/Yuan1z0825/nature-skills/skills/nature-experiment-log/templates/anomaly-log.md)和 PaperSpine 的[证据记录](repositories/WUBING2023/PaperSpine/dist/codex/skills/paper-spine/references/scientific-evidence-ledger.md) | 记录首次偏离、影响范围和恢复条件。结果文件关联到具体运行和决策，改变后触发下游复核。 |
| K-Dense 的[分析选择](repositories/K-Dense-AI/scientific-agent-skills/skills/statistical-analysis/references/test_selection_guide.md)与[假设检查](repositories/K-Dense-AI/scientific-agent-skills/skills/statistical-analysis/references/assumptions_and_diagnostics.md) | 先明确估计目标和独立单位。CLI 只做等权配对描述，不根据观测结果自动挑选检验。 |

训练排错参考 [Karpathy 的训练经验](https://karpathy.github.io/2019/04/25/recipe/)，把极小样本拟合作为适用时的实现检查。配对差参考 [NIST 的成对观测说明](https://www.itl.nist.gov/div898/handbook/eda/section3/eda353.htm)。实验设计参考 [Bouthillier 等对基准波动来源的研究](https://arxiv.org/abs/2103.03098)，区分采样、初始化和超参数选择。复核误差线含义与算力记录参考 [NeurIPS 论文检查表](https://neurips.cc/public/guides/PaperChecklist)。

## 验收记录

使用临时 Git 课题和三个独立的 Codex CLI 会话，关闭通用记忆和网页检索，保留项目指令和本地 Skill。运行教学数据无需外部数据集。三个会话的观察如下。

1. 只给「重排提高首位命中」的初步想法，要求先定判据。导师先留 P1，再运行示例、复算 q1，保存 R1、R2、A1、D1。一次用普通进度命令修改卡片实质字段的请求被拒，改为只更新位置和待办后保存成功。已在[卡片说明](../research-mentor/references/cards.md)明确两种更新方式。
2. 新会话从「继续排错」进入。导师识别 deeper 同时改变候选深度，拒绝单独归因。复核 q2 和 q5，比较保留正确查询和增加候选的两个方向。决策 I1 保存选择理由、翻错率不降或总命中降低时停止的条件，更新 P1 的返回点。
3. 提供 challenge 文件并要求不修改既有文件。导师从上轮取回规则，复核四份 CSV，发现翻错率均为 1/3、总命中比全量重排低 25 个百分点，建议暂停并保留正反结果。遵守本轮只新增文件的约束，另写复核记录，没有更新原数据库。该回合验证了恢复和改判，写回由前两轮与自动测试覆盖。

自动测试在仓库根运行 `python3 -B -W error -m unittest discover -s tests`。本轮 30 项通过，其中 [7 项实验测试](../tests/test_experiments.py) 覆盖正反例、控制变量不匹配、样本错配、数值与方向、失败状态、记录依赖、跨窗口和源文件变化。另有 6 项独立原型测试通过，Skill 格式检查通过。

这些结果验证了本地命令和上述情境下的指导行为。尚未验证真实 GPU 长训练、远程调度或桌面端多窗口交互。脚本按 ID 对齐两份可装入内存的表，只核指定控制列。漏报的配置差异、两边共同漏掉的样本、有效独立单位以及因果假设仍需回到原始资料核对。

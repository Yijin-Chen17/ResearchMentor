# 从实验计划核到论文数字

学生只想知道工作是否完成时，按[完成程度](progress-check.md)分别报告执行、核验、科学回答。下文 checkpoint 提供核验依据，不能用 route 直接判定整项研究已经完成。

先用[本轮请求与原方案](research-context.md)定位要核的判断。只说「跑完了」时先核运行对应的方案版本与组别。确有多项可能且会影响回答时再问。对“现在能写摘要吗”，任选一句最强承诺，从原文回算到计划。对“跑完了吗”，从计划的组别和产物入手。只有旧材料就先核原件，缺失的条件留空或标未知，禁止事后补写成预先决定。

## 从承诺到运行

开启时用 `M schema 类型 --extended` 查看扩展字段。在[卡片](cards.md)的 data 内填，保留原有必填项。按需删除不适用的可选表，不能把占位符当数据。有实验设计但还没见数据时先存方案版本。

1. **plan** 的 dataset 与 exposure 成对出现。为同一评测划分使用稳定 ID，fresh 表示设计时尚未看过，seen 表示已见，unknown 表示无法确认。记录代码、标签、调参或挑选停止时点是否接触过测试集。脚本只会查本项目内在该方案实质版本之前、同一 dataset ID 已记录的已完成运行，能查到历史版本。换别名、重叠样本、事后补录和项目外观察仍需人工核对。
2. 可选 cells 为所有计划的 arm 和 slot 组合，例如每个方法分别跑 42 和 73 两个种子就写四行。run 写相同的 slot。无 cells 时每组默认一个 `-`。每次重试保留独立 ID，补一项改动应另立计划。先用一条输入验证开关真的改变了代码路径，再用已知真值检查计分。按[实施](experiment-run.md)检查版本和运行状态。
3. `M checkpoint P` 检查计划。看 cells 的 attempts、completed。缺组先查排队或中断，不能看到空格就重启。旧方案中途改判据后，旧尝试不自动算到新版。核实确实只需补缺的部分后再执行。inspect_results 只表示登记的格子有可读产物。
4. 可选 rules 仅适用于两份逐 ID 配对 CSV 的**均值改善下限**，每行限定同一 slot 的两组。count 是预期配对行数，match 为必须相等的控制列，用逗号分隔，无则填 `-`。minimum 含等号，fraction 以百分点计，raw 用原单位。higher 用候选减基线，lower 用基线减候选。多条规则要求全部达到。置信区间、严格大于、跨种子平均等其他判据写在 criterion 内并单独复算，不要用近似规则替换。

示例只展示 plan 新增部分，原 arms 需包含这两组。教学数据本身已看过，必须保留探索边界。

```json
{"dataset":"toy-dev","exposure":"seen","cells":[{"arm":"baseline","slot":"42"},{"arm":"rerank","slot":"42"}],"rules":[{"control_arm":"baseline","test_arm":"rerank","slot":"42","unit":"qid","metric":"hit","scale":"fraction","direction":"higher","match":"split,depth,candidates,truth","count":"6","minimum":"16.67"}]}
```

## 把两种解释留在同一次对照里

plan 的 contrasts 可省略。已明确判别实验时每项给出 control_arm、test_arm 和相同 slot（没有 cells 时用 `-`），再写两种解释下可观察的区别、无法判别时怎么办和对应交付。沿用 plan 的分组、预算和原判据。同一臂跨条件比较时先把实际条件声明为不同的组。不要给旧方案倒填。

```json
{"contrasts":[{"control_arm":"baseline","test_arm":"rerank","slot":"42","if_main":"同池首位改善","if_rival":"同池无改善，放宽池才改善","undecided":"同池区间过宽则限为先导，不推断原因","deliverable":"同池逐查询胜负表，列出池外正确答案数"}]}
```

`M checkpoint 方案ID` 按原组带回两边预测。旧卡缺失返回 null。程序检查组别、配置和明显同文，真正的可区分性由导师核实。这里的预期不会覆盖 prediction 或 rules，也不授予运行权限。

## 如何接回原预测

按[原问题与事前判据](original-criteria.md)先查当时的方案和已见材料。plan 中 hypothesis 是假设，criterion 保留原判读文字。data 可分别增加 prediction（可观察的预测）、success（成功条件）、stop（停止条件），各自独立可选。checkpoint 缺这些字段时返回 null，回查原文，不能用假设填补预测。核对 rules 与文字是否一致。查旧运行用 `M resume 运行ID` 的 plans，不能用当前版替代。时间和来源另看当时的逐问记录。

将 analysis.runs 绑定到实际使用的运行。新增五项判读一起填，依据不足时保留旧结构也可以。

- test_role 选 primary_test 或 exploratory。核对“承诺的比较、实际比较、为何偏离”。同一数据上临时选出的子群只能作为线索。
- integrity 为 checked、invalid 或 unchecked。核对输入版本、独立真值、程序是否读取本轮产物，比较双方能用的信息和调参预算。只有代理真值就限定主张，发现失真先回[失败诊断](failure-diagnosis.md)。
- precision 为 adequate、limited 或 unknown。围绕原判据解释不确定性，检查重复测量和独立单位，不把样本多或单次显著当成充分证据。
- protection 选 met、violated、unchecked 或 not_applicable。检查原图性能、最坏群体或成本等**预先约定**的保护条件。
- judgment 指回实际证据，说明主指标、反例和哪个动作能改变决定。把降低复杂度、补一格对照与暂停作比较。

运行 `M checkpoint A`。看绑定版本、原判据、实际纳入项、未纳入尝试、阈值、已见划分和阻碍。alerts 中有新反证也须回核。route 是检查建议。要决定[下一步投入](improvement.md)，先核当前目标、已有产物和剩余资源。

| route | 带学生做什么 |
|---|---|
| repair / recheck | 修测量或复核原件。文件字节相同可能是确实打平，也可能读错文件。多个成功尝试要核选择规则。不要为了通过检查删除记录。 |
| supplement | 区分漏纳入、在途、缺失和精度不足。先核已有记录。仅在新证据可能改变决定时考虑补测，说明相反结果与仍未定的去向。 |
| explore / narrow | 已见数据、多方案或保护条件有问题。保留实际观察，限制适用范围。新预测另起独立验证。 |
| review_support | 核假设、控制、精度与替代解释后决定是否报告支持。人工字段仍需核原件。 |
| review_alternatives | 检查能否排除有意义的收益。可靠负结果可完成复现目标，未获授权不自动转向。 |

## 同时核几项证据

在规划整篇、决定是否扩大投入或起草贡献前，先按[整套设计](study-design.md)列出缺了哪项就必须改主张。已有记录且允许读取时，可在一次只读查询中并排看几个当前版本。主辅分工是导师对本次问题的判断，不能修改原实验的主次指标。没有卡片的缺口也要列出，不为查询专门建卡。

```sh
M study --primary A P2 --support S
```

- primary 必填，support 可省。传方案或分析 ID，各用一次。例中 A 检查整体收益，P2 是不可缺的机制对照，S 只提供案例解释。问机制时 P2 尚无结果就保留未定，S 表现再好也不填这格。若只问整体收益，重按该句的条件选择必要项。命令不保存角色或改焦点。
- 逐行先看 review、alerts、panels 与 blockers。recorded_conclusion 仅转述已登记的分析结论，需要重新对照原件。有来源变更、专项前提未解或主要异议时回原件。missing_cells 列无可用完成记录的组别与尝试 ID，先查在途和失效文件。omitted_cells 仅在可检查的分析上列已完成但未纳入的格。没有返回这些字段时不能推断完整。细查每次尝试、判据与数值用 `M checkpoint ID`。
- shared_plans、shared_datasets 只提示标识相同。两份分析引用同一次实验不能算两次独立支持。标识不同仍需核重叠、调参、历史使用和测试泄漏。结合原件给每句可写范围、反例和最小缺口，不能按支持项计票。旧稿的引用版本仍用 [M audit](handoffs.md)。

## 核对数字和稿件

analysis、claim、paper、figure、revision 可以加 numbers，每个关键数字一行。两份 CSV 和所引稿件用 `M fingerprint` 绑定到本卡 files。analysis 中的 CSV 还必须来自列出的 run。at 指向 UTF-8 稿源路径，或用 `-` 引卡内 contrast、statement、rewrite、draft、caption、已核的 excerpt 或回复 reply。excerpt 原样摘录足够区分组别的句子。下例故意保留错误，供复核。

```json
{"numbers":[{"at":"-","excerpt":"本例提升33.33个百分点","baseline":"toy/baseline.csv","candidate":"toy/rerank.csv","unit":"qid","metric":"hit","scale":"fraction","direction":"higher","match":"split,depth,candidates,truth","count":"6","stat":"change","expected":"33.33"}]}
```

用 `M audit ID` 逐层检查绑定的依据。stat 为 change 时始终核候选减基线，符号按原文，精确到原文小数位，恰好居中向远离零取整。baseline_hits 和 candidate_hits 只接受二值命中列和原样分数，例如 4/6。数字指向原文和源文件，不能借另一子组的同值过关。

示范时从 3/6 到 4/6 只多 1 条，精确增量是 100/6 个百分点，写 16.67 正确。若事前最低要求恰好是 16.67，精确值仍低于门槛。回到摘要、图注与回复信同步修正。先看 review、findings 与 alerts，再看 numbers 和 checkpoints。未登记的卡内数字可能是编号或类别，核后说明。只核登记的摘句，不能保证覆盖整稿。重复测量先按 [panel](experiment-analysis.md) 核重，配对行数相同仍需核 ID 总体、分母和分析单位。独立性、置信区间和因果关系须另核。

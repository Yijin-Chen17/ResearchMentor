# 论文带教与实测

这一阶段实现[整体规划](research-mentor-plan.md)中从结果到论文的写作、图表、审稿和返修部分。教学数据和稿件均为虚构。示例展示如何把有问题的短稿改成有据可查的评测说明，篇幅与结构无需套用到其他论文。

## 试着先审一遍

先只读[原稿](examples/writing/original.md)，把最容易误导读者的句子圈出来。回到[原排序](examples/writing/toy/baseline.csv)和[重排](examples/writing/toy/rerank.csv)逐条对照 pred 与 truth。读图前，试着分别回答这三个问题。

1. 哪一行能反驳所有人都受益的判断？
2. 哪个错误再换排序也无法挽回？
3. 两个配置都得到 5/6，能据此把它们互换吗？

![固定两候选的六条查询中，两条纠错、一条翻错、三条不变](examples/writing/change.png)

q2 的 a 在候选中，重排却选了 b。q5 需要 c，任何仅在 a 和 b 中选择的方法都无法选中它。扩大候选池的 deeper 纠正了 q5，选择性重排的 guarded 保住了 q2。相同的总分来自不同的变化。主线由此转为「平均命中率改善时，哪些结果变差，又有哪些错误超出排序器的能力？」

## 从审稿到改稿

| 编号 | 原稿问题 | 怎样改，怎样验收 |
|---|---|---|
| S1 | 摘要把 83.3% 归给两候选全量重排 | 摘要、结果段、图注都用同一比较，3/6 到 4/6，差 16.7 个百分点。另述三候选设置。 |
| S2 | 原稿承诺逐条改善 | 写清两胜一负三平，q2 是反例。图中的零可能两次都对，也可能两次都错。 |
| S3 | 标题及摘要声称加速 | 没有可比的计时证据，撤回速度承诺，保留限制。 |
| S4 | 宣称算法创新，材料仅给预测 | 明确贡献范围为固定预测的评测示例，写清配对和计分。若再提方法创新，应另核算法、相关工作与独立验证。 |

对读[修订稿](examples/writing/revised.md)和[逐项英文回复](examples/writing/response.md)。先暂时不看回复，单靠修订稿能否回答四项疑问？读者无需知道修稿过程，正文只保留可验证的做法、结论和约束。回复则明确说清哪些内容已改，哪些证据仍缺失。

## 复现配对图

在已启用的独立教学课题运行。使用 Python 3.11+ 和 Matplotlib 3.6+，输出目录必须是新的。若已有 toy 文件可省略第二行。记录与比较命令本身不依赖绘图库。

```sh
scripts="$HOME/.agents/skills/research-mentor/scripts"
python3 -B "$scripts/pilot.py" toy
python3 -B "$scripts/mentor.py" plot toy/baseline.csv toy/rerank.csv \
  --id qid --metric hit --direction higher --scale fraction \
  --match split depth candidates truth --labels Baseline Reranker \
  --measure Hit@1 --out fig1
```

图以候选组减基线表示差值。中文示例把最后两行的组名、标签和输出选项换成 `--match split depth candidates truth --labels 原排序 重排 --measure 首位命中 --lang zh --out fig-zh`。超过 20 对时用经验累积分布显示全体变化。这个阈值只决定显示方式。分组、删样本、选显著性检验和统计推广都不能交由这张图决定。

打开 change.png 检查零点、字体、正负号和图例，回到 pairs.csv 对读第二行样本，核对 summary.json 的单位、匹配列与指纹。change.svg 可继续编辑，change.pdf 供排版。复核后再用 figure 卡保存产物与证据。大型稿件用稳定原稿快照保存审稿基准，另写修订版本，避免把审稿当时的证据覆盖掉。

## 依据和改造

上游版本由[本地清单](repositories/sources.tsv)固定。具体方法入口如下，运行时不要求安装这些项目。

| 本地资料 | 采用与调整 |
|---|---|
| Ducktor 的 [W01](repositories/HKUSTDial/Ducktor/cards/W01.md)、[W06](repositories/HKUSTDial/Ducktor/cards/W06.md)、[W12](repositories/HKUSTDial/Ducktor/cards/W12.md) 与 Supervisor-Skills 的[技术论文提纲](repositories/HKUSTDial/Supervisor-Skills/skills/tech-paper-template/references/thinking-template.md)和[一致性检查](repositories/HKUSTDial/Supervisor-Skills/skills/tech-paper-template/references/consistency-checks.md) | 先找可兑现的贡献，再让引言缺口、方法与结果逐项对应。按读者需要决定过渡和章节顺序，不限定贡献或引用条数。 |
| PaperSpine 的[贡献](repositories/WUBING2023/PaperSpine/dist/codex/skills/paper-spine/references/contribution.md)、[动机](repositories/WUBING2023/PaperSpine/dist/codex/skills/paper-spine/references/motivation-thread-writing.md)、[图表](repositories/WUBING2023/PaperSpine/dist/codex/skills/paper-spine/references/figure-story.md)与[逐条回复](repositories/WUBING2023/PaperSpine/dist/codex/skills/paper-spine/references/respond.md) | 区分研究价值与实际贡献。让图中可见的反例约束结果段。给每个可独立回答的要求一个稳定编号，在现有笔记里跟踪。 |
| ARIS 的[主张核验](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/paper-claim-audit/SKILL.md)、[写作](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/paper-write/SKILL.md)和[答辩](repositories/wanshuiyin/Auto-claude-code-research-in-sleep/skills/rebuttal/SKILL.md) | 核查同一数字在不同位置的版本、分母与单位。保留稿件快照，按影响和限字取舍，不自动清理旧稿或调用外部评审。 |
| nature-skills 的[实验与主张](repositories/Yuan1z0825/nature-skills/skills/nature-writing/references/experiments.md)、[图形质量](repositories/Yuan1z0825/nature-skills/skills/nature-figure/references/qa-contract.md)、[审稿维度](repositories/Yuan1z0825/nature-skills/skills/nature-reviewer/references/review-axes.md)和[一致性核查](repositories/Yuan1z0825/nature-skills/skills/nature-reviewer/references/forensic-consistency-audit.md) | 区分读者可见证据与稿外复算。先生成并查看图，再核图注与单位。期刊版面数值不跨场所照搬。 |
| ARS-Codex 的[复审流程](repositories/Imbad0202/academic-research-skills-codex/skills/academic-research-suite/ars/academic-paper-reviewer/references/re_review_mode_protocol.md) | 先读新稿，再核旧稿、差异与回复。一次模型自查不能宣称独立审稿共识。 |

章节与段落练习参考 [Mensh 与 Kording 的论文结构建议](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005619)，让段落从读者问题走到可核对的回答。图形选择和图注参考 [Rougier 等的绘图建议](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833)。逐项回应和清楚标出改动参考 [Noble 的审稿回复建议](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005730)。

## 实际验收

- 两个临时 Codex CLI 会话禁用通用记忆与网页检索。首轮从短稿和四份 CSV 核对 24 项预测，保存贡献、图、论文主线和四项模拟意见。次轮接续原意见，另写英文短稿和回复，逐项核对后保存 REV1，原稿未改。以上示例整理自实测产物，调整了链接和个别措辞。
- [自动测试](../tests/test_writing.py)覆盖证据不足、变更传播、缺失或重复回复、修订原句不符、未完成状态、输出路径与实际绘图。运行命令见[项目说明](../README.md)。另实际查看中英文示例的 PNG 预览。
- 校验程序能核对绑定版本和文本原句存在性。稿件语义、图注与数据是否一致、回复是否解决问题仍需逐项阅读。验证使用合成材料和 Markdown，未覆盖真实投稿系统、外部同行评审或特定期刊 LaTeX 模板的排版验收。

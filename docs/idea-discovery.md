# 如何判断已有工作、剩余研究价值与跨领域启发

面对一条 Idea，导师先还原最容易被已有工作推翻的主张，再评估剩余问题值不值得投入。学生卡在同一个领域时，从目标和约束出发找异领域操作，再回到本领域检索已做过的迁移。下面记录一次实际检索和一次探索实验。检索范围有限，未进行系统综述。

## 这次的真实问题

[上一轮实验](examples/digit-shifts/revised.md)把 1,347 张原图扩到五倍。现在如果只允许另存 256 张副本，能否用最远优先的选样规则改善斜向识别？学生的初始提法是“提出一种全新的距离选样规则，用在训练增强上”。应先把规则、应用和收益拆开。

### 检索从哪里转向

下列为本轮实际网页检索所用的关键词摘记与核查位置。它们来自不同问题，按教学顺序排列。没有把网页搜索算成多个专业数据库独立检索。

| 路线 | 关键词与落点 | 读完后怎样改变判断 |
|---|---|---|
| 目标领域 | nearest neighbor classification、prototype selection、farthest、k-center | 直接搜到多种类型的代表选择。只凭“原型选择”无法判断是不是同一更新式，进一步搜索最坏服务距离。 |
| 设施选址 | minimax location、facilities、discrete k center、Gonzalez。见 [Mount 讲义的贪心步骤](https://www.cs.umd.edu/class/fall2025/cmsc451-0101/Lects/lect06-greedy-k-center.pdf) | 每轮加入离最近设施最远的点。已有图库可以当初始设施。该目标优化距离覆盖，不能直接推论分类准确率。 |
| 土壤光谱校准 | Kennard Stone、sample selection、maximin、spectroscopy。见 [Ng 等，2018，Kennard Stone Sampling](https://doi.org/10.7717/peerj.5722) | 光谱中的选样也有最大化最近距离的步骤。这里借用选择准则，保留原图库作为初始集合，未照搬初始化、数据处理或性能结论。 |
| 带回机器学习 | core-set、active learning、k-center。见 [Sener 与 Savarese，算法 1](https://arxiv.org/pdf/1708.00489) | 从已有集合出发按最远优先扩充的规则已出现。原文用于主动学习选择标注对象，不能把它说成已经验证本例的副本策略。 |
| 回查增强 | data augmentation、coreset、subset。见 [Liu 与 Mirzasoleiman，2022，算法 1 和式 9](https://proceedings.neurips.cc/paper_files/paper/2022/file/2130b8a44e2e28e25dc7d0ee4eb6d9cf-Paper-Conference.pdf) | 选择子集再增强已有研究。其方法涉及类别、梯度空间和训练更新，本次选择已生成副本用于 1 近邻。不能再以“首次把子集选择用于增强”为卖点。 |
| 查最强反例 | nearest neighbor、handwritten digits、farthest first、augmentation、direction matched random | 本轮未确认条件完全一致的原件。组合词过长可能漏召回。应另追训练集压缩、样本编辑和增强选择的引文及代码，暂不宣称新颖。 |

**逐项结论**。选择规则有单篇直接覆盖，应用动机与已有工作相交，固定原图库、同方向配额的实证差异仍待核。多篇分别包含若干部件，并不能证明一篇文章已做过完整方案。把候选问题改成“方向构成固定后，距离选择还贡献多少，是否值得额外选样成本？”

### 能不能用一个便宜实验改变建议

在原切分上生成八方向候选，共 10,776 个。原图库保留，额外选择 256 张。每一步从训练候选中选到当前库的最小平方欧氏距离最大者，距离并列按候选顺序。只使用训练图做选择。用 0 到 19 共 20 个种子做均匀无放回抽样。**第一次结果出来后**发现贪心方案选了 153 张斜向副本，均匀随机平均仅 131.3 张，于是追加一组按八个方向各自固定名额和顺序、在方向内随机抽取的对照。

| 方案 | 斜向副本数 | 斜移命中数 / 1800 | 斜移准确率 | 训练候选到最近原型的最大平方距离 |
|---|---:|---:|---:|---:|
| 均匀随机，20 次均值 | 131.3 | 1427.90 | 79.33% | 1978.65 |
| 匹配方向随机，20 次均值 | 153 | 1448.25 | 80.46% | 1924.35 |
| 最远优先，一次确定选择 | 153 | 1476 | 82.00% | 1326 |

原图均命中 443/450。贪心与均匀随机均值相差 48.1 个视图，约 2.67 个百分点。匹配方向后相差 27.75 个视图，约 1.54 个百分点。20 个匹配随机库里有 3 个至少达到贪心方案的命中数。覆盖改善不能保证每次都赢。这里的 20 次仅反映选样随机性，四个视图共享底图，也没有 1,800 张独立样本。两种随机基线的差距不能直接当作方向构成的因果贡献。

**本轮建议是收缩问题，保留一次限额验证。** 若目标是维护固定容量图库，选择本身的时间和成本会影响是否采用。当前只匹配库容，没测选样成本，未预设最小可接受增益，使用的切分也早已看过。下一步先查有没有同配额实验，再以独立划分、预先确认的收益门槛和选择成本比较。如果廉价配额策略已达到需求，优先复用它。如剩余优势稳定、覆盖收缩与分类结果不一致的原因有可检验预测，才考虑继续机制研究。没有独立数据时，可以交付这份教学反例，暂停泛化主张。

[选样代码](examples/digit-shifts/selection.py)沿用原数字研究的环境和[数据说明](examples/digit-shifts/README.md)，[逐种子结果](examples/digit-shifts/selection.json)可重算。下面第一条命令在仓库根目录运行。第二条在已开启的课题内用 Skill 工具运行，替换为实际仓库路径。scout.json 的四条候选是从上述来源人工整理的检索片段，用来复演分路排序，不能用于估计开放检索的召回率。

```sh
python3 -B docs/examples/digit-shifts/selection.py
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py scout < /path/to/ResearchMentor/docs/examples/digit-shifts/scout.json
```

## 为什么这样改

| 依据 | 落到项目里的动作 |
|---|---|
| [Hope 等的类比检索研究](https://ijcai.org/Proceedings/2018/0736.pdf)把目的与机制分开研究。原实验涉及产品描述。 | 先移除学科名，分别搜同目标与同操作。通过角色映射和失败例判断能否迁移，不假定不同领域效果相同。 |
| [LitSearch](https://aclanthology.org/2024.emnlp-main.840/)比较了真实科研问题上的多种检索和重排方式。[Shahid 等的查新研究](https://aclanthology.org/2025.sdp-1.9/)把广泛召回与分维度比较结合。 | 搜索先分路保留候选，再回原文按照具体贡献重排。scout 只做本地词组筛选，语义判断由导师结合原文完成。没有复现论文模型，也不继承论文报告的性能数字。 |
| [SciMON](https://aclanthology.org/2024.acl-long.18/)把检索启发、与前作比较及想法修订结合。[DARPA 的 Heilmeier 问题](https://www.darpa.mil/about/heilmeier-catechism)追问受益者、风险、成本和阶段验收。 | 改题后重新检索，再明确值得改变什么选择。不给新颖性、研究价值或录用机会编百分比。 |
| 本地 [ARIS 选择启发](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/idea-creator/SKILL.md)与[近似工作核查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/novelty-check/SKILL.md) | 先找最强反证和可定位的工作，再决定撤回哪条。去掉固定模型、命中数和统一年份要求。 |
| [ARS 领域桥接](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/deep-research/references/interdisciplinary_bridges.md)与 [Supervisor 分学科搜索](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/deep-research/references/search-strategy.md)、[多维评估](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/five-dimensions.md) | 分开查异名、机制和应用。按任务选效果、成本、稳健性等维度，每项都要对应具体对照，避免把多个维度加成总分。 |

## 操作入口

[跨领域检索](../research-mentor/references/transfer.md) · [贡献对照](../research-mentor/references/overlap.md) · [价值判断](../research-mentor/references/value.md) · [卡片与接续](../research-mentor/references/cards.md) · [测试](../tests/test_discovery.py)

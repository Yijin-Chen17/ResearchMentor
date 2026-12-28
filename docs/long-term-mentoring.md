# 长期带教如何接回科研现场

科研任务、个人练习和团队汇报各自保存。实验失败可能带来重要发现，导师帮忙完成一张正确的图也不能说明学生已经能独立作图。项目复盘要同时回答两个问题。哪些证据改变了下一步投入？哪些判断下一次可以由研究者自己完成？

## 两次独立会话试跑

在临时课题中使用两次独立的 Codex CLI 会话，关闭通用记忆读取，沿用项目内的导师记录。数据、答题记录和资源约束均为合成案例。

1. **从旧错误接回**。两份材料里都混用了百分比和百分点，建议先示范。第一个窗口核对两道新材料上的独立正确回答，转到边界练习，留下「误伤率从 0% 到 5% 时，可以报告哪些变化？说明分母并写一句结果」。没有把导师复算实验的操作记成学生的新技能。
2. **用反例决定是否再调一周参数**。导师逐条核对原排序、全量重排和门控重排，交付配对核对表。开发样例分别命中 3/6、4/6、5/6，构造反例分别命中 3/4、3/4、2/4。门控保住了一条已答对的查询，也错过了一次纠错，另有一条仍被翻错。检查表可以验收，推广结论仍缺证据。
3. **写出会改变建议的条件**。没有新数据与预算，建议暂停在这十条上调阈值。取得独立目标查询后，冻结阈值，检查触发日志，在相同候选下比较翻错和总命中。只有翻错减少且总命中不降才考虑续投。这是该案例的建议判据，须结合实际目标确认。构造反例不能估计真实误伤率。
4. **换窗口做复盘和组会**。第二个窗口找回尚未作答的原题，重新核对十条预测，保存完整复盘和组会记录。三分钟讲稿在 0、30、80、135 秒依次讲问题、开发结果、反例和重启条件，另备两项答疑。稿件没有包含个人错题。原任务及练习保留，复盘后看板没有重复列出已覆盖的工作。秒数为计划，未做真人朗读计时。

## 日常检查

打开课题后可以直接用自然语言提出要求。下表列的是导师内部操作，命令约定见[研究卡](../research-mentor/references/cards.md)。

| 要确认什么 | 检查方法 | 结果怎么用 |
|---|---|---|
| 为什么减少提示 | `M coach '指标单位'` | 查原尝试、材料和提示程度。学生能纠正误判或暂停使用一条记录。自述和习惯分列。 |
| 到期了先做什么 | `M resume`、`M board` | 核验阻碍、实际交付和旧依据，优先解决会影响多个下游判断的事项。 |
| 别的窗口刚写了结果 | 全局复盘保存开始时的 cursor | 晚到的结果留给下次检查。多个完整复盘优先取覆盖工作最远的一次。局部回顾不重置周期。 |
| 组会能否沿用旧稿 | `M report ID`、`M brief ID` | 已绑定的证据变化会阻止导出。只导出指定汇报字段，仍需人工核实字段里的私人信息、图表和结论。 |
| 调整周期和学习记录 | `M settings` 后按返回版本修改 | 0 天关闭复盘提示。关闭 learning 暂停新增观察和自动建议，保留已有历史。配置仅影响本课题。 |

同一材料以稳定名称去重。名称写法不一致可能被算作不同材料，需对照原记录修正。最近五份材料、两次独立完成、30 天后回忆检查、默认每 7 天复盘及提前 3 天关注期限均为产品初始规则。它们不提供个人能力分数，也没有经过长期学习成效验证。实际教学深度服从当前表现和本人要求。

## 方法来源与调整

以下文件按[本地参考仓库快照](repositories/sources.tsv)阅读，链接指向相应版本。上游工具无需安装。实现使用现有课题数据库和版本检查。

- Ducktor 的[学习复盘](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-learn/SKILL.md)与[追问时机](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-why/SKILL.md)强调回看约定、结果和判断来源。这里把承诺、判断归属和下一次独立练习分开记录，赶交付时允许直接完成。
- [ARS 的苏格拉底式提问](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/deep-research/references/socratic_questioning_framework.md)提供澄清概念、检验假设、追问证据的方法。结合 [IES 学习实践指南](https://ies.ed.gov/ncee/wwc/PracticeGuide/1)关于交替使用示范与解题、间隔学习和主动回忆的建议，每次选择能暴露当前误解的一问，再换材料检查迁移。
- Supervisor-Skills 的[资源与阶段匹配](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/lifecycle-capability-matching.md)和[关键缺陷检查](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/fatal-flaws.md)，结合 [DARPA Heilmeier 问题清单](https://www.darpa.mil/about/heilmeier-catechism)对成本、风险及阶段检验的追问，落实为同一预算下的路线比较。区分关键前提失效、可修复的验证问题和暂时缺资源。
- ARIS 的[研究迭代](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md)和[论文报告](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-talk/SKILL.md)用于回到原问题、选择听众真正需要的证据。[Scientific Slides](https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/scientific-slides/SKILL.md)的时间与讲稿安排用于分段预算。[科研进阶经验](https://github.com/pengsida/learning_research/blob/1ee561e5019fcc7d102b9a647591372871e40204/getting_advanced_in_research.md)里的写作、实验和汇报练习被放回实际课题，每轮留下能验收的一件成果。

自动化回归见[长期带教测试](../tests/test_guidance.py)。时间推进通过临时库中的历史日期模拟。两次会话验证接续与产物，不代表数月使用效果。项目记录只在同一课题目录共享，按需进入当前模型上下文。看板和原始笔记均应视为内部材料。

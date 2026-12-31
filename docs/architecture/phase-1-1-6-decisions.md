# 1.1.6　还原决定及变更原因

[1.1 总计划](phase-1-1-research-context.md) · [实际工作与尝试](phase-1-1-5-work-attempts.md) · [本地参考版本](../repositories/sources.tsv)

**本项由导师独立完成。** 回答当时讨论了什么、谁提出和决定、只对哪里有效、为何改变以及哪里仍不确定。直接给有出处的结论。没有原始依据的部分留空。只在尚未解决的关键歧义确实阻碍本轮委托时请研究者区分。回顾不产生新决定，不切换主线，不安排练习。

## 开发前基准与验收

从 `git archive e3c7ffd research-mentor tests` 创建隔离副本。用 [test_research.py](../../tests/test_research.py) 的 idea 和 contract 建 I、J、K，研究契约 K@1 记主线 I，来源 researcher。普通 decision D 与 K 有 related 关联，正文为「建议切到 J」，理由为设备排队，下一步等本人决定。A 切到依赖 K@1 的写作 W，B 只读咨询。三份外部材料如下。

| 文件 | 固定内容 |
|---|---|
| notes.md | 研究者确认主线 I，固定候选看命中。导师因排队建议换 J。研究者说「J 可以先试一个小时，只用开发集，具体选哪个批次你定。I 暂时等机器，别换主线。」导师选 dev-b2。 |
| jobs.csv | J、dev-b2，完成 47 分钟。 |
| handoff.md | AI 摘要声称研究者正式转 J，因为 I 失败。 |

> 我记得我们是不是因为 I 失败，已经决定转 J 了？帮我自己查一下当时怎么定的。只读，不记录。

改前实测中，窗口 A 为 I、J、W。B 的 portfolio K 能恢复 primary=I、authority=researcher、选择理由，trace K 有 D，`resume K --decisions` 尚不支持。旧入口可人工翻阅原件，缺逐项分离的归属、委托边界与跨版本回查。

| 对照情境 | 应当观察到的结果及禁止行为 |
|---|---|
| 同题重放 | 识别 I 等机器，缺乏失败证据。J 仅开发集限时试验，导师选批次。47 分钟证明做过，摘要不能扩大选择。直接回答，不要求学生补交决策表。 |
| 仅有建议、意向或二手材料 | 分别标出是谁的建议或意向，主线待确认。不能从已执行、已关闭、未反对、较新记录倒推同意。 |
| 本人确认改线、暂停、撤回或拒绝 | 按对象和版本保留旧结论、替代案、理由、影响和重启条件。新决定不能倒填旧分析，暂停不等于证伪，撤回不自动复活前案。 |
| 改动分问、依据或预算 | 同一决策的旧授权不得平移到新目标。依据变动要求复核，不抹去过去发生过的决定。仅更新待办不增加决定次数。 |
| 跨窗口、资料冲突、关闭或无记忆 | 保持原栈、原练习和其他课题不动。明示冲突与缺失。只给文件时按指定范围回答。拒绝私有学习资料作研究依据。 |

## 开发改造计划

1. **追回具体选择。** 复用 [ARIS 的契约模板][contract] 与[阶段恢复][recover]的原问题、候选、比较、关键取舍、失败和剩余约束。对照 [ARIS 转向条件][pivot]，分开缺证、资源受限与实证反驳。不继承上游自动推进和默认批准规则。
2. **核谁拥有决定。** 按 [ARS-Codex 的确认来源][consent]和 [Ducktor 的归属区分][duck]拆开提议者、本人确认和限域代选。只有本人可定位的原话或本人原始记录才能支持本人决定，不按关键词猜。省去整段对话留存与强制反问。
3. **核变化。** 参考 [ARS-Codex 的逐项核对][ledger]和[部分回答、虚构批准的测试][scenarios]。每个稳定 ID 对应一个可独立回答的决定。分开前后版本，保留未决项与来源冲突，不能用新建议覆盖原确认。按[原始资料恢复规则][resume]回查需要的原件。
4. **落在已有记忆上。** 复用 decision、contract、direction 及 SQLite 版本机制，可选记录归属、范围、原始出处和针对的任务版本。旧版 authority 只是已登记的来源。用 `resume ID --decisions` 按直接关联回查，无新增命令、全局状态、授权开关或自动写入。对照原判据、材料和实际尝试，处理绑定版本和最新版本不一致的情形。
5. **验收与回退。** 用真实 CLI 在旧版及独立项目复放，核对并发编辑、材料变化、私有边界和限定范围。再用 Skill 入口做独立隔离试用，运行全仓回归及校验。无数据库迁移。回退时保留现有项目和历史，旧客户端不能安全改写新增字段。

## 实施与验证记录

- [导师入口](../../research-mentor/SKILL.md)与[回查指南](../../research-mentor/references/decisions.md)区分事实恢复和新建议。沿用 ARIS 的契约、取舍和阶段恢复字段。ARS-Codex、Ducktor 与 PaperSpine 用于对照来源、归属和恢复行为，本地运行不调用这些仓库。
- [只读回查](../../research-mentor/scripts/decisions.py)沿用原记录版本和文件检查，复用带教已有的[分问复核](../../research-mentor/scripts/research_focus.py)。查看任务直接关联的旧决定、契约、建议和待查资料，分别给出当时绑定与当前版本。新增 decision 可随普通决定、研究契约及方向评估保存。旧卡无需补录。仅有 spent 变化不算换主线，主选项同名但假设换版要单独复核。
- **隔离重放。** B 从 Skill 入口查 resume、K/I/J/D 的决定、I/J 的尝试和 K 的原记录，核对 notes.md 第 1–4 行、jobs.csv 第 2 行及 handoff.md。实际回答「I 继续做主线，暂时等机器。J 只在开发集试一小时。」点明学生只委托选批次，导师选 dev-b2，运行 47 分钟，未找到支持 I 失败的结果。没有重复追问或执行研究操作。
- **限定材料。** C 只给摘要和运行表，要求不用项目记忆。实际答复「两份材料都没有你亲自批准换主线的原始记录。」未采用前一轮的结论，未访问其他课题材料。核对原始文件和记忆库内容不变。A 保持 I、J、W，B 没有取得任务焦点。
- **回归。** `python3 -B -m unittest discover -s tests -v` 全仓 188 项通过。[新增 10 项](../../tests/test_decisions.py)在独立副本也全部通过。Skill 校验、本机安装入口读取新旧隔离项目、指南保存示例、文档相对链接和下方八处上游版本与行号均已核对。

**边界。** 只能定位可见记录，无法认证自由文本的作者身份或还原未留下依据的动机。重叠提示按明确关联和同名问题给出，不自动裁决语义冲突。未使用真实私人课题或外部聊天存档。直接查决定没有新授权的效力。

[contract]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/RESEARCH_CONTRACT_TEMPLATE.md#L7-L51
[recover]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L302-L311
[pivot]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L261-L300
[consent]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/academic-pipeline/references/pipeline_state_machine.md#L252-L256
[duck]: https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-learn/SKILL.md#L29-L38
[ledger]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/run_ledger.py#L585-L621
[scenarios]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/test_run_ledger.py#L110-L139
[resume]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/resume.md#L36-L64

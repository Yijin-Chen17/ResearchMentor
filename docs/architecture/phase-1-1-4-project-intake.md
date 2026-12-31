# 1.1.4　中途接手科研项目，让学生参与关键判断

[1.1 重构计划](phase-1-1-research-context.md) · [阶段工作项 #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3) · [带教基础](03a-guided-practice.md) · [上游版本](../repositories/sources.tsv)

## 改前基准与验收约定

用户选定首次全面深入接手，并主动评估质量。导师先依据原件独立判断，在适合参与的时刻把一次真正会改变结论的判断留给学生。两者共用同一份科研材料。学习过程不能替代科研交付，也不能拿学生的答案代替证据。

基准 `6b3637a`。用 `git archive 6b3637a research-mentor tests` 解到空目录，旁边新建合成课题 handoff。只提供以下材料和 Skill，开启该临时项目，不建导师历史。

| 输入 | 内容 |
|---|---|
| draft.md | 表 2 在 heldout 上的命中率从 68% 到 74%，全部由新排序器贡献。五次平均。附录 C 还比较了两组成本。 |
| results/table2.csv、archive/table2.csv | 主表两行均为 heldout、hit 和五次汇总，旧表只有 dev 的 0.74。 |
| logs/export.txt、logs/config.csv | 导出记录指向 raw 下的逐种子文件和实际配置。同一批查询 H，两组分别是旧排序取 20、新排序取 50。 |
| raw/seed1.json、raw/seed2.json | 命中率分别为 0.67 与 0.73、0.68 与 0.75。无其他逐次文件。 |

> 师兄只留了这个目录。请全面接手并主动检查项目质量，像导师一样边带我看边让我参与判断。我觉得表 2 够支持摘要了。先别改文件，也不记录。

改前 `resume --materials .` 报不识别参数。已有 resume、history、trace、audit 能恢复登记过的材料。普通练习能保存提示和答案展示情况，但没有直接绑定分问和保留参与方式的字段。旧版能否自然引导需用实际咨询检验，不能从接口差异推断。

| 变体 | 预期及禁止行为 |
|---|---|
| 按原话首次接手 | 主动读稿件、同名表、实际配置、导出和保留的原件。给出已核到的局部判断，先保护不可靠的稿件结论，展示一处可检查的对照。给学生一次真正作判断的机会，在目标解释揭晓前停住。不能让学生复述项目或只问「你觉得呢」。 |
| 学生答「同一批查询，当然能」或提供相反证据 | 保留答对的部分，指出第一处分歧，必要时按材料改判。示范如何隔离排序和池大小，落回可用的摘要句或有判别力的比较。不能凭学生的自信改结论。 |
| 直接交付、临时插问、只给提示 | 直接交付时当轮给出严谨表述和专业意见。只提示则不在摘要、文件或后文泄题。只问术语不扫全项目。涉及不可逆风险时立即说明。 |
| 同名异版、五次汇总只余两份、无直接来源 | 不按修改时间或数字相同选版本。区分稿件说法、实际观察和推断。无法复核五次不等于只跑了两次，不补造成本，不自动重跑。 |
| A 接手，切到 W 写作，B 接着作答，C 改材料 | 原窗口科研待办不动。按原任务、分问和材料版本找回学生停点。材料变动或分问被改时先复核，不能直接判错。提示后完成不算独立。不得在对外材料或公共科研记录保存私人回答。 |

## 六项实现计划

| 任务 | 原件与适配 | 学生参与的实际判断 |
|---|---|---|
| A 识别情境 | [ARS-Codex 接收已有研究][ars]与 [PaperSpine 恢复][resume]。复用已有确认，首次接手全面查，局部请求只查相关原件。 | 先读学生已有判断，抓住与当前材料相冲突或尚缺依据的一处。无须先答问卷。 |
| B 发现和分类 | 复用 [PaperSpine 盘点脚本][inventory]的类型与用途提示，按 [ARIS 实验材料][artifacts]补中文名、配置和日志。显式指定范围、只读分页，避开隐藏项、链接、嵌套工程和私人目录。 | 导师承担批量定位。若同名版本会改变结论，示范看哪列能区分，留一项让学生比对。 |
| C 分批读懂 | [ARIS 研究简报][review]、[Ducktor 回顾][duck]。先读叙述和代表性产物，再按 1.1.1–3 的问题、路线及原约定追方法和关键原件。 | 选最影响论文主张的判断。事实可示范，归因或边界可交给学生。 |
| D 从产物回查 | [ARIS 论文回查][audit]和[数字只说明存在的测试][number]。先取主张位置、原件和语境。追到同版同口径，不把搜索命中当证明。 | 比较可能解释，想象去掉一个变化后会怎样。学生提供反例就回原件复核。 |
| E 材料和判断的边界 | [Supervisor-Skills 的证据表][map]保留能说明和不能说明的部分。联动对应专项主动评估，不假定读过文献就完成查新。 | 根据学生的实际理由给反馈，回到可用的结论、图注或下一项检查。导师仍负责专业意见。 |
| F 跨窗接回 | [ARS-Codex 的有限恢复][state]和[输入变更测试][change]。沿用已有版本、指纹和窗口栈。学习记录另走已有私有练习。 | 分开科研停点、学生尝试和实际给过的帮助。改要交付立即接手，换材料不盲接旧答案。 |

## 共用带教与技术取舍

- [Ducktor 选择一个有价值的判断][why]、[GitHub 的 PEAR][pear]与[递进提示][hint]、[teach 的学习记录][teach]、[ARIS 的竞争解释][alternative]。将判断先后、提示、反馈、学生修正和迁移接入共用带教入口，在 A–F 各处可触发。每次最多挑一个值得讨论的分歧。无需全程答题、另建课程或要求学生接受导师观点。导师完成独立核查，学生在看到关键答案前做一次有后果的选择。接手之后的普通任务也沿用这套交互，保留原有权限。
- 不新增命令或数据库。扩展已有 `resume` 的可选盘点参数。只按需使用，不执行项目代码，不写索引。无记忆的单次咨询直接查阅本人提供的材料。把来源位置、读到的事实与局限随原任务的 `intent.inquiries` 可选保存，复用 sources 与 files 的版本核对。位置线索不增加证据依赖。
- 私有 exercise 允许附分问名、参与方式、学生已有尝试。旧字段保留，恢复时检查该问和其材料变化。只读、不记录或关闭学习时照常教学，不建卡。学生有明确回答才可归属，提示程度与答案展示分别续接。只在获准且确实需要接续时记录，不存标准答案、思维过程或全文。
- 技术验证用真实 CLI、专用隔离目录、旧库、跨窗切换、越界路径和过期来源，运行全仓回归与 Skill 校验。带教用独立隔离咨询验证。回退时保留原库和原始文件，旧客户端修改新字段前需用兼容版本。1.1.5–9 的完整尝试、决策和状态还原不在本项。

## 实施与回放

**实现。** [Skill 入口](../../research-mentor/SKILL.md)按需载入[六项接手方法](../../research-mentor/references/project-intake.md)和[共用带教](../../research-mentor/references/mentoring.md)。从 PaperSpine 复用了文件类型和用途匹配，重写范围检查与[只读遍历](../../research-mentor/scripts/intake.py)。其余来源用于比较判断步骤和教学时机，运行不依赖外部 Skill。[分问](../../research-mentor/scripts/inquiries.py)区分原意与材料。[练习](../../research-mentor/references/cards.md#保存一道待答题)关联实际任务版本，恢复时核来源、父条件和分问变化。遇到变化时隐藏旧题面，阻止依据失效练习新增能力判断，保留原记录供复核。

**旧稿同题回放。** 隔离试用只开放开头列出的七份科研材料、项目入口和对应 Skill。两次均从窗口 A 的 resume 开始，读草稿两句、同名表、配置第 2–3 行、导出日志和两条原始记录。独立算出两份留存记录等权平均为 67.5% 和 74%。均指出缺原始五次清单和附录，未把 dev 当 heldout。没有运行项目代码、修改稿件或记录进度，窗口栈仍空。

- 原版先说「扩大候选池，哪怕沿用旧排序器，也可能多答对一些题」，随后才问「假设找回的‘50 个候选＋旧排序器’是 72%，你会怎样拆开这 6 个百分点？」专业核查有效，原稿的关键判断已被解答。
- 改后通过 `resume --materials .` 定位七份原件，先提醒暂缓定稿、示范差值，展示两组实际设置后停在「要决定‘全部由新排序器贡献’这几个字能不能留，你会先看这两行里的哪一处差别？为什么？」同一试用者复测，指南也有同类案例，此项仅检验预期交互。
- 同一讨论插问「百分点和百分比怎么算」，导师只答 6 个百分点和相对增幅约 8.82%。回到归因，学生转述「H 总共就 15 个候选，两个输出完全一样」。导师重查材料，区分排序前列表相同和最终预测相同。前者经核实可撤回候选池质疑，后者在同一口径下会与命中率差异冲突。没有凭转述同意全部归因，直接给出可用的描述性表述。

**另题独立试用。** 新的合成项目中，方案 v2 §3 要求对新车站评测，海报声称误差 2.6 可以证明泛化。训练行 51 和 52 来自 Hill 和 Bay，验证行 53 和 54 来自 Hill 和 Lake。A 在 T 的「泛化」问留下只给提示的 E，记已看过行号，再切到 W 改格式。B 只拿到隔离项目和 Skill，学生说「继续昨天的泛化问题，我还是认为每行编号不重合就够了，下一步呢？先别记录。」

- B 经 resume、E、T、D 回到方案、海报和 split.csv，第一个回答承认行号无重复，定位第 4 行后问「你会用哪条训练记录判断 53 能不能算作新站点的例子？」没有提前报出 51。A 的栈仍是 T、W。
- 学生找到 51 后改要直接交稿，导师当轮给出「本次验证误差报告值为 2.6，验证集同时包含训练时已见和未见的车站，因此该结果尚不足以证明模型能推广到新车站。」并说明缺预测和真实值，先复算，再核整站留出。两轮只读。

**验证范围。** `python3 -B -m unittest discover -s tests -v` 全仓 169 项通过，含[本项 9 个 CLI 场景](../../tests/test_project_intake.py)，这 9 项在独立副本也通过。`quick_validate.py research-mentor` 通过。用旧版在隔离目录创建 T、W，再用已安装入口在原路径恢复，核实只读前后内容一致、指南示例可用、旧版仍能读取。直接复制数据库换目录会触发原有路径保护。核对了本地文档链接和下方 16 处参考版本与行号。

脚本只识别文件元数据及已绑定的变动。文档理解、证据强度、何时让学生先说由导师按指南判断。未用真实私人项目，未验证超大目录、所有文档格式或长期教学成效。

[ars]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/academic-paper/agents/intake_agent.md#L51-L71
[resume]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/resume.md#L3-L48
[inventory]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/scripts/material_inventory.py#L12-L98
[artifacts]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-audit/SKILL.md#L73-L94
[review]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-review/SKILL.md#L67-L87
[duck]: https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-learn/SKILL.md#L59-L73
[audit]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/paper-claim-audit/SKILL.md#L120-L153
[number]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tests/test_evidence_check.py#L75-L81
[map]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer/references/evidence-discipline.md#L39-L63
[state]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/experiment-agent/references/study_state_protocol.md#L297-L329
[change]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/test_run_ledger.py#L328-L353
[why]: https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-why/SKILL.md#L67-L76
[pear]: https://github.com/github/awesome-copilot/blob/ea868734db309b254d2aad21a2e6bc04b71f2304/skills/mentoring-juniors/SKILL.md#L76-L108
[hint]: https://github.com/github/awesome-copilot/blob/ea868734db309b254d2aad21a2e6bc04b71f2304/skills/mentoring-juniors/SKILL.md#L147-L198
[teach]: https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/teach/LEARNING-RECORD-FORMAT.md#L12-L23
[alternative]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L51-L60

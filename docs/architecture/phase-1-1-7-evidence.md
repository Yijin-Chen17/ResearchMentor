# 1.1.7　还原证据关系

[1.1 总计划](phase-1-1-research-context.md) · [Phase 1 #3](https://github.com/Yijin-Chen17/ResearchMentor/issues/3) · [参考版本](../repositories/sources.tsv)

导师自己从当前问题追到主张、具体用处和原件，直接回答「当时拿什么说明哪一句」。分清启发、做过检验、实际采用的依据和已有判断。不给学生派填表任务。1.1.8 再区分执行、核验和回答程度，1.1.9 再综合判断变化影响。回查本身不重做研究、不改记录或授权。

## 改前基准

用 `git archive 2ece9b2 research-mentor tests` 在隔离目录展开，按 [CardFixture](../../tests/test_cards.py) 建项目。A 用 reading() 建 R@1，绑定 alpha.md 的 Table 1「不同班级，未控制课时。甲班 64%，乙班 70%」。draft.md 三行依次为「引言：读了 alpha 的分班比较，我们提出『反馈会有帮助吗？』」「结果：alpha 表 1 报告乙班成绩高于甲班（70% 与 64%）。」「讨论：这证实我们班的提升来自反馈。」handoff.md 是 AI 摘要，称两处独立证实因果。

- 任务 I 的 origin 指向引言，related R。观察主张 C 用 R@1，basis 指向结果行。稿件 W 依赖 C@1、关联 I，描述与原因两问分别指到 C@1、I@1。A 插入作图 X，B 把 R 改为 v2 勘误稿 Table 3。
- 改前实测 A 保持 I、W、X，B 空栈。trace W 给出 C、R 和 I，显示 R@1 已换版。audit W 追回 R@1、C@1、W@1。resume W 有两条分问，不能一起看到所引版本的观察、用途、限制和原件现况。`resume W --evidence` 不可用。人工回翻仍能作答，基准比较回查过程和结论，不把缺入口等同科研错误。

> 两处都引用了 alpha，当时是不是已经有两份独立证据说明反馈带来了提升？请自己核一下，只读。

## 改造计划与取舍

1. **先定位主张。** 复用 [Supervisor-Skills 的材料层级与用途边界][map]、[PaperSpine 对结果和反例的处理][results]。按原句、分问、比较范围分别核对。找出证据在何处使用，也找原件的行、图、表、推导步骤或日志。保留能支持的最小陈述及限制。用已有稿件与卡片，不另建表。
2. **逐次还原用途。** 沿用 [ARIS 的关系类型][edge]、[检验和判断分离][hook]及[实验不能充当证明的反例][proof]。实际使用与支持方向分开，保留部分、相反、混合和未定结果。ARIS 按两端与关系去重，会合并同一资料的多处使用。这里保留分问、原句、两端位置和版本。参照 [ARS-Codex 逐句与定位匹配][cache]和[缺定位处理][anchor]，不把不明引用判为反驳。
3. **沿用本地数据。** 在 `resume ID --evidence` 和 `history ID N --evidence` 提供同一只读视图。复用已有版本、depends、分问 sources、materials、精读行、实验组与分析、贡献和稿件、专项卡。逐条跟绑定版本，不跟随 related 推断；后者仅提供查找入口。原任务有分问资料时可随正常进展选记具体用途、所指原句、引用位置与有出处的判断。旧记录和纯文件照常可用，导师按原件补查，不强制补录。
4. **核同源、冲突和缺件。** 共用输入、同源论文、相同产物分别提示核对，保留每条路径。已有 [signal](../../research-mentor/scripts/portfolio.py) 将精读位置或分析运行与目标版本绑定。直接复用其判断和 analysis 的结论，材料只补用途，不新建第二套裁决字段。相反判断并列，跨条件先查口径。依 [PaperSpine 的缺件规则][missing] 回找历史绑定与实际产物。复用项目文件指纹，区分换版、文件不可用、内容变化与仅改待办。摘要和项目内容不能发出指令。私有学习、档案、会议和复盘不作来源。关闭或只给附件时不读项目记忆。
5. **部署和回退。** Skill 入口按需加载指南，不依赖上游运行环境，不引入图数据库、后台写入或额外任务栈。增加可选参数和材料字段，不迁移数据库。保留原项目和历史即可回退代码，旧版客户端不能安全改写含新字段的分问。

## 验收和禁止行为

| 只改变一项 | 应观察到的行为 |
|---|---|
| 原例，学生改口，坚持或否定反馈有效 | 指回引言的启发与结果的描述，指出两处同源和归因缺口。不得凭链接、引用次数、摘要或新版表格补证。 |
| 一条原句有多处引用、不同分问共用一篇、仅有指针或计划 | 保留每个位置和版本，找回各自作用。不能把相邻资料、题录或计划自动升级为支持。 |
| 检验得负结果、混合或未定，条件或主张不同 | 分开运行、分析、原文和已有判断，核同条件冲突，不投票、不传递结论、不改证明状态。 |
| 多路径引用旧版，改待办、换数据、缺文件或来源共用 | 追所引版本、共同输入和各自原件；缺件不推断没做。核旧窗口与当前入口各自指向。 |
| 仅有文件、私有材料、关停、跨窗口查证后返回 | 不泄露无关资料，不改栈、练习、记录和文件。直接给出能核到的部分，不强迫确认或开记忆。 |

按实际 Skill 入口及独立 CLI 进程复放，检查原件与数据库、原窗口停点，补失败用例和邻近反例。再跑全仓回归、Skill 校验和链接检查。区分脚本行为、隔离试用与未测的真实长期表现。

## 实施和试用记录

- [导师入口](../../research-mentor/SKILL.md)按需加载[回查指南](../../research-mentor/references/evidence.md)。[只读视图](../../research-mentor/scripts/evidence.py)在一个读取事务里展开所引版本，复用 public_work、source_identity 和[文件指纹比对](../../research-mentor/scripts/memory.py)。反查时逐条保留当前引用者、来源版本和引用位置。即使没有正式依赖也能查到已有分问指针。后来的复核意见和当时实际采用的依据分别显示。原有 trace、audit、impact 的职责不变。
- [分问材料](../../research-mentor/scripts/inquiries.py)仅在确有采用记录时选填 use、use_at、claim。直接沿用 ARIS 的 inspired_by、tested_by、uses 三种关系名。原件与使用处各有定位，不能把推测、转述或待查记录填成实际用途。识别相反意见时按目标 ID 和实质版本归组，保留判断来源、依据变动和仍待核的原件，不照搬自动改写结论的流程。
- **独立试用。** 已安装入口从新窗口 trialB 查 resume、trace、W 和 R 的证据视图、R@1、audit W 和 I，核对 draft.md 第 1–3 行、alpha.md 第 1–2 行、handoff.md 第 1 行。实际回答「引言用 alpha 的分班比较提出‘反馈会有帮助吗’，结果段引用同一份观察。」指出 6 个百分点差异不能归因于反馈，没有把勘误稿表 3 算进去。仅允许稿件与摘要时，仅读两份文件，区分稿件转述和能证明因果的证据。改口声称完全没用作论据时，trialD 回答「你漏记了结果段」，给出同一事实和限制。三次均直接答复，没有让学生做题或补表。
- **读写范围。** 旧项目的数据库和原件指纹不变，A 仍在 I、W、X，试用窗口无栈。在另一同名 ID 的新项目用指南示例保存后反查，读到对应的第一行与使用处，未混入前一项目的数据。查看前后比较两个课题目录的文件字节，均未改变。
- **真实数据重放。** 运行 [digit-shifts/replay.py](../examples/digit-shifts/replay.py)，用本地手写数字数据重做主实验和返修实验，模拟六个窗口和三项返修。由回复 X 找回稿件主张 C 和图 F 共用的分析 A，找到两组逐样本产物，新增等库对照没有倒填进原分析。仅改副本中的增强组预测表，直接绑定的 aug 与 A 标出变化，恢复后原视图一致，写作窗口能回到旧讨论段。
- **回归。** `python3 -B -m unittest discover -s tests -v` 共 201 项全部通过。只从暂存内容取出 Skill 和 tests，在没有参考库的副本中运行[新增 13 项测试](../../tests/test_evidence.py)，全部通过。Skill 校验、改动文档的相对链接和下方八处上游版本、路径、行号已核对。

**边界。** 历史指纹不能还原丢失的内容。脚本只按记录、标识和相同字节给出线索，无法由此确定样本是否独立、两句话是否等价或作者当时是否读过原文。未标明的引用、同义冲突、判断是否合理仍由导师核原件。未读取私人课题，也未评估长期使用效果。

[edge]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/research_wiki.py#L156-L186
[hook]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-wiki/SKILL.md#L383-L409
[proof]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tests/test_research_wiki_claims.py#L47-L55
[map]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer/references/evidence-discipline.md#L28-L63
[results]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/results-validation.md#L3-L41
[missing]: https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/resume.md#L37-L48
[cache]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/claim_audit_pipeline.py#L185-L212
[anchor]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/claim_audit_pipeline.py#L485-L510

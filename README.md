# ResearchMentor

在一个科研项目里开启一次，之后可以在新对话里直接说「继续上次的实验」。导师把各项工作的问题、判断、依据和下一步分别记录在本地。实验、查新和写作可以并行，每个窗口保留自己的返回位置。

[当前架构说明](docs/architecture/01-current.md) · [长期科研导师设计与实施计划](docs/architecture/README.md) · [三项里程碑与当前任务](docs/architecture/08-roadmap.md) · [旧项去向](docs/architecture/08a-coverage.md) · [验收案例](docs/architecture/08b-cases.md) · [科研阶段与本硕博能力对照](docs/architecture/04c-research-stage.md)（规划功能，尚未实施）

## 开始使用

在**你的科研项目**中打开 Codex，第一次选中 ResearchMentor 或直接输入 `$research-mentor` 提问，即可在当前项目持续开启。无需额外说「开启」或手动执行 Python。

```text
$research-mentor 我的目标是判断重排模块是否有独立贡献。请先看实验记录，带我找最需要补的对照。
```

首次成功后，导师会说明生效目录和指令文件。之后在同一项目的新会话中，可以直接说「继续」「回到写引言之前的实验」「先看这篇论文会不会影响我们的创新性，之后回来」。

- 只想临时试用，可以说「`$research-mentor` 仅这次，帮我检查这张表」。本轮不读写项目记忆，原开关不变。
- 说「导师状态」可检查设置。说「关闭科研导师」会保留记录。主动关闭过的项目需要明确说「重新开启科研导师」才能恢复。
- 询问使用方法、自动匹配或其他项目的调用不会替当前项目开启记录。

还没有题目也可以直接说「我想了解智能体长期记忆，举个例子就好」。[导师会区分研究方向、目标和本轮关注点](research-mentor/references/research-context.md)。如果只想看表里的一行，不必先说明整个课题。两个窗口在同一个位置追问不同问题时，导师会保留各自的原问题和共享最新版。

同一批材料可以研究不同问题。比如「我既想改进访谈分类器，也想知道教师的表达方式是否变了。这两项各需要什么证据？」导师会[分开判断研究路线、预期贡献与适用边界](research-mentor/references/research-routes.md)，指出哪些材料可以共用、哪些结论必须另查。需要跨窗口接续时，可[按问题保留资料版本与位置](research-mentor/references/memory.md#按研究问题接续)。未定题也能直接咨询。

换了窗口想问「当初是要降低错误率，还是提高速度？」导师会按这次运行绑定的方案[找回原问题、预测和判据](research-mentor/references/original-criteria.md)，指出后来改了什么、哪些只在看到结果后才提出。只剩结果表时可以描述差异，不能据此补造事前门槛。

接手前人的工作时可以直接说「请看草稿和结果目录，主动检查质量，带我判断表 2 能不能支持摘要」。导师会[从关键产物追到原始依据](research-mentor/references/project-intake.md)，跟你一起看影响结论的那一步，听过你的理由再把判断用回稿件。也可以随时说「先只给提示」或「现在直接给我能用的版本」。开启记录后，未完的讨论与科研待办分开接续。

也可以直接问「上次那几组到底跑完了吗，重试用了多少算力？」导师会[还原实际尝试和投入](research-mentor/references/work-attempts.md)，核对方案、日志与现有结果，区分失败、重试、排队和缺失记录。查进度默认只读，无需整理交接表或回答练习。

想查过去的选择时可以问「当时是决定改方向了，还是只让我试了一次？」导师会[核对决定和变更原因](research-mentor/references/decisions.md)，说明谁提议、谁确认、适用到哪里。只查历史不会切换主线或启动实验。

也可以问「这篇论文在引言和结果里各用来说明什么？有没有相反的发现？」导师会[从原句追到当时的依据](research-mentor/references/evidence.md)，分清启发、检验、引用和已有判断，标出共用材料和查不到的原件。无需自己整理关系表。

问「实验都跑完了，两个问题都有结论了吗？」导师会[逐问核对执行、核验和科学回答](research-mentor/references/progress-check.md)。例如，严谨的复现可以回答「提升有没有达到预期」，即使答案是否定的。「为什么会提升」仍需要能区分不同解释的证据。

查完文献回来说「继续写刚才的结果段」，导师会[对照原停点和现在的材料](research-mentor/references/changes.md)，先用一句话交代变化再接着做。只改了图注排版也会提一句。如果换了测试集，会说明哪些数字只属于旧版、哪些独立结果还能保留。

## 哪个方向还值得投入

可以直接这样问导师。三个检查共用原课题的版本记录，旧项目不用重新开启。

| 你的问题 | 导师怎样核实 |
|---|---|
| 上次为什么先做 A？现在换 B 还来得及吗？ | [研究契约与候选池](research-mentor/references/portfolio.md)对照原预测、已看数据、备选和剩余预算，保留中断的工作。 |
| 刚读到一篇相似工作，是否要撤回首创？ | [影响复核](research-mentor/references/impact.md)列出可能受影响的对照与下游记录，核原文后再改建议。 |
| 这些实验能支持摘要里的数字吗？ | [实验验收与复算](research-mentor/references/verification.md)检查漏跑、被忽略的结果和已看划分，用已登记的配对 CSV 复算原句与事前门槛。 |

脚本限于本地记录，检索外部资料由导师在可用工具和授权范围内进行。相似性、数据独立性和科学解释仍需结合原件判断。[设计来源与跨窗口用例](docs/research-decisions.md)

## 换窗口和反复切换

- **接回一串工作**。说「接上次插去查新之前的引言，核对数字后再回实验」。导师可以复制原窗口的返回路径。多次访问同一任务会保留各次停点。
- **两个窗口在写同一篇稿**。一个窗口改引言，另一个写方法。返回时对照中断时的位置和共享的最新判断。若只说「继续」且位置有歧义，先根据实际待办选择。需要独立推进的章节可以分成两个任务。
- **结果或论文变了**。说「这份结果表改了，帮我查哪些主张、图、段落和返修回复需要重看」。导师能沿已绑定的证据版本追溯影响。临时阅读和启发可通过普通关联找回，不触发整条依赖重查。
- **实验还在等**。说「先写方法，实验回来再继续」。上次记录为运行中的尝试会单独列出。真实状态需要重新检查日志或调度器。

旧项目继续沿用现有记忆。旧版本没有保存的分窗口段落位置无法追溯。详见[跨模块和跨窗口审查记录](docs/workflow-audit.md)与[记忆命令](research-mentor/references/memory.md)。

## 从查文献到判断创新性

已有课题可以从任一项进入。想自己练时，试着说「先示范一项，下一项让我做，等我回答再纠错」。想直接得到结果时，可以指定材料、产物和完成范围。

| 模块 | 可以直接这样说 |
|---|---|
| [文献调研](research-mentor/references/survey.md) | 「我只有这篇种子论文，带我改一次检索词，找一个相反结果和一个更合适的基线。」 |
| [论文精读](research-mentor/references/reading.md) | 「先带我看表 2，演示怎么找公平对照，再让我试一下表 3。」 |
| [找 Idea](research-mentor/references/ideation.md) | 「只有一周和已有日志，从这组失败样本找两个解释，选最值得先排查的一个。」 |
| [创新与重合](research-mentor/references/overlap.md) | 「先去掉我的方法名，比较实际操作。帮我划清哪句话需要撤回，哪条还值得做。」 |
| [跨领域找方法](research-mentor/references/transfer.md) | 「我搜到的都是同一批论文。把问题翻译成其他领域的说法，找可迁移的操作，再回来查有没有人做过。」 |
| [查重后的研究价值](research-mentor/references/value.md) | 「扣掉已有贡献后，谁还需要这个结果？帮我找一个最便宜、能让我改变决定的对照。」 |

导师会分别核查直接竞品、异名方法、回到本领域的既有移植与反例。已开启的课题可用 [methods](research-mentor/references/methods.md) 从精读中找回相关操作和限制，用 `scout` 按不同检索式筛选本地精读卡和输入候选，用 `assess` 查看同篇覆盖、分散覆盖、证据缺口和价值取舍。脚本不自行联网。外部检索由 Codex 使用可用工具完成，检索受限时明确标出未核实的部分。

[实测案例与研究来源](docs/idea-discovery.md)展示从设施选址、光谱校准借来选样规则后，如何找回机器学习中的既有工作，并在真实手写数字数据上补做匹配方向的比较。

实质进展可保存为[研究卡](research-mentor/references/cards.md)。直接说「把上次的贡献对照整理成 Markdown，标出要重新核查的地方」。也可以执行 `python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py report N1`，把 N1 替换成实际 ID。原始文件或所依赖的结论变动后，旧卡会显示待复核。文献检索由 Codex 结合实际可访问的工具完成，脚本负责记录、格式和依赖检查。

[带读案例、方法来源和验收记录](docs/literature-mentoring.md)

## 推导、基准和系统综述

可以从任何一项开始。已有项目沿用原来的记忆和返回路径。

| 可以直接这样问 | 导师会带你做什么 |
|---|---|
| 分组平均为什么和总体平均不同？这一步还能用等号吗？ | [理论推导与证明](research-mentor/references/theory.md)展开每项系数，检查引理依赖和反例，标出受影响的结论。 |
| 两种算法换个计分方式就换了冠军，基准哪里有问题？ | [Benchmark 构建](research-mentor/references/benchmark.md)从抽样、实体隔离和标注裁决查到分层计分。附可复算的教学数据。 |
| 综述筛到一半，预印本和期刊版该算几项？ | [系统综述](research-mentor/references/systematic.md)恢复分歧与全文定位，区分检索记录、报告和独立研究。 |

例如先查两篇论文是否共用测试集，转去证明计分公式，发现条件不满足再建小基准。新窗口能接回待证步骤，再退回原样本或筛选工作。[专项路线的设计、范围和验证](docs/specialist-routes.md)

## 从想法到下一轮实验

直接带上一个初步想法、一段报错或一份旧结果即可。已有科研项目沿用原开关，无需重建记录。想先体验，可以在空白教学项目里说「开启导师，用自带的离线重排例子带我跑一次。先定判据，再让我手算一条，最后用反例检查我的改进」。

| 模块 | 可以直接这样说 |
|---|---|
| [实验设计](research-mentor/references/experiment-design.md) | 「我觉得多加一个打分器会更好，但只够再跑一组。先带我选最能说明问题的对照。」 |
| [实验实施](research-mentor/references/experiment-run.md) | 「从一条输入走到指标，帮我验证开关真的起作用，再试跑最小规模。」 |
| [结果分析](research-mentor/references/experiment-analysis.md) | 「这批都跑完了，带我看一遍。哪些数据有问题，哪些现象值得追？」也可以只核一项、只要提示或直接交付。 |
| [失败诊断](research-mentor/references/failure-diagnosis.md) | 「平均分没变。先帮我查是没跑到新逻辑，还是改了分数也没有改变排名。」 |
| [下一轮改进](research-mentor/references/improvement.md) | 「根据反例判断要补数据、改一个机制，还是停掉这条路线，写清怎么改判。」 |

导师可按需保存方案、每次运行、分析、诊断和改进决策。换窗口能从中断点复核文件和结论。也可只读比较两个逐样本 CSV。以下示例要求项目已开启，文件路径相对项目根目录，指标是取值 0 到 1 的命中值。

```sh
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py scan-table toy/baseline.csv --key qid --number hit
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py compare toy/baseline.csv toy/rerank.csv --id qid --metric hit --direction higher --scale fraction --match split depth candidates truth
```

工具计算等权配对差值和胜负样例。它只核对指定字段，统计推断和因果判断仍要结合设计。[离线示例、方法来源及验收记录](docs/experiment-mentoring.md)

## 让导师站在反方检查

可以直接说「先找一个足以推翻这个 Idea 的理由。最多两轮，第一轮后我会切去做实验，回来再按原标准复核。」选题、实验设计、结果和论文都能单独进入。导师保留每轮原件版本、反方意见、逐点裁决和实际改动，遇到退化、没有进展或预算用尽时说明下一步。

反方包只含选定的当前原件和评阅要求。裁决包再带本轮异议和历次固定标准。工具不会自动联系其他人或调用外部模型。已读过作者分析的会话只能自查，独立评阅需要另有隔离的评阅者和真实回执。身份与上下文来自声明，程序无法认证。

[多轮操作和示例](research-mentor/references/panel.md) · [设计依据和验证范围](docs/adversarial-review.md)

## 从实验结果到论文返修

带着结果文件、半篇草稿或一封审稿信，都可以直接开始。想跟练时说「示范第一段，第二段让我写，你按证据逐句纠错」。想先看完整例子，可以对照[问题原稿](docs/examples/writing/original.md)、[英文修订稿与图](docs/examples/writing/revised.md)和[逐条回复](docs/examples/writing/response.md)。

| 模块 | 可以直接这样说 |
|---|---|
| [贡献表述](research-mentor/references/claims.md) | 「把摘要里最强的三句话追到原始证据，告诉我哪些词必须删，怎样写仍有价值。」 |
| [论文写作](research-mentor/references/writing.md) | 「均值上升但部分样本退步。根据结果选主线，先带我写一个结果段，再倒推引言。」 |
| [科研绘图](research-mentor/references/figures.md) | 「用两份预测画一张能看出误伤的配对图，核一条记录，检查版面并给出英文图注。」 |
| [模拟审稿](research-mentor/references/review.md) | 「先只读稿件，再用日志查数字。列出最影响可信度的问题、位置和改到什么程度才算解决。」 |
| [返修与复审](research-mentor/references/revision.md) | 「把每条意见拆开，给我修订稿和逐项回复。再只读新稿，查有哪些问题其实没改。」 |

实验、查新与写作可以穿插。已绑定的原始材料变化时，下游记录会提示复核。返修记录会检查回复编号是否完整，标成原句已核的内容必须能在绑定的文本文件中找到。语义是否正确仍需对照原稿与证据。

[绘图命令、案例讲解、设计来源与实测记录](docs/writing-mentoring.md)

## 个性化导师与长期科研管理

已开启的课题可以直接接着用。导师按具体技能看你在不同材料上的尝试，区分本人自述、实际习惯、提示后完成、独立完成和可定位的错误。你可以纠正记录、临时要求不记录，或直接要求交付成果。

| 想解决的问题 | 可以直接这样说 |
|---|---|
| [调整指导深度](research-mentor/references/coaching.md) | 「哪些判断我已经能独立做？拿我反复出错的地方换一道题，只给一个提示。」 |
| [一起核验 AI 的结论](research-mentor/references/mentoring.md) | 「先帮我复算这个数。结论有没有写过头我想自己判断，先给我一个提示。」 |
| [排进度](research-mentor/references/progress.md) | 「这周只有两个晚上，数据还没到。先排一个能验收的目标，再安排等数据时能做的事。」 |
| [阶段复盘](research-mentor/references/progress.md) | 「对照上次约定，把没做完的事和推翻原假设的结果分开。下周怎么验收？」 |
| [组会](research-mentor/references/meeting.md) | 「把这周结果整理成三分钟讲稿，留一个要请组里决定的问题，再模拟两轮追问。」 |
| [方向取舍](research-mentor/references/direction.md) | 「再投一周值得吗？比较继续、缩题和暂停，给我最强反例和改判条件。」 |

默认开启本课题学习记录，每隔 7 天在下一次相关会话中提示复盘。可以说「改成每两周复盘」「关掉复盘提醒」或「暂停学习记录，保留科研进度」。暂停后旧记录仍可显式查询。没有后台定时推送。组会讲稿单独生成，核对后自行分享。

同一课题涉及多个研究方向时，可以问「我在检索方向已经能独立选对统计单位了吗？依据是什么？」导师会按方向查看[实际尝试与帮助程度](research-mentor/references/coaching.md)，区分自己做过、经提示完成和看过解法。熟练后减少重复讲解，数据与结论仍照常核查。当前学习记录只留在各自课题内。

跟练时，导师可以先指明检查位置，卡住再给一个对照或留出关键一步的示范。允许保存的[练习](research-mentor/references/cards.md#保存一道待答题)会分别记录提示给到了哪一步、关键解法是否已展示。换窗口可以接着练，也可以说「现在直接改稿」，无需先交答案。

[两次独立会话的例子、方法来源与限制](docs/long-term-mentoring.md)

## 从一个反例练完整条研究流程

真实数据案例见[手写数字平移研究与六窗口试用记录](docs/examples/digit-shifts/README.md)。从查新到实验、初稿、模拟审稿、补对照和返修，提供原始计算代码及可复跑的跨窗口测试。待答练习可单独保存，不占用当前任务的下一步。配对工具支持同一对象的多次测量。

试着说「带我做八条文本的分组练习。先核对数据，再解释两种均值为何反向，改写结果段，最后模拟审稿人追问」。随 Skill 附带两张合成表，不用下载外部数据。已开启课题可以直接使用以下能力。

| 场景 | 导师会怎么查 |
|---|---|
| 多篇文章结果冲突 | [精读对照](research-mentor/references/reading.md)标出同源版本、正文位置和需要重看的材料。 |
| 总体上升但某类样本退步 | [分组复算](research-mentor/references/experiment-analysis.md)对齐样本、比较两种权重，核对稿件里的差值。 |
| 旧稿引用已经改变的结果 | [历史证据核查](research-mentor/references/handoffs.md)分别还原当时引用的版本和目前受影响的记录。 |
| 返修后还有疑问 | [复审](research-mentor/references/revision.md)按原始验收条件对照修改位置和状态，重核保留理由。 |

[分板块对标、改动与实际验证](docs/reference-depth-audit.md) · [对照 ARIS 的流程缺口与优先级](docs/aris-coverage.md)

## 项目内的记录

首次开启会在项目根目录的 `AGENTS.md` 或生效的 `AGENTS.override.md` 中写入带边界的简短指令。关闭时移除原样保留的指令块。项目指令属于可提交文件，团队共享前请检查差异。数据库保存在 `.research-mentor/memory.sqlite3`，目录内的忽略规则让 Git 默认跳过本地记录。不会将论文库或聊天全文自动复制到记录中。

## 安装与范围

需要 Python 3.11+，核心脚本仅用标准库。内置 `plot` 出图另需 Matplotlib 3.6+，中文标签还需本地中文字体。从本仓库根目录安装一次。

### 原生 Windows

在 PowerShell 中运行以下命令。没有 `py` 时，可用指向 Python 3.11+ 的 `python` 替换 `py -3`。

```powershell
py -3 --version
py -3 -X utf8 -B .\scripts\install_skill.py
```

安装器把 Skill 复制到当前用户的 `$HOME\.agents\skills\research-mentor`，无需管理员权限或符号链接。遇到同名目录会停止。更新前请先核对来源，将旧副本移到技能目录之外备份，再重新安装。安装不会开启仓库本身。在目标课题新开 Codex 对话，首次选用导师即可。[PowerShell 命令、中文管道与实验示例](research-mentor/references/windows.md)。

### macOS、Linux 或 WSL

```sh
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/research-mentor" "$HOME/.agents/skills/research-mentor"
```

符号链接依赖本仓库路径，移动后需要更新链接。

### 项目边界

个人 Skill 安装只提供入口。每个目标课题分别开启。请在 Codex 实际运行的系统里安装。Windows 与 WSL 的用户目录和绝对路径不同，不要交替操作同一个本地记忆库。新安装后若原窗口没有发现 Skill，请在新会话中调用。官方机制见 [Skill 发现](https://learn.chatgpt.com/docs/build-skills) 与 [项目指令](https://learn.chatgpt.com/docs/agent-configuration/agents-md)。

- 同一项目目录下的窗口共享已写入的摘要和证据位置。聊天上下文、未落盘的附件和其他工作树不会自动迁移。Git 项目优先从根目录首次开启。非 Git 项目请在同一根目录启动新会话。
- 自动接续依赖 Codex 读取项目指令并按 Skill 执行。没有常驻后台程序。外部文件改动在下次读取时核对，只有绑定文件或版本的证据才能自动提示变化。指纹适合小型结果表、清单和稿件，避免反复扫描大数据集。
- 新会话自动加载可能受客户端、指令覆盖及长度限制影响。已打开的旧窗口可以显式调用 `$research-mentor`。旧窗口即使保留旧指令，关闭后也无法通过本工具读写研究记录。
- SQLite 版本检查保护笔记，论文和代码仍需在修改前重新核对。个人记录保存在本地，按需读取的内容会进入当前模型上下文。不要记录凭据和不必要的敏感原文。

## 核查与测试

在目标项目目录中，可通过以下只读命令查看开关、未决问题和历史切换路径。Windows 使用 [PowerShell 版本](research-mentor/references/windows.md)。

```sh
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py status
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py resume
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py trails
```

在开发仓库根目录运行 `python3 -B -m unittest discover -s tests -v`。Windows 在临时 PowerShell 会话设置 `$env:PYTHONUTF8 = '1'` 后运行 `py -3 -B -m unittest discover -s tests -v`。测试使用临时目录，包含独立进程、并发写入和本地 Codex 指令发现，不需要向模型发请求。需要 Git，未找到 Codex CLI 时跳过指令发现测试。未安装 Matplotlib 时跳过实际渲染测试。原型保存在 `prototype/` 作为设计阶段的独立快照，运行时只使用 `research-mentor/`。

[Skill 入口](research-mentor/SKILL.md) · [记忆命令](research-mentor/references/memory.md) · [指导方法](research-mentor/references/mentoring.md) · [跨窗口设计与验证](docs/memory-and-resumption.md) · [当前开发计划](docs/architecture/README.md)

## 方法来源

本版借鉴 Ducktor 的课题开关、ARS-Codex 的恢复检查、ARIS 的任务与结果区分以及 PaperSpine 的证据关联。用本地事务、窗口返回栈和独立的证据版本适配 Codex，没有把上游仓库作为运行依赖。详见[研究依据与设计取舍](docs/design-evidence.md)和[参考版本与许可](docs/repositories/README.md)。

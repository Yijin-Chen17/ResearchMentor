<p align="center">
  <img src="docs/assets/research-mentor.svg" width="100%" alt="ResearchMentor · 未来城市研究室里的学生、银色 MacBook 背盖与悬浮的机器人导师">
</p>

<p align="center">
  <strong>让 Codex 当你的科研导师，从选题到返修。</strong>
</p>

<p align="center">
  <a href="research-mentor/SKILL.md"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-218875?style=flat-square"></a>
  <a href="#快速开始"><img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-407CB0?style=flat-square"></a>
  <a href="#项目记录"><img alt="SQLite 本地存储" src="https://img.shields.io/badge/SQLite-Local-8259A6?style=flat-square"></a>
</p>

<p align="center">
  <a href="#快速开始">快速开始</a> ·
  <a href="#科研场景">科研场景</a> ·
  <a href="#实验案例">实验案例</a> ·
  <a href="#项目记录">项目记录</a>
</p>

## 1,800 行，算几个样本？

> **你**　`$research-mentor` 实验跑完了。摘要里能写「在 1,800 张手写数字图片上验证」吗？
>
> **导师**　看结果表的前四行，图片编号相同，平移方向却不同。这四行是怎么来的？
>
> **你**　同一张图，往四个斜向各挪了一格。原来只有 450 张图。
>
> **导师**　摘要里可以写「我们对 450 张手写数字底图分别做了四种斜向平移，得到 1,800 个测试视图」。估计准确率提升的置信区间时，也要按底图抽样，每次把它的四个视图一起带上。

这段对话改编自[手写数字实验](#实验案例)。想自己判断，可以说「先给我一个提示」。赶着交稿，也可以说「帮我复算，直接改摘要」。

在课题里开启一次，之后换个窗口说 **「继续上次的实验」**，导师会找回当时的问题、依据和下一步。查文献、跑实验、改稿可以分开进行，各个窗口保留自己的停点。

## 快速开始

需要 **Codex、Git 和 Python 3.11+**。核心脚本只用 Python 标准库。使用内置 `plot` 绘图时另需 Matplotlib 3.6+，中文标签还需本地中文字体。

**1. 下载仓库**　已有本地仓库时，直接进入仓库根目录。

```sh
git clone https://github.com/Yijin-Chen17/ResearchMentor.git
cd ResearchMentor
```

**2. 安装到 Codex**　在运行 Codex 的系统里选一条命令。

| 系统 | 在仓库根目录运行 |
| --- | --- |
| macOS、Linux、WSL | `python3 -B scripts/install_skill.py` |
| Windows PowerShell | `py -3 -X utf8 -B .\scripts\install_skill.py` |

安装器把 Skill 复制到当前用户的 `~/.agents/skills/research-mentor`，遇到同名目录会停止。Windows 没有 `py` 时，可用指向 Python 3.11+ 的 `python` 替换 `py -3`。详见 [PowerShell 指南](research-mentor/references/windows.md)。

<details>
<summary>更新已有安装，或用符号链接跟随源码</summary>

复制安装后，拉取源码不会更新已安装的副本。更新前请核对来源与个人修改，将旧副本移到 Skills 目录之外备份，再从新版仓库运行安装器。

在 macOS、Linux 或 WSL 上开发时，也可以跳过复制安装，在仓库根目录执行以下命令。请保留仓库，移动后需更新链接。

```sh
mkdir -p "$HOME/.agents/skills"
target="$HOME/.agents/skills/research-mentor"
if [ -e "$target" ] || [ -L "$target" ]; then
  echo "目标已存在，未覆盖：$target"
else
  ln -s "$PWD/research-mentor" "$target"
fi
```

</details>

**3. 在自己的科研项目里新开 Codex 对话**　打开课题根目录，输入下面这句话，换成你正在研究的问题。

> `$research-mentor` 我想知道重排模块有没有独立贡献。先看实验记录，带我找最需要补的对照。

首次主动调用会在当前课题持续开启导师，写入[项目指令和本地记录](#项目记录)。只想试一次，可以这样说，本轮不读写项目记忆，也不改变开关。

> `$research-mentor` 仅这次，用自带的八条文本带我看看，为什么总体准确率上升，分组平均却下降了？

## 科研场景

| 想做什么 | 试着这样说 |
| --- | --- |
| [找研究问题](research-mentor/references/ideation.md) | 我只有一周和一批失败样本。哪一个现象值得追下去？ |
| [读论文](research-mentor/references/reading.md) | 带我看表 2，示范怎么挑公平的对照。表 3 让我自己试。 |
| [判断创新性](research-mentor/references/overlap.md) | 去掉方法名再比较。和这篇论文重合的部分拿掉后，还剩下什么贡献？ |
| [设计实验](research-mentor/references/experiment-design.md) | 算力只够再跑一组。怎么区分是新模块有效，还是候选数变多了？ |
| [分析结果](research-mentor/references/experiment-analysis.md) | 平均分涨了。帮我找出原来做对、现在做错的样本，看它们有什么共同点。 |
| [核对论据](research-mentor/references/evidence.md) | 摘要里的三个数字分别来自哪一版结果？换过测试集后，哪些还能用？ |
| [返修论文](research-mentor/references/revision.md) | 对照审稿信和新稿，找出回复里答应了、正文里还没改的地方。 |
| [准备组会](research-mentor/references/meeting.md) | 把这周的结果讲成三分钟，留一个需要组里决定的问题，再模拟两轮追问。 |

更多场景见[完整指南](docs/guide.md)，包括[理论推导与系统综述](docs/guide.md#推导基准和系统综述)、[反方审查](docs/guide.md#让导师站在反方检查)和[长期指导](docs/guide.md#个性化导师与长期科研管理)。

## 实验案例

训练时只把图片向上下左右平移，模型能认出**斜着移动**的数字吗？在开头的实验里，斜移视图的准确率从 **38.78% 提升到 73.89%**。回到 450 张底图逐张看，350 张改善，83 张持平，17 张退步。

![左图比较三种训练库在不同输入下的准确率，右图按底图统计改善、持平和退步的数量](docs/examples/digit-shifts/results.png)

图中带星号的对照是模拟返修时补跑的。保持训练库大小不变，改用斜向副本后，准确率达到 98.22%。这组结果支持横竖平移带来的收益能部分迁移到斜向，仍不足以证明模型具备平移不变性。

[实验前方案](docs/examples/digit-shifts/protocol.md) → [初稿](docs/examples/digit-shifts/draft.md) → [模拟审稿](docs/examples/digit-shifts/review.md) → [修订稿](docs/examples/digit-shifts/revised.md) → [逐条回复](docs/examples/digit-shifts/response.md)

实验和图表来自实际运行，对话与审稿为教学模拟。可按[复现说明](docs/examples/digit-shifts/README.md#复现)重跑实验和六个窗口的接续测试。

## 项目记录

每个课题单独开启。同一目录的窗口共享已保存的研究摘要和证据位置，各自保留返回路径。导师不会自动复制聊天全文、未保存的附件或论文库。

| 在对话里说 | 导师会做什么 |
| --- | --- |
| 「回到查文献之前的结果段」 | 找回原来的停点，核对期间哪些材料变了，再接着写。 |
| 「暂停学习记录，保留科研进度」 | 停止记录个人练习表现，仍可接续实验和写作。 |
| 「导师状态」 | 查看当前项目的开关和目录。 |
| 「关闭科研导师」 | 关闭接续，保留历史记录。之后需明确说「重新开启科研导师」。 |

**共享项目前请检查 Git 差异。** 首次开启会在项目根目录的 `AGENTS.md` 或生效的 `AGENTS.override.md` 中写入一段项目指令。关闭时会移除保持原样的指令块。本地数据库位于 `.research-mentor/memory.sqlite3`，默认由 Git 忽略。按需读取的记录会进入当前模型上下文，请勿保存凭据或不必要的敏感原文。

<details>
<summary>换窗口没有接上，或想手动检查记录</summary>

- 在同一课题根目录打开新对话。其他工作树不会自动带上数据库。Windows 与 WSL 请勿交替操作同一个记忆库。
- 自动接续依赖 Codex 读取[项目指令](https://learn.chatgpt.com/docs/agent-configuration/agents-md)并发现 [Skill](https://learn.chatgpt.com/docs/build-skills)。客户端、指令覆盖或长度限制都可能影响加载。可显式输入 `$research-mentor` 继续。
- 导师没有后台监控进程。下次读取时才会检查已绑定的文件或版本。建议绑定小型结果表、清单和稿件。修改论文或代码前仍需重新核对原件。

在目标课题目录运行以下只读命令，分别查看开关、未决问题和切换路径。Windows 见 [PowerShell 指南](research-mentor/references/windows.md)。

```sh
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py status
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py resume
python3 -B ~/.agents/skills/research-mentor/scripts/mentor.py trails
```

</details>

## 参与开发

- **运行机制**　[Skill 入口](research-mentor/SKILL.md) · [指导方法](research-mentor/references/mentoring.md) · [记忆命令](research-mentor/references/memory.md) · [跨窗口验证](docs/memory-and-resumption.md)
- **设计与进展**　[架构设计](docs/architecture/README.md) · [开发路线图](docs/architecture/08-roadmap.md) · [验收案例](docs/architecture/08b-cases.md) · [旧项去向](docs/architecture/08a-coverage.md)
- **背景资料**　[早期架构快照](docs/architecture/01-current.md) · [科研阶段与能力对照（规划）](docs/architecture/04c-research-stage.md)
- **方法来源**　[研究依据与设计取舍](docs/design-evidence.md) · [参考仓库与许可](docs/repositories/README.md)

感谢 Ducktor、ARS-Codex、ARIS 和 PaperSpine 对课题开关、恢复检查、任务与结果区分和证据关联的启发。使用 ResearchMentor 无需安装这些项目。

<details>
<summary>运行回归测试</summary>

在本仓库根目录运行。测试使用临时目录，需要 Git，无需向模型发请求。缺少 Codex CLI 时跳过指令发现测试，缺少 Matplotlib 时跳过实际绘图测试。运行时只使用 `research-mentor/`，`prototype/` 保留为早期设计快照。

```sh
python3 -B -m unittest discover -s tests -v
```

在 Windows 临时 PowerShell 会话中运行以下命令。

```powershell
$env:PYTHONUTF8 = '1'
py -3 -B -m unittest discover -s tests -v
```

</details>

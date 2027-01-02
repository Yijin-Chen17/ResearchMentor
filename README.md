![ResearchMentor · Codex Skill](docs/assets/research-mentor.svg)

**ResearchMentor 是 Codex 里的 AI 科研副导师。** 它会读你项目里的论文、代码和实验记录，和你判断什么问题值得做、方法能否成立，再带你设计实验、动手验证、打磨论文。换个对话，也能找回上次的判断和下一步计划。

[快速开始](#快速开始) · [上手示例](#上手示例) · [科研场景](docs/guide.md) · [项目记录](#项目记录)

## 快速开始

在运行 Codex 的系统上安装。需要 **Git** 和 **Python 3.11+**，核心功能只用 Python 标准库。

**macOS、Linux 和 WSL**

```sh
git clone https://github.com/Yijin-Chen17/ResearchMentor.git
cd ResearchMentor
python3 -B scripts/install_skill.py
```

<details>
<summary><strong>Windows PowerShell</strong></summary>

```powershell
git clone https://github.com/Yijin-Chen17/ResearchMentor.git
cd ResearchMentor
py -3 -X utf8 -B .\scripts\install_skill.py
```

没有 `py` 时，用指向 Python 3.11+ 的 `python` 替换 `py -3`。另见 [PowerShell 指南](research-mentor/references/windows.md)。

</details>

已有仓库时，在仓库根目录运行最后一行即可。安装器不会覆盖已有版本。[安装位置与更新](docs/setup.md)

## 上手示例

在刚下载的 **ResearchMentor 仓库**里新开 Codex 对话，粘贴下面的请求。「仅这次」表示本轮不读写项目记忆。

```text
$research-mentor 仅这次，帮我核对摘要。
docs/examples/writing/original.md
请用同目录 toy/ 里的预测表复算。
83.3% 是怎么来的？这句话该怎么改？
```

[原稿](docs/examples/writing/original.md)说，在候选答案不变的情况下，重新排序把首位命中率从 50% 提高到了 83.3%。下面是六条合成查询的复算结果，点击实验条件可以查看原始预测。

| 实验条件 | 首位命中 | 命中率 |
| --- | ---: | ---: |
| [原排序，两个候选](docs/examples/writing/toy/baseline.csv) | 3 / 6 | 50.0% |
| [重排，两个候选](docs/examples/writing/toy/rerank.csv) | 4 / 6 | **66.7%** |
| [重排，三个候选](docs/examples/writing/toy/deeper.csv) | 5 / 6 | 83.3% |

**83.3% 来自增加了候选答案的那组实验。** 多命中的那条查询是 `q5`。正确答案是 `c`，原来的候选只有 `a` 和 `b`，怎么排序都选不到它。要单独报告重排的效果，就比较前两行。

> **改写示例**　固定每条查询的两个候选答案后，重排将首位命中率从 50.0% 提高到 66.7%。六条查询中，两条由错变对，一条由对变错，其余三条结果不变。

[英文修订稿](docs/examples/writing/revised.md) · [逐条回复](docs/examples/writing/response.md) · [复现配对图](docs/writing-mentoring.md#复现配对图)

## 用在自己的课题里

在**课题根目录**新开 Codex 对话。首次主动调用会写入[项目指令](#项目记录)，在这个课题中持续启用导师。

```text
$research-mentor 读一下草稿和实验记录。
找出摘要里证据最弱的一句话，
带我判断还需要补哪组对照。
```

说「带我判断」，导师会先核材料，给出能用的改句和最值得补的对照，顺着实际数据讲清选择依据。想自己练，可以说「先示范一条，下一条让我判断」。要赶组会，也可以直接说「把结论和证据整理成三分钟讲稿」。

| 场景 | 可以接着问 |
| --- | --- |
| [查新](research-mentor/references/overlap.md) | 把方法名遮住。两篇论文的做法到底差在哪一步？ |
| [选题](research-mentor/references/ideation.md) | 这批失败样本里，哪个现象值得花一周研究？ |
| [写作](research-mentor/references/evidence.md) | 换过测试集后，哪些图和段落还在引用旧数字？ |
| [返修](research-mentor/references/revision.md) | 对照审稿回复和新稿，找出答应了却还没改的地方。 |

更多用法见[科研场景指南](docs/guide.md)。[手写数字实验](docs/examples/digit-shifts/README.md)保留了从查新到返修的完整材料，可以按步骤复现。

### 项目记录

在同一课题的新窗口说「回到查文献之前的实验」，导师会核对已记录的文件变化，说明哪些变化影响了原来的判断。不同窗口共享已保存的研究摘要和证据位置，各自记住上次讨论到哪一步。

- **项目指令**写入根目录的 `AGENTS.md` 或生效的 `AGENTS.override.md`。共享项目前请检查 Git 差异。
- **本地记录**保存在 `.research-mentor/memory.sqlite3`，Git 默认忽略。导师不会自动复制聊天全文或论文库。按需读取的内容会进入模型上下文，请勿记录凭据和敏感原文。
- **[科研档案与带教](research-mentor/references/research-profile.md)**　可以说「代码你来写，带我看决定结果的几行」或「我已经会取数，和我讨论怎么选对照」。导师分别看实施、科研判断和核验 AI 的实际表现。其他项目和 PersonalMentor 的背景只在授权后临时参考，不自动同步。
- **关闭与恢复**　说「关闭科研导师」会保留历史。恢复时说「重新开启科研导师」。也可以单独要求「暂停学习记录，保留科研进度」。

[换窗口后没有接上？](docs/setup.md#换窗口后没有接上) · [记忆机制](docs/memory-and-resumption.md)

---

[Skill 入口](research-mentor/SKILL.md) · [指导方法](research-mentor/references/mentoring.md) · [路线图](docs/architecture/08-roadmap.md) · [测试](docs/setup.md#运行测试) · [方法来源](docs/design-evidence.md)

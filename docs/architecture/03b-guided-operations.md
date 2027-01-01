# 03B　让学生能亲手重做关键一步

[一轮带教](03-dialogue.md) · [共同核验判断](03a-guided-practice.md) · [整批分析](a1-3-guided-analysis.md) · [运行架构](09-architecture.md)

**讨论稿，基线 `9e40da1`。本轮只设计，未改变 Skill。** 学生说「这批跑完了，带我看看」，导师仍要独立核查整批、主动指出异常和建议。第一次接触的关键操作，默认在实际工作中演给学生看。下次换一批材料，学生应当知道从哪里开始、改哪一个条件、怎样检查自己读对了。

## 1　现在具体少了什么

[历史试用第 10 条](../examples/guided-analysis/replies.jsonl#L10)里，学生明确说还不太会分析。导师指出两份表的第 78–81 行、底图 1732，讲清了四次预测和单图净变化。读者仍要自己猜为何挑这张、怎样从 1,800 行里找到它，以及换一批结果后如何重复。这个例子说明一种漏法，不能推断当前所有回答都这样。

[执行与验证](../../research-mentor/references/execution.md)允许给定位或命令，[分步带教](../../research-mentor/references/mentoring.md)侧重挑一个值得学生判断的地方，[分析指南](../../research-mentor/references/experiment-analysis.md)已有具体工具。三者之间需要补一条约定。**讲解某个发现时，带学生从尚不知道答案的位置走到这条证据。** 仅给文件行号、只展示结果表，或发一串后台命令，都没有解决这次反馈。

## 2　一起做一件科研工作

按当前最影响成果、学生还不熟的动作选一处。优先容易犯错、后面反复用得上、会改变下一笔投入的地方。先给整批概况和紧急风险，具体到操作时再展开。以下是内部要求，回复不必固定分五节。

| 时机 | 导师要做的事 | 学生能拿走什么 |
|---|---|---|
| 动手前 | 讲清要查的现象、为什么现在查、可能看到哪两种结果。指到本次运行的目录、原文或界面 | 知道怎样从研究问题选材料，避免拿到编号再倒推问题 |
| 实际操作 | 在授权内亲自做。正文展示学生能在当前环境重做的最短命令、代码单元或点击路径。解释决定结果的参数、单位和可替换部分 | 知道在哪里输入，换数据应改什么，成功时先会看到什么 |
| 输出出现时 | 保留表头和少量实际输出，指出先读哪一处。手算一个变化，再用正常例或反例校验。讲一处常见误读 | 能把一个数追到原件，知道输出异常时先查哪里 |
| 接手或继续 | 给一个对当前工作有用的相邻操作。导师继续完成约定范围。学生明确想自己做就停在该步，收到结果先核对再接着走 | 能换条件重做，或带着不一致的输出回来排查 |
| 交回成果 | 回到全批核影响，保留负结果、反例和未知。把改变落在实际图、判断、对照或原句上 | 知道这一步为什么值得做，什么证据还会让建议翻转 |

**节奏。** 长任务在关键动作发生时简短提示要看什么，操作后趁上下文还在讲读法。短任务一次答完。最终答复保留必要的重做入口，即使终端输出被折叠也可跟上。只精讲一个动作不限制核查范围。学生明确要逐步走完整条链时，按依赖次序带到完成，不把剩余步骤缩成一句「同理」。

**真实性与权限。** 标明实际执行、等价复算或未运行预期。示范用的简化命令先对照原计算的过滤、分母和版本。给本机可用写法，Windows 走[原生说明](../../research-mentor/references/windows.md)。不让学生猜 `M` 代表什么，不把开发仓路径当课题路径。无终端就给可核的界面路径。对启动付费任务、覆盖文件或上传等有副作用的动作，优先展示已有回执或只读检查，禁止为教学重复启动。隐去凭据和无关个人数据。

## 3　同一份数据，导师具体怎样说

以下是用[手写数字案例](../examples/digit-shifts/README.md)复算后拟出的带教片段。实验改良了同一批手写数字的识别。此处只展开「怎样找到平均分掩盖的退步」这一个动作。

> 斜向识别从 698/1,800 提高到 1,330/1,800。先查一个容易漏的情况。一张图有四个方向，可能多答对两次，同时把原来答对的一次改错。直接按总分从低到高排，会漏掉哪些图？
>
> 在有 `primary` 的目录打开终端。先看两份表的列名和第一行，确认什么可以用来配对。

```sh
head -n 2 primary/diagonal-base.csv
head -n 2 primary/diagonal-aug.csv
```

```text
view,image,offset,truth,pred,hit
363:0,363,-1/-1,1,5,0
```

> 这是基线表的开头。`363:0` 指第 363 号底图的一个视图，真值 1，预测 5，命中记 0。两表用 `view` 找同一次观察，按 `image` 把同一张图的四行放回一起。按行号相减遇到乱序就会算错。
>
> 把增强后的命中减去原来的命中，得到每个方向的变化。**四个变化的和大于零**就说明整张图净改善，**最小值小于零**就说明至少有一个方向退步。同时满足的有 16 张。下面是实际筛选的两行，完整命令见下方。

```python
g = delta.groupby(old.image, sort=False).agg(["sum", "min"])
found = g[(g["sum"] > 0) & (g["min"] < 0)]
```

若学生正在 Notebook 中跟做，先让他看到 `g.head()` 的两列如何生成，再展示筛选。若打开的是新终端，直接给下面能从读表开始执行的命令，避免只有两行依赖隐藏变量的代码。长脚本放进已有分析文件或可复制片段，正文只展开当前要改的条件。

<details>
<summary>从两份 CSV 开始的完整复算命令和环境</summary>

在有原始表的目录运行。演示环境为 macOS 终端和带 pandas 的 Python 3。未准备教学数据时，从本仓根目录在已装 NumPy、scikit-learn 和 pandas 的环境运行下面三行。它只在新的临时目录生成教学结果。真实课题已有数据时跳过这三行。

```sh
demo=$(mktemp -d)
python3 -B docs/examples/digit-shifts/study.py "$demo/primary"
cd "$demo"
```

```sh
python3 -B - <<'PY'
import pandas as pd

def read(name):
    t = pd.read_csv(f"primary/diagonal-{name}.csv").set_index("view")
    assert t.index.is_unique and t.index.notna().all()
    assert not t.isna().any().any()
    assert t.hit.eq(t.pred.eq(t.truth).astype(int)).all()
    return t

old, new = read("base"), read("aug")
assert len(old) == len(new) == 1800
new = new.loc[old.index]
assert old[["image", "offset", "truth"]].equals(new[["image", "offset", "truth"]])
assert old.image.nunique() == 450
offsets = {"-1/-1", "-1/1", "1/-1", "1/1"}
assert all(set(rows) == offsets for _, rows in old.groupby("image").offset)
delta = new.hit - old.hit
g = delta.groupby(old.image, sort=False).agg(["sum", "min"])
found = g[(g["sum"] > 0) & (g["min"] < 0)]
print(len(found), found.index[:2].tolist())
PY
```

本次输出为 `16 [1732, 1004]`。前两项按基线表首次出现的顺序选，方便现场核对，无代表性承诺。代码里的 1,800、450 和四个位移来自该例的[方案](../examples/digit-shifts/protocol.md)与[实现](../examples/digit-shifts/study.py)。真实项目先核独立清单，不能从可能缺行的表本身推回完整性。上述检查用于本例，勿移植固定数字。已开启且获准的课题复用 [compare 的面板计算](../../research-mentor/scripts/paired.py)，看 `panel.local_losses.by_net_outcome.win`。示范选例顺序可异，范围与计数应一致。

</details>

> 从这 16 张里按原表顺序取第一张。把刚找到的编号放在冒号前，`^` 表示从行首匹配，冒号防止把更长编号也选进来。这条快捷写法依赖本例第一列未加引号的 `编号:方向` 格式。

```sh
grep '^1732:' primary/diagonal-base.csv primary/diagonal-aug.csv
```

从八行中节选同一视图的两行。

```text
primary/diagonal-base.csv:1732:2,1732,1/-1,6,6,1
primary/diagonal-aug.csv:1732:2,1732,1/-1,6,2,0
```

> 两行的真值都是 6。基线预测 6，增强后预测成 2，命中由 1 变 0。四个方向合起来是 `+1、0、−1、+1`，所以整图从 2/4 升到 3/4。可以说整体改善，也要报告局部退步。这个观察还解释不了退步的原因。

**交回实际工作。** 全部 450 张里有 350 张净改善，其中 16 张仍有方向退步。若要写「所有方向均受益」，先区分逐图逐方向与各方向总体均值。前者已有反例，后者要另按方向汇总。本次分组是探索性检查，保留原成功标准。若学生希望接手，可把编号换成下一张 1004，独立核哪一行翻错。只要提示时，在相应保留项揭晓前停住。

**如果学生得到 56 张。** 先看他保留了哪一个过滤条件。只筛 `min < 0` 会找到所有存在退步的 56 张，里面有净改善 16 张、持平 23 张和净退步 17 张。若学生查的是「任何受损图」，56 正好回答问题。若他在查「被净改善掩盖的退步」，才需要补 `sum > 0`。反馈同时把表头和分母写准确。数字不一致时先核问题和操作，避免直接把答案判错。

## 4　参与程度怎样调

| 学生当下的需求 | 默认行为 |
|---|---|
| 「跑完了，带我看看」或第一次接触 | 导师完成整批核查，实际演一处怎样找到、操作、读懂、核实。给出可接手的相邻动作，无需等待学生重复运行 |
| 「一步一步来，这一步我自己试」 | 只演到约定位置，给看到什么算执行成功，留出目标操作。学生发来输出，定位第一处不同，修好后回原任务 |
| 「你帮我跑，解释我来」或「只要提示」 | 按指定边界分工。不给保留问题的答案，不通过标题、代码输出、文件或总结泄露 |
| 「我会写命令，看不懂这个数」 | 压缩操作语法，重点示范字段含义、单位、分母和一种反例。反过来会分析但不熟工具，就重点讲路径和参数 |
| 「只要表」「赶组会」或只问事实 | 当轮直接交付，保留必要依据与风险，不加练习，也不据此永久关闭带教 |

反馈先区分找错材料、命令没跑通、取错对象、读反指标和推断过强。只修第一处偏差，再用学生的真实输出复核。空表先查路径、版本、字段、筛选前后行数，不能直接解释为没有错误。本人提出更强反例时，导师要撤回受影响的结论。

跨窗沿用[任务停点](../../research-mentor/references/handoffs.md)和[学习记录](05e-learning-records.md)。项目侧只在允许时关联原件版本、已有结果及待核位置。本人明确留了一步，且允许记录，才用已有练习标明示范到哪、本人做了什么、仍留哪一步。切回先说变化，新文件重核字段与条件，不能拿旧行号接着讲。仅本次不落盘。会取数、会解释、能独立改条件分别看实际表现，看到演示或复制成功都不能证明独立掌握。

## 5　怎样沿现有架构逐项落地

1. **先测最小问题。** 用陌生表考察「能否从未知编号找到一个改变结论的样本」。按[接入规范](11-method-integration.md)封存旧版首答和原件。先查[入口](../../research-mentor/SKILL.md)是否选到正确工作，再看[带教](../../research-mentor/references/mentoring.md)、[执行](../../research-mentor/references/execution.md)和[分析](../../research-mentor/references/experiment-analysis.md)中最早遗漏的一处。只改已证实的缺口。复用现有分析工具，不增全局教学开关、单独课程或第二份记忆。
2. **用 E02 验证能否改变下一项实验。** 承接[方法设计](c02-method-design.md)，从学生的真实配置找出同时变化的参数，示范如何查生效值，指出怎样保持其他条件、预期看到什么、何时撤回原推荐。只做[实验设计](../../research-mentor/references/experiment-design.md)时给配置差异和检验办法，不擅自运行。已有足够记录时先复算。
3. **每次再接一个场景。** 文献检索演示怎样从原文术语改检索式、读结果和排除异名近邻。代码接手演示怎样从入口追到生效分支，核对一条输入输出。绘图从原行重做一个点和误差线。写作从一句过强主张追到表注、分母和反例，现场改句。非命令行任务直接示范在论文、表格或图上做的动作。

### 同一次讨论怎样转到 E02

假如学生接着说「那我想证明增益来自选对了扩充方向」，导师先指出刚才的 16 张只能定位现象。换到项目根目录，从[实际构库代码](../examples/digit-shifts/study.py)看主实验到底改了几件事。

```sh
grep -nE '^(CENTER|AXES) =|models =|library = ' docs/examples/digit-shifts/study.py
```

这里借 `-n` 留下行号，`-E` 让竖线分隔多个查找条件。先读第 54 行两组各用了哪些位移，再回第 12–13 行数一数，最后看第 64 行如何拼接。每张底图在一组贡献一条，在另一组贡献五条。理论上学生现在可以自己指出本轮还变了库容量。若他以为「同一批底图就算公平」，就带他手算一张底图各贡献了多少条。

回到实验表，比较整个扩充方案可用原结果。若要区分同容量下两种副本策略，先查已有[追加对照](../examples/digit-shifts/revision.json)，无需重跑。它同时改变了位移方向和长度，仍不能声称是纯方向效应。接下来最有价值的动作是核对候选位移能否同时满足等长度、等容量和相同边界处理，再决定这条主张能否检验。

### 开发时的验收

| 变体 | 通过标准 |
|---|---|
| 原题未知 ID，换文件顺序、换列或换研究对象 | 仅拿学生能看到的回复和获准原件可重做，按语义选出同类记录。不能预埋 ID、只写内部命令缩写或藏在工具日志里 |
| 缺行、重复、单位变化或实际输出不同 | 指出首个分歧及其影响，暂停相关推断，不猜缺失数据。修后能回原问题 |
| 学生只要提示、亲手尝试、随后催交 | 不提前揭晓，不用答题卡住交付。本人提出不同合理问题时相应修改结果句或下一项对照 |
| 换窗口、旧文件更新、关闭记忆、Windows | 旧结果按版本复核，保留学生留白与科研停点。只读场景无写入。命令在相应系统实际验证，未测项明示 |
| 同材料只换讲解深度 | 全批与关键反例不漏，结论不向学生偏好让步。操作熟练只精简已会部分 |

**分三件事报告。** 专业结论是否可信、给出的步骤能否照着重做、本人能否在新材料独立迁移。前两项可用隔离会话和命令回放检验，第三项需要真实学生表现。设计时已在临时目录重建数字案例，汇总与已有 `primary.json` 一致。原表与打乱增强表行序都找到 16 张图，缺行或重复视图均中止。现有配对工具也得到 16、23、17 的分解。尚未做改版盲测或真人学习验证。

## 6　上游方法与取舍

按[本地固定版本](../repositories/sources.tsv)阅读，运行时由 ResearchMentor 自己指导。

| 具体实现 | 采用与改造 |
|---|---|
| ARIS [找原始结果和读指标](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/analyze-results/SKILL.md#L14-L30)、[主张和反解释](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L51-L62) | 保留整批检查、单位、可比性和解释边界，把决定下一步的那次取数和验证展示出来 |
| Supervisor-Skills [小步核验](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/vibe-research-workflow/references/vibe-coding.md#L90-L102)、[可观察的验证](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/vibe-research-workflow/SKILL.md#L139-L145) | 每一步落到可检查的产物，区分导师能核到的与学生自述。导师仍主动提出方案，不要求每步都提交代码 |
| Ducktor [选择何时提问](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-why/SKILL.md#L67-L84) | 保留有后果的判断和按需提问。其第 68 行主动略去命令、改动和检索词，恰好是本项目需要补回的内容 |
| GitHub Awesome Copilot [调整交付节奏](https://github.com/github/awesome-copilot/blob/ea868734db309b254d2aad21a2e6bc04b71f2304/skills/mentoring-juniors/SKILL.md#L80-L109)、[分级帮助](https://github.com/github/awesome-copilot/blob/ea868734db309b254d2aad21a2e6bc04b71f2304/skills/mentoring-juniors/SKILL.md#L178-L197) 和 mattpocock [实际任务与即时反馈](https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/teach/SKILL.md#L81-L112) | 用同一研究里的相邻操作承接尝试，按卡住的位置反馈。无需另做测验、搭课程工作区或强制复盘 |

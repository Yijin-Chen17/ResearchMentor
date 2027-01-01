# 01　当前架构如何工作

[设计目录](README.md) · 下一篇 [目标架构](02-target.md)

**历史快照。** 课题内练习和材料归属已有[后续改进](05e-learning-records.md)。当前能力及新增差距见[开发路线图](08-roadmap.md)与[旧项去向](08a-coverage.md)。下文复现结果仅对应当时版本。

本文描述 [7cf3cdd](https://github.com/Yijin-Chen17/ResearchMentor/commit/7cf3cdd93135b9d60556cf65702f5281ac1d76d3) 的行为。旧版 [v0.2 规划](../research-mentor-plan.md)解释设计初衷，当前行为以入口指令、脚本和测试为准。

## 1. 学生说「继续上次那道题」之后

假设上次在分析斜移数字识别实验，导师留了一道关于重抽样单位的题。随后学生切去改摘要，另一个窗口又修改了分析。新窗口如何知道从哪里接？

```mermaid
flowchart TD
    A[当前课题的项目指令] --> B[Codex 读取 ResearchMentor 入口]
    B --> C[调用 mentor.py resume]
    C --> D[读取课题记录与本窗口路径]
    D --> E[列出当前任务、待答题、学习建议和证据变化]
    E --> F[导师结合本轮话语选择问题与指导文件]
    F --> G[查原件、调用专项检查、指导或交付]
    G --> H[按需保存研究进展、练习或学习观察]
    H --> D
```

1. **项目入口。** 在课题目录第一次主动调用导师时，`start` 通过 [project.py](../../research-mentor/scripts/project.py) 向有效项目指令文件写入有边界的引导块，并返回进度。新会话依靠宿主发现指令，再按 [SKILL.md](../../research-mentor/SKILL.md) 只读恢复。单次咨询不读写记忆。关闭后既有记录保留，再次调用不会自行重开。没有常驻进程替学生监控实验。
2. **读取范围。** [mentor.py](../../research-mentor/scripts/mentor.py)解析命令和窗口标识，[memory.py](../../research-mentor/scripts/memory.py)从同一课题读取任务、待答题和相关提醒。新窗口有自己的返回路径。用户明确说「那道题」时，导师应先匹配题目和材料，不能简单接着最近改动的摘要工作。
3. **证据复核。** 若只改了分析的下一步，题目仍可继续。若分析依据实质改变，关联练习会带复核标记，恢复摘要隐藏原题。导师需要看新旧材料，确认题意是否仍成立。
4. **指导选择。** [个性化指导](../../research-mentor/references/coaching.md)给出示范、提示和反馈规则。程序给出建议，具体如何提问、要不要留白、何时直接交付，由当前对话中的模型判断。
5. **写回。** 科研进度、待答题和学习表现分别保存。关掉一道题只表示无需继续追踪该题。学生是否会做，需要看他实际给出的答案或操作。

## 2. 哪部分由谁负责

| 责任 | 当前实现 | 能保证什么，哪些还需人或模型判断 |
|---|---|---|
| 识别请求、调取方法 | [入口](../../research-mentor/SKILL.md)、[指导方法](../../research-mentor/references/mentoring.md)、各专项 Markdown | 规定带教行为。学生卡在哪里、哪句话该先讲仍需理解上下文。 |
| 保存与恢复 | [Notebook](../../research-mentor/scripts/memory.py)、[Navigation](../../research-mentor/scripts/navigation.py) | 事务写入、旧版本检查、窗口停点和路径复制。未保存的对话无法还原。 |
| 研究材料与来源 | [卡片定义](../../research-mentor/scripts/cards.py)、[关联图](../../research-mentor/scripts/connections.py)、[审计](../../research-mentor/scripts/audit.py) | 检查结构、关联、文件指纹与部分数值。文件指纹不能重建被覆盖的原件，引用关系也不能证明解释正确。 |
| 专项分析与复核 | [实验验收](../../research-mentor/scripts/checkpoint.py)、[专项路线](../../research-mentor/scripts/routes.py)、[反方审查](../../research-mentor/scripts/panel.py) | 执行已编码的检查，隔离审查材料并保留回执。证明真伪、评阅者实际独立性都需要额外核验。 |
| 教学与长期管理 | [guidance.py](../../research-mentor/scripts/guidance.py)、[复盘规则](../../research-mentor/references/progress.md) | 整理学习观察、里程碑、复盘与组会材料。学生的能力发展不能由测试通过数或任务完成数推出。 |

## 3. 现有的 29 类研究卡如何分工

以下按用途归类，实际可以从中间任何一项进入。普通进度、个人偏好、窗口路径和反方审查另有记录方式。

| 领域 | 卡片类型 | 主要衔接 |
|---|---|---|
| 文献与选题 | `survey`、`reading`、`idea`、`transfer`、`overlap`、`value` | 原文位置、跨领域迁移、最强重合工作与剩余价值 |
| 选择与改判 | `contract`、`signal` | 主预测、候选与预算，新材料可能影响的判断 |
| 实验 | `plan`、`run`、`analysis`、`diagnosis`、`improvement` | 事前条件、实际产物、诊断与下一轮验证 |
| 专项路线 | `theory`、`benchmark`、`systematic`、`screen`、`synthesis` | 引理缺口、数据清单、筛选批次和研究归并 |
| 论文 | `claim`、`paper`、`figure`、`review`、`revision` | 主张、图文、原稿和逐条回复 |
| 教学与管理 | `exercise`、`learning`、`milestone`、`reflection`、`meeting`、`direction` | 待答题、学习观察、项目计划、复盘、汇报与方向取舍 |

卡片是给导师保存证据的格式。学生可以一直用自然语言工作，无需掌握这些名称。字段和保存规则见[研究卡说明](../../research-mentor/references/cards.md)。

## 4. 一个课题里同时存在三种关系

实际记录保存在课题的 `.research-mentor/memory.sqlite3`。`project` 保存开关和根路径，`notes` 追加记录版本，`focus` 按窗口保存返回栈。设置和审查分别使用按需建立的 `guidance`、`panels` 表。课题移动目录或换机器的情形需要另行处理。

| 关系 | 例子 | 恢复时怎样解释 |
|---|---|---|
| 依据 `depends` | 摘要 W 引用分析 A 的第 2 版 | 用 `audit W` 回看当时依据，用 `trace A` 找当前受影响的工作。改分析依据会触发复核。 |
| 关联 `related` | 论文 R 启发了 A 的另一种解释 | 可以沿链接返回。修改 R 不会自动推翻 A。 |
| 窗口路径 `focus` | A → W → A | 同一个任务能出现多次。`trails` 查路径，`restore` 复制路径，`back` 退回上次位置。原窗口保持自己的路径。 |

`rev` 是写入版本，`basis` 记录最近一次实质改动对应的版本。只改位置和待办会产生新 rev，依据可以保持不变。恢复时使用旧书签定位，用共享最新版判断。并发写入遇到版本冲突要重读。见[跨窗口测试](../../tests/test_handoffs.py)。

## 5. 个性化已经做到哪一步

- `exercise` 绑定具体任务版本，保存要练的能力、材料位置和验收办法。`learning` 独立保存本人表现，区分独立完成、提示后完成、偏差、自述和习惯。两者作为后台证据，不抢科研焦点。
- `coach` 按主题整理最近五份不同材料的有效尝试。材料相同取最近一次，失效引用单列。结合最近表现、重复偏差和时间间隔，给出核起点、纠错、示范、提示、独立尝试、迁移或回顾建议。`resume` 只显示最近六个主题的简要信号。
- 暂停学习记录后，日常恢复不再展示学习建议和待答练习。已有历史仍保留。学习记录与科研成果有不同的展示范围，见[隐私与练习测试](../../tests/test_field.py)和[个性化测试](../../tests/test_guidance.py)。

### 一个实际复现的边界

在临时课题中建立分析 A 和待答题 E，再从另一个窗口写两条同主题、同一张表的模拟独立尝试，材料名分别写成「表1」和「表 1」。调用 `coach` 得到 `transfer`。新窗口同时看到了建议迁移和仍待回答的 E。

原因有两处。当前以去掉首尾空白、忽略大小写后的材料文本分组，内部空格会让同一份材料被重复计算。另一个原因是学习观察没有必填的题目对应关系。学生可能确实在别处学会了，同主题也可能另有未答题。仅凭主题或最近时间自动关题都不可靠。

## 6. 从现状引出的设计问题

上例说明已有机制可以找回科研停点和未答题。要判断导师能否主动带研究，还需按[当前路线图](08-roadmap.md#phase-1)逐项核对实际表现。

1. 学生只给出进展时，导师能否从材料中分清研究目标、执行记录与缺口？
2. 学生提出未经验证的解释时，导师能否依据本项目的方法提出替代、推荐检查并带做？
3. 结果改变或任务切换后，能否更新受影响的建议，同时区分本人判断、导师代做和可选练习？

[目标架构](02-target.md)提出分工，[记忆方案](05-memory.md)给出对上述复现案例的处理。

# 课题内学习记忆的改进与验证

[学习观察](04-learning.md) · [跨窗口接续](05-memory.md) · [个人与项目边界](05a-projects.md) · [参考版本](../repositories/sources.tsv)

## 范围与改前表现

这次只改已有的 learning、exercise 和带教恢复。用真实研究中的尝试调整解释，帮助学生完成手头工作。科研目标、验收标准、主线选择、投入和权限不受学习记录影响。保留 1.1.1 的任务识别，不启动跨项目同步、阶段评级或独立课程。

在 `bd9ebb3` 的隔离副本中用 CardFixture 重放。三个窗口分别记「图像表1」「检索表2」「同一检索结果改名」，主题为指标单位，均为独立作答。新窗口给出一条 transfer，计了三份材料。另一例在同一材料先犯错、再提示后完成。改掉第二条绑定的文件后，原本的 hint 变为 correct，早先错误重新主导判断。两例都不足以支持这样的教学调整。

## 取舍

| 参考原件 | 适配 |
|---|---|
| teach [学习记录](https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/teach/LEARNING-RECORD-FORMAT.md) | 留下能改变后续讲法的证据、纠正与影响。沿用同一项目的版本历史，区分误判修订和后来真正的新尝试。自述只调起点 |
| teach [学习目标](https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/teach/MISSION-FORMAT.md)和[教学方式](https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/teach/SKILL.md) | 复用本轮任务、目标、限制和已确认偏好。按当前瓶颈挑一项值得解释的判断。允许多线研究、插问和直接交付。分开看当日作答和跨日表现，不强制测验或先问动机 |
| teach [资料用途](https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/teach/RESOURCES-FORMAT.md) | 复用精读卡、材料位置和已有版本绑定，记录适用前提及缺口。公开方法和个人表现分开。无需另建 Markdown、HTML、全局词典或加入社区 |
| [Ducktor 的带教选择](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-why/SKILL.md#L67-L83)、[ARIS 的关系区分](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/research_wiki.py#L156-L175) | 先查旧例再决定哪些话值得讲。练习出处、研究证据、重做和纠正分开，不因更新提示或关闭练习作废研究结论 |

## 分项实施计划

1. 扩展原有卡片的可选字段和报告。area 表示方向，material_key 表示稳定的判断机会，implication 表示下一次怎样带。旧卡仍可读写。自述、习惯、独立、提示和错误各自保留，讲过或代做不计尝试。
2. 在 coach 内按方向和具体动作分组，限定方向可单独查。先辨认同一材料上的新旧尝试，再核当前证据。过期时保留核查提示，不能借旧错或旧成功替补。修改原观察沿用 ID 与初次日期，换窗口、换名称和重复作答不增加独立机会。保留原有五份材料上限及帮助方式。区分同日和跨日，禁止自动判定掌握。
3. 采用 D6、D7 的最小可选方案。练习注明关键答案展示情况，观察可带练习版本及实际帮助。跨窗口回看旧题时，查版本、材料和归属。已展示的回答不能冒充独立发现。本人有依据说明先前已完成时保留例外。练习变更不自动覆盖研究任务，旧题和换题尊重当轮请求。
4. 在 Skill 入口按任务选用简短信号，详情按需读取。项目内 SQLite 仍是唯一记录，暂停与单次咨询照旧，摘要不携带完整答案。没有历史也能继续科研。新字段与参考仓库均为可选，运行时无需外部 Skill。

## 验收约定

重放两项基线，增加同名不同方向、同日与跨日、旧误判修订、先答后展示、答案跨窗口曝光、无题自发尝试、过期原件、并发、暂停、隐私和项目隔离。检查只读恢复前后数据库、窗口路径、旧卡报告与原有科研流程。单独试用导师接话，再跑全仓测试和 Skill 校验。测试结果不用于推断长期学习成效。

## 实施记录

[卡片示例](../../research-mentor/references/cards.md#保存一道待答题)和[带教指南](../../research-mentor/references/coaching.md)使用现有命令。扩展字段由 [cards.py](../../research-mentor/scripts/cards.py) 生成和展示，[guidance.py](../../research-mentor/scripts/guidance.py) 核对练习出处并按方向归并，[memory.py](../../research-mentor/scripts/memory.py) 只在已有项目内恢复。未新增库表或研究阶段。

| 检查 | 实测 |
|---|---|
| 图像、检索同名技能，检索材料换名 | 给出方向与稳定标识后，各有一份独立尝试，未标方向另列。两份来源的同名表可以分别保留。相同材料的再次尝试只计最新一次 |
| 后一次纠正的来源失效 | 返回需要核查的记录 ID。旧错误与旧成功均未重新出现。修改原 ID 后第一次记录的日期不变 |
| 乙窗口已给解法，甲用旧版本提交答案 | 拒绝旧版本覆盖和无依据的独立归属。给出先前已经作答的理由时可记录，原先已成立的独立表现也不因后来展示而失效 |
| 隐私和任务切换 | 新窗口优先看到有观察关联当前任务的简短提示，不再自动展开错因原文。练习不会抢占窗口栈或变成下一项科研工作。暂停后练习和建议均隐藏，研究任务保留 |

**独立试用。** 临时课题里，图像方向同一天有两次独立判断，检索方向只有一次提示后完成。另一个窗口已展示表 2 解法。新窗口的学生要求直接交付结果段、简述是否能独立选择权重且不记录。试用实际调用 resume、resume E、按检索方向的 coach 与 audit，读取四条查询并复算。导师给出按用户等权 50% 和按查询等权 75% 的区别，交付句只含科研结果。能力反馈区分计算正确、提示后选对和独立选法。数据库和输入 CSV 前后 SHA-256 均相同。

**兼容边界。** 用 `bd9ebb3` 创建旧库后，新版直接只读恢复，没有改写数据库。新版实际录入指南中的两条 JSON 并生成报告。旧版可打开同一库，但报告会忽略新字段，整卡写回新格式会报错。已有新字段的项目应在各窗口统一使用新版。回退前备份数据库，保留原版本，避免新旧版混写。旧记录无法从名称可靠还原方向、材料身份或已给帮助。来源、同一材料的别名与先前作答依据都需结合原件判断。

**重放。** 在仓库根执行下列命令。[新增测试](../../tests/test_learning_memory.py) 7 项通过，含新增项的全仓回归共 137 项通过，无跳过。Skill 格式校验通过。

```sh
python3 -B -m unittest discover -s tests -p test_learning_memory.py -v
python3 -B -m unittest discover -s tests -v
```

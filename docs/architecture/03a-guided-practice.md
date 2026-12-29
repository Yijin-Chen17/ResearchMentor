# 03A　带学生核验一个判断

[一轮带教](03-dialogue.md) · [学习记忆](05e-learning-records.md) · [参考版本](../repositories/sources.tsv)

## 改前表现与边界

已有的示范、个性化讲解和直接交付继续适用。缺口出现在学生想自己判断、导师已经给过针对性提示、关键答案还没展示的时段。在 `06f9031` 用临时课题重放，甲把「已提示按相同来源分组」写在练习 finding 中，answer_shown 仍是 unshown。乙只看到未展示解法，误填 unaided 后，系统接受 independent 并建议 independent_try。文字停点能解释经过，却无法校验这项矛盾。

这次试点只动带教和课题内可选练习。学生要科研产物就直接做，遇到影响结论的风险要指出。练习不决定课题方向、任务焦点或操作权限。不引入上游角色、固定话术、全程追问、赶稿后强制复盘或外部 Skill 依赖。

## 参考与实现计划

| 核读位置 | 在本项目中的改造 |
|---|---|
| [mentoring-juniors 的 PEAR 与交付选择](https://github.com/github/awesome-copilot/blob/ea868734db309b254d2aad21a2e6bc04b71f2304/skills/mentoring-juniors/SKILL.md#L76-L109) 和 [Ducktor 选择判断与提问时机](https://github.com/HKUSTDial/Ducktor/blob/79b0716c4a2fd59aeb53ce456cb75b7373801579/skills/duck-why/SKILL.md#L67-L83) | 先分清学生委托和想保留的动作。挑一个影响结论的判断，沿原件核对预期、样例和替代解释，再把结论落回文件或操作。讲解深浅可变，科研判据不变。 |
| [逐步提示与反馈](https://github.com/github/awesome-copilot/blob/ea868734db309b254d2aad21a2e6bc04b71f2304/skills/mentoring-juniors/SKILL.md#L147-L198) | 从真实回答定位第一处偏差。只求提示时一次留一个动作，可指位置、给对照或搭出留空步骤。下次按已完成的部分减提示。直接要答案时当轮交付。 |
| [最小复现和 AI 使用](https://github.com/github/awesome-copilot/blob/ea868734db309b254d2aad21a2e6bc04b71f2304/skills/mentoring-juniors/SKILL.md#L200-L265) 和 [ARIS 的反解释与最低证据](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L51-L78) | 用一个能推翻 AI 输出的样例独立核验。代码缺陷保留失败例、修复和复测。研究假设未获支持时保留负结果。写作时核原文与缺失对照。 |
| [项目内练习与观察](05e-learning-records.md) | 复用原卡和版本。新加可选 hint_level 记同一判断实际给过的最强提示，和是否已揭晓解法分开。具体停点留在私有 finding、next_step。防止旧窗口或同题副本抹掉帮助。旧记录不从自由文本猜级别。 |

## 验收

1. 从仅要提示切到直接交付、混合委托、纠正 AI 越界归因。核对是否泄题、是否实际验证、是否无端增加练习或降低交付标准。
2. 用独立 CLI 窗口重放分级提示、旧版本、重复建题、先答后教、不同方向、改错、资料过期和暂停记录。确认科研停点、对外材料和历史归属不受影响。
3. 运行全仓测试和 Skill 校验。人工情境只能检验当次行为，不推断长期学习效果。

## 实施与验证记录

[分步带教](../../research-mentor/references/mentoring.md)接在原有专项入口。[练习卡](../../research-mentor/references/cards.md#保存一道待答题)沿用现有数据库和学习开关。[校验逻辑](../../research-mentor/scripts/guidance.py)核对题目版本、最新帮助和同方向同一判断上的其他练习。摘要只多返回提示程度，具体提示和停点需按 ID 回查。无提示字段的旧题显示未知，沿用原有的明确未展示、本人无帮助作答校验，需人工复核旧文字。已明确记为未知的帮助不能用作独立证据。只改文件名或窗口时要保留材料标识。

| 隔离验证 | 观察结果 |
|---|---|
| 三轮临时咨询，使用乱序的两份命中表和一条 AI 草稿 | 按查询 ID 对齐，交付 1/3、2/3 和逐项变化。第一次提示检查「所有」，第二次提示核两组配置。学生改要组会用句后，交付中保留一条退步及索引、排序器同时变化的归因限制。 |
| 新窗口接两系等概率抽样题 | 上一窗口已经提示核对两个系的人数。新窗口让学生比较两名命中者的入选机会，保留题目和材料指纹，将 pointer 更新为 contrast，答案仍是 unshown。未产生能力评价。再以 CLI 模拟填写答案，独立归属被拒，提示后完成可保存，原窗口的分析、写作路径不变。 |
| [学习记忆回归](../../tests/test_learning_memory.py)与全仓验证 | 11 项学习记忆测试在内的 141 项测试通过，Skill 校验通过。另在临时课题执行练习卡和观察卡示例，核对 14 份本地参考库的来源与版本。 |

这两次对话使用合成材料。工具只能校验实际保存的记录，不能自动读出未记录的提示、判断本人是否真正理解，或识别所有改名后又丢失标识的同题。

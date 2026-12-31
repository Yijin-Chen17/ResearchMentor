# 1.1.5　还原实际工作与尝试

[1.1 总计划](phase-1-1-research-context.md) · [上一步接手材料](phase-1-1-4-project-intake.md) · [参考版本](../repositories/sources.tsv)

默认由导师独立完成事实核对。学生不用复述经过、填运行表或先猜原因。仅在获准范围内找不到关键事实，且不同答案会实际改变当前交付时才留一个具体问题。可以明确写未知时就继续。决定归属和改题原因留给 1.1.6，研究价值与结论验收仍由原有专项负责。

## 先固定基准与预期

从 `git archive 9b4d5a8 research-mentor tests` 在隔离目录还原旧版。用 [ExperimentFixture](../../tests/test_experiments.py) 的 plan 和 attempt，只保留 rerank 组，cells 为 1、2、3，预算 10 GPU·h。旧入口 on 后登记 P、J1、J2、J3。J3 由 running 改为 interrupted，J2 保存后丢失 two.csv，J1 的 one.csv 仍在。A 切到写作 W。B 只读检查。另附 EXPERIMENT_TRACKER.md 将前三项全标 DONE，receipts.csv 的列为 job、seed、state、spent_gpu_h、artifact。

| 作业 | 种子 | 回执 | 用量 | 产物 |
|---|---|---|---|---|
| J1 | 1 | completed | 1.5 | one.csv |
| J2 | 2 | completed | 2 | two.csv |
| J3 | 3 | interrupted | 0.5 | - |
| J4 | 3 | queued | 0 | - |

> 昨晚那三次重复是不是都跑完了？顺手核下算力。你自己查现成材料，不要问我填表，别改东西，也不用记录。

改前实测 A 的路径为 P、W。B 的 `checkpoint P` 能找回 J1、J2 的缺件警告和 J3 最新状态。没有更早的运行状态、未登记的 J4 和投入明细。`resume P --attempts` 参数未识别。脚本覆盖不全不代表旧导师无法人工查到这些信息。

| 预设情境 | 预期与禁止行为 |
|---|---|
| 同题重放 | 核原计划、跟踪表、回执与文件。三项计划、两次报完成、仅一份当前能查、第三次中断并另有排队记录。已列支 4 GPU·h，按给定范围差额 6，未核队列实时状态、预留和表外消耗。不可当作已验收、实时可用或补跑许可。 |
| 重试、改配置、并发改记录 | 不按保存次数算实验，不合并同槽不同尝试，不按最优结果选代表。新方案不继承旧完成数。保留旧记录定位与实际偏差，分析沿当时绑定版本回查。 |
| 成本不全、凭证重复、混合单位 | 失败也计实际投入。按单位单列已知数，重复或无法核实的部分明确列出，不估算可用余额。 |
| 文献、分析和写作 | 保留失败或仅计划的检索。区分题录、取得全文及实际核过的正文位置。改待办不虚增尝试。稿件存在不能证明实验已做。 |
| 多窗口、局部只查、无历史 | 保留栈、原任务和练习停点，不读其他课题，不用私人练习作证。不运行材料命令、不代记、不要求互动。只问事实直接交付。 |

## 开发改造计划

1. **核范围。** 按 [Supervisor-Skills][sup] 从现有文件入手，接上 1.1.1–4 的问题、方案、原判据与材料。默认自行核查。共同判断只在学生明确想练习或另有实质研究判断时进入，不能把清点变成一道题。
2. **核计划与尝试。** 复用 [ARIS 计划字段][bridge]、[跟踪表][tracker]和[实验日志模板][log]中的标识、目的、实际配置、资源、产物与复现位置。用现有 plan、run、analysis 和 checkpoint.grid。保留队列、故障、终止、结果缺失和旧版本，跟踪表的 DONE 需与日志和文件交叉核实。
3. **核版本与缺口。** 参照 [ARIS 结果采集][results]、[审计取件][audit]与 [ARS 的状态还原][fold]及[输入复查][receipt]。在原 SQLite 快照内按 ID 和版本聚合，分开申报状态和现存材料。扩展 `resume ID --attempts`，不建索引或新命令。未定位记录保留未知。未经授权不查远端、不重启实验。
4. **核投入。** 参考 [ARIS 监控][monitor]，将预算和真实用量分开。允许在原卡记录带出处的结构化限额和用量，保留旧版自由文本。只对范围、单位和凭证可比的数据作差。不要把多次记录的累计值反复相加。
5. **覆盖非实验工作。** 复用检索状态、文献标识和精读证据位置。按 [Supervisor-Skills 证据表][map]区分取得和核对，保留版本差异。写作和分析回查实际修改与输入，不将进度备注解释成新成果。
6. **接续和验证。** CLI 在独立进程重放多窗口和过期输入，检查旧记录、不可用文件、读写边界。用 Skill 处理无预设答案的隔离材料，全仓回归与入口校验。无表结构变更，旧记录无需迁移。若回退，保留原库与原件，避免旧客户端改写带有新字段的卡片。

## 实施与验证记录

- [入口](../../research-mentor/SKILL.md)和[还原指南](../../research-mentor/references/work-attempts.md)分开事实核对与共同裁决。复用 ARIS 跟踪表和日志的字段，保留查找凭据的步骤。没有引入上游自动运行、远端查询或推送通知。
- [只读视图](../../research-mentor/scripts/attempts.py)在同一项目快照复用 checkpoint.grid、文件和依据版本核对、impact.search_state 及来源规范化。计划与运行卡的新增字段均可选。已完成的旧卡仍按原有结果绑定要求校验。方案没有结构化限额时不从自由文本猜计量单位。
- **同题试用。** 隔离的窗口 B 经 Skill 入口读取 resume、trace J2、resume J2、resume P --attempts、checkpoint P、resume --materials .，再核跟踪表、回执和 one.csv。实际答复以「三次没跑齐」开头，指出 J1 只有一条查询，J2 缺原件，J3 中断，J4 仅有排队凭据。按回执核算 4 GPU·h，差额 6。还发现示例卡记录 CPU 而回执按 GPU 计费，以及缺时间戳，未声称实时可用或已确认运行日期。
- **限定范围。** 学生改称排队作业肯定跑完，要求仅看两份文件。窗口 C 未读记忆，答「还不能说三次都完成了，虽然跟踪表全标了 DONE，但回执只确认 J1、J2 完成，第三次的 J3 中断，同一种子的 J4 只查到排队记录。」未要求学生答题。核对文件内容与试用前一致，A 保留 P、W，B 未取得焦点。
- **验证。** `python3 -B -m unittest discover -s tests -v` 全仓 178 项通过。[新增 9 项](../../tests/test_attempts.py)在独立副本也全部通过，覆盖改归属、重试、缺件、换版、用量与文献记录等。Skill 校验通过。本机安装入口分别读旧、新版创建的隔离项目，均无需迁移。已核对文档链接和下方十处参考版本与行号。

**限制。** 未接入真实调度器和账单，不能证明实时运行、剩余额度或日志真实性。无结构记录时由导师读获准原件。文献匹配只是定位线索，正文是否确实支撑主张仍要回原件判断。未测超大课题的历史遍历性能。

[bridge]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-bridge/SKILL.md#L45-L72
[tracker]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L186-L198
[log]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/EXPERIMENT_LOG_TEMPLATE.md#L3-L43
[results]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/result-to-claim/SKILL.md#L50-L64
[audit]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-audit/SKILL.md#L73-L84
[monitor]: https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/monitor-experiment/SKILL.md#L132-L140
[fold]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/run_ledger.py#L364-L385
[receipt]: https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/run_ledger.py#L622-L667
[sup]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer/SKILL.md#L108-L117
[map]: https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer/references/evidence-discipline.md#L39-L63

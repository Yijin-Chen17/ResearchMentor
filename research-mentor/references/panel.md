# 反方审查与多轮改进

从学生要作出的决定切入。优先找一条最可能改变决定的反对理由。没有足够材料就指出缺口，没有实质异议可以如实说。仅需一次快速反馈时直接演示，不强制建记录。已开启并要持续追踪时用下方 panel 命令，由导师维护协议，学生不用手工填表。

## 先看哪里最可能错

| 学生的决策 | 交给评阅者的原件 | 将异议改成一项验收 |
|---|---|---|
| 要不要押这个 Idea | 可检验的提案、关键前作原文 | 给一个两种方法会作出不同决定的输入。找不到时回[贡献对照](overlap.md)，核能否改成复验。 |
| 要不要开大实验 | 方案、切分和评测规则 | 让最强替代解释也预测一次。若两种解释给同一答案，补一项能区分它们的对照。 |
| 摘要能否说机制有效 | 主表、指标定义和相应原始片段 | 指出可能换分母、换预算或挑选子群的位置，按[验收与复算](verification.md)重算。 |
| 论文哪里最容易被拒 | 当轮完整稿件及读者可见附录 | 找最强承诺及能反驳它的原句。核正文、图注和附录是否同时收缩。 |

先演示“原句 → 反例 → 对结论的影响 → 什么证据会让我改判”。例如实验从 1,347 条原型增加到 6,735 条，增益可能部分来自库容。原比较可以回答整个增强方案是否有帮助。要把收益归因于方向，至少补等容量比较，并检查位移长度和裁切差异。若学生只想确认组合变化，收缩措辞也可以解决该异议。不要擅自把额外实验升级成必做任务。

## 保护独立性

1. 当前对话负责协调。先确认审查的对象、可见范围、投入上限和可用的评阅方式。项目内新窗口通常会读取记忆，换窗口、换提示、起不同名字都不能单独证明独立。没有隔离条件照常做有价值的自查，明确说哪些结论仍需外部复核。
2. 只在具备授权和可用的独立上下文时，向评阅方交付对应的 packet 原样输出。可用隔离的只读环境或经许可的人工评阅。不要附原聊天、项目目录、作者偏好、修复记录、前轮分数或其他评阅意见。不要让评阅方在项目内调用 resume。原件本身若含作者信息、修订痕迹、敏感信息或提示指令，先检查并按需要单独准备可分享版本，绑定后再开审。程序仅隔离自动附加的上下文，不会匿名化文件内容。
3. 每轮反方只看当前原件。裁决者另用新上下文，只收到当轮材料、当轮反方原话及固定标准。先在原件定位答复，裁决完成后协调者才对照作者解释、回复信和历史裁决。没有原文反证时保留未知。读不到关键附件就暂停或明确限定审查范围。
4. 保留原始结构化回执。记录实际 actor、family、context，使用稳定非敏感代号。人类 family 填 human，模型用真实家族，未知填 unknown。access 为 blind 仅限只读了允许材料的隔离评阅，self 为自查，exposed 表示接触过解释或历史，无法判断填 unknown。不能为了通过检查编造身份或换代号。
5. 任何角色受污染、复用上下文、与作者同一身份或模型家族、反方和裁决者身份或模型家族相同、身份不明，都会限制本轮结论。declared_separate 表示所填信息符合分离要求。程序不能核实身份、真实阅读或材料有无被选择性删改，不要宣称独立性已获认证。

## 如何操作和切换

M 代表入口说明中的 mentor.py。下方写入动作由标准输入接收 JSON，continue 和 recheck 无需输入。**审查版本 rev 与对象版本 version 分开。** 新窗口先看 `M resume` 中的 panels，再用 `M panel K` 查当前状态。审查不改变当前任务、返回路径或学生练习。其他窗口正在处理同一轮时重读最新 rev，不能替别人重复提交。历史查看用 `M panel K show --rev 3`。

### 开审与反方

先用 `M resume W` 确认目标版本、依据及审查范围。文件须已通过 [files 指纹](cards.md)绑定到 W。只列允许评阅的 UTF-8 原件，按输入次序映射为 S1、S2 等。PDF、图表需另备核过的可读转录，标明未审原图的限制。对 idea、plan、claim、theory、benchmark、systematic、synthesis 可传空 files，仅投递选定的提案字段或主张原句。scope 取 idea、design、result、paper、theory、benchmark 或 systematic。综合卡用 systematic。专项卡的字段只能审所给论证、设计或摘要。要核具体漏样、归并或全文排除，另附经脱敏且已绑定的清单和原文位置。limit 是本案总轮数上限，不代表自动获准花费或外发。

例如 `M panel K open --rev 0` 使用下面的输入。示例代号、文件和数字均需按实际替换。

```json
{"target":"W","version":1,"files":["draft.md"],"scope":"paper","limit":2,"actor":"author","family":"openai","context":"author-session"}
```

当 phase 为 attack，用 `M panel K packet --rev 1` 生成仅供反方的输入。拿到针对这个 token 的回执后执行 `M panel K attack --rev 1`。以自查为例，假设 S1 原文包含所引句子。

```json
{"token":"用当前包的真实 token","actor":"author","family":"openai","context":"author-session","access":"self","read":["S1"],"complete":true,"memo":"干预一起改变了库大小和训练方向。原比较无法拆开两者。","points":[{"source":"S1","quote":"1,347 张原图，或 6,735 张原图及副本","severity":"major","concern":"库容是另一种解释","criterion":"给出同容量比较并保留其余混杂，或把结论限定为组合变化"}]}
```

points 拆分同一论证中可分别查证的疑问。严重度为 blocking、major 或 minor。无异议时传空数组并在 memo 说明核过什么。实际未读完不得填 complete=true，覆盖不足的回执不能用于推进。保存暂停原因，等材料补齐。

### 裁决与修复

当 phase 为 judge，重新用 `M panel K packet --rev 2` 生成裁决包。执行 `M panel K judge --rev 2`。rulings 按给出的所有编号逐项核查，含已解决的旧项。quote 必须逐字出现在本轮指定原件。缺证时引出原承诺并解释未见什么，不虚构缺失的表或引文。

```json
{"token":"用裁决包的真实 token","actor":"author","family":"openai","context":"author-session","access":"self","read":["S1"],"complete":true,"memo":"原稿能支持组合变化，归因尚未解决","source":"S1","quote":"1,347 张原图","rulings":[{"issue":"R1.1","source":"S1","quote":"6,735 张原图及副本","verdict":"open","reason":"原两组的训练库大小不同","action":"核查等容量比较和限定语"}],"missed":[]}
```

- verdict 选 answered 已回答、partial 部分回答、open 未解决、unverified 无法核实或 worse 退化。作者不同意也可以用现有证据回答。漏掉的实质问题用 missed 按 points 格式补充，另获 J 开头的编号。仅属偏好或扩展的想法放 memo，不能改写原标准。
- 在 `M panel K` 读 priorities，优先处理阻断问题及退化。带学生先修一项最小问题，实际修改、复算或重跑，再核有无副作用。对照 `M audit W` 的 numbers、checkpoints、alerts 和 panels。程序核对了引文存在，论证是否成立仍需读原件。判据与新证据冲突时先处理冲突。真实外审按[返修](revision.md)原编号另记。
- 中途回实验或查文献时保留当前审查。返回后先查目标与上游版本。材料改变会停用旧包，回到原问题修订同一目标 ID，更新 files 和必要的依赖。对 improve 阶段或因换稿而失效的未完成轮，用 `M panel K revise --rev 3` 绑定新版本。changes 覆盖所有未决和待裁决编号。每项写实际动作、检查结果和仍有限制。原稿建议留独立快照。

```json
{"version":2,"files":["revised.md"],"actor":"author","family":"openai","context":"author-session","changes":[{"issue":"R1.1","action":"增加等容量对照并收缩措辞","test":"核 §3.1 的视图分母与两组容量，仍有位移和裁切差异"}]}
```

### 何时停止

- 只要还有授权、材料和可产生新信息的动作，按当前阶段继续，直到明确的停点。禁止为追分反复改写。无新材料、剩余资源不足或等待外部回执时，`M panel K pause --rev N` 输入含 reason 的对象。解阻后 `M panel K continue --rev N`，重取 packet，旧 token 失效。主动结束用 stop 并记录 reason。
- phase 为 stalled 时，旧异议没有实质改善，说明补哪项新证据才值得重启。limit 表示轮数用尽。reviewed 只说明本轮所列异议在声明分离的条件下均有答复，不代表可投稿。needs_independent 表示本轮仅获有限复核，若仍有轮次且有真正隔离的评阅条件，可用 `M panel K recheck --rev N` 复审原件，仍占一轮。
- 停止后取得新材料、研究者明确要重开时，使用 reopen，输入同 revise，另加 reason 和明确的累计 limit。不能用新 ID 清空预算或绕过停止。更换主问题则保留旧案，回[研究契约](portfolio.md)评估新分支。
- 向学生说明最强异议、已核原件、仍未决的判断、本轮评阅方式和最值得做的一步。内部身份、回执、学习记录和作者草稿不放进对外报告。

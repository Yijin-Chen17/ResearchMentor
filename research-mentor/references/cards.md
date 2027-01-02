# 研究卡的保存、核验和返回

仅在开启的项目内持久化。M 为 SKILL.md 指定的命令。先 `M resume` 和 `M search 关键词` 查已有 ID。默认返回概览，按 ID 读取完整卡。用 `M schema reading` 等查看对应 JSON 样式，选项字符串只能取一个值。用 `M card reading P1 --rev 0` 从标准输入读一个完整 JSON 对象。使用安全引用的 heredoc 或文件重定向，不在 shell 中展开论文文本。每次更新前 `M resume P1` 读最新版本，用实际 rev 和完整 data 提交。并发冲突按[记忆操作](memory.md)处理。

- 通用必填 question、finding、next_step、data。另可传 location、reason、kind、state、depends、files、related。contract 和 direction 可在顶层传 [decision](decisions.md#何时保留记录) 说明来源和范围。task 还可在顶层附[任务意图](memory.md#保存任务意图)，不放入 data。只有实际材料才绑定文件指纹，使用 `M fingerprint` 的 files 对象。缺失的资料具体说明缺口，不拿示例占位。
- 默认建 task，能跨窗口聚焦和返回。为某项对照临时读的论文，可建 `"kind":"evidence"`，不抢焦点。用 `--background` 保存非当前任务。改现有卡要保留类型，勿将同一 ID 从精读改成查新。进度更新仅传 next、location、state 或导航用的 related。已有卡的 finding、reason、files 和 depends 等实质内容通过同类型完整 card 修订。只改待办时用 `M save ID --rev N --next '下一步'`。
- 数据来源版本用 `"depends":{"P1":1}` 等绑定。调查引用精读时不要反向让精读又依赖同一调查。若一项想法来自某论文，可沿「精读 → 想法 → 对照」引用。对照卡还要直接绑定所比较的精读卡。引用替换整组时保留其他依赖。
- `M report ID` 输出 Markdown。回复时给出原文链接或路径、证据位置、scope 边界和具体动作。若用户要求可编辑文件，将报告保存到约定的新文件并核对。存储通过只说明格式和依赖可用，作者身份、检索真实性和判断仍由导师核对。

| 类型 | 实际录入 |
|---|---|
| [theory](theory.md) | 固定目标、假设、根步骤。引理引用绑定精读版本。用 route 追首个缺口。 |
| [benchmark](benchmark.md) | 用不同实体数定分层配额。绑定清单指纹。预测试算为只读，引用时另存文件指纹。 |
| [systematic、screen、synthesis](systematic.md) | 协议绑定调查，后台批次绑定协议及纳入精读，综合绑定协议和所用批次。改目标、假设、抽样、计分或筛选协议，以及按新协议复筛，都在顶层 reason 说明本次改动。 |
| survey | 每个查询写日期 YYYY-MM-DD、渠道、检索式、search_state 和 outcome。[执行状态](impact.md)区分计划、失败、部分执行、已查和未知。papers 可为空，decision 选 keep、exclude 或 pending。合并同 DOI 或 arXiv 版本，在 reason 标差异。 |
| 跨域 survey 和 transfer | [回查](transfer.md)用扩展模板。每条新查询的 search_route、search_domain 成对记录，旧行不猜。transfer 的 return_domain 标明要回查的方向，未设时按 target 匹配。 |
| contract | [研究契约](portfolio.md)按一个决策问题保存主选、备选、累计预算和改判依据。默认 decision。 |
| signal | [影响复核](impact.md)绑定来源与目标的具体版本，说明支持、反驳、取代、无关或待核。默认 evidence。 |
| reading | access 选 metadata、abstract、excerpt、full。evidence 每一项 level 选 metadata、abstract 或 body。body 只用于亲自看过的正文、图表或明确的正文片段。at 写稳定位置。只有摘要就写摘要，不补推测。claim 只写原作者表达的主张或规则，observation 写原件内容，自己复算要标明。跨文献比较和「与我方等价」属于导师分析，放到 finding 或对照卡。 |
| idea | 一张卡一个可反驳方向。标清触发现象与来源、价值、假设、对手解释、预测、测试、放弃条件与预算。 |
| reading 的可选 methods | `M schema reading --extended` 查看字段。一个独立操作一行，at 对到本卡 evidence 的具体 body 位置。用 [methods](methods.md) 找回，原先的 method 仍为全文方法概述。 |
| overlap | comparisons 每行一个我方主张和一个精读卡 ID。at 原样匹配该卡的位置。same、partial、different 只用于正文中有直接依据的相对判断。仅摘要或缺资料用 unknown。无可比论文时 paper 用 ?，at 说明缺口，verdict 用 unknown。 |

示例仅为演示，省略了示例文件指纹，真实使用须换为当前材料。

```sh
M card reading P1 --rev 0 <<'JSON'
{"kind":"evidence","question":"前人如何决定重排？","finding":"用分数差触发","next_step":"查延迟定义","data":{"title":"示例甲","source":"notes/a.md","version":"课堂节选","access":"excerpt","method":"比较前两名差值","evidence":[{"at":"§3","level":"body","claim":"按需重排","observation":"差值小于 0.2 时重排","limit":"未见延迟分布"}]}}
JSON
M card overlap N1 --rev 0 <<'JSON'
{"question":"能否主张新门控？","finding":"这条规则已被甲覆盖","next_step":"找尾延迟方面的原始结果","depends":{"P1":1},"data":{"scope":"仅比较本地示例甲","position":"复用分数差门控，拟评估尾延迟","comparisons":[{"claim":"提出差值门控","paper":"P1","at":"§3","shared":"同输入同阈值","delta":"改名没有改变决定","verdict":"same","action":"撤回规则首创"}]}}
JSON
```

## 实验记录与接续

先用 `M schema 类型` 取实际字段，替换为本轮材料，再用 `M card 类型 ID --rev N` 从 stdin 写完整 JSON。不要把模板提示当内容。没有实测就不写实测，缺材料时只记进度或待核项。先取 `M resume ID` 检查完整资料和版本。实验插队、旧结果导入、退回查新都可以独立进入。

| 类型 | 怎么保留依据 |
|---|---|
| plan | 每个 arms 组名唯一，写清变化与判别目的。依赖已选的 idea 或上轮 improvement 版本。看过结果后补的方案标回顾性。 |
| run | 每次独立尝试单独 ID，同一作业更新原 ID。作业号、计划限额和实耗见[工作还原](work-attempts.md#保留实际用量)。plan 填方案 ID，depends 绑定具体版本，arm 使用原组名。无方案的旧记录填 ? 并标缺口。execution 取 queued、running、interrupted、failed、finished_unverified 或 completed。只报结束却拿不到可绑定结果用 finished_unverified。按状态留凭据、最后有效步和偏差。完成时 artifact 必须是 files 中已核对的项目相对结果路径。别绑定持续增长的日志，使用稳定快照。 |
| analysis | runs 逐行写 run ID、用途与观察位置，depends 绑定每项。可比 comparable 要求这些运行已完成。混杂 confounded 或资料不全 incomplete 只能选 undetermined。可比仍可能无法判定。其余选 supports、mixed 或 against，写清针对的预测。方案、运行、分析和定量图文可用 `M schema 类型 --extended`，按[验收与复算](verification.md)记录可重放的检查。 |
| diagnosis | 可从一条报错起步。checks 写竞争原因、预期征象、最小检查和实际结果，未查明确写待查。已有运行或分析时关联版本。 |
| improvement | depends 至少绑定一项 analysis 或 diagnosis。options 留下选项、预测、验证和成本。choice 区分导师建议和已决定，记录保护指标与回退条件。 |

尽量只保留一个当前任务。例如 P1 是方案兼主任务，R1/R2 和 A1 用 kind=evidence，D1 记录排错，选择 I1 用 kind=decision。每次补证据后用 `M save P1 --rev N --next '先看 A1 的 q2，再查…' --location '…'` 留返回点。插入独立排错可开 task 后 back。P1 可用 related 关联 A1 和 I1，供新窗口查找。新窗口按该位置读具体卡。不要让 P1 反向依赖 A1。新干预建 P2 关联 I1，保留 P1。不要用新结果覆盖旧运行。输出有 review 时先回查源文件及版本，不能只换指纹。若只收到口头汇总且无可核实产物，允许给条件性分析并记普通进度，不能建已完成的运行冒充复核。

## 从论文主张到回复信

沿用 `M schema 类型`、`M card 类型 ID --rev N` 和 `M report ID`。能直接从现成稿件、图片或意见进入。保留原审稿版本的独立快照以便复查。用项目相对路径、稳定快照和实际读取的版本，尽量让当前写作或返修问题做 task，其余资料用 evidence。

| 类型 | 绑定与边界 |
|---|---|
| claim | 一条贡献一张。support 取 observation（有 files 或依赖的观察）、effect（直接绑定可比且支持该主张的 analysis）、pending（待核）。解释冲突先收缩或保留待核。不要挑掉不利的研究。查新与结果分别给依据。 |
| paper | sections 一行一节或一段，at 写稳定位置，draft 给可用句。可绑定 claim、figure 和稿件快照。若还没写成文件，留提纲和下次落笔位置。 |
| figure | artifact 写 files 里的成图路径，同时绑定源文件或依赖。plot 返回的 files 可用于核实后写卡。未成图先记普通进度。 |
| review | review_type 取 simulated 或 received，issues 每个 issue 编号唯一，severity 取 blocking、major、minor。无实质问题允许空列表。绑定原稿快照与可用意见来源，收到的意见不要混入模拟项。 |
| revision | review_id 必须绑定对应 review 版本。responses 覆盖全部编号各一次，未处理也要列。response_state 取 open、in_progress、verified 或 defended。verified 要求 target 在 files 中且 excerpt 原样存在于修订后 UTF-8 源稿。PDF 或图片修订可绑定附有具体改动的核对记录并标明，另行人工回看原件。未解决时写明缺口，不能关闭，可暂放 parked。defended 仅用于有依据保留原文，不能替代未完成修改。 |

示例路径为 review V1 绑定 draft-v1.md，revision B1 的 depends 含 V1 的实际版本，files 绑定 draft-v2.md。以后改稿时先读取 B1 的 review 提醒再逐项重核。引用校验只能验证文字存在，语义、图表和是否解决审稿意见须另外核实。不要让原审稿卡依赖回复信或让原稿快照跟着修订变化。

## 个性化与长期管理

每次先查已有记录，使用 `M schema 类型` 取字段。按本轮情况从下列类型中选，不要求全部建立。沿用 question、finding、next_step 和完整 data。新建默认自动选非任务类型，无需显式传 kind。不会改变当前工作线。长文本按最小必要范围保存。用户明确要追踪时主动记录，不要求本人填表。

| 类型 | 使用规则 |
|---|---|
| exercise | 待答练习。question 只放题目，finding 记已做到哪，next_step 放留给学生的一步及明确约定。data 的 task 填原任务，depends 必须绑定它的版本。topic、material 和 criterion 记录技能、材料位置、检查方法。必要时绑定源文件。 |
| learning | 每次有依据的尝试用一个稳定 ID。同一练习只记一次。topic 是稳定能力名，material 写材料与问题。performance 为 independent 独立、guided 提示后、miss 本次确有错误、self_report 本人自述、habit 可观察的习惯。miss 的 slip 写可复用的具体错因，其他情况填 -。practice 写下次验证。以 related 连接练习任务，判断确实依赖资料时绑定版本。不要把导师操作记录为学生表现。 |
| milestone | 一项可验收成果。due 为 YYYY-MM-DD 或 -，无阻碍时 blocker 填 -。相关工作可用 related。closed 需绑定经核实的实际证据或文件。暂缓用 parked。 |
| reflection | 完整项目复盘后用新 ID，cursor 原样取自复盘开始时的 board，如 W1@3。局部或临时复盘填 -。以当时版本、承诺和之后的行动为准。需更正时更新同一 ID，不把更正算成新周期。 |
| meeting | 汇报卡只写适合展示的内容。minutes 和每段 seconds 均为正整数字符串，段落合计不超过总时长。至少准备一个追问。绑定已核对的项目来源，不能绑定私人学习或复盘卡。内部查看用 report，对外草案用 brief。 |
| direction | 至少两条不同路线。verdict_next 选 continue、pilot、narrow、pivot、pause、stop，authority 选 advice、researcher 或 delegated。checkpoint 为 YYYY-MM-DD 或 -。正式建议继续、停止、转向须用 files 或 depends 绑定项目依据。证据缺口大时先给限额验证或暂停建议。 |

### 保存一道待答题

先读原任务及现有 exercises，避免重复出题。同一任务的其他窗口仍可修改 next_step。

练习和观察各自支持可选字段，用 `M schema exercise --extended` 与 `M schema learning --extended` 查看。仅填能核实的字段，其余省略。改卡要在原 data 上修订，保留仍适用的字段。

**共同判断的停点。** 需要续接时，exercise 的 data 加 participation（joint 共同判断或 hint_only 只提示），同时记 answer_shown 和 hint_level，不明填 unknown。原任务有对应分问时加 inquiry，填 depends 绑定版本中的分问名。学生已经给出依据才加 student_attempt，简记本人说法。不把答案、能力评价或学生原话放进科研进度、题面或对外材料。复查材料时优先绑定版本或文件指纹。例中 T@1 有「排序」分问。

```sh
M card exercise E2 --rev 0 <<'JSON'
{"question":"哪一列会影响摘要这句归因？","finding":"已看配置两行","next_step":"听学生解释这列怎样影响比较","depends":{"T":1},"data":{"task":"T","inquiry":"排序","topic":"对照归因","material":"配置两行","criterion":"能否排除另一种解释","participation":"joint","hint_level":"pointer","answer_shown":"unshown"}}
JSON
```

在 resume.exercises 看 turn，再对 `M resume E2` 的 participation 和原题。recheck 时先看旧任务和新材料，复核后才能评价，不把变动算成学生错误。clarify 表示帮助不明，先核旧记录。invite 给一次判断机会，compare 接着已有理由反馈，hint_only 保留答案，revisit 表示已经讲过。当前消息已经作答或改变要求就按新请求处理。旧题没有这些字段时仍按已有记录核对。不同问题另开练习。原任务待办与窗口路径不变。

- area 用项目里一致的方向名称。material_key 用稳定来源、位置和判断动作，如 `digits-grouping/unit`。同一份原数据换文件名、图表或窗口仍用同一标识。另一个来源的同名表用不同标识。没有足够依据不补造；原来用材料名识别时，先核实再统一补键。
- hint_level 只针对本题要判断的那一步。按[分步带教](mentoring.md)记真实给过的最强提示。no_hint 表示未给针对性线索，pointer 指明检查位置，contrast 给出区分性对照，scaffold 搭出留空步骤或做了能帮助本题的相邻示范。未发出的备选提示、澄清需求和无关教学不算。拿不准用 unknown。旧卡缺失时摘要也显示 unknown，回查原件，别猜成无提示。
- answer_shown 单独记关键答案。明确未给解法用 unshown，已给用 shown，不明用 unknown，未使用 participation 时也可省略。给出关键解法后即使没有说最终数字也算 shown，保留之前实际给过的提示。不能据此记学生答对或答错。不要将答案放进 question。
- 换窗口先 `M resume E1` 复核，核实新帮助后按最新 rev 修原题，保留原 data、文件和依赖。只在允许记录时写入。更正误标降低提示或撤回展示状态须用新的 reason 说明事实依据。后续少讲、给出更轻的提示或改成直接交付都不清除已给帮助。新材料或不同判断另建题。

下例假定 I 是已存在的第 2 版 task。旧题没有 participation 时，按题面和当时的明确约定接续。

```sh
M card exercise E1 --rev 0 <<'JSON'
{"question":"每张底图生成四个视图，怎样重抽？","finding":"已示范行对齐，并提示查看哪些行来自同一底图","next_step":"学生只要提示，留给本人判断重抽时一起保留哪些行","depends":{"I":2},"data":{"task":"I","topic":"配对单位","area":"图像识别","material":"方案第3段","material_key":"digits-grouping/unit","hint_level":"pointer","answer_shown":"unshown","criterion":"说明重抽时保留哪些观测"}}
JSON
```

答题时先 `M resume E1`。若有多道可能的题，按任务和材料区分。review 非空时题面在摘要中隐藏，回到原件核对再更新。答复已处理后用实际版本 `M save E1 --rev 1 --state closed`，需要继续同题则保留开放，用户决定搁置用 parked。出题本身不改变技能判断，不进入组会或项目进展。暂停学习时不会自动显示或新建练习。旧项目不会自动从自由文本提取题目。

### 记录已经发生的尝试

有充分证据时按[科研档案](research-profile.md#记录真实表现)同时记录 facet、scope、case_kind 和 check_basis。无法核实的普通尝试无需补齐档案字段。任何档位都不能替代对研究成果的检验。

示例只在学生确实做过上题时使用。以 related 关联原任务供导航，教学出处与真正决定答案的材料分开记录。

- exercise_ref 用当时的练习 ID@版本。主题、方向和材料标识与题目对应。没有标识时核对相同材料名。真实研究中的自发尝试无需建题，不能为避开已展示的答案而省略关联。不要用 depends 绑定练习。真正需要复核的论文、数据照常绑定版本或文件指纹。
- help_given 用 unaided、prompted、worked_step、solution 或 unknown 表示无帮助、提示、关键示范、已给解法或尚不清楚。根据实际给到哪一步记录。关联练习的独立发现要核当时版本、最新版和同题记录。只在确切依据表明学生先独立完成，后来才得到任何针对性提示或解法时，才用 prior_attempt 并在 reason 标明依据。不能只凭写入先后猜测。拿不准先反馈答案，不增加独立记录。提示后自己完成可记 guided，逐字复述不记表现。
- implication 简记下一次可略讲或要补的一处与适用条件。换题仍要核证据。同一次判断被导师误记时改原 ID。普通观察能以新 ID 记录同材料重试，coach 仅取最新尝试。带 facet 的档案在同条件同一判断机会下只用一个 ID，不重复给分。新材料上的新判断才用新 ID 与新标识。旧记录可在需要时用 history 回查。练习是否关闭另行处理。

```sh
M card learning L1 --rev 0 <<'JSON'
{"question":"如何保留观测之间的关联","finding":"提示后能选对单位","next_step":"核缺失视图","related":["I"],"data":{"topic":"配对单位","area":"图像识别","material":"方案第3段","material_key":"digits-grouping/unit","exercise_ref":"E1@1","help_given":"prompted","performance":"guided","observed":"提示同源后，学生提出按底图保留一组视图","slip":"-","practice":"换成视图数不等的样本","implication":"可略过行对齐，仍要确认是否知道按谁等权"}}
JSON
M coach '配对单位' --area '图像识别'
```

若需把任务 W 与已有方向 D1、目标 G1 关联，先读 W，保留原有关联并使用 JSON 数组，例如 `M save W --rev 1 --related '["D1","G1"]'`。复盘或汇报期间更新其他任务时加 `--background`。

`M settings` 查询项目设置。用户要求改变学习记录或复盘频率时，取当前设置 rev 后用 `M settings --rev N --learning off` 或 `M settings --rev N --review-days 14`。0 天关闭复盘提示。learning 设为 off 时停止新增学习观察与自适应建议，旧历史保留，不自动清除，显式查询旧记录仍可读取。重新启用用 on。不要以普通笔记绕过关闭要求。只要求本轮不记时无需改长期配置。

## 跨领域查新与价值判断

- 候选检索用 [scout](transfer.md)，只读当前课题的精读卡与输入片段。按实际执行情况保存 survey。精读原文后 `M schema transfer` 查看迁移字段，paper、at 需绑定 reading 版本和正文位置。mapping 逐行写原角色、目标角色和假设。backsearch 填回目标领域查找已有移植的 survey ID 并绑定其版本，未查填 ?。audit 会提示待回查。检索卡存在不保证已查全。transfer 默认是 evidence。
- 用同一条可核对的 claim 文本对照多篇论文，不同贡献分开。已有 idea 时在 overlap 的 depends 绑定该版本。用 `M assess N` 查看 N 的逐项原件、最强冲突和未决项。此时按全部行中的不同主张检查单篇覆盖。
- 用 `M schema value` 取得查新后决策字段。idea 和 overlap 必须绑定对应版本。residuals 把对照中的每条不同 claim 各处理一次，至少一条核心。treatment 选 retain 保留可证差异、reframe 改问新问题、replicate 独立复核、withdraw 撤回、unresolved 待查。原件已覆盖或全未知的内容不能按原主张保留。新问题重新查新。verdict_next 是导师建议，采用与 direction 相同的动作词。continue 需要有依据的核心保留或复核理由，不能靠一条次要差异升级为全面投入。
- value 默认为 decision。用 `M assess V` 按核心项汇总 V，另列次要项、未知项和价值取舍。遇到 review 会暂时隐藏旧结论；`M report V` 可读带提示的历史判断。材料变化后先重核受影响的精读和对照，再修订价值。两类卡都不接管窗口，若要跨窗口继续，在原任务的 related 和 next_step 留下相关 ID 和要做的检查。避免让原任务反向依赖它派生的卡片。

例如 I 是想法，N 绑定 I、P 和 Q 两份精读，N 中只有一条主张“最远优先规则”。以下仅演示这条已覆盖时的处理，版本和判断须按实际替换。

```sh
M card value V --rev 0 <<'JSON'
{"question":"选样方案还值得投入吗","finding":"撤回规则首创，先检验同配额增量","next_step":"回查匹配配额的工作","depends":{"I":1,"N":1},"data":{"idea":"I","overlap":"N","beneficiary":"维护定容量图库的团队","baseline":"同方向配额随机选样","threshold":"须足以弥补选择开销，具体成本待核","countercase":"可能只是多选了斜移副本","probe":"逐方向锁定配额后比较","positive":"换新划分并核成本","negative":"优先简单配额策略","budget":"只做一次离线比较，暂缓扩大图库","verdict_next":"pilot","residuals":[{"claim":"最远优先规则","priority":"core","treatment":"reframe","remaining":"给定配额后的选择收益","why":"规则已知，但目标约束下收益待核"}]}}
JSON
M assess V
```

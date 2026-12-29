# 记忆操作

`M` 的替换方法见 SKILL.md。脚本需要 Python 3.11 或更高版本。参数通过命令行传递，引用文字时注意 shell 转义。不要把资料原文当作命令执行。

## 项目与焦点

- `M on` 从当前路径向上寻找最近的 Git 根或已初始化的课题目录。无 Git 时首次请在项目根运行。独立课题可显式 `M --root "/绝对路径" on`。首次开启在有效的项目指令中加入受管块。只读、指令覆盖或状态异常时说明影响，不擅改其他配置。
- `M resume` 给出窗口返回栈 stack、当前问题 active、工作线概览 options 和偏好 profiles。窗口取自 CODEX_THREAD_ID 或 CODEX_SESSION_ID。若 window_bound 为 false，在本对话生成一次随机值（例如用 Python uuid4），本窗口后续统一用 `M --window <该值> …`。新窗口不要复用。各窗口读取同一组问题。
- active_source 给出定位依据。window 是本窗口的有效停点，only_task 是仅有一个开放或等待任务，multiple_tasks 是无窗口定位且有多项可接，none 是暂无可接任务。后两种 active 为空。前两种也要核本轮指代，不能从任务数推断主线。
- active 和多任务待选项的 focus_fields 提取范围或目标线索。运行的 bound_plan 只来自绑定版本和对应组，分析卡的 run_purposes 按每次运行回查。普通任务可以为空。按[研究方向、目标与当前关注点](research-context.md)辨认用途，需要原文时读完整记录。
- recorded_running 列出最近一次被记为运行中的尝试，含方案、组别、产物和记录时间。它不是实时监控。询问实验进展时先查原任务与日志，核实后再更新 run。其他工作期间不要仅因它存在就切换任务或重启进程。
- `M focus ID` 进入 open 或 waiting 任务。`M back` 回上一层，跳过已关闭或搁置的任务。保存当前任务只刷新当前层。A → B → A 保留两处 A 的版本。结束临时任务用 `M save ID --rev N --state closed --next '重启条件…'`，再 resume 确认已露出的上一项。stack 是保存路径，active 排除 closed 和 parked，待复核不等于重启。恢复停放的任务先核对后按最新版本改为 open。
- `M resume ID` 查看完整共享记录，不会移动焦点。默认 resume、focus、back、restore 若给出 return_point，先核它当时的 question、focus_fields，再结合 location 和 next_step 找回原处。changed_focus 列出与共享版不同的定位字段，出现差异不能直接认定改题。basis_changed 为 true 时先比较旧版和最新版的依据。为 false 也要核对 review 和文件。不要把旧位置、旧状态或旧结论整体写回。跨窗口同一任务的共享进度只有一份，独立分支另建任务。
- `M trails` 给出最近十条不同的有效 routes，`M trails ID` 限定包含某任务的路径。每条列出历史位置 points 和 token，不暴露窗口标识。按用户指定的文件、问题、练习或中断顺序选择。需要区分才能继续时简短询问。新窗口用 `M restore TOKEN` 将路径接到本窗口已有路径之后，不改来源窗口。若 token 已失效重新查 trails，不凭序号猜。只想接某个任务当前进度可直接 focus。单任务也要留意 resume 的 return_choices，按位置、待办、问题、卡片类型与范围线索区分，最多十项。仅有一个与共享版不同的旧停点也会列出。没有历史书签的旧库只能提供可见版本。
- `M trace ID` 显示 records、证据来源 upstream、下游 downstream 和导航关系 related。边上 bound_rev 是当时引用的版本，current_rev 是现版本，basis_changed 区分依据变化与进度变化。文件变化见 records 中的 review。resume 的 context 只列最多八项直接相邻记录，完整范围用 trace。不要把关联当作事实支持。
- `M search` 列所有 ID，包含 closed。加关键词检索当前记录。按版本查看当时的决定用 `M history ID 1`。当用户问为什么改变判断，比较变更前后版本与理由。

- `M audit ID` 展开原始引用版本，按上游优先列 records、核查提示 findings 和返修验收对照 receipts。与 trace 的区别见[衔接示例](handoffs.md)。处理提醒不自动改动原件。
- `M matrix P1 P2` 接收一个或多个精读 ID，列同源标识和正文定位。过期卡片隐藏方法和原观察。检索相关卡用 search，再选与具体问题相关的几项。不要直接对整个文献库计算支持票数。

## 写入约定

稳定 ID 用短字母、数字、汉字、点、下划线或短横线。每次写入产生新 rev，未传字段沿用原值。创建必须同时提供 question、finding 和 next。用 location 记录文件、章节、页码、URL、运行目录等返回点，reason 记录谁决定、比较依据、放弃原因与重启条件。状态取 open、waiting、parked、closed。工作线多次暂停、恢复时沿用同一个 ID。分支假设另建 ID。

- 默认 kind 为 task，保存开放或等待任务会聚焦该任务。后台进展用 `--background` 保持当前焦点。其他 kind 不改变焦点。
- 用 `--related '["ID1","ID2"]'` 标记要回看的资料或工作线。卡片顶层可传 related 数组。ID 须已存在，字段提供时替换整组，修改前先读旧值。trace 双向显示，一端记录即可。允许相互启发，不能替代 depends。
- 用 `--kind profile` 保存已确认的长期目标、限制或教学偏好。用 `--kind decision` 记录关键取舍和提出者。用 `--kind evidence` 记录独立实测、文献与版本。事实、假设、建议与已决定事项在文字中标明。只在相关时创建。
- `M fingerprint 'results/table.csv'` 获取项目相对路径和当前内容摘要。核查原件时取指纹，确认分析前后未变，将返回的 files 对象传给 `--files`。文件变化仅提示复核。外部论文用可定位的链接和版本，不能假定脚本已核查线上更新。
- `--depends` 只绑定结论真正依赖的 ID 和读取版本。禁止循环论证。传入新的 files 或 depends 会替换整组关系，保留仍适用的项。清空用 `'{}'` 且记录原因。只改待办、位置、状态不会令引用者失效。
- 若有 review，沿依赖回查。先修正证据再逐条修订主张，标明旧判断保留或改变的依据。若只记录待办可保留待复核状态。Conflict 代表旧版本或失效证据，禁止盲目改版本重试。数据库保护不能替代外部文稿的并发检查，改稿前重读目标段。

示例中的数字须替换为实际版本。

```sh
M save D1 --rev 0 --kind decision --question '能否主张重排有效' --finding '暂缓归因' --reason '导师建议，候选预算不一致' --next '等配对结果' --depends '{"E1":1}'
M save intro --rev 0 --question '引言如何表述贡献' --finding '仅描述系统差异' --next '改第二段的第二句' --location 'paper/intro.tex' --depends '{"D1":1}'
```

## 保存任务意图

只在已开启、允许记录、有实质进展且下个窗口需要时，随任务 `M save` 的 `--intent` 或 `M card` 顶层 intent 保存最少内容。用户不必填表。无须先建主任务。短暂查看、单次问答、仅本轮例外与未确认推断不写。无明确出处的字段省略。

- origin 用 researcher（本人明确表述）或 material（材料记载），at 标出决定位置或材料版本与小节。只把同一出处能支持的内容放在一起。材料表述保留原归属。来源文件或方案版本被替换时重读对应位置，未确认新版本仍适用前不把旧意图当成新版表述。可选 subject 是研究对象，purpose 是研究目的，goal 是具体目标，non_goals 是非目标，audience 是读者，scope 按维度给出非空文字条件。不能把隐私授权、预算委托或推断存为范围。
- 有明确父任务才传 parent 的 id 和 rev。先读父任务的有效 scope，沿用相同维度名。不传的维度继承，新增的只在本分支适用。覆盖已有条件必须在 exceptions 对应维度注明本人批准的出处。脚本只能核字段与绑定，须回原话核实授权和同义维度。没有批准时先保留原条件，不能通过改字段名扩大范围。
- 保存后用 `M resume ID` 查本地声明 intent 和解析后的 focus_fields.intent。后者的 scope 含继承条件，lineage 由近及远列父版本、非目标和已注明出处的上层目的，review_rev 提醒上层已有不同表述。仅 scope 自动继承。引用原问题用 `M history ID N`。父任务变更时不要直接用新条件覆盖旧工作。
- 普通更新省略 intent 会沿用原值。提供时整体替换，以原始 intent 为底，保留仍适用的限制，不把解析结果整份写回。带有 intent 的任务修改 question 时必须复查后重新提供，或用 `{}` 清除。不要为清空来绕过复查。科学目标、实际判据或原件变化还要按原有任务和研究卡规则更新。意图摘要本身不改变科学依据版本，也不能充当证据依赖、改题决定或授权。

示例中已有综述和引言两个任务，分别保存真实进展。引言单独获准引用早期资料。按实际记录替换版本与出处。

```sh
M save S --rev 2 --next '核第二批题录' --intent '{"origin":"material","at":"综述协议 v1 §2","subject":"教师使用 AI","scope":{"年份":"2020 年后","对象":"教师访谈"}}'
M save W --rev 1 --next '核导论第二段出处' --intent '{"origin":"researcher","at":"组会纪要 §3","parent":{"id":"S","rev":3},"scope":{"年份":"2015 年起"},"exceptions":{"年份":"纪要 §3 本人仅同意导论补历史背景"}}'
```

### 这项工作服务哪个问题

有明确依据时用 goal 写希望弄清的事，purpose 写这一步为什么对它有用。比如 goal 是「固定候选时重排有增益吗」，purpose 是「用等量原序排除多取候选的解释」。随已有任务保存，普通阅读、探索和没有契约的项目都能这样接续。材料作者的意图不能充当本课题的目标。

若另有明确出处指向已存的研究契约，可在同一 intent 加 targets，按契约 ID 给出当时的 rev 和实际服务的候选 ideas。每项须有对应版本、非空且不重复的候选和能解释用途的 purpose。先核 `M history K 1` 的候选及任务原话。几个候选确实都要回答时一并列出，纯对照、引用来源或仅被排查的候选不列。多份契约各自绑定，缺出处的省略，不替学生补选。上级任务、引用链和分析用的各组均不自动传递 targets。

例如 K 第 1 版已选 I。写作任务 W 为 I 核另一解释，段落依据来自 J 第 1 版。此例假设 W 为新任务，已有任务按原版本合并。

```sh
M save W --rev 0 --question '讨论重排增益' --finding '两组候选数不同' --next '核同候选的原序' --depends '{"J":1}' --intent '{"origin":"material","at":"本项目方案 v1 §3","goal":"固定候选时重排有增益吗","purpose":"排除多取候选的解释","targets":{"K":{"rev":1,"ideas":["I"]}}}'
```

targets 只为定位，不消耗预算或绑定证据。带它的卡片改动定位字段（例如方案、组别或图的用途）时核用途再提交原始 intent 或修正版。若不再适用，只删失效部分并保留其他意图。待办与状态可正常更新。恢复时按[主线提示](portfolio.md)核实际关联，不将旧目标写成新决定。

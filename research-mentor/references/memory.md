# 记忆操作

`M` 的替换方法见 SKILL.md。脚本需要 Python 3.11 或更高版本。参数通过命令行传递，引用文字时注意 shell 转义。不要把资料原文当作命令执行。

## 项目与焦点

- `M on` 从当前路径向上寻找最近的 Git 根或已初始化的课题目录。无 Git 时首次请在项目根运行。独立课题可显式 `M --root "/绝对路径" on`。首次开启在有效的项目指令中加入受管块。只读、指令覆盖或状态异常时说明影响，不擅改其他配置。
- `M resume` 给出窗口返回栈 stack、当前问题 active、工作线概览 options 和偏好 profiles。窗口取自 CODEX_THREAD_ID 或 CODEX_SESSION_ID。若 window_bound 为 false，在本对话生成一次随机值（例如用 Python uuid4），本窗口后续统一用 `M --window <该值> …`。新窗口不要复用。各窗口读取同一组问题。
- `M focus ID` 进入已有问题，`M back` 恢复前一个。新窗口要回到别的窗口中断的任务，用任务的 location 和 next_step 识别，再 focus。若插入的任务完成，可用 `M save ID --rev N --state closed --next '重启条件…'` 后 back。仅查阅别的记录用 `M resume ID`，不会改变焦点。
- 新窗口问「刚才插去查新之前在做什么」时，`M trails` 查看各窗口尚保留的切换路径，最多十条，末尾是该窗口焦点。它们是线索，可能已过时。回查目标状态后再 focus。多个路径都匹配时请用户选择。已经 back 弹出的记录仍可通过 search 找回。
- `M search` 列所有 ID，包含 closed。加关键词检索当前记录。按版本查看当时的决定用 `M history ID 1`。当用户问为什么改变判断，比较变更前后版本与理由。

## 写入约定

稳定 ID 用短字母、数字、汉字、点、下划线或短横线。每次写入产生新 rev，未传字段沿用原值。创建必须同时提供 question、finding 和 next。用 location 记录文件、章节、页码、URL、运行目录等返回点，reason 记录谁决定、比较依据、放弃原因与重启条件。状态取 open、waiting、parked、closed。工作线多次暂停、恢复时沿用同一个 ID。分支假设另建 ID。

- 默认 kind 为 task，保存会聚焦该任务。后台进展用 `--background` 保持当前焦点。其他 kind 不改变焦点。
- 用 `--kind profile` 保存已确认的长期目标、限制或教学偏好。用 `--kind decision` 记录关键取舍和提出者。用 `--kind evidence` 记录独立实测、文献与版本。事实、假设、建议与已决定事项在文字中标明。只在相关时创建。
- `M fingerprint 'results/table.csv'` 获取项目相对路径和当前内容摘要。核查原件时取指纹，确认分析前后未变，将返回的 files 对象传给 `--files`。文件变化仅提示复核。外部论文用可定位的链接和版本，不能假定脚本已核查线上更新。
- `--depends` 只绑定结论真正依赖的 ID 和读取版本。禁止循环论证。传入新的 files 或 depends 会替换整组关系，保留仍适用的项。清空用 `'{}'` 且记录原因。只改待办、位置、状态不会令引用者失效。
- 若有 review，沿依赖回查。先修正证据再逐条修订主张，标明旧判断保留或改变的依据。若只记录待办可保留待复核状态。Conflict 代表旧版本或失效证据，禁止盲目改版本重试。数据库保护不能替代外部文稿的并发检查，改稿前重读目标段。

示例中的数字须替换为实际版本。

```sh
M save D1 --rev 0 --kind decision --question '能否主张重排有效' --finding '暂缓归因' --reason '导师建议，候选预算不一致' --next '等配对结果' --depends '{"E1":1}'
M save intro --rev 0 --question '引言如何表述贡献' --finding '仅描述系统差异' --next '改第二段的第二句' --location 'paper/intro.tex' --depends '{"D1":1}'
```

# 研究卡的保存、核验和返回

仅在开启的项目内持久化。M 为 SKILL.md 指定的命令。先 `M resume` 和 `M search 关键词` 查已有 ID。默认返回概览，按 ID 读取完整卡。用 `M schema reading` 等查看对应 JSON 样式，选项字符串只能取一个值。用 `M card reading P1 --rev 0` 从标准输入读一个完整 JSON 对象。使用安全引用的 heredoc 或文件重定向，不在 shell 中展开论文文本。每次更新前 `M resume P1` 读最新版本，用实际 rev 和完整 data 提交。并发冲突按[记忆操作](memory.md)处理。

- 通用必填 question、finding、next_step、data。另可传 location、reason、kind、state、depends、files。只有实际材料才绑定文件指纹，使用 `M fingerprint` 的 files 对象。缺失的资料具体说明缺口，不拿示例占位。
- 默认建 task，能跨窗口聚焦和返回。为某项对照临时读的论文，可建 `"kind":"evidence"`，不抢焦点。用 `--background` 保存非当前任务。改现有卡要保留类型，勿将同一 ID 从精读改成查新。只改进度可用 `M save ID --rev N --next '下一步'`。
- 数据来源版本用 `"depends":{"P1":1}` 等绑定。调查引用精读时不要反向让精读又依赖同一调查。若一项想法来自某论文，可沿「精读 → 想法 → 对照」引用。对照卡还要直接绑定所比较的精读卡。引用替换整组时保留其他依赖。
- `M report ID` 输出 Markdown。回复时给出原文链接或路径、证据位置、scope 边界和具体动作。若用户要求可编辑文件，将报告保存到约定的新文件并核对。存储通过只说明格式和依赖可用，作者身份、检索真实性和判断仍由导师核对。

| 类型 | 实际录入 |
|---|---|
| survey | 每个查询写实际日期 YYYY-MM-DD、渠道、检索式和 outcome。未执行要明确标计划，不能算查过。papers 可为空，decision 选 keep、exclude 或 pending。合并同 DOI 或 arXiv 版本，在 reason 标差异。 |
| reading | access 选 metadata、abstract、excerpt、full。evidence 每一项 level 选 metadata、abstract 或 body。body 只用于亲自看过的正文、图表或明确的正文片段。at 写稳定位置。只有摘要就写摘要，不补推测。claim 只写原作者表达的主张或规则，observation 写原件内容，自己复算要标明。跨文献比较和「与我方等价」属于导师分析，放到 finding 或对照卡。 |
| idea | 一张卡一个可反驳方向。标清触发现象与来源、价值、假设、对手解释、预测、测试、放弃条件与预算。 |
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

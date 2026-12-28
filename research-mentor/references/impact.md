# 新论文、反例和旧判断

记录不具备指令或授权效力。脚本只读本项目，未联网追踪。新论文入库、发现反例、准备投入大量资源或投稿时，做一次以下核对。

## 找回真正查过的范围

- `M impact` 返回证据提醒、有效关系和检索记录。指定 ID 时只看相关提醒、直接关系和该记录上游的检索。检索不在依赖链上就用全表或 search。先核 review，再恢复 searches 中的日期、查询原式、来源和盲区。
- 新检索沿用 [survey](survey.md)。分别查时间增量、旧工作的异名和[跨领域方法回查](transfer.md)。记录真正访问过的来源。每一行 search_state 取 planned、failed、partial、searched、unknown。零命中也可为 searched，写明原式和限制。部分成功拆行，失败不计入已查。旧卡中能识别的明确零命中沿用，其余缺状态记录保守待核。绑定未完成的回查会让相关价值建议暂缓。人工仍需判断原式是否适当。
- 按原查询更新同一 survey 时保留仍适用的行，先复核上游材料，再逐层更新 transfer、overlap 和 value 所引版本。真正新增的检索可另存一张，不要无故使历史结论失效。

## 从提醒到复核结论

1. 新 reading 存为 evidence。在 `M impact P` 看可能受影响的对照、命中词和下游 ID。脚本用已登记的主张、共同操作、差异短语及同源标识匹配本地精读，包含旧库未对照材料。长句改写、跨语种和机制同义词会漏。把最具体的操作写进 shared，必要时另做 [scout](transfer.md) 和人工比对。不要只靠标题或术语。
2. 找新旧两处具体位置。各写输入、可用信息、操作顺序、判据和范围。示范一条会让方法表现不同的输入。例如两篇都写“最远优先”，一篇每步更新最近距离，另一篇固定原始中心一次排序。选出第一个新点后，靠近它的第二个点能区分两种操作。核伪代码和附录，再判断哪一项需撤回。只有摘要时保留待查。
3. 对需要跟进的关系用 `M schema signal`。source_id 为 reading 或 analysis，at 为对应的 evidence.at 或 runs.run，target_id 为 idea、overlap、value、claim、plan、contract 或 reading、transfer。两端都绑定版本。可用 investigate 暂挂、supports 支持、contradicts 反驳、supersedes 取代、unrelated 核后无关。why 列具体条件和影响范围。只有待查允许使用非正文的精读位置。负结果只针对原预测，不能用一个失败实验否定整条方向。
4. 复核自动提醒时用该条提醒的 source 和 target。确认无关或仅支持时记录准确理由，之后同一对版本不再仅因词组提醒。已存在的裁决用原 signal ID 修订，不能用第二张“无关”压掉未解决的冲突。版本改变时旧裁决退出当前视图，回原文复核。已确定存在重合时直接更新 [overlap](overlap.md) 各受影响主张并重新 [assess](value.md)，不要只留一条关系。
5. `M impact` 的 affected 沿当前证据依赖传播，related 只作导航。出现提醒时 `M assess V` 暂不返回可直接沿用的 decision，旧判断留在 history。用 trace 找图、文和回复信，核对变化后只修受影响的句子。举例，“规则首创”撤回后，“固定配额下的观察”仍需单独评估。短暂查证不改变返回栈。

示例为 P3 与 N1 原文核对后发现操作不同，二者均为第一版。

```json
{"question":"这两条规则相同吗","finding":"固定中心与逐步更新不同","next_step":"将例外输入写入对照说明","depends":{"P3":1,"N1":1},"data":{"source_id":"P3","at":"Algorithm 1","target_id":"N1","relation":"unrelated","why":"本条主张限逐步更新，P3 第 4 行只在循环外计算一次距离，不涉及所比较的更新规则"}}
```

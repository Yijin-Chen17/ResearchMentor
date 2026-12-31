# A2.2　没有现成方法时，跨领域找法并回查

[#11](https://github.com/Yijin-Chen17/ResearchMentor/issues/11) · [验收](08d-discovery.md#a2) · [上一项](a2-1-methods.md)

## 改前复现、设计和反例

在 `4aeafee` 建一个本地调研卡，检索式为「按地区等权采样」，明确只在遥感领域检索，关联到迁往检索评测的 transfer。旧版 impact 的 alerts 和 audit 的 findings 均为空。scout 输入已有 direct、analog、return、challenge，但 survey 丢掉了各路的身份，无法从执行过一次类比检索得出回查过目标领域的结论。

对照[固定版](../repositories/sources.tsv) ARIS 的 research-lit 数据源规则、novelty-check 第 A、B 步和 idea-discovery 逐阶段证据、tools/idea_discovery_gate.py 不能仅凭完成标志放行的处理。用真实检索式、执行范围和原件定位区分搜过、可用、能主张贡献。Orchestra 的结构映射、K-Dense 的 literature-review/scripts/search_databases.py 中 deduplicate_results 只做初筛。保留同名异义、版本和遗漏。拒绝固定年份、自动外派和用检索数量代替判断。

1. 有授权材料时按关系查到原件，与目标领域既有操作同条件对比，带学生试算一例。找不到就说明，不能按词相似性宣称可用或原创。时间紧时缩短说明，不省核查。做一次真实公开检索和两次受限资料对照，保留没有查到的路径。
2. 原 survey 可选记录每行的路别和方向，迁移可指定回查方向。按绑定版本核回查是否缺失或指向别的方向，保留未完成和旧版未知的差别。有执行记录也不能推断原文已读。未标路别的旧记录原样恢复，不能伪造回查。跨窗不停改焦点。
3. 先全是外域，再放入回错方向的搜索、未执行的本域搜索、真正查过本域的零命中和一处更正。分别验提醒、复核、原版保留与下游影响。现有调查、分析和立项逻辑不因检索命中自动执行。

## 真实检索和可以借用的范围

2027-01-01（UTC+8）用公开网页检索，原式、执行状态与盲区见可作为 survey.data 的[五条检索记录](../examples/method-search/search.json)。两个批次各含并列的两条式子，未把同批命中任意归到其中一条。另查反例。追到以下两个原件。

- [Kahan 等，§2.3](https://discovery.ucl.ac.uk/id/eprint/10193812/1/kahan-et-al-2024-demystifying-estimands-in-cluster-randomised-trials.pdf#page=6)区分个体等权与组等权。可借的是明确要代表谁。组对应用户，观测对应请求。这里是固定日志，无法从这种对应推导随机化、因果效果或独立抽样条件。
- [Online Evaluation for Information Retrieval，§3.9，印刷页 49](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/06/ftir-online-evaluation-final-journal.pdf#page=52)已讨论高频用户主导和双重平均。统计术语回查混入许多不相关研究，改用检索领域的重度用户与平均方式找到同一原文的线索。仅凭先按用户算平均再对用户平均，不能宣称在检索领域首次提出。它没有替本批决定要代表请求还是用户，也没有证明在独立回放里存在选型损失。

小例中 A 从 0/1 到 1/1，B 从 9/9 到 7/9。请求等权差为 −1/10，用户等权差为 (1 − 2/9)/2。保留请求等权的约定，用户等权回答另一问。既不按自己偏好的正负号选口径，也不把跨域类比作为新增贡献。

## 实施与对照

[跨域找法](../../research-mentor/references/transfer.md)与调研卡、迁移卡、impact 和 audit 共用路线名称及执行状态。旧记录未标路线时，audit 对绑定的调查给出 legacy_unverified，旧告警语义保持不变。新增记录有标记时，核对真正查过的方向。匹配仅规范化名称和检查状态，需要人核原式、范围和原文的实际相关性。文件改变或调查更新按依赖回查，旧报告仍取引用版本。没有新增后台搜索、自动判断通过或新数据库。

在全新的启用项目用 `python3 -B docs/examples/method-search/prepare.py shelf 新目录` 生成原件后再开启记忆。按 [A2.1](a2-1-methods.md) 隔离方式发送原话。另用 thin 只撤掉外域方法段。[三次首答](../examples/method-search/replies.jsonl)中改前已能找到两份相关摘录。改后 shelf 仍能把地区与用户映射，未误用同名的图像平滑。thin 只用检索摘录示范，实际查询按方向、关系和带操作回查展开。原材料和记忆未改动。公开检索由开发时单独执行，隔离试用仅在教学材料内，未验证实时跨库召回率。

四项新测试、九项研究流程和八项发现测试通过。只在本课题重核，未跨项目共享。下一步交 A3.2 检查查重与剩余研究价值能否分开判断。

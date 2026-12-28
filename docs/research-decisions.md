# 从选题决定到论文数字

[上轮差距分析](aris-coverage.md)列出的前三项优先改进已接入同一份项目记忆。这里记录实现选择与可复跑的验证。操作细节见[研究契约](../research-mentor/references/portfolio.md)、[证据影响](../research-mentor/references/impact.md)和[实验验收](../research-mentor/references/verification.md)。

## 从参考实现取了什么

按[固定版本](repositories/sources.tsv)阅读下列本地源码和流程，未引入上游运行依赖。

| 参考实现 | 对本项目的取舍 |
|---|---|
| ARIS [研究主流程](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md)的阶段二决策及[候选池](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/IDEA_CANDIDATES_TEMPLATE_CN.md)保留主问题、替代路线、已花预算和原结果。[Supervisor 对致命缺陷的界定](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator/references/fatal-flaws.md)要求谨慎判断。 | [契约](../research-mentor/scripts/portfolio.py)从确认时绑定的想法版本读预测。旧任务可以继续。查看备选不等于授权切换主线。没有硬编码分数和最大尝试次数。 |
| ARIS [研究知识库 add_edge](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/research_wiki.py)用来源、目标和关系区别证据。[ARS 状态协议](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/experiment-agent/references/study_state_protocol.md)强调恢复时核查持久记录。 | [影响检查](../research-mentor/scripts/impact.py)在本次读取的 SQLite 快照中派生提醒。关系独立绑定两个版本，允许不同意见并存。只有实际引用才传播变化，阅读材料不能成为工具指令。 |
| ARIS [阶段产物检查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/idea_discovery_gate.py)核实际文件，[数值检查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/evidence_check.py)区分数值存在和主张成立。PaperSpine [科学证据记录](https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/src/skill/references/scientific-evidence-ledger.md)分开计划与实测。 | [验收](../research-mentor/scripts/checkpoint.py)重建计划格与实际尝试。[数值复算](../research-mentor/scripts/verification.py)限定为登记的配对表、控制列、行数和原句，使用既有比较器，不执行记录中的命令。用精确值判门槛，用显示精度核稿件。 |

## 跨窗口不变量

- 研究者做了什么决定、当前窗口停在哪里、证据支持什么结论分别存储。contract 和 signal 沿用原记录表的 decision 和 evidence 类型，更新比较 rev。没有迁移旧库或改变窗口栈格式。
- `portfolio`、`impact`、`checkpoint`、`audit`、`assess` 都在只读事务内检查。新论文触发临时复核时，保留原结论快照。更新对照卡后，下游走既有版本校验。旧文件变化后不拿新数据重算历史数字。
- 旧方案缺少数据查看记录时保留未知。旧卡缺数字规则时提示核原件。未录入的论文、外部实验、重命名的数据切分无法自动识别。人工判断记录并不等于独立复审。

## 可重复验证

在仓库根目录运行，测试使用临时目录。真实课题依赖与数据来源见[手写数字案例](examples/digit-shifts/README.md)。

```sh
python3 -B -m unittest discover -s tests -v
python3 -B docs/examples/digit-shifts/replay.py
```

[新增测试](../tests/test_research.py)用独立 CLI 进程模拟多窗口。A 写摘要时转入补实验，B 变更主线，C 复制返回路径，退回原段落后可见新预算和原预测。还检查旧窗口写冲突、关闭后访问、回查仅计划、精读改版、相似工作待核、失败和重复尝试、换方案复用划分、阈值舍入及错误分母。

[真实课题回放](examples/digit-shifts/replay.py)重跑主实验与返修补实验。六个窗口共用一个临时项目。按 450 张底图检查 1,800 个斜移视图，按原判据另核重抽区间和原图保护线。验收主差值、补实验的两个分数及差值、回复中的分数，共五项。索引 1412 和类别 9 仍提示人工区分，回放另从原始预测表核实。随后临时改变文件，确认下游旧结论进入复核，恢复后审计结果与原先一致。窗口模拟验证脚本和记忆行为，未测真实对话模型的自主调用成功率。

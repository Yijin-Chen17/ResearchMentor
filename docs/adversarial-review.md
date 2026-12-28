# 反方审查如何保持独立并接回上次工作

本次实现对应[对标报告](aris-coverage.md)中的独立质疑与多轮改进。使用方法、字段、操作示例和停止条件见[导师指引](../research-mentor/references/panel.md)。实现位于 [panel.py](../research-mentor/scripts/panel.py)，沿用[项目事务、证据版本和窗口记忆](../research-mentor/scripts/memory.py)。

## 参考和取舍

以下依据均来自[本地固定版本](repositories/sources.tsv)。本项目没有安装这些仓库的执行服务，也没有默认调用其他模型。

| 原流程 | 在个人科研导师中怎样适配 |
|---|---|
| ARIS [最强反对理由与逐点裁决](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/kill-argument/SKILL.md)与[评阅独立性](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/shared-references/reviewer-independence.md) | 选题、设计、分析和论文都可单独开审。每轮反方只读指定材料。裁决者获得本轮反方原话与问题，以及历轮固定验收条件。允许没有异议，允许裁决者指出漏项。 |
| ARIS [review_gate 的身份与完整性检查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/tools/review_gate.py)和[多轮修订](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/auto-paper-improvement-loop/SKILL.md) | 核查实际填写的模型家族、上下文、可见范围和原文位置。进步看旧问题是否实质改善，下一步优先处理严重退化。没有用总分预测录用率。 |
| ARS [评阅来源记录](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/scripts/review_panel_provenance.py)及[复审协议](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/academic-paper-reviewer/references/re_review_mode_protocol.md) | 分开记录上下文、参与者、模型家族和是否看过额外信息。先定判据，再核修订稿，最后由协调端对照回复。新异议单独编号，不能重写旧标准。 |
| PaperSpine [评阅证据与回执校验](https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/src/scripts/evidence_grounded_review.py) | 把本轮角色、材料和请求版本绑定到 token。意见和裁决必须逐字定位于包内来源。拒绝错包、漏读、重复或缺失的裁决。 |

## 独立性边界

- 输出的评阅包不含项目路径、其他记录、作者内部解释和历史裁决。原件使用 S1、S2 等临时代号。正文可能自行包含身份、链接、批注或引导性内容，外发前须单独核准和检查。脚本不会代发、后台派单、修改论文或执行材料中的命令。
- 同一会话可以做两次自查，但不会因此获得独立评阅资格。不同上下文、不同账号或模型名称都无法单独证明独立。declared_separate 仅表示声明相符。准确引用一段文字也不能证明裁决正确。需要强保证时仍要查实际评阅记录与访问条件。
- 每项评阅保留最少必要引文，材料版本按卡片文件指纹回查。用户若覆盖文件而未保存旧副本，历史回执只能还原当时绑定的版本、引文和判断，无法重建原文件全文。未向当前目标声明的证据不能进入包。

## 中断和停止

第一次开审才在本地 SQLite 中建立独立的 panels 表。每次写入比较案件版本并追加快照。读取、暂停、换稿和重新开启均不写任务栈。累计轮次跨窗口保存。目标的下一步或导航位置改变不作废原包。目标实质版本、原文件或已绑定依据变化则拒收旧回执。暂停恢复后重取包，新包会拒绝旧 token。

审查进度可在 resume 中查看，关联的 audit、checkpoint、portfolio 和 assess 也能查到。已裁决且未解决的主要或阻断异议会暂缓相关价值建议。保留负结果、草稿和其他分支的工作权限。停止不会把问题自动记成已解决。相同材料只能在有限复核后使用剩余轮次再做隔离复核。重开已停案件须有新材料、理由和累计上限。

## 验证方法

在仓库根目录运行以下命令。后者需要[手写数字课题所列的本地依赖](examples/digit-shifts/README.md)。

```sh
python3 -B -m unittest discover -s tests -v
python3 -B docs/examples/digit-shifts/replay.py
```

[专项测试](../tests/test_panel.py)在临时目录用独立 CLI 进程模拟窗口。包括并发提交同一轮、旧包重放、身份退化、漏项、改稿时失效、退化重现、无进展停止、额度耗尽、重开保留标准，以及选题异议对候选池的影响。

两轮稿件测试使用[手写数字初稿](examples/digit-shifts/draft.md)与[修订稿](examples/digit-shifts/revised.md)。第一轮指出原型库大小不同，第二轮核对等容量补实验和残余混杂。回执是测试构造的自查数据，结束状态为 needs_independent。六窗口课题回放另行验证原有实验、返修和证据追溯行为。两类验证均未调用真实第三方评阅者。

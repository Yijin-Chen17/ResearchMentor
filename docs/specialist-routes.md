# 三条专项科研路线怎样接回同一个课题

学生问「综述里两篇论文的榜首不一样，能判断哪种模型更好吗？」先对照两篇原件的样本、预算和指标。若只差权重，先推导两种计分何时一致，再用相同样本重算。最后回到综述，按评测口径分组，写明还有哪些证据缺失。

## 从参考实现到本项目

- ARIS 的[公式推导](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/formula-derivation/SKILL.md)区分对象、恒等关系、条件、近似和解释。[证明撰写](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/proof-writer/SKILL.md)先核命题可行性，[检查器](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/proof-checker/SKILL.md)沿依赖检查量词和缺口。这里将假设和中间步骤拆成稳定 ID，检查根结论依赖的子图，显式区分缺口和反例。[证明编排](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/proof-orchestrator/SKILL.md)与[形式化](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/lean-formalize/SKILL.md)启发了中断点和末句核对。项目沿用已有版本记录和反方审查，不要求安装证明器。[带教示例](../research-mentor/references/theory.md)
- ARIS [实验审计](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-audit/SKILL.md)强调输入来源和代理信号。Supervisor 的[评测设计](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/benchmark-paper-template/references/benchmark-design.md)、[构建流程](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/benchmark-paper-template/references/construction-pipeline.md)和[实验安排](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/benchmark-paper-template/references/experiments.md)进一步覆盖构念、抽样和基线。这里选取能用本地数据复核的部分，按独立实体核配额，用清单定义完整分母，在同一批预测上复算两种权重。[基准教程](../research-mentor/references/benchmark.md)使用合成小样，不能据此判断模型优劣。数据来源说明也不能代替授权核查。实际发布另核[数据集说明书](https://arxiv.org/abs/1803.09010)涉及的采集、用途和维护问题。
- ARIS [文献检索](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-lit/SKILL.md)提供多来源查找的思路。ARS 的[合并投票脚本](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/sr-screener/scripts/merge_decisions.py)、[裁决规则](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/sr-screener/references/decision_rules.md)及[质控](https://github.com/Imbad0202/academic-research-skills-codex/blob/f869e0a416b238f6a91a78d2f8f6c4136ebccc57/skills/academic-research-suite/ars/sr-screener/references/quality_control.md)帮助划分题摘与全文阶段。这里复用本地调查和精读，把批次作为后台证据，分别统计原票一致数、未取回、排除原因及独立研究。按 [PRISMA 2020](https://www.prisma-statement.org/prisma-2020-flow-diagram)对账时还要回查原始导出和登记前移除数。[综述教程](../research-mentor/references/systematic.md)说明如何决定哪些结果可合并。程序不认证筛选独立性，也不自动拟合荟萃分析模型。

## 重复切换时如何验证

用临时目录和多个独立命令进程测试，下表的 ID 只属于[测试用例](../tests/test_routes.py)。M 为 [Skill 入口](../research-mentor/SKILL.md)中的命令简写。

| 操作 | 应当观察到的结果 |
|---|---|
| 两个窗口分别把 B1 和 B2 筛选批次绑定到 SR 协议 | 批次不抢焦点。6 条登记合为 5 条，4 篇寻求全文，1 篇未取回，纳入 2 篇报告、1 项研究。 |
| 综合 Z 绑定 SR、B1、B2，T 引用 Z，B 引用 T，再回 T | 查看 `M route T` 定位 L，`M route B` 仍可看到上游缺口。只读查看不改变栈。 |
| 新窗口用 `M trails T` 查路径，`M restore TOKEN` 复制 SR → Z → T → B → T，再两次 `M back` | 依次回到 B 的样本争议和 T 的原引理位置，原窗口保留完整路径。 |
| 另一窗口更新 B2 的获取记录，或改了纳入的精读 | 需要复核的批次、综合、推导和基准随各自依赖变化。用 `M trace` 追当前后果，`M audit` 核旧稿引用，`M history` 看当时理由。 |
| 独立检查教学基准，删除预测、重复 ID 或让同一实体跨集合 | 不产生看似完整的排名。恢复原文件后，A 逐样本领先，B 各层等权领先。 |

切换路径是人的工作次序，依赖是判断的依据。若 B 只是启发 T，使用 related。只有结论确实依赖清单时才引用 B 的具体版本。避免把互相启发的两条路线写成证据循环。

## 开发者复验

```sh
PYTHONPATH=tests python3 -B -m unittest test_routes -v
python3 -B -m unittest discover -s tests -v
python3 -B docs/examples/digit-shifts/replay.py
```

前两项使用一次性项目，教学清单和预测直接取自 Skill 的 assets。第三项回放既有课题，检查专项扩展是否破坏原有多窗口实验与返修。以上验证覆盖脚本和保存协议。实际授课时仍需核用户原件、评价推导和研究设计，并按学生反馈调节提示。

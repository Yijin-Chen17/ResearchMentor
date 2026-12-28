# ResearchMentor 的 GitHub 仓库调研

2026-12-28 · 第一轮

如果只读三份材料，先看 [Supervisor-Skills 的选题评估](https://github.com/HKUSTDial/Supervisor-Skills/blob/main/skills/idea-evaluator/SKILL.md)、[ARS-Codex 的引导式提问](https://github.com/Imbad0202/academic-research-skills-codex/blob/main/skills/academic-research-suite/ars/deep-research/references/socratic_mode_protocol.md) 和 [Ducktor 的阶段复盘](https://github.com/HKUSTDial/Ducktor/blob/main/skills/duck-learn/SKILL.md)。它们分别展示了导师怎么做判断、怎样让学生自己想清楚问题、下次讨论如何接着上次的决策往下走。

## 高星候选

用 GitHub 仓库搜索和网页检索交叉查找，关键词包括「科研」「科研导师」、research skills、research advice、academic research、AI scientist。主表选取超过 1,000 星且能直接帮助科研判断或训练的项目，按用途排列。星数取自当天 GitHub API，仅反映关注度。核对范围是公开文档、目录和部分技能正文，未安装或实测。

| 仓库 | Stars | 适合回答的科研问题 | 借鉴方式与局限 |
| --- | ---: | --- | --- |
| [HKUSTDial/Supervisor-Skills](https://github.com/HKUSTDial/Supervisor-Skills) | 15,611 | 我这个想法值得花几个月吗？ | [选题评估](https://github.com/HKUSTDial/Supervisor-Skills/blob/main/skills/idea-evaluator/SKILL.md)先查致命缺陷，再考虑课题成熟度、能力匹配和可行性。评估时保留具体理由，避免用总分掩盖关键风险。 |
| [Imbad0202/academic-research-skills-codex](https://github.com/Imbad0202/academic-research-skills-codex) | 16,195 | 我只有一个大方向，怎么缩成能回答的问题？ | [选题对话协议](https://github.com/Imbad0202/academic-research-skills-codex/blob/main/skills/academic-research-suite/ars/deep-research/references/socratic_mode_protocol.md)让研究者自己形成问题。纯提问模式会限制直接建议，适合探索阶段。 |
| [pengsida/learning_research](https://github.com/pengsida/learning_research) | 16,471 | 这周实验失败了，组会上该讲什么？ | [科研能力训练](https://github.com/pengsida/learning_research/blob/master/getting_advanced_in_research.md)串联读论文、实验记录、失败分析和每周汇报。部分经验来自图形视觉实验室，细节在外链。 |
| [NJUAgent/Research-Starter-Kit](https://github.com/NJUAgent/Research-Starter-Kit) | 11,273 | 第一次做科研，从哪一步开始？ | 适合作为新手学习顺序的参考，涵盖找论文、读论文、提出想法和投稿。正文多在飞书，仓库主要提供目录。 |
| [wanshuiyin/ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) | 21,393 | 最接近的工作已经做到了哪一步？ | [查新流程](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/novelty-check/SKILL.md)逐条对照贡献与已有工作，标出未核实的文献。完整的跨模型检查依赖额外工具。 |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | 61,948 | 这些证据足以支持我的解释吗？ | [科学批判性思维](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-critical-thinking/SKILL.md)检查偏差、混杂和统计解释。具体证据分级标准需匹配研究类型。 |
| [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) | 15,493 | 现有思路走不通，还能怎么想？ | [研究构思](https://github.com/Orchestra-Research/AI-Research-SKILLs/blob/main/21-research-ideation/brainstorming-research-ideas/SKILL.md)从矛盾、失败案例和适用边界生成候选方向，再筛选。技术部分偏机器学习。 |
| [WUBING2023/PaperSpine](https://github.com/WUBING2023/PaperSpine) | 6,705 | 稿子里的数字和结论能查回原始结果吗？ | 借鉴图表、代码、数据来源和论文之间的对应关系，适合写作前检查证据。 |
| [shaily99/advice](https://github.com/shaily99/advice) | 2,618 | 别的研究者怎么选项目、安排读博期间的研究？ | 收集了研究者的文章和讲座。用作寻找一手经验的索引，引用前回到原文核对适用范围。 |

另有两个相关项目需要单独看。

- [HKUSTDial/Ducktor](https://github.com/HKUSTDial/Ducktor) 只有 270 星，仍在早期预览，但与目标体验最接近。它是 Supervisor-Skills 团队面向 Codex 和 Claude Code 的配套插件。关键取舍先征询，事后可以[追问依据](https://github.com/HKUSTDial/Ducktor/blob/main/skills/duck-why/SKILL.md)，再结合项目决策、报告和 Git 改动[复盘](https://github.com/HKUSTDial/Ducktor/blob/main/skills/duck-learn/SKILL.md)。值得优先试用，确定它在真实课题上还缺什么。
- [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) 有 61,994 星，是面向 Claude Code 的同系列项目。上表单列 Codex 版的独立星数。可参考原项目中由研究者决定问题、方法及结论的分工。

## 建议用一个真实课题检验导师能力

以机器学习项目为例，学生说「新方法比基线高了 0.7 个百分点，能开始写论文了吗？」

1. **给初步判断。** 可以先写实验记录，暂缓把提升归因于新方法。单次差值无法区分方法效果、随机波动和训练预算差异。
2. **只追问影响决策的信息。** 两边的数据划分、调参预算是否一致？有配对的多次运行结果吗？如果日志已经提供答案，直接引用对应记录。
3. **安排下一步。** 先核验已有配置。若训练预算不同，优先补同预算基线。若预算一致，再根据已有结果的波动和资源安排配对复跑。
4. **说明什么会改变判断。** 同预算后差异消失，优先调查预算的影响。差异稳定存在，再通过消融检验提出的机制。即便提升稳定，也不能单凭它认定机制成立。
5. **留下复盘依据。** 记录当前判断、证据位置、尚未解决的问题和下次要看的结果。下次根据新证据更新结论，并解释变化原因。

这是给 ResearchMentor 的设计建议。试用时让不同工具处理同一份实验记录，比较它们能否找到最关键的不确定性、给出成本合理的验证步骤，并在证据变化后修正判断。

## 复用边界

[Supervisor-Skills](https://github.com/HKUSTDial/Supervisor-Skills/blob/main/LICENSE) 标明 CC BY-NC-SA 4.0。[Ducktor](https://github.com/HKUSTDial/Ducktor/blob/main/LICENSE) 按目录区分许可，技能文本与代码适用不同条款。[ARS-Codex](https://github.com/Imbad0202/academic-research-skills-codex/blob/main/LICENSE) 标明 CC BY-NC 4.0。两份中文科研经验仓库在本次查询中未显示明确的仓库级许可证。建议保留出处，根据自己的科研案例编写规则，若要直接改编或分发内容，逐项核对原许可。

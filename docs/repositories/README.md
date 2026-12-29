# ResearchMentor 本地参考库

收录 14 个公开仓库，按 GitHub 的「作者/仓库」路径存放。每个目录是独立的 Git 浅克隆，保留下载时默认分支的工作文件、最近一次提交和远端地址。具体版本见 [sources.tsv](sources.tsv)，使用计划见[自建科研方法](../architecture/06-methods.md)和[开发路线图](../architecture/08-roadmap.md)。

**仅供开发调研。** 开发某个小功能时，核读相关原件，比较判断依据，讨论后在 ResearchMentor 内实现。运行导师无需安装或调用这些 Skill，也无需保留此目录。

## 按问题找原文

| 想解决什么 | 先看 | 再看 |
|---|---|---|
| 怎么从模糊兴趣走到能研究的问题？ | [从入门到独立课题](pengsida/learning_research/getting_started_in_research.md) | [ARS 选题对话](Imbad0202/academic-research-skills-codex/skills/academic-research-suite/ars/deep-research/references/socratic_mode_protocol.md) |
| 怎么搜得准，怎样知道漏了什么？ | [构造检索式](HKUSTDial/Supervisor-Skills/skills/deep-research/references/search-strategy.md) | [覆盖与核验](HKUSTDial/Supervisor-Skills/skills/deep-research/SKILL.md) |
| 一篇论文到底该读出什么？ | [精读卡](Yuan1z0825/nature-skills/skills/nature-paper-card/SKILL.md) | [评估证据质量](K-Dense-AI/scientific-agent-skills/skills/scientific-critical-thinking/SKILL.md) |
| 想不到方向，怎样从失败案例找问题？ | [研究构思方法](Orchestra-Research/AI-Research-SKILLs/21-research-ideation/brainstorming-research-ideas/SKILL.md) | [竞争解释与可检验预测](K-Dense-AI/scientific-agent-skills/skills/hypothesis-generation/SKILL.md) |
| 有人做过了吗，值得投入吗？ | [按主张查新](wanshuiyin/Auto-claude-code-research-in-sleep/skills/novelty-check/SKILL.md) | [致命缺陷与能力匹配](HKUSTDial/Supervisor-Skills/skills/idea-evaluator/SKILL.md) |
| 实验先跑哪组，对照怎么选？ | [实验设计与顺序](wanshuiyin/Auto-claude-code-research-in-sleep/skills/experiment-plan/SKILL.md) | [可复现性](Imbad0202/academic-research-skills-codex/skills/academic-research-suite/ars/experiment-agent/references/reproducibility_protocol.md) |
| 实验失败或有小幅提升，如何解释？ | [结果分析](wanshuiyin/Auto-claude-code-research-in-sleep/skills/analyze-results/SKILL.md) | [结果能否支持主张](wanshuiyin/Auto-claude-code-research-in-sleep/skills/result-to-claim/SKILL.md) |
| 论文怎么组织，哪句话说得太满？ | [论文写作](HKUSTDial/Supervisor-Skills/skills/paper-writer/SKILL.md) | [证据与数字追溯](WUBING2023/PaperSpine/dist/codex/skills/paper-spine/references/scientific-evidence-ledger.md) |
| 图怎么检查，审稿人可能追问什么？ | [科研绘图](Yuan1z0825/nature-skills/skills/nature-figure/SKILL.md) | [反方审稿](Imbad0202/academic-research-skills/academic-paper-reviewer/agents/devils_advocate_reviewer_agent.md) · [返修回复](Yuan1z0825/nature-skills/skills/nature-response/SKILL.md) |
| 组会该讲什么，怎么复盘？ | [科研能力训练](pengsida/learning_research/getting_advanced_in_research.md) | [阶段复盘](HKUSTDial/Ducktor/skills/duck-learn/SKILL.md) |
| 怎样让导师在新会话接上进度？ | [Ducktor 开关逻辑](HKUSTDial/Ducktor/bin/duck.js) · [启动事件](HKUSTDial/Ducktor/hooks/claude-codex-hooks.json) | [ARS 研究状态协议](Imbad0202/academic-research-skills-codex/skills/academic-research-suite/ars/experiment-agent/references/study_state_protocol.md) |

## 仓库目录

仓库名打开本地说明。许可列指向上游文件，具体素材和子目录可能另有声明。

| 仓库 | 主要用途 | 许可 |
|---|---|---|
| [Ducktor](HKUSTDial/Ducktor/README.md) | 个人导师的交互与项目记录 | [按目录区分](HKUSTDial/Ducktor/LICENSES/README.md) |
| [Supervisor-Skills](HKUSTDial/Supervisor-Skills/README.md) | 评估想法、调研与写作判断 | [CC BY-NC-SA 4.0](HKUSTDial/Supervisor-Skills/LICENSE) |
| [ARS-Codex](Imbad0202/academic-research-skills-codex/README_ZH-CN.md) | Codex 工作流、提问与研究状态 | [CC BY-NC 4.0](Imbad0202/academic-research-skills-codex/LICENSE) |
| [learning_research](pengsida/learning_research/README.md) | 科研能力与组会训练 | 未见根目录许可证 |
| [Research-Starter-Kit](NJUAgent/Research-Starter-Kit/README.md) | 新手学习顺序与手册索引 | 未见根目录许可证 |
| [ARIS](wanshuiyin/Auto-claude-code-research-in-sleep/README_CN.md) | 查新、实验与论证检查 | [MIT](wanshuiyin/Auto-claude-code-research-in-sleep/LICENSE) |
| [Scientific Agent Skills](K-Dense-AI/scientific-agent-skills/README.md) | 科学推理、假设与统计 | [MIT](K-Dense-AI/scientific-agent-skills/LICENSE.md) |
| [AI-Research-SKILLs](Orchestra-Research/AI-Research-SKILLs/README.md) | 研究构思与机器学习实践 | [MIT](Orchestra-Research/AI-Research-SKILLs/LICENSE) |
| [PaperSpine](WUBING2023/PaperSpine/README.zh-CN.md) | 结果、图表和论文主张的对应关系 | [MIT](WUBING2023/PaperSpine/LICENSE) |
| [advice](shaily99/advice/README.md) | 研究经验与讲座索引，优先看 Research 章节 | [MIT](shaily99/advice/LICENSE) |
| [ARS](Imbad0202/academic-research-skills/README.zh-CN.md) | 对照原版学术工作流和审稿方法 | [CC BY-NC 4.0](Imbad0202/academic-research-skills/LICENSE) |
| [nature-skills](Yuan1z0825/nature-skills/README.md) | 补充精读、绘图和返修细节 | [Apache 2.0](Yuan1z0825/nature-skills/LICENSE) |
| [teach](mattpocock/skills/skills/productivity/teach/SKILL.md) | [学习观察的取舍与更正](mattpocock/skills/skills/productivity/teach/LEARNING-RECORD-FORMAT.md)、目标与资料的用途 | [MIT](mattpocock/skills/LICENSE) |
| [awesome-copilot](github/awesome-copilot/README.md) | [mentoring-juniors](github/awesome-copilot/skills/mentoring-juniors/SKILL.md) 的递进提示、最小复现和 AI 产物核验 | [MIT](github/awesome-copilot/LICENSE) |

## 使用和维护

- 本地可直接阅读仓库里的文件。飞书、Notion、讲座和论文等外部链接没有镜像。检索资料时用 `rg --no-ignore -g '*.md' -g '!**/.git/**' '关键词' docs/repositories`，以免被父项目的忽略规则过滤。
- 资料只作参考。没有安装其中的插件或执行仓库脚本。整理方法时保留来源、版本与适用条件，直接引用或改编前核对相应许可。[Ducktor 已内含同一版 Supervisor-Skills](HKUSTDial/Ducktor/library/upstream.lock.json)，ARS 两个版本也有大量共用内容。
- [忽略规则](.gitignore)将上游工作目录留在本机。换机器后仅克隆 ResearchMentor 不会附带这些目录。可按清单的 origin 和 commit 重新获取对应版本。例如在此目录用支持 `--revision` 的 Git 运行以下命令恢复 **缺失** 的 Ducktor 目录。

```sh
git clone --depth 1 --revision=79b0716c4a2fd59aeb53ce456cb75b7373801579 https://github.com/HKUSTDial/Ducktor.git HKUSTDial/Ducktor
```

- 更新已有仓库前先检查本地改动，比较新旧版本的相关方法和许可。更换参考版本时同步更新清单并复核上面的原文路径。

# 模板和实现来源

[决定与变更回查](references/decisions.md)采用并调整了 ARIS 的[研究契约](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/RESEARCH_CONTRACT_TEMPLATE.md#L7-L51)和[研究流程恢复记录](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-pipeline/SKILL.md#L302-L311)中的取舍与边界字段。

[还原实际工作与尝试](references/work-attempts.md)复用并调整了 ARIS 的[运行跟踪表](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L186-L198)和[实验日志模板](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/EXPERIMENT_LOG_TEMPLATE.md#L3-L43)中的字段。

[接手盘点脚本](scripts/intake.py)改编自 PaperSpine 的 [material_inventory.py](https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/scripts/material_inventory.py#L12-L98)，沿用文件类型和用途提示，改为显式范围内只读分页。

[共同判断](references/mentoring.md)与[练习接续](references/cards.md#保存一道待答题)参考并调整了 GitHub 的 [mentoring-juniors](https://github.com/github/awesome-copilot/blob/ea868734db309b254d2aad21a2e6bc04b71f2304/skills/mentoring-juniors/SKILL.md) 提示方法和 Matt Pocock 的 [teach 学习记录](https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/teach/LEARNING-RECORD-FORMAT.md)。

[研究路线与边界](references/research-routes.md)选用并改写了下列 MIT 模板中的主张映射表、证据分类和边界检查项。

- [ARIS 的实验计划模板](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/EXPERIMENT_PLAN_TEMPLATE_CN.md#L8-L13)和[实验计划](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/experiment-plan/SKILL.md#L51-L60)
- [PaperSpine 的贡献与证据模板](https://github.com/WUBING2023/PaperSpine/blob/fc38fab29c0f744c601fa41a07bd665c8ca8b4be/dist/codex/skills/paper-spine/references/contribution.md#L26-L62)

[原问题与事前判据](references/original-criteria.md)复用并改写 ARIS 的[实验块字段](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/templates/EXPERIMENT_PLAN_TEMPLATE_CN.md#L15-L42)、[原问题检查](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/d2d74840ad3f5937f4c7b0a16492a1438b5d6a49/skills/research-refine/SKILL.md#L137-L149)与 K-Dense 的[事前计划和变更核对项](https://github.com/K-Dense-AI/scientific-agent-skills/blob/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/hypothesis-generation/references/preregistration_and_open_science.md#L75-L130)。

MIT License

Copyright (c) 2026 wanshuiyin
Copyright (c) 2026 PaperSpine contributors
Copyright (c) 2025 K-Dense Inc.
Copyright GitHub, Inc.
Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

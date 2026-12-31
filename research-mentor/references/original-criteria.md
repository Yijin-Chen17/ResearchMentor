# 这次工作原本要检验什么

在接回实验、讨论改题或改指标、解释新发现、核稿件和返修承诺时使用。先查本轮点名的研究问题。只问某个操作或概念时直接答。没有允许查看的历史也能用眼前材料，不要求先选 Idea、立项或填表。

## 先找原件，再看结果

1. **定位原目标。** 从[当前关注点](research-context.md)回到本项目原话和当时的范围。拿掉方法名，找出想解决的困难、为什么重要、预期贡献、明确不做的事和不能牺牲的条件。多个问题分别核对。眼前在画速度图，不代表效率已经成为主问题。
2. **还原逻辑。** 从哪条观察产生了哪种解释？如果解释成立，在哪种条件下应看到什么？同一现象还有哪种解释，在哪个对照下二者会给出不同预期？只恢复当时确实提出的部分。可以当场示范如何补全推理，但要标出这是今天提出的判断。
3. **核对当时的约定。** 每个实验块依次看「验证的主张 → 数据集、划分和任务 → 对比系统 → 主次指标 → 实验设置 → 成功标准 → 失败解读」。区分原定对照、现在更有说服力的对照和实际跑过的组。核版本、预算、分母、尺度、阈值方向、等号、波动和保护条件。达到预算只解释为何停下。未达收益、条件不足、反驳机制是三种不同情况。一次阴性复现也可能回答原问题。
4. **查先后。** 按每项判据对应的数据、批次或命题核实。先看带日期的方案、组会决定、当时的版本与首次查看记录。再看学生回忆，说明与原件的差别。记录时间、上传时间、版号、文件名或今天口述的日期都不能单独证明先后。只见汇总数、看过中期结果、做过挑选或调参也可能影响判断。数据已经收集但目标结果仍盲，单独说明。内部事前约定不等于正式预注册。
5. **找出变化。** 改实现时核瓶颈和验证条件是否仍相同。改主指标、删反例、挑子组、换分母、放宽保护条件、补前提、采纳审稿建议时，先用旧方案问一遍原问题。若回答会改变，指出改动位置、理由、何时开始适用及要复核的旧结论。保留原问和旧结果。确实要换主目标时先讨论并等本人确认，不能因学生试探、导师推荐、评审要求或切换窗口擅自换题。

**按[研究路线](research-routes.md)换判据。** 理论查原命题、量词、定义域和前提，只证明等长组要指出比任意组弱在哪。综述核原问题、纳排条件、筛选时点与会受影响的条目。评测核能力定义、抽样、隔离和计分版本。解释性研究核材料边界、解释规则及反例。未提出方向性预测就留空。

## 只读恢复

沿用 [Skill 入口](../SKILL.md) 的开关与权限。单次咨询只看本轮允许的材料。已开启时先 `M resume`，有多个停点时核任务和版本，再读 `M resume ID`。只读回查不要用 focus、back、restore 或 save。旧窗口返回时先核 return_point.changed_focus，若有 criteria_changes，按问题看新增记录的类型、适用范围和字段。recheck_history 表示旧链已中断，须按旧版本回查。

- **任务。** 从 inquiry.inquiries 的问题名取 stated、sources 和可选 criteria。stated.required 是所需证据，guidance 是专业检查提示，两者都不证明当时已有门槛。若任务明确指向[研究契约](portfolio.md)，核对应版的 primary、authority、problem、comparator、criterion、seen 和 change，再按 depends 找当时的 Idea 与预测。候选池中出现过、引用过或导师推荐过都不能代替正式选择。
- **运行与分析。** 看详情的 plans，按 runs 和版本回到当时的方案。changed 列出与现版不同的字段。即使同名、共享科学依据版本也要分开看。用 `M history ID 版本` 查当时的原文和 inquiry，对应新版另用 resume。未绑定方案时不能从相关卡、最近任务或最好结果猜。若有 review，先确认哪些内容仍能引用。
- **进入判读。** 将当时的预测、判据及缺口带给[实验核对](verification.md)或对应专项。checkpoint 可核覆盖、已见数据和数值，不能认证先后或自动批准写论文。当前专业判断若与原判据不同，具体说明会改变哪句结论。只有缺失信息会改变当前回答时才追问最关键的一处。

## 怎样带学生看

学生问「重排后快了 40%，能写成验证了我们的假设吗？」先看方案里用于区分解释的是哪个量。若假设是旧条目排太高，原预测应从记录核实，不能凭假设补造。

> 方案第 2 段写的是旧条目进入前三的比例会下降，表 1 里的 40% 来自延迟列。先沿这两列看，检索变快也可能只因少看了候选。摘要可以写观察到的速度变化，若想主张改进了排序机制，还得看同一候选池下的排名记录。

若只剩表 1，就只描述表中观察。原预测、成功线和停止条件分别说清未知。若 0.5 个百分点的门槛小于已有重复运行的波动，原样保留门槛，解释单次过线的局限。新发现可以提出新预测，说明下一份独立材料如何区分解释。当前子组不能再充当这条新预测的独立验证。

## 有实际进展且允许保存时

沿用[逐问记录](memory.md#按研究问题接续)。可在一个问题下加 criteria 数组。按同一出处、制定时点、适用对象合记，任一不同就分条。多个假设若有不同预测，给每个用稳定的分问名，避免混成一条。每条只填有依据的内容。下例是 **inquiries 中一问的值**。

```json
{
  "question": "重排能否减少引用旧偏好？",
  "route": "mechanism",
  "criteria": [
    {
      "kind": "original", "origin": "material", "at": "方案 v1 §2",
      "applies_to": "A", "timing": "before", "decided_at": "2026-04-01",
      "seen_at": "2026-04-05", "basis": "第 2 段已签定，A 在运行日志第 3 行首次解盲",
      "facts": {"problem": "减少旧偏好干扰", "hypothesis": "旧条目排得过高", "prediction": "旧条目进入前三的比例下降", "comparator": "同池原排序", "primary_metric": "错误率"}
    },
    {
      "kind": "finding", "origin": "material", "at": "A 表 1",
      "applies_to": "A", "timing": "during", "basis": "首次查看 A 时发现",
      "facts": {"observation": "错误率持平，延迟降低 40%"}
    },
    {
      "kind": "proposal", "origin": "researcher", "at": "4 月 6 日讨论",
      "applies_to": "B", "timing": "unknown", "facts": {"success": "延迟降三成"}
    }
  ]
}
```

- kind 分 original 原始记载、finding 新观察、proposal 待议、amendment 已确认修订。origin 取 researcher 或 material，mentor 只可记 proposal。at 定位原件或发言。另有已保存的本项目公开科研记录时可加 `"ref":{"id":"P","rev":1}` 固定版本，不能引自己或私人记录。这里的公开只指可用于本项目科研判断，不授予外传权。
- applies_to 用稳定的适用对象，如划分 ID、复现批次或协议范围。timing 相对于该对象首次获知相关结果，取 before、during、after、unknown 或 conflict。除 unknown 外都用 basis 指出先后或冲突的依据。只知道相对先后就写事件。确知日期可分别填 decided_at 和 seen_at（YYYY-MM-DD）。同日先后须另核。A 上产生的观察与 B 的新预测各留一条，另查 B 是否独立。
- facts 只写有依据的文本。目标可用 problem、motivation、bottleneck、contribution、boundary、non_goals、constraints。推理用 observation、hypothesis、rival、prediction、rival_prediction。比较用 comparator、conditions、primary_metric、secondary_metric、success、refutation、uncertain、protection、stop、rationale。证明用 proposition、assumptions，综述用 eligibility、exclusion。
- 以原始 intent 为底追加，保留先前记录及其他问题。修订用 at 定位确认，reason 说明依据，affects 写生效边界与需重核的旧工作，facts 只写变化项。补找到的旧原件按原时点另记 original。不能把找回日期当制定日期。正式改题、改判据还要更新相应契约或方案，保留原依据。单改意图不会更新科学依据。
- 详情按 applies_to 返回 records，index 表示录入顺序。original_before 仅索引有事前记载且未发现冲突的原始项。它不裁定哪版有效。联读 amendments 及对应记录的生效边界，逐条核对原件。conflicts、recheck、unestablished 分别提示冲突、待复核、尚不能确认的常用原判据。其他事实缺失也按未知处理。数组和派生结果不能原样混写。

模板来源见[许可说明](../THIRD_PARTY_NOTICES.md)。

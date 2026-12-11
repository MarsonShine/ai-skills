# 自然写作技能的转交范围

以 `a473bb8` 为基线，审查 `skills/write-natural-prose/SKILL.md` 及 `agents/openai.yaml`。目标是 Codex 调用该技能时交给哪种专项能力，以及最后交付什么。技能没有附加参考文件。对入口指向的四个相邻技能，已核对名称、文件是否存在及各自说明的用途。[写作技能](../../skills/write-natural-prose/SKILL.md) · [宿主入口](../../skills/write-natural-prose/agents/openai.yaml)

**一项高置信发现。** 基线 `SKILL.md:55` 写着 “Route ordinary English-to-Chinese translation to `translate-tech-en-zh`”。后者入口第 3 行将适用范围限定为“独立的英文技术文本”，第 8 行的任务说明也限定为技术材料。普通英文家书满足前一句的转交条件，却超出了接收技能的工作范围。这属于 `prompt-audit` 第 2 组的项目指令冲突。文件间的矛盾可以直接核实；它在实际回答里有多大影响需要另测。[旧转交指令](https://github.com/MarsonShine/ai-skills/blob/a473bb8bd2c66e7892ba075459cb0bfc44e79df7/skills/write-natural-prose/SKILL.md#L55) · [翻译技能范围](../../skills/translate-tech-en-zh/SKILL.md)

首次把转交条件改成“独立的英译中技术材料”，并将普通非技术翻译交给当前助手直接处理。初测有一份双语配对答卷正确更新了内容，却把同步称为直接处理。第二次修改先判断是否在维护已有配对，明确即使两段文本都贴在聊天里也走同步，再对独立翻译按材料性质选路。第 24、32 和 53 行分别要求按文体选择开头、让个人叙述有作者材料依据、保住会改变含义的技术约束，在已见样本中有明确作用。文风、选语规则和技能发现描述均予以保留。[初测失分样本](runs/initial/prose-managed-pair--r2--candidate.json) · [复测计划及两版正文](runs/prose-recheck/plan.json)

**旧证据的覆盖面。** 此次基线入口与此前六技能对照的候选快照一致。家庭口述、财务更新说明和值班手册的六份候选答卷全部满足三项原始判据。此前选技集的 `standalone-translation` 是英文技术文章。以上数据能支持已有写作和技术翻译场景，不能给普通家书翻译的误选率定值。[写作题逐份判分](../six-skill-comparison/grades/initial/write-natural-prose.json) · [选技用例](../skill-routing-evals/cases.json)

**这次怎样复核。** 修改前先写下家书、独立 API 说明和已有双语文档配对三道题。每题都请执行者声明采用哪个技能或直接处理，然后交付成品。三个判据分别检查声明的处理路径、事实或技术含义、可采用的交付物。声明只代表模型报告的下一步，不能证明运行时确实调用了下游技能。效果、耗时和 token 的逐项结论以本轮对照记录为准。[三题与逐项判据](cases-prose.json)

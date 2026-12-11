# 代码简化和代码审查技能

基线为 `a473bb8`。两项都是供编码助手使用的文字指令，每项各查看一个 `SKILL.md`、一个条件加载的参考文件和一个 `agents/openai.yaml` 默认提示。核对了仓库工作约定、专项路由、已归档的真实答卷及其判据。两者均无技能自有模型调用代码、API 参数或工具 schema。历史对照的目标是 `gpt-6.2-sol`、低推理强度，不据 Claude 模型代际变化推断 Codex 或 dsh 的效果。[审查指南](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/prompt-audit.md) · [先前改动缘由](../agent-prompt-audit/README.md) · [先前样本及局限](../six-skill-comparison/README.md)

## find-code-simplifications

**发现一项适用范围过宽的说明。** 参考页第 39 行进入替代方案选择，第 41 行要求比较真实候选的语义、环境和成本；但原第 43 行写的是 “For dependency changes”，将采用率、发版频率、许可证、运行时支持等同样用于纯删除。比如，一个内部工具确认包已无调用、无动态加载、无下游依赖时，调查这个即将移除的包受不受欢迎，并不能回答删完后成品还能不能运行。入口第 13–15 行已要求从用户指定的范围和真正消费者出发。仓库工作约定第 9 行也只要求为具体问题补读相关资料。这是官方指南 Group 2 所述的指令约束范围失配。文字覆盖了两类不同工作可以直接核实，置信度高；它是否真的会让目标模型多做工作，需要另测。[入口规则](../../skills/find-code-simplifications/SKILL.md#workflow) · [参考原文第 43 行](https://github.com/MarsonShine/ai-skills/blob/a473bb8/skills/find-code-simplifications/references/candidate-playbook.md#L43) · [仓库约定](../../AGENTS.md#scope-and-completion)

**变更。** 第 43 行把对采用率、许可证、维护状态等的评估限定于引入新的替代包。删除且不引入新包时，检查消费者、删除后的依赖图、项目已有锁文件及受影响的交付路径。调用者证明、公开兼容和实施授权均有实际用途，予以保留。只改参考页，入口的按需读取条件和默认提示仍适用。[修改后的参考页](../../skills/find-code-simplifications/references/candidate-playbook.md#replacement-selection) · [冻结的删除及替换用例](cases-code.json)

旧样本 `simp-export-build` 的两份初测候选答卷都删了仅包装 `len` 的依赖，并保住动态加载的 XLSX 插件。两份都没有提出调查库的采用率或发版频率。另两题分别只清理重复测试配置、保留会被已发布扩展按名导入的 SDK 入口。三个任务的两轮均满足原有判据。历史样本支持保留动态消费、依赖图和兼容检查，却不足以证明本次改动能提高回答质量或降低费用。[历史逐答判分](../six-skill-comparison/grades/initial/find-code-simplifications.json)

## review-code-change

**保留原样，本轮无建议 diff。** 入口第 12 行已经区分用户直接给出的补丁和需要确认基线的远端 PR。第 19、23 行分别按实际风险加载参考页、按 .NET 语义是否会影响判断才加载专项技能。两条路径均指向现有文件；专项入口第 8 行将范围和报告交回通用审查，因此没有互相抢占报告所有权。参考页第 3 行写明各维度只是提示，入口第 29、33 行把无法验证的缺口限定于尚有实际行为风险或必需检查的情形。默认提示也只要求审查实际正确性和生命周期风险。没有证据支持进一步合并这些规则或删除无缺陷结论的分支。[通用入口](../../skills/review-code-change/SKILL.md) · [专项入口](../../skills/csharp-dotnet-code-checklist/SKILL.md) · [条件参考页](../../skills/review-code-change/references/review-dimensions.md) · [默认提示](../../skills/review-code-change/agents/openai.yaml)

核对了旧题中目标技能当前版本的六份答卷。两次审非空类型 `List<Row>` 的计数比较均正确判定等价，没有虚构缺陷或要求先读远端。两次识别出相同下载量的次序颠倒，两次识别出旧数据读取时被放大 60 倍。既有样本均为显式加载技能的文本任务，不能外推真实远端 PR 的取证效率。本轮没有修改这个技能，没有产生相应的新旧运行、耗时或 token 读数。[历史逐答判分](../six-skill-comparison/grades/initial/review-code-change.json)

# 业务方案与分片评审的指令审查

本轮比较从提交 `a473bb8bd2c66e7892ba075459cb0bfc44e79df7` 起步。两个技能用于中文或英文的编码代理会话，本轮已知的行为基线来自 Codex `gpt-6.2-sol`。因此以下判断采用项目事实和已经保存的回答作为依据。审查规则取自[固定版本的 prompt-audit](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/prompt-audit.md)。当前沙箱用户不是工作区和 `.git` 的所有者，按指南跳过 Git 作者史调查；版本来源和历史行为取自仓库冻结计划和已有评测。工具描述、API 请求参数和 Claude 型号迁移规则在本次范围之外。下述静态发现与修改后的实测结果分开记录。

## business-solution-architect

审阅了 [SKILL.md](../../skills/business-solution-architect/SKILL.md)、[缺省规则](../../skills/business-solution-architect/references/common-defaults.md)、[输出模板](../../skills/business-solution-architect/references/output-template.md)及技能内的原始场景。两个参考文件是技能起草方案时可读的指令，`evals/evals.json` 仅用于了解任务意图。配图技能的独立正文没有纳入审查。

**一项具体问题，中等置信度。** 基线 `references/common-defaults.md:9` 把“提交可能重复，或多人会同时修改”放在同一个触发条件内，随后一律要求说明“哪些请求代表同一次业务动作”。两位成员同时领取一件物品，属于两个独立的领取动作。只有同一次提交可能重放，且要恢复原结果或避免重复副作用时，才必须认出同一个业务动作。这是 `prompt-audit` 第 1c 组所说的固定做法。入口第 20、37–39 行又要求以已有契约和任务范围为准。表格将两个问题合写，会引导开发把识别重放当成裁决竞争的前提。

两份最近的画板题回答都要求客户端生成或复用请求标识，并把重放后的原结果纳入验收；第一份甚至要求没有现有幂等机制时增加持久化字段和唯一约束。原题仅明确两个不同成员同时扫码，并未禁止考虑响应丢失，所以这些回答是观察到的额外工作，不能单独证明幂等设计错误或确证其来源。改动仅将一行拆成两条分别触发的指导。竞争题可按资源状态原子裁决；确实要处理同一动作的重复副作用时，仍按重试和查询契约选择业务单号、幂等键或已有记录。[画板答卷一](../six-skill-comparison/runs/permission-fix/business-reserve-last-board--r1--candidate.json) · [画板答卷二](../six-skill-comparison/runs/permission-fix/business-reserve-last-board--r2--candidate.json) · [本轮两道新题与判据](cases-business.json)

**保留。** 入口第 37 行和参考资料第 7 行对业务权限的依据有明确要求。此前有两份案例如实展示了删错或加错权限的后果，权限修正后的两个画板例和两个分馆例都通过。模板第 3、7–11 行按读者的决策选择章节；没有依据把一切角色、异常、状态或验收指引删掉。默认不写实现代码、明确要求时可继续落到接口的约定也予以保留。[权限修正的成对结果](../six-skill-comparison/results-permission-fix.json)

## reviewable-change-slices

审阅了 [SKILL.md](../../skills/reviewable-change-slices/SKILL.md)、[分片参考](../../skills/reviewable-change-slices/references/slicing-rules.md)、[Codex 展示与默认提示](../../skills/reviewable-change-slices/agents/openai.yaml)及原始场景。入口和参考对于用户选择逐片或一批交付的条件一致。`agents/openai.yaml` 的默认提示保留“按要求的人工停点暂停”。

**一项报告契约冲突，两处措辞，高置信度。** 属于 `prompt-audit` 第 2 组。基线 `SKILL.md:62` 要求“commit hash, or `not committed — authorization not provided`”，但第 32–35 行允许动作受阻，并将提交授权作为操作前提。用户已授权而提交钩子拒绝时，既没有哈希，也不能报告未获授权。第 64 行还要求无条件给出“the next slice, clearly marked `not started`”；第 36 行却允许一次完成所有授权切片，随技能发布的 `evals/evals.json:30` 正是全部提交后统一汇报的情境。最后一片之后没有可标为未开始的下一片。两项矛盾均可由规则本身核实，未在历史答卷中观察到真实的提交钩子失败。

现在只要求记录真实的提交结果和未提交原因，有未完工作才说明其状态。这两处报告调整不改变谁能提交、提交范围或何时等用户评审。此前批量交付和明确停点等任务在原判据下都通过；新用例分别固定提交被拒绝和全数提交成功的执行事实，由两版生成给评审者的报告。[原分片盲评](../six-skill-comparison/grades/initial/reviewable-change-slices.json) · [本轮两道新题与判据](cases-slices.json)

**保留。** 入口第 16–23 行的激活和审阅停点、第 33–35 行的提交授权，以及参考第 73–80 行关于尊重工作树原改动的约束，都保护真实交付契约。8 个文件或约 400 行的数字在入口第 44–49 行和参考第 65–69 行都已说明是拆分信号；无证据表明现在仍将其当成强制重新审批的门槛。

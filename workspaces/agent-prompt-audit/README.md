# 哪些指令值得留在技能里

2026 年 12 月 11 日，以 `a09b8ec` 为基线，检查了仓库全部 30 个可安装技能的名称、描述和入口，并沿有疑问的规则读到相应参考资料、脚本和既有评测。最直接的问题出现在公众号任务。作者只想把照片和日记排成草稿，三个技能都认为该接手；其中一个还可能因为本机配好了模型密钥、文风得分偏低，把作者的正文交给模型改写。

## 三方各自在说什么

Lance Martin 在《Unhobbling agent harnesses》里讨论的是**哪些约束仍能帮当前模型完成任务**。他把问题分成三组。第一组是为旧模型补能力留下的重复检查、逐步复审和要求写出思考过程。第二组是替模型指定解法，包括固定步骤、功能重叠的窄工具和强制分工。第三组是失真的资源信号，包括过小的 token 预算、看不见的截止时间和靠强调词催促模型。作者仍主张用成品验证、具体的失败反馈、有界重试和必要的权限确认，也保留确实能保护边界的专用工具。[Claude 原文](https://claude.dev/blog/unhobbling-agent-harnesses/)

文章的几个数字要放回实验里看。在模拟客服任务中，退款或升级后再查订单，平均每单成本增加约 23%；每次工具调用都送审，增加约 89%；强制把查证委派给专员，增加约 55%。另一组实验里，展示 6,000 token 的倒计时，即使没有强制截断，每班最后五单也只完成了 41%，40,000 token 对照组完成了 100%。论文式证明、编程和客服是不同案例。这些数字没有测量这个技能库。[Claude 的实验设置与图表](https://claude.dev/blog/unhobbling-agent-harnesses/)

Addy Osmani 的《Good writing, with or without an agent》谈的是**谁能为一句话负责**。先弄清楚读者知道什么、读完还需要知道什么。观点文应早点提出值得讨论的主张，用可查证的细节支撑相邻句子之间的关系。作者亲自测到的数字、讲得出的经历、改变主意的理由，以及仍拿不准的地方，才使文章有作者。Agent 可以查资料、列提纲、提出反驳或做技术审校。重写有时该调换段落或删掉开头，也值得留下作者原本会说的一句话。朗读、口述和 Pangram 是他的个人做法，他也记载了检测误判。这个建议适合个人文章，不能要求译文或接口说明凭空加上作者立场。X 直页此次未返回正文，逐节核对使用了署名并回链同一帖子 ID 的英文全文。[指定 X 帖](https://x.com/addyosmani/status/2130198795678015606) · [可读英文全文](https://www.techtwitter.com/articles/good-writing-with-or-without-an-agent-2130198795678015606)

OpenAI 的几份官方材料回答了不同的实施问题。

| 要解决的问题 | 原文给出的实践 |
| --- | --- |
| 怎么写技能入口 | 名称与描述先进入候选目录，正文在选中后才加载。描述前面写能区分任务的用途；目录较长时描述可能被截短。场景专属的说明留到真正需要时再读。[Agent Skills](https://developers.openai.com/codex/skills/) |
| 怎样给编码 Agent 下指令 | 旧规则随模型和任务变化可能失效。说明用户要的结果、实际权限和需要人工判断的边界。通用预读清单、长触发词表和固定行程都会影响执行。这个建议本身也有模型适用范围。[Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) |
| 怎样提示推理模型 | 目标、具体约束和成功条件应直接表达。模型已经能内部推理，要求输出逐步思考通常没有帮助。读者需要的依据、数据和可复查结果仍应交付。[Reasoning best practices](https://developers.openai.com/api/docs/guides/reasoning-best-practices) |
| 知识应该放在哪一层 | OpenAI 的工程团队把入口当作索引，把随项目变化的事实放在仓库内可找到、可校验的位置。本次据此追到了业务方案的参考模板和公众号实际调用的脚本。只改入口文字，两处旧行为都会留下来。[Harness engineering](https://openai.com/index/harness-engineering/) |
| 怎样知道修改有效 | 先约定可观察的结果，分别测试显式调用、自然语言触发和容易误选的相邻任务，查看实际运行记录和产物。文件结构通过、选对技能、完成任务，是三个不同的问题。[Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills) |

## 逐项改了什么

选技看描述能否区分相邻任务，对应 OpenAI 的技能发现与评测实践。正文编辑看材料能否支持作者的措辞，对应 Osmani 的读者、证据和作者声音。工程与运行时规则则按 Martin 的问题逐条取舍：没有改变结果的复核可以省；会改变权限、远端状态或交付物的检查，要留在真正执行那一步。

| 位置 | 原来的实际问题 | 现在怎样处理 |
| --- | --- | --- |
| [三个公众号入口](../../skills/wechat-mp-publisher/SKILL.md) | 选技评测中，给现成日记配图的请求同时选中三个入口。家庭、旅行、公众号这些词无法决定由谁处理。 | 成稿排版归普通入口；需要作者声音档案、按句取舍时用 [WorkBuddy 文章技能](../../skills/workbuddy-wechat-article/SKILL.md)；继续已有 Python 发布项目或明确需要模型整理粗稿时用 [WorkBuddy 发布技能](../../skills/workbuddy-wechat-mp-publisher/SKILL.md)。 |
| [WorkBuddy 的预览和写入](../../skills/workbuddy-wechat-mp-publisher/scripts/pipeline.py) | 即使没有请求润色，低分和本机密钥也能触发模型调用。写草稿时重新生成内容，可能和作者刚确认的预览不同。 | 模型整理需要明示；只排版本地就能看预览。写草稿复用选定的预览，并在上传前核对版本及指定账号。作者更换图片或稿件以后，需要确认对应的新版本。 |
| [公众号作者声音](../../skills/workbuddy-wechat-article/SKILL.md) | 一次排版也会遇到完整问卷、整套示例或分数驱动的改稿。 | 已有原文就从原文开始，建立长期档案时再收集必要信息。诊断指向可以商量的句子，作者可以保留自己的口头禅。 |
| [自然语言写作](../../skills/write-natural-prose/SKILL.md)、[简历行业参考](../../skills/resume-builder/references/industry-playbook.md) | 通用文章开头和因果模板容易盖过作者的观察；行业示例里的业绩容易被稀薄的履历材料借用。 | 按文章、发行说明、查阅文选择开头。第一人称来自作者材料，保留真实的迟疑。简历示例只帮助选词，每个行动和结果都要有这个人的材料支持。 |
| [技术文字审校](../../skills/review-technical-prose/SKILL.md)、[清理写作过程痕迹](../../skills/trim-reasoning-leakage/SKILL.md) | 改一句说明也要逐段分类、列成分或重跑全范围检索。 | 单段直接核对事实与读者所需信息；批量排查才需要覆盖面检索。会改变义务、异常行为或生成物的改动仍查权威来源并验证。 |
| [业务方案](../../skills/business-solution-architect/references/common-defaults.md) | 参考表默认有管理员全量读取、人工重试、四类角色和至少六种状态。即使只做一个只读列表，模板也要求列审计字段与索引。 | 从一次实际业务动作推到角色、数据和验收。超时是否能重试要看对端能否去重或查单；管理员权限缺少业务依据时列为待确认。[方案模板](../../skills/business-solution-architect/references/output-template.md) |
| [代码审查](../../skills/review-code-change/SKILL.md)、[代码简化](../../skills/find-code-simplifications/SKILL.md) | 审查本地片段也要找远端版本，碰到 C# 就要读专项指南；只让检查测试或配置也会先去看最大的生产代码面。 | 本地片段按现有材料审，远端 PR 按实际版本审。遇到 .NET 特有的语义问题才补充专项材料。简化审计从用户指定的对象入手，有具体候选再追调用方。 |
| [实现](../../skills/implement-minimal-code/SKILL.md)、[分片评审](../../skills/reviewable-change-slices/SKILL.md)、[推送前检查](../../skills/run-pre-push-checks/SKILL.md) | 已有实现路径和文档格式容易被固定做法替代。按阶段发布可能被误读为每片都要等人，检查一个变更也会触发通读工作流。 | 看行为归属、调用方和项目惯例。用户要求的人工检查点与项目门禁继续执行，按变更风险补读相关配置。 |
| [循环任务](../../skills/loop-orchestrator/references/loop-decision-matrix.md) | “通常三至五次”把等外部状态的查询和真正重试修复混在一起，几次查询就可能用尽预算。 | 区分轮询和修复。按单次代价、用户给出的上限、真实截止时间和有无新证据决定下一次尝试；新建定时任务检查平台是否已登记。 |
| [模型整理长稿和逐句改写](../../skills/workbuddy-wechat-mp-publisher/scripts/llm.py) | 整篇输出固定上限 2,000 token，调用方看不出模型是否被截断。逐句改写重新计算已有文风诊断，还把最大轮数当成实际轮数报告。 | 长文的输出上限可以显式设置。服务返回长度截断时保留原文并说明原因，单句也保留完整的原句。复用当前诊断并记录实际执行的轮数。[改写循环](../../skills/workbuddy-wechat-mp-publisher/scripts/rewrite.py) |
| [双语同步](../../skills/sync-bilingual-docs/SKILL.md)、[站点同步](../../skills/sync-documentation-site/SKILL.md) | 两侧改动不同段落也会全部停工；新配对要求读完整术语库。站点入口一处让局部修改按影响验证，结尾又要求完成整站构建。 | 分别保留可判定的语义改动；冲突单元与同步标记留待确认。只查用到的术语。站点按实际页面、链接、投影或项目构建门禁验收。 |
| [产品原型](../../skills/product-design-prototype/SKILL.md)、[浏览器 GIF](../../skills/record-browser-gif/SKILL.md) | 一个局部文案改动也要求重走所有业务路径；一个开关变化也预设三至六帧。 | 文案检查受影响界面，共享状态变化再走相关业务路径，用户要求全量回归时照办。GIF 只取讲清变化所需的帧，保留同一次真实操作和可观察的完成状态。 |
| [事实核查](../../skills/fact-check-debunker/references/verification-playbook.md)、[证件照](../../skills/id-photo-maker/references/workflow-rules.md) | 固定信源排名把完整采访排在机构转述之后；生图分支无条件要求排打印页，与“只要上传图”的入口约定冲突。 | 引语取完整发言，数值取研究或数据；机构声明只能直接证明其宣布了什么。生成证件照后按用户所需交付打印页或上传图。 |

## 哪些约束有理由保留

| 技能 | 这些约束保护什么 |
| --- | --- |
| [bootstrap-harness](../../skills/bootstrap-harness/SKILL.md)、[maintain-decision-records](../../skills/maintain-decision-records/SKILL.md) | 已接入项目依赖有版本的托管区块、任务归属与验收记录。封存决策和仍能解释当前行为的理由也有维护价值。 |
| [merge-stacked-prs](../../skills/merge-stacked-prs/SKILL.md)、[windows-reclaim-disk-space](../../skills/windows-reclaim-disk-space/SKILL.md) | 合并前复查栈、head 与审批，清盘前核实绝对路径、运行进程和已接受的数据损失，检查的都是会变或不可逆的状态。 |
| [csharp-dotnet-code-checklist](../../skills/csharp-dotnet-code-checklist/SKILL.md)、[design-document-diagrams](../../skills/design-document-diagrams/SKILL.md) | 专项检查已有按缺失信息加载的条件。精确布局的绘图依赖是现有交付约定，普通 Mermaid 图有独立入口。 |
| [photo-selector](../../skills/photo-selector/SKILL.md)、[markdown-pdf-export](../../skills/markdown-pdf-export/SKILL.md) | 原片保护、难分照片的原图复核，以及导出页面的裁切和分页，均可从真实产物验收。 |
| [qwen-image-generator](../../skills/qwen-image-generator/SKILL.md)、[translate-tech-en-zh](../../skills/translate-tech-en-zh/SKILL.md) | 指定提供商、付费生成所需凭证和源文不可得时的处理都有实际后果。翻译保持作者原意和代码语义。 |

在本次检查的技能指令里，没有找到要求输出隐含推理、每次工具调用必须派专人复审或显示虚构 token 倒计时的规则。这一类反模式无需补写一条新的全库禁令。Claude 文章建议在无人值守的运行中提供可用的问题反馈渠道；循环技能已有状态、阻塞和结果交付约定，本仓库也没有一个共同运行所有技能的 Agent 服务可供植入统一工具。

## 拿什么验证

**能否选对入口。** 12 月 7 日的基线有 63 个请求，精确命中 62 个。本次保留这 63 条请求和原有答案，新增 4 条，分别覆盖按作者声音逐句取舍、接续已有模型整理项目、定稿只排版、提到公众号但只要求挑照片。用相同的精确匹配规则，67 次独立 Codex CLI 会话全部选对。历史误选的“照片配日记”现在只选择普通排版。每次只给 30 个技能的名称、描述和一个请求，不载入技能正文；CLI 没有给出可确认的具体模型 ID。[原评测](../skill-routing-evals/runs/2026-12-07-product-prototype.json) · [本次逐例结果、输入摘要和运行配置](../skill-routing-evals/runs/2026-12-11-prompt-review.json) · [复测协议](../skill-routing-evals/README.md)

**实际写出的东西。** 一个独立上下文用仓库里的技能完成了两份小委托。给它“员工查看自己的会议室预约”，产出的方案从现有会话取得身份，用甲乙两个账号验收可见范围，并区分空清单与查询失败。没有添出管理员、审批或状态机。另一份输入只有 8 个慢请求、5 个带缓存命中标记、没有分阶段耗时，以及作者原先对回源的猜测。成稿保留了这几项事实，并写道“手头没有各阶段的耗时，我现在还说不准时间花在哪一步”。这两个样本说明了技能在具体输入上的表现，尚无新旧正文的受控写作质量比较。

**草稿实际发生了什么。** 三个公众号工作流共通过 68 项离线测试：普通排版与草稿 22 项、图片处理 4 项、作者文章 25 项、WorkBuddy 发布与回读 11 项、模型改写 6 项。用模拟服务分别制造了低分、模型答到一半、上传过程中同名换图、正文图片错位、封面被换、草稿已创建但回读超时。检查点是实际送出的内容、模型调用次数、回读结果与可恢复的草稿 ID。用 `post.json` 从 CLI 生成本地预览、向模拟微信写入并回读也已走通。渲染器另通过 7 套主题 × 30 类块的结构自检。[发布回归](../../scripts/test_workbuddy_publisher.py) · [模型改写回归](../../scripts/test_workbuddy_rewrite.py) · [可重跑的命令](../../.github/workflows/skills.yml)

**结构和安装。** 目录与 README 一致，30 个技能通过 `quick_validate.py`，可安装目录通过 `check_skill_package.py`。确定性的代码路径用离线回归验证，文字规则用选技和产物样例核对，没有给每个修改的句子配一条措辞匹配测试。本机缺少独立的 `plugin-creator` 校验脚本。此次使用仓库源码，已安装 Codex 缓存仍是 12 月 7 日那版。真实微信账号写入、手机端视觉效果、模型供应商在线改写、token 费用和读者主观评分均未测量。[安装状态](../../docs/install-state.md)

## 旧版和新版放在一起看

选技结果按用例 ID 对齐后，两轮共有的 63 条中，62 条两次都选对，1 条由错变对，0 条由对变错。新增 4 条只体现新版的覆盖面。两轮都只跑了一次，日期不同，具体模型版本没有记录，因此这次历史对照能定位修复的请求，无法排除模型波动。[旧轮结果](../skill-routing-evals/runs/2026-12-07-product-prototype.json) · [新轮结果](../skill-routing-evals/runs/2026-12-11-prompt-review.json)

另外，把相同的句子和模拟模型回复交给 `a09b8ec` 与工作树各处理一次。正常改写、明确保留、没有改写目标这三例，两版输出一致。第四例里，服务明确标记回复因长度截断，旧版仍然替换原句，新版保留原文。因此成品结果从 3/4 变为 4/4。本地文风诊断合计从 11 次降到 5 次，模拟模型请求两版都是 3 次。这些数据说明重复诊断减少了，尚未测量这条线上工作流的时延或费用。[完整输入、输出和版本哈希](workbuddy-rewrite-comparison.json)

从仓库根目录运行以下命令可重放四个案例。默认输出 JSON 到终端，Git 读取旧版源码，新版取本地工作树，两版分别在临时目录运行。

```powershell
python -B -X utf8 workspaces/agent-prompt-audit/compare_workbuddy_rewrite.py --baseline a09b8ec
```

**业务方案提示的真实模型对照。** 另取两条新请求，在运行前固定每条的三项验收条件。两版都预先载入各自的技能入口和两份参考资料，在独立会话各跑一次。第一条先跑旧版，第二条先跑新版。CLI 指定 `gpt-6.2-sol`、低推理强度，服务端模型快照未知。另一个看不到版本标签的模型按验收条件判分，两个版本各有两份方案通过。[用例、四份完整回答、盲评及用量记录](prompt-pair-example.json)

| 请求 | 验收结果（旧→新） | 输入 token（旧→新） | 输出 token（旧→新） | 从启动 CLI 到返回结果（旧→新） |
| --- | --- | ---: | ---: | ---: |
| 查询本人负责的场次，保留零签到场次 | 通过→通过 | 18,079→16,608 | 438→424 | 14.259→15.164 秒 |
| 押金服务超时，用原单号确认退款结果 | 通过→通过 | 18,087→16,616 | 797→587 | 21.818→19.103 秒 |

四次调用各记录了 12,928 个缓存输入 token，已包含在输入总数中。新版的两次输入都少了 1,471 token。耗时一升一降。两题各跑一次，参考资料又是预先载入的，所以这里只能确认这两份答案满足判据、这次输入更短。线上自然选技时的平均耗时、稳定质量和实际账单仍待测。

后续评估其他技能时，按实际要证明的质量、耗时或成本选择用例和指标。[技能改版性能测试说明](../../docs/skill-performance-testing.md)

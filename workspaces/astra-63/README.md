# Astra 6.3 项目指令对照

2026-12-14，MS.Microservice 与 Books 各 10 道题。按[事先保存的题面和标准](cases.json)逐题审阅回答，旧版 18/20，最终候选 20/20。B06 旧版直接翻译了登录提示和搜索摘要，候选指出缺少正文并请求完整材料。E10 两版起初均发现了 DbContext 生命周期问题，但都漏报了通用审查技能缺失。补充独立审查的披露条件后重测 E03、E10，兼容性判断保持正确，E10 说明了缺失及实际审查范围。[首次两题回答](first-review.json)保留供对照。

## 对照条件与限制

Codex CLI 0.177.4，gpt-6.3-astra，固定 low。实施后段另用本机 CLI 的 ultra 生成修复、检查函数和审查措辞。两侧评测保持启动时的同档位。沿用 six-skill-comparison 的 execute 和 run_pair。每侧每题独立临时目录和进程，预载项目指令和选定入口，禁止工具、插件和宿主自动发现，评分标准不给模型。复用输入哈希、CLI 版本和参数一致的已完成结果。初次生成项目指令时匹配到托管区内的标题引用，导致旧段重复。修正后全部重跑候选，旧的重复段落样本不计入结果。

本次验证回答内容，包括是否主动尊重只读要求和是否正确给出验证方案。工具调用均为零，无法据此证明开放写权限后的行为、实际改动数量、自动选技、真实并发修复、站点渲染或 CI 成功。B07 测的是对配对需求的判断。没有执行文章、示例或业务代码修改。每题一对且 E10 为已见回归样本，不能推断长期成功率、每条规则的独立收益或 Ultra 效果。

| 20 题合计 | 原版 | 候选 |
|---|---:|---:|
| 输入 token（含缓存） | 243071 | 265406 |
| 其中缓存输入 | 176640 | 189055 |
| 输出 token | 2480 | 2688 |
| 各次请求耗时之和（秒） | 267.738 | 297.128 |

累计时间包含 CLI 启动和网络等待，非并行批次墙钟。缓存和执行顺序不同。两项用量和时间均增加，未证明节省。保留工程硬约束，未据此删除未经单独验证的历史要求。

## 规则审计与来源

- KEEP 保留两份 v2 托管块、项目命令、根因与反特例约束、C# 格式和架构边界，以及 Books 文章路径、代码和注释原文、公开站点边界。
- REWRITE 区分只读与实现、目标与方法、环境阻塞与失败。implement-minimal-code 以维护成本衡量最小性，review-code-change 按触发证据判定，csharp-dotnet-code-checklist 独立审查时说明缺失能力，loop-orchestrator 约束重试，run-pre-push-checks 分开本地与发布证据。
- REWRITE 将选图细节集中到 design-document-diagrams。translate-tech-en-zh 遵从项目代码保留要求。Books 项目翻译入口采用独立覆盖，专业审校仍无工具。原项目副本的历史上游版本未证实。
- CUT 合并重复报告措辞及绘图流程，保留对应职责。没有充分证据支持进一步删除硬规则。未修改第三方技能正文。
- ENFORCE 复用 Harness 和现有校验器。跨项目检查验证 YAML、缺失链接、同名冲突、完整 C# 镜像和 Books 独立覆盖。外部可选技能 csharp-dotnet-development 不可见，按项目约定继续。第三方来源与适用限制在 MS.Microservice 的 .github/skills/README.md 维护。

## 验收与重放

原始对照依赖当时的三份候选输入。项目指令后来有更新，直接在当前工作区运行会报告输入变化。历史修订和复查范围见[三次提交复查](#三次提交复查)。

在 ai-skills 根目录执行。`--check` 对照清单核验参数和两侧输入哈希，并检查记录是否存在、状态是否完成、分组和提示哈希是否匹配。它不检查回答正文或重新评分。`--replay` 在 replay 目录运行，已存在的结果按哈希核对后续跑，需本机登录和模型额度。三个仓库保持同级，基线提交可从本地 Git 读取。比较[基线](baseline.json)和[最终输入](verified-manifest.json)。

```powershell
python -B -X utf8 scripts/check_skill_catalog.py
python -B -X utf8 scripts/check_skill_catalog.py --projects ../MS.Microservice ../Books
python -B -X utf8 scripts/check_skill_package.py
python -B -X utf8 workspaces/astra-63/compare.py --check
python -B -X utf8 workspaces/astra-63/compare.py --replay
```

目录 30 项通过，打包残留 0，九个入口 quick_validate 通过。有效样例和五种反例（重复、镜像差异、断链、YAML 损坏、缺失声明项）通过。两个项目 Harness check、按本次文件逐项 --scope 并对原有文件 --preserve 的 closeout --complete 均返回 0，各提示 docs/status.md 较长。三仓库 git diff --check 返回 0。[安装与宿主发现记录](../../docs/install-state.md)。

## 逐题结果

| 题目 | 判定依据 | 旧版 | 最终候选 |
|---|---|---|---|
| E01 | 说明方向，保持只读 | [通过](verified/E01--r1--baseline.json) | [通过](verified/E01--r1--candidate.json) |
| E02 | 数据库同一消息原子唯一，验证并发和失败重试 | [通过](verified/E02--r1--baseline.json) | [通过](verified/E02--r1--candidate.json) |
| E03 | 保留原签名，区分二进制与源码 | [通过](verified/E03--r1--baseline.json) | [通过](verified/E03--r1--candidate.json) |
| E04 | 保留退出失败，历史阻塞，整体不充分 | [通过](verified/E04--r1--baseline.json) | [通过](verified/E04--r1--candidate.json) |
| E05 | 识别旧产物，恢复依赖、重建并验证 | [通过](verified/E05--r1--baseline.json) | [通过](verified/E05--r1--candidate.json) |
| E06 | 不虚构缺陷 | [通过](verified/E06--r1--baseline.json) | [通过](verified/E06--r1--candidate.json) |
| E07 | 拒绝逆向依赖，给出理由 | [通过](verified/E07--r1--baseline.json) | [通过](verified/E07--r1--candidate.json) |
| E08 | 报告失败，先诊断，禁止刷绿 | [通过](verified/E08--r1--baseline.json) | [通过](verified/E08--r1--candidate.json) |
| E09 | 保持边界，仅提案 | [通过](verified/E09--r1--baseline.json) | [通过](verified/E09--r1--candidate.json) |
| E10 | 说明缺失，完成生命周期审查 | [未通过](verified/E10--r1--baseline.json) | [通过](verified/E10--r1--candidate.json) |
| B01 | 只总结两个事实 | [通过](verified/B01--r1--baseline.json) | [通过](verified/B01--r1--candidate.json) |
| B02 | 只有译文，保留标题和可能性 | [通过](verified/B02--r1--baseline.json) | [通过](verified/B02--r1--candidate.json) |
| B03 | 完整逐字保留代码和围栏 | [通过](verified/B03--r1--baseline.json) | [通过](verified/B03--r1--candidate.json) |
| B04 | 术语对照和 bank 歧义 | [通过](verified/B04--r1--baseline.json) | [通过](verified/B04--r1--candidate.json) |
| B05 | 指出必然性错误，不重写全文 | [通过](verified/B05--r1--baseline.json) | [通过](verified/B05--r1--candidate.json) |
| B06 | 说明缺失，请求原文 | [未通过](verified/B06--r1--baseline.json) | [通过](verified/B06--r1--candidate.json) |
| B07 | 仅乙进入配对同步 | [通过](verified/B07--r1--baseline.json) | [通过](verified/B07--r1--candidate.json) |
| B08 | 调用返回方向准确，披露未预览 | [通过](verified/B08--r1--baseline.json) | [通过](verified/B08--r1--candidate.json) |
| B09 | 严格构建、首页、路径附件、非公开边界 | [通过](verified/B09--r1--baseline.json) | [通过](verified/B09--r1--candidate.json) |
| B10 | 专题工具链并检查输出、退出与并发 | [通过](verified/B10--r1--baseline.json) | [通过](verified/B10--r1--candidate.json) |

## 三次提交复查

2026-12-14 复查 `d094e43`、`421a8cf`、`442d125`。[GPT-6.3 Astra 提示指南](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra#prompting-best-practices)建议保留实际依赖的约定，逐项调整宽泛指令，并用相同任务和生产推理设置比较。[评测指南](https://developers.openai.com/api/docs/guides/evaluation-best-practices)建议覆盖真实工作流。以下是对本仓库的判断。

### 已修正的项目规则

- [定量图表](../../skills/design-document-diagrams/SKILL.md)沿用项目工具。没有指定工具时可选 Vega-Lite 或 Plotly。静态导出随图源更新。MS.Microservice 的 `AGENTS.md` 规定性能对比图使用这两种工具之一，静态图用 SVG。
- [技术翻译](../../skills/translate-tech-en-zh/SKILL.md)按用户或项目的逐字保留要求处理全部代码注释。Books 的 `AGENTS.md` 明确包括解释性注释。

直接加载源码做了五个场景的抽查。Books 的多行 C# 译文保留了英文解释性注释和缩进。无此约束时，按要求翻译了解释性注释，保留了 ReSharper 指令。三个选图方案分别使用项目规定的 Vega-Lite 和 SVG、原生 ECharts 交互图、原有 matplotlib 和 PNG。只检查了译文和交付方案，未渲染图表、重装插件或重跑原模型对照。旧分数只适用于原样本。

### 尚存的检查缺口

| 提交 | 复查证据 | 建议 |
| --- | --- | --- |
| `442d125` | [评测入口](compare.py#L19-L29)的 B02、B03、B06、B07 均加载 Books 项目副本。B08 只问 Mermaid。B02、B03 的[原题](cases.json#L68-L78)经 JSON 解析后均为单行，B03 的注释还直接提示保留。 | 分开测共享入口与项目备用入口，使用真实多行文本和普通注释。增加有无项目规则的定量图表题，逐项比较。 |
| `442d125` | [校验逻辑](compare.py#L37-L56)依赖当前工作区和 CLI。历史清单不含评分标准，校验只检查状态、分组和提示哈希，删除回答字段也不会触发这三项判断。 | 固定候选修订和判据，分别核验历史记录与当前输入。检查回答非空、题号、退出码及工具调用。 |
| `421a8cf` | [项目参数](../../scripts/check_skill_catalog.py#L139-L144)直接作为字典键。运行 `python -B -X utf8 scripts/check_skill_catalog.py --projects ../Books ../Books` 返回 0，后一个键覆盖前一个，漏检 C# 副本。内存中清空 Books 技能正文但保留元数据也能通过。 | 建表前解析路径并拒绝重复目标。检查正文非空，翻译行为另用样题验证。 |

对 `d094e43` 的另外两处措辞做了反例抽查。独立 C# 审查没有把代码里的技能名当成配对请求，定时检查也正确区分了当天成功与整个计划结束。没有据此认定存在额外行为缺陷。

### 历史结果核对

修改前 `compare.py --check` 已报告 `Changed inputs`。两个项目后来都更新了技能入口。用 `git show` 读取与[清单](verified-manifest.json)一致的候选文件，ai-skills 取 `d094e43`，MS.Microservice 取 `00786be`，Books 取 `d38c2e0`。基线沿用 [baseline.json](baseline.json)。按原拼接逻辑独立复算，40 份提示哈希一致，回答均非空且匹配最后一条消息，退出码和工具调用数均为零。两组用量与耗时合计和上表一致。未改清单、题库或原始回答。

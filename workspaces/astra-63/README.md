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

在 ai-skills 根目录执行。--check 只核验回答完整性、参数和两侧输入哈希，不重判语义。--replay 在新的 replay 目录运行，已存在的结果按哈希核对后续跑，需本机登录和模型额度。三个仓库保持同级，基线提交可从本地 Git 读取。比较[基线](baseline.json)和[最终输入](verified-manifest.json)。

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

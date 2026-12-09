# 图文需求到可点击评审原型

2026-12-07。本次源代码基线为 `3eee88a` 加当前工作区的[产品原型技能](../../skills/product-design-prototype/SKILL.md)。样例使用虚构数据。运行任一原型时可双击其 HTML；刷新和跨视图验证请在本目录运行 `python -m http.server 8000 --bind 127.0.0.1`，通过同一服务器地址打开。

| 场景 | 原始材料 | 生成前固定的验收依据 |
| --- | --- | --- |
| 员工撤回申请 | [业务要求](withdrawal/input/request-v1.md)、[旧界面](withdrawal/input/legacy-list.png) | [首轮 A–G](withdrawal/expectations/v1.md) |
| 局部修改成功提示 | [变更要求](withdrawal/input/change-v2.md) | [增量 H1–H2](withdrawal/expectations/v2-delta.md) 与原有 A–G |
| 独立留出样例 | [需求](holdout/input/request.md)、[手绘稿](holdout/input/morning-wireframe.png) | [独立预期](holdout/expectations/v1.md) |

直接打开[撤回原型](withdrawal/prototype/index.html)或[会议室预约原型](holdout/prototype/index.html)。最短路径分别在[撤回简报](withdrawal/prototype/brief.md)和[预约简报](holdout/prototype/brief.md)开头。

## 评审证据

- **主样例及局部修改。** 首轮 A–G 通过；第二轮保留旧数据，按新要求验证两个实际申请编号并回归原有流程。双击入口由用户在本机实测，HTTP 的状态持久化与操作由独立浏览器检查。源码差异及可还原首版的补丁均有记录。[验收及快照](withdrawal/evidence/review.md)
- **手绘留出样例。** 生成者只收到原件和技能。独立代理读交付说明后，从干净入口识别已占时段，预约松间 09:30，找到本人的记录并确认同一时段的汀兰仍可约，实测 26.816 秒。H1–H5 的界面结果和独立模拟宿主的运行数据核对通过。这是代理走查时间。[预约验收记录](holdout/evidence/review.md) · [计时及状态](holdout/evidence/timed-path.json)
- **负责人暂时无法确认权限。** 另一个独立会话只获得同一张旧列表图，以及“先看跨申请人查找与详情返回，查看与删除权限会后再定”的简短说明。它交付了可演示的查找和详情，将跨人样例标为演示假设，并保留权限选项。轻量 DOM 运行测试验证了周禾 → SQ-102 → 返回保留筛选、空结果恢复为林青的 SQ-103，以及界面没有可执行删除动作。此补充场景只验证交互逻辑。
- **发现与安装。** 63 个独立会话中 62 个精确匹配，新增 7 个全部匹配。既有微信草稿用例额外选中两项 WorkBuddy 微信技能。技能结构、目录与打包检查通过。此环境缺少独立的 plugin-creator 校验脚本，另以正式 CLI 安装和内容比对验证打包结果。Codex 中启用的 173 个技能文件及清单与源一致。[逐例结果](../skill-routing-evals/runs/2026-12-07-product-prototype.json) · [安装记录](../../docs/install-state.md)

复测时给生成者技能正文、原始材料及交付目录，把冻结的预期单独交给验收者。验收者使用交付说明重走流程，检查实际运行数据；保存真实失败和修复记录。材料中的查看权限假设仅用于演示。留出预期的 SHA-256 为 `78f460d2d06a0a819d7e2f46983cc6541f3d45bf1f380f8d7a1ef053a7770784`。撤回场景的文件摘要见[冻结清单](withdrawal/expectations/frozen.sha256)。

设计调研参考了 BMad 的用户流程与视觉规格、Anthropic 的界面设计和实际浏览器验收，以及 Stitch 的跨页面视觉语义。技能指令为本仓库独立编写，默认在本地运行。[BMad UX](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/docs/plan/design-ux-and-architecture.md) · [Frontend Design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) · [Webapp Testing](https://github.com/anthropics/skills/blob/main/skills/webapp-testing/SKILL.md) · [Stitch Design MD](https://github.com/google-labs-code/stitch-skills/blob/main/plugins/stitch-utilities/skills/design-md/SKILL.md)

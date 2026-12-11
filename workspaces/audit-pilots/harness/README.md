# WorkBuddy 公众号流水线试点

测试对象是 `workbuddy-wechat-mp-publisher` 的整篇生成、文风诊断与局部改写、确认预览、上传图片、新建或更新草稿和回读。基线是 `fa10a423b8b011b32462eda92ceb1bfe36a53f94`，所有素材均为合成数据，未连接真实模型或微信账号。

## 官方命令在这里能做什么

这次使用 Anthropic 技能版本 `c82f95bc9d46711013adb11f692bcd915f559ce0`。`harness-audit` 的 Step 0 要求只审查 Claude 调用路径。配置以源码为准，`llm.config` 默认使用 OpenAI 兼容的 Chat Completions 及 `gpt-4o-mini`；代码允许覆盖服务地址和模型标识，仓库没有给出一个已配置的 Claude 调用路径。按原命令到此停止，正式 findings 为零，建议 diff 为空。私有设置可能改变实际供应商，不能据此指定用户的线上模型。[固定版官方指南](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/harness-audit.md)

Env, credential and key files, coding agents' settings files and MCP server entries were not audited, and any search match in them was discarded, so check any setting or model ID kept only there.

用户同时要求审查本项目的流水线，所以继续按仓库的[测试说明](../../../docs/skill-performance-testing.md)做了供应商无关的审查。下述发现来自本地代码及故障重放。参考了官方指南中检查“报告与实际行为是否一致”、保留确认与验证、根据新旧对照决定取舍的方法。整个试点未更改模型、请求上限、超时或轮数。

## 两个复现的问题

1. **整篇生成失败后，系统说会保留原文，却仍可能发起第二次模型调用。** 旧版的生成器会在服务报错、返回无法解析的内容或回复被截断时返回本地排版，但编排层只识别截断。只要本地文风分数偏低，`preview` 和 `voice` 仍可能把原句送去改写。实测 HTTP 503 后的预览改了原句，非法 JSON 后的诊断报告也包含改句，两者仍提示“已退回保真模式”。修正后以整篇生成失败作为保真回退的边界，正常生成且作者允许润色时仍能进入逐句改写。本轮没有改动提示词。问题见基线 `llm.py:115`、`pipeline.py:166` 和 `wx_publish.py:222`。截断特判可追溯到 `fa10a42`，未发现将其他错误继续提交给模型的业务约定。结论置信度高，两条正常入口均能重放。
2. **微信凭据刷新后，正文图和封面重试只发出了空文件。** 请求层收到认证错误会强刷一次凭据，图片上传却在两次尝试中传入同一个已读至末尾的文件对象。测试用真实 `requests` multipart 编码器组装请求，再从请求体中解出文件。测试图第一次是 99 字节，第二次变为 0 字节。现在上传时读出图片字节，两次尝试复用同一份内容。只有一次强刷，第二次认证仍失败就返回原错误。正常草稿 JSON 重试路径不受影响。问题见基线 `wx.py:157` 的重试和两处 `upload_*` 调用，自 `00d346b` 引入。这是微信适配器的重试错误，在模拟服务上可确定复现，和模型能力无关。实现会在上传期间持有一份本地图片字节；本轮没有测大图峰值内存。

改动位置及兼容性可在[实际补丁](changes.patch)、[生成器](../../../skills/workbuddy-wechat-mp-publisher/scripts/llm.py)、[编排入口](../../../skills/workbuddy-wechat-mp-publisher/scripts/pipeline.py)、[诊断命令](../../../skills/workbuddy-wechat-mp-publisher/scripts/wx_publish.py)与[微信请求代码](../../../skills/workbuddy-wechat-mp-publisher/scripts/wx.py)中核对。应用补丁已体现在工作树。

## 新旧对照

十个不同场景按预先写好的[验收条件](protocol.md)各跑两轮，顺序为旧新、新旧。在独立 Python 进程和临时目录运行，替身不返回供应商用量。微信图像上传比较整个 multipart 文件的内容，草稿 JSON 重试比较文章。下表场景数按不同题计，两轮的判定相同。[运行器](compare.py) · [逐次数据与源码哈希](results.json)

| 场景 | 每轮通过，旧 → 新 | 可以从结果确认什么 |
| --- | ---: | --- |
| 整篇生成 HTTP 503、返回非法 JSON | 0/2 → 2/2 | 保真回退保留原文或原始诊断。每题模拟模型请求 2 → 1。 |
| 正常润色、整篇截断、默认保留原文 | 3/3 → 3/3 | 模拟模型调用分别保持 2、1、0 次，正常改写成品及截断回退仍正确。 |
| 正文图和封面认证错误后恢复 | 0/2 → 2/2 | 第二次提交均带完整原图，分别取回 URL 或素材 ID。 |
| 图片首次成功、连续两次认证错误、纯 JSON 重试 | 2/3 → 3/3 | 连续认证错误时旧版同样会停，但第二次发空图；新版两次均带原图。其余两题行为持平。 |

**效果。** 每轮 5/10 提升至 10/10。正文及封面的两种恢复场景从取不到结果变为取回目标，且源文件字节一致。另运行发布和改写回归，其中包括未获确认不写入、回读失败保留已创建的草稿 ID、重复提交不另建草稿和关键内容不匹配报告。没有为了省一次读取而放松这些检查。

新版另用三种输入检查了回退边界。整篇输出上限为零、模型连接超时、缺少模型凭据时，预览都保留原文，模拟模型请求依次为 0、1、0 次。以上三条只检查了新版，单列于十题对照之外。

**耗时。** 每个场景从进入命令或上传方法到返回计墙钟时间。十个场景相加，第一轮旧版 117.01 ms、新版 91.97 ms；第二轮旧版 77.84 ms、新版 92.04 ms。本地耗时方向相反，不能判断稳定快慢。真实微信、模型与网络等待均未计入。

**用量。** 每轮模拟模型请求合计 7 → 5，模拟微信业务请求 9 → 9，另有 4 → 4 次模拟凭据强刷。这次真实模型请求数为零，输入、输出、缓存及计费用量均无供应商读数。两次少发的模拟请求不能换算成线上 token 或费用。

运行以下命令可重录对照。运行器从 Git 读取旧代码、从当前工作树读取候选，逐文件 SHA-256 记录在结果中。

```powershell
python -B -X utf8 workspaces/audit-pilots/harness/compare.py --out workspaces/audit-pilots/harness/results.json
python -B -X utf8 scripts/test_workbuddy_publisher.py
python -B -X utf8 scripts/test_workbuddy_rewrite.py
```

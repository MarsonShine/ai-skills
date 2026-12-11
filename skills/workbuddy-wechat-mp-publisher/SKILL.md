---
name: workbuddy-wechat-mp-publisher
description: "WorkBuddy 公众号批量素材与模型润色。处理已有 post.json 或 wx_publish.py 项目，也适用于明确要用配置的外部模型将粗稿整理成图文、定点润色并预览的请求。"
allowed-tools: Read, Write, Bash, Glob
---

# WorkBuddy 公众号图文

用于已有的 WorkBuddy 文章项目或作者选定的外部模型润色流程。普通图文预览可以在本地完成。有现成的 `profile.yaml` 就沿用其中的称呼、语气和禁忌。没有档案时按原文排版；作者要保存长期偏好才运行 `init`，按需提供 `--answers` 或 `--template`。作者提供两句话，也可以排成短文。

## 预览和改稿

在技能目录使用 Python、Pillow、PyYAML 和 requests。命令中的素材路径和文章工作目录由本次任务决定。已有 `post.json` 可以用 `--post` 代替原文和图片参数。

```text
python scripts/wx_publish.py preview --images ./photos --text-file copy.txt --scene family --quality balanced --workdir ./article
```

已指定目标公众号时，在预览命令上加 `--account 目标AppID`，更新已有草稿时同时加 `--media-id 草稿ID`。绑定目标的预览也不需要微信凭据。默认在本地整理原文、配图和诊断文风。有意保留的口语和不完整句可以原样交付。把返回的 `preview_path` 给作者看，说明标题、候选封面和图片顺序。单要效果预览，到这里即可。用户要单独看诊断时，`voice` 返回具体的 `issues`、`keep` 及其依据。

作者选择用已配置的外部模型润色时，给 `preview` 或 `voice` 加 `--rewrite`。此选项会向配置的模型服务提供原文、用于写作的档案信息以及可用图片路径。整篇生成的输出上限由 `LLM_EXPAND_MAX_TOKENS` 设置，默认 2,000。整篇生成失败时使用原文排版和诊断，说明回退原因，本次跳过逐句改写。没有模型凭据时仍可生成本地预览。选用的改动随最终稿呈现，低分本身不会触发联网或要求作者补写事实。图片默认 `balanced`，需要保留截图细节时可选 `lossless`，或用 `qc` 查看本地处理是否可行。

## 确认和交付草稿

展示作者要写入的最终预览，说明目标 AppID、新建或更新、封面以及涉及上传哪些图片。作者已确认同一目标和版本时直接继续。只有目标、操作、封面、画质或稿件改变时，才展示变化后重新确认。新账号或凭据、白名单有问题时用 `check` 检查微信连接，密钥在本机配置。

```text
python scripts/wx_publish.py draft --images ./photos --text-file copy.txt --scene family --quality balanced --workdir ./article --account 目标AppID --confirmed 预览返回的fingerprint
```

沿用预览的素材、画质、封面、场景、档案和润色选项。默认 `draft` 在同一账号、文章目录内根据已有记录复用草稿；明确覆盖某篇时，预览就指定其 `--media-id`，写入用 `update --media-id 草稿ID`。作者要另建副本时，预览和 `draft` 都带 `--force-new`，并展示是另建操作。同一已确认版本重试沿用第一次写入的 ID。正文图和封面从预览时保存的文件读取；素材有变或旧项目缺少版本记录时，重新预览。上一次写入结果不明时，先核对草稿箱及已有的 `media_id`，再决定恢复方式。

交付标题、`media_id`、草稿回读的逐项结果，以及图片回读报告。出现不匹配或回读失败时保留草稿 ID，说明哪些内容仍待核对。最终发表由作者在微信后台完成。

## 需要细节时

- 确定写法或解释诊断时查阅[素材与写作](references/writing-craft.md)和[语气诊断](references/voice-rules.md)中对应的段落。
- 调整主题、块或编辑器兼容性时查阅[场景](references/scenes.md)或[编辑器规则](references/editor-html-rules.md)。修改渲染器或排查跨主题问题才运行 `python scripts/selftest.py`，日常交付检查本篇预览。
- 处理图片超限或压缩时查阅[画质](references/image-quality.md)。接口报错或草稿回读失败时查阅[微信接口](references/wechat-api.md)和[故障恢复](references/troubleshooting.md)中相应条目。

---
name: workbuddy-wechat-article
description: "公众号作者声音写作与逐句改稿。按作者档案和已有素材起草生活文章，审阅可保留或替换的原句，支持 blocks 稿件、预览和草稿交付。"
---

# 公众号人味写作与草稿助手

按作者本人的说话习惯处理这篇文章。现成文章只需预览时，用原文或已有 blocks 直接排版。预览会一并生成诊断。用户要审阅文风或改句时，再单独运行相应命令。写入微信草稿前让作者看过并同意最终版本。

运行环境为 Python 3.10+、Pillow 和 PyYAML；缺包时在技能目录运行 `python -m pip install -r requirements.txt`。不需要 Node.js。

## 0. 初始化作者档案

```text
python -X utf8 scripts/article.py profile --workdir 文章目录
```

已有档案直接复用。返回 `profile: null` 时，沿用作者给的素材和语气。作者想为以后的文章保存风格时，用问卷补齐想保留的偏好，把回答写成 JSON，再运行：

```text
python -X utf8 scripts/article.py profile --answers 回答.json --save 文章目录/profile.yaml
```

可用 `--profile` 指定档案。没有档案时省略此参数，使用默认声部。字段、查找顺序、枚举和校验规则见 [作者档案](references/profile.md)。

有档案时使用 `profile` 输出的 `contract`。具体句子的语气难以拿捏时，到[文风合同](references/style-contract.md)选相关例子。

## 1. 写文章块

起草时用 `blocks` JSON 描述内容，版式由主题提供。块类型、场景专属块和微信降级规则见 [块与场景](references/blocks.md)。下面的写法可以用来处理原文中的具体问题：

- 从一个具体动作或画面切进去，不用“周末我们去了……”开场。
- 原文有时间、天气、花费或原话时，可用这些细节交代事情的经过。
- 允许矛盾、允许没想明白；不要升华，不要替读者总结人生。
- 读者能自己补的留白，不解释。
- 结尾停在动作、一句对话，或一个未解决的问题。
- 图说事还是文说事，先定；图注只写用户提供的信息。
- 反复使用作者自己的词，不要为了避免重复换同义词。

这些写法按作者意图选用，保留其点名的原话、口头禅、开头和结尾。只使用作者提供的事实。缺少的细节可以留白，影响文章事实时再问作者。`profile.yaml` 里的 `taboo.private` 和 `family.ok_to_write` 是硬约束。脚本逐字段筛查登记过的词和昵称。另看照片、署名、图注和替代文本，检查能拼出身份的线索。报错只给位置。

## 2. 自检

```text
python -X utf8 scripts/article.py check --blocks 文章.json --profile 文章目录/profile.yaml --out 文章目录/voice.json
```

输出 `report`，其中包含 `scores`、`issues`、`clusters`、`keep`、`positive` 和 `targets`。`--out` 把同一份报告写成文件。分数只供定位，不能据此判断创作来源、强行改成第一人称或决定发表。`keep` 是建议保留的原句，改写前先读它。

规则和评分见 [AI 味检测](references/voice.md)。不要为了让分数好看删掉作者的短句、口头禅或未解决的情绪。

## 3. 定点改写

作者要求润色时，从 `targets` 里选确实影响表达的句子。作者另点名的句子可用 `check --target 3:text:1` 单独纳入审阅，多句重复传参。核对原句、前后文和作者保留要求，再决定保留或替换。提示词示例和四道校验见 [定点改写](references/rewrite.md)。

```json
[
  {"sentence_id": "3:text:1", "rewrite": "那天搬家，我第一次觉得，离开父母是件具体的事。", "reason": "拆掉对仗，换回当天的一个动作"},
  {"sentence_id": "5:text:0", "keep": true, "reason": "短句是人的呼吸，不是缺陷"}
]
```

```text
python -X utf8 scripts/article.py rewrite --blocks 文章.json --report 文章目录/voice.json --rewrites 改写.json --out 文章目录/blocks.2.json --changes 文章目录/changes.json
```

校验失败会进 `rejected`，原句保留。对照原稿复读事实、语气、引语归属、数字和否定词。表达问题解决即停，自动润色最多两轮，同一句不反复改。仍有疑问标给作者。

## 4. 排版预览

```text
python -X utf8 scripts/article.py preview --blocks 文章.json --workdir 文章目录 --quality balanced
```

可直接给 `--text 原文.txt`，或用 `--blocks` 选原稿或已采用修改的稿件。生成 `preview.html`、`article.html` 和 `bundle.json`。复杂稿或改版实际打开 375px、430px 两档预览，检查图注与照片对应、图序、换行和溢出。简单校字只复核受影响段落。场景可选 `family`、`travel`、`daily`、`anniversary`，`auto` 按日常处理。随预览产生的 `voice.json` 可供后续改稿使用。

## 5. 图片

四档：`lossless`、`high`、`balanced`（默认）、`small`。顺序永远是先定尺寸、再定格式、最后才谈质量。正文图走 `media/uploadimg`，单图硬上限 1 MiB；封面走 `material/add_material`，上限 10 MiB。

上传后必须回读：`draft` 会把 CDN 上的图下载回来，用 Pillow 比对像素和字节，逐张输出 `lossless` 与原因。PNG 才可能真无损；JPEG 一律标 `lossless: false`。超限且无法在不降质前提下处理时返回 `exit 7` 和可选方案，绝不偷偷降质。细节见 [图片质量](references/images.md)。

```text
python -X utf8 scripts/article.py qc --blocks 文章.json --quality lossless
```

`qc` 不上传，只预演预处理结果。

## 6. 确认并写入草稿

1. 生成确认码并用一句话展示：账号、操作（新建/更新）、标题、版本、正文图和封面的 `lossless` 结论。

```text
python -X utf8 scripts/article.py confirm --workdir 文章目录 --account 公众号AppID --action draft
```

2. 等作者明确同意。一次同意只覆盖这一版正文、正文图和封面。正文、图片或账号变化后重新确认。
3. 写入：

```text
python -X utf8 scripts/article.py draft --workdir 文章目录 --account 公众号AppID --action draft --confirmed 确认码
```

更新只覆盖指定草稿的第一篇。生成确认码和写入时都加 `--media-id 草稿ID --action update`，向作者展示目标 ID 和篇序。凭据从 `WECHAT_APPID` / `WECHAT_APPSECRET` 或 `~/.config/workbuddy-wechat/config.json` 读取，不写进文章目录。交付 `media_id`、逐图结果、草稿回读结果和后台入口。`written:true` 且 `ok:false` 表示已写入但未核验通过，保留 ID 仅补读，勿重新创建。作者在微信里查看实际裁切后手动发表。接口与恢复见 [微信草稿接入](references/wechat.md)。

## 输出约定

- 所有命令输出单个 JSON 对象；失败时 `ok:false`、`code`、`error`。
- 退出码：`0` 成功；`2` 参数/文件/配置错误；`4` 自检低于 `--fail-under`；`7` 无损档超限，需要作者选择；`8` 上传或回读失败。
- 绝不把绝对路径、AppSecret、access_token 或家庭成员隐私写进文章正文或公开预览。

## 参考

- [作者档案](references/profile.md)
- [文风合同与正反例](references/style-contract.md)
- [块与场景](references/blocks.md)
- [AI 味检测](references/voice.md)
- [定点改写](references/rewrite.md)
- [图片质量](references/images.md)
- [微信草稿接入](references/wechat.md)

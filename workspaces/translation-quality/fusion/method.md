# 复跑说明

2026-12-18，Windows，Codex CLI 0.178.0-alpha.5，指定 gpt-6.3-astra、low。每次启动独立临时会话，不加载用户配置、其他插件、钩子或项目说明。禁用嵌套委派。翻译者看不到评判标准、别组输出或版本对照。运行次序为快翻 CAB、BAC，普通文件 BCA，精翻 ACB。组内串行，任务间有并发。各组同场景的语言、请求、源文、权限和模型设置相同。

## 三组材料

- A 为改动前实际安装版本 0.2.0+codex.20261218105500，保留[入口](baseline.txt)和[译例](baseline-examples.txt)快照。不能用 Git HEAD 代替，因为此前的本地更新尚未提交。
- B 为 Jim Liu 的 [baoyu-translate 1.117.3](https://github.com/JimLiu/baoyu-skills/tree/bf1ff076e25f8da4a339eb1c8cf03361fea5ea4c/skills/baoyu-translate)。按提交下载原始技能目录，逐文件核对 Git blob。未改源码或安装到个人目录。在每组临时目录提供相同偏好文件，宝玉读取简体中文、普通读者、叙事风格和标准模式，精翻由请求触发。首次偏好设置不计入。
- C 为[融合入口](../../../skills/translate-tech-en-zh/SKILL.md)、[译例](../../../skills/translate-tech-en-zh/references/translation-pitfalls.md)和[精翻指引](../../../skills/translate-tech-en-zh/references/refined-translation.md)。技能冻结后才编写新增题，采集结果后没有按答案微调。已验证三组实际输入可由脚本重建。每次记录的摘要按 UTF-8、换行归一化和首尾去空白计算。

## 两种口径

1. 受控快翻。将[既有题目](../cases.md)和[新增题目](additional.md)拼成一批，整批各做两轮，批内共享上下文。直接提供各自入口，A、C 同时提供译例，B 提供自带术语表。统一要求只回复译文，禁用工具，不写文件。此项比较翻译表现，包含主动提供参考的输入成本，不能代表自然路由、按需加载或宝玉默认的落盘流程。
2. 文件流程。同一篇[工程博客](article.md)分别做普通翻译和精翻，每组每种一次，允许本地工具按需读文件。原文约 290 词，含跨段隐喻、统计限制、租约、表格、[配图](clocks.svg)、引用和代码。脚本创建本地链接占位页，要求保留相对路径，未要求搭建可发布站点。宝玉标准模式生成三份文件，精翻生成六份。A、C 仅交付译稿。没有触发超长文章分块，没有测并行代理、图片重制或 WorkBuddy 的其他模型。

## 盲评与复核

每轮按题独立打乱版本。两轮快翻分别交给不继承聊天历史的模型会话，另一个会话评两种文章。按[预定标准](criteria.md)对原文逐题检查，另记偏好，复核争议项。所有回答均保留，未挑选较佳轮次。评审用的是同一类模型，非真人读者实验。代码、原始链接目标、审定译文和题号另做确定性核对。

每组三个字母依次表示 X、Y、Z 的真实身份。每行按 01–60 排列。

```text
第一轮 CAB CAB ACB ABC BAC ABC BCA ACB BCA ACB CAB CAB CAB ABC ACB CBA ACB CAB ABC BCA ACB CAB ACB ACB ACB BAC BAC ACB CBA ACB CBA CAB BCA CAB CAB CBA CBA ABC CAB ACB BAC CAB CBA CAB CBA BCA CAB ACB ACB CBA CBA BAC BAC BAC BCA BAC ABC CAB BAC CBA
第二轮 CBA BAC CAB ABC ABC BCA ABC BCA CBA ABC ABC ABC CAB BAC BAC BCA CBA BCA ABC BAC BAC ABC ACB BCA CAB ACB CBA CAB ACB BCA CBA CAB BCA BAC ABC BAC BCA BCA BCA CAB BCA CAB BAC ABC ABC ACB CBA BCA CAB CBA BCA ACB CAB CAB CBA CBA BAC ACB ABC BAC
普通 BCA
精翻 ABC
```

- 第一轮未过为 01Z、25XYZ、46Z、48X、52X、54XY、55XYZ。
- 第二轮未过为 01Z、15Z、25YZ、41X、54YZ、55X。
- 其他快翻译文均通过。第 55 题按原始 Markdown 段落数严格判定，内容无误。第 15 题语义力度有判断空间，主表保留盲评原判。

## 如何复跑

从上面的提交取出宝玉技能目录。在 Windows 仓库根目录执行下面的[采集脚本](run.py)，指定上游路径、全新临时目录及空结果目录。需要 Python 3.12、本机已配置的 Windows 沙箱和已登录的 Codex CLI。命令会向模型提交测试材料并消耗用量，保留临时目录供核查。不要指向已有结果。

```powershell
python -B -X utf8 workspaces/translation-quality/fusion/run.py --upstream <baoyu-translate目录> --scratch <新临时目录> --results <新结果目录> normal inline1 refined inline2
```

首次文件尝试使用独立配置后未启用 Windows 工作区写入沙箱，读取受阻。修正为本机标准 Windows 沙箱后重跑。两条失败记录单列在 results/blocked-*.json，合计 123,845 Token。最终脚本保留修正后的设置、拒绝覆盖记录，并避免首个任务异常取消其他批次。CLI 的 turn.completed.usage 是用量来源。计时从启动子进程到退出，含网络等待。服务端模型快照、费用、盲评与调试用量未包含在译文对比里。

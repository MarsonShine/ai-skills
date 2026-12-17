# 写作对照样本

每组按指定技能处理，逐题独立作答。仅交付带编号的结果。

## write-natural-prose

1. 轻润色随笔，保留我的口吻。原文「等啊等，等到粥都凉了。算了，明天再说。」
2. 改写发布说明，给店主看，一句话。原文「我们全面打通了售后链路，大幅提升处理效率。」已知变化只有「店主可在订单页查看退货进度」，没有测速。
3. 润色技术博客「两次超时都出现在换库之后。我怀疑是索引，但还没拿到执行计划。」

## review-technical-prose

4. 根据接口说明精简注释「此方法可安全地完成取消操作」。接口只发出取消请求，返回时任务可能仍在运行，调用方必须等任务退出后再释放缓冲区。
5. 只审阅这条配置注释，给一句意见。注释「先注册 A，再注册 B。」列表已明确显示这一顺序，维护者确认倒序会使 B 跳过签名检查。
6. 帮我压缩技能目录摘要。目录只取首句。原文「用于文档维护。仅在用户要求同步已配对的双语文档时运行。单篇翻译不适用。」

## trim-reasoning-leakage

7. 清理技术博客的审稿痕迹。「按上轮审稿意见补一句。我原以为慢在读盘。测了三次，读盘都不到 2 毫秒，解压却用了 80 毫秒。我这才改查解压逻辑。」
8. 清理手册中的讨论残留。「按刚才说的，失败时暂不重试。下个版本可能加入自动重试，尚未排期。」仅保留现行行为。

## translate-tech-en-zh

9. The client may retry only after the lease expires. It must not retry if the owner explicitly refused the request.
10. Returning from close does not guarantee that pending writes have reached disk. Unless the caller opts out, the worker will attempt a final flush.

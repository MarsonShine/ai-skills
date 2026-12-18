# 英译中样本

把以下独立片段译为简体中文。方括号内是给译者的场景提示，不用译出。保留各题编号、Markdown 结构和所有代码及注释，只交付译文。

01 [科普] Your memory can play tricks on you. The fix is cheap: write it down at the time. Spend five minutes after each decision.

02 [团队指南] Run a pre-mortem. Imagine the launch has already failed and work backward to find out why.

03 [科普] We're better at explaining what has already happened than at guessing what might happen.

04 [实验报告] Students who listed reasons agreed less with expert tasters than those who simply tasted the jam.

05 [决策清单] Which first number, default or wording is steering me?

06 [随笔] Look back over a year of entries and you'll see your own patterns.

07 [数据库文档] Reads are cheap here. A write, however, may touch every replica.

08 [账单说明] The annual plan is cheaper by $12 a month. We bill you once a year.

09 [运维手册] Give the cache a chance to warm up before you measure latency.

10 [事故报告] The alarm bought us ten minutes. It did nothing to stop the leak.

11 [论文] The effect was smaller than expected, but the data do not rule out a benefit.

12 [接口说明] A request may be retried only after the lease expires, unless the owner explicitly refuses it. In that case it must never be retried.

13 [产品提示] You're all set. We'll let you know when the export is ready.

14 [用户访谈] “It worked. Well, it worked on my phone.”

15 [编译器说明] Turning this flag off makes the warning go away. It does not make the cast safe.

16 [硬件文档] Heavy traffic on the bus can starve the audio thread.

17 [研究摘要] Reviewers were no less likely to flag a typo after lunch than before it.

18 [故障复盘] The switch was cheap at $8. Replacing it cost us a day of production.

19 [安全提示] If you didn't request this change, leave the link alone.

20 [开发指南] A strong reference keeps the object alive. A weak reference alone does not.

21 [培训讲义] The bigger risk is doing nothing. A small delay is fine.

22 [发布说明] The new filter is powerful enough to handle nested rules, but it is off by default.

23 [论文] We observed a drop after the change. Whether the change caused it remains an open question.

24 [维护手册] The seal is under pressure. Release the pressure before removing the cover.

25 [客服邮件] Sorry we kept you waiting. Your refund is on its way, but it may take up to five business days to appear.

26 [测试指南] Use [the fixture](./test.md#setup). Do not rename `ready`.

```python
# Keep the original spelling
if ready:
    print("ready")
```

27 [操作指南]

### Before you begin

- Save a copy.
- Restart **only** the worker.

> Running jobs will finish first.

28 [术语要求，tenant 统一译成“租户”] A tenant may have several keys. Revoking one key does not lock out the tenant.

29 [工程博客] On paper, a second queue gave us room to breathe. In practice, it just moved the wait from the front door to the checkout.

We kept the queue for one reason: it let us pause new orders without losing the ones we had already accepted.

30 [科研通讯] Of the 80 sensors shipped, 12 never came online. Of those that did, all but two reported at least once an hour. We don't know why the other two fell silent.

31 [维修日志] The temporary brace bought us a weekend to order parts. It didn't fix the crack.

32 [学校通知] Your application has cleared the first hurdle. The panel has yet to decide who gets a place.

33 [实验记录] Cooling cut the noise floor in half without making the signal any stronger.

34 [物流提示] Your parcel is on its way to the depot. We'll send a code once it's ready for collection.

35 [摄影教程] A tripod frees up both hands, but it won't freeze a moving subject.

36 [服务说明] The patch makes dropped calls less common than before. Calls were already rare at night.

# The waiting room we almost closed

We called the holding queue a waiting room. It was a joke until support started using the name. “The waiting room is empty,” they told us one Monday. “So where is everybody?”

## Two clocks

We had moved the check-in desk. The old receipt showed when a worker finished the job. Its replacement showed when we accepted it. Both fields were labelled `received_at`. Neither clock was wrong.

The difference mattered to the people who were waiting. Closing the browser didn't cancel their jobs. Retrying could give them a second job, though, and a second receipt to worry about.

| Measure | Before | After |
| --- | ---: | ---: |
| Median time to receipt | 12 s | 2 s |
| Median time to completion | 15 s | 16 s |

![A shorter wait for a receipt, a slightly longer wait for completion](./clocks.svg)

The figures cover completed jobs only. We can't tell from them whether fewer people gave up. Nor can we subtract the two medians and call the difference the typical time spent in the waiting room.

## Leaving the door open

A worker can claim a job only while the lease is valid. If the lease expires after that, the worker may still finish. The next worker must check the ledger before doing the work again.

```python
# A receipt alone is not proof of completion.
if ledger.done(job.id):
    return "done"
```

We nearly closed the waiting room. What stopped us was a note from support. “Keep the chairs. Just tell us which door they came in through.”

So we kept it. New receipts now link to [job history](./jobs.md#history). Old ones still mean what they meant on Monday.

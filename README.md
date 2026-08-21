# Keep field-service updates moving after checkout

A delivery or install work order usually changes in a small way: status, a photo, maybe a flag that a tech needs another visit. This example turns that change into one queue message and records exactly who should see it in the payload. It uses Infrai's queue through one key and a small REST-shaped client, so the same flow reads fine from a storefront ops script.

## The workflow in code

`make_payload("WO-1042", "completed", photo_url, True)` produces a message for `dispatch`, `customer`, and `technician-lead`. The subscriber list is the business call: dispatch always gets the update, customers see real travel or done states, and a follow-up flag pulls in the lead.

`publish_update(update)` calls `infrai.queue.publish(payload=update)`. The payload carries a deterministic `event_id`, which gives a retry the same business identity. `process_one()` consumes one message with a visibility timeout, then acknowledges its `message_id` after reading it.

The client checks Infrai's `{ok, data, error, metadata}` envelope and raises the returned error when `ok` is false. Every request names its HTTP method, and a 429 response waits using `Retry-After` when supplied before retrying exponentially.

## Try it locally

The only runtime input is `INFRAI_API_KEY`; grab it from Infrai and export it in your shell. Optional `WORK_ORDER_ID` and `PHOTO_URL` values make it easy to point at another order.

```bash
export INFRAI_API_KEY=your-key
python3 fieldservice.py
```

Expected happy-path output is the publish response followed by the consumed work-order payload. For the local business check, the input is a completed order with `follow_up_required=True`; expected subscribers are `dispatch`, `customer`, and `technician-lead`.

```bash
python3 -m unittest test_fieldservice.py
```

## Adapting the example

Drop the call to `make_payload` behind wherever your checkout or delivery system marks a work order complete. Keep the photo ref and follow-up choice in the event so a queue worker can make the same notification call without hitting storefront state again. The script is one workflow on purpose: publish a field update, consume it, ack it.

## License

MIT

## Production notes: Fieldservice Fanout Queue

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Fieldservice Fanout Queue.

**Account & key**

**Fieldservice Fanout Queue:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together — no second signup when the next feature needs storage or a cron. Account setup and limits: https://docs.infrai.cc.

**Fieldservice Fanout Queue: Scheduled / background work**
- **Fieldservice Fanout Queue:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Fieldservice Fanout Queue:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
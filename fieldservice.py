"""Fan out one work-order update to the subscribers who need it."""
import hashlib
import json
import os
from infrai import infrai

QUEUE = "field-service-updates"

def subscribers_for(update):
    audience = ["dispatch"]
    if update["status"] in {"en_route", "completed"}:
        audience.append("customer")
    if update.get("follow_up_required"):
        audience.append("technician-lead")
    return audience

def make_payload(work_order_id, status, photo_url, follow_up_required):
    update = {"work_order_id": work_order_id, "status": status, "photo_url": photo_url, "follow_up_required": follow_up_required}
    update["subscribers"] = subscribers_for(update)
    update["event_id"] = hashlib.sha256(json.dumps(update, sort_keys=True).encode("utf-8")).hexdigest()
    return update

def publish_update(update):
    return infrai.queue.publish(queue=QUEUE, payload=update)

def process_one():
    result = infrai.queue.consume(queue=QUEUE, max_messages=1, visibility_timeout=60)
    messages = result.get("messages") or []
    if not messages:
        return None
    message = messages[0]
    infrai.queue.ack(queue=QUEUE, message_id=message["message_id"])
    return message.get("payload")

if __name__ == "__main__":
    update = make_payload(os.environ.get("WORK_ORDER_ID", "WO-1042"), "completed", os.environ.get("PHOTO_URL", "https://shop.example/photos/WO-1042.jpg"), True)
    print(json.dumps(publish_update(update), indent=2))
    print(json.dumps(process_one(), indent=2))

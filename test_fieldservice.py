import unittest
from fieldservice import make_payload

class SubscriberDecisionTest(unittest.TestCase):
    def test_completed_work_order_reaches_customer_and_follow_up_lead(self):
        update = make_payload("WO-7", "completed", "photo.jpg", True)
        self.assertEqual(update["subscribers"], ["dispatch", "customer", "technician-lead"])
        self.assertEqual(len(update["event_id"]), 64)

if __name__ == "__main__":
    unittest.main()

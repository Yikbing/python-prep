# Producer and worker

Requires Python 3.10+. From this folder:

1. `python -m app.publish`
2. `python -m workers.receipt_worker --once`
3. Open var/receipts/order-42.txt.

The producer and worker are separate processes and communicate through a SQLite-backed pending-job table. The producer can run while the worker is stopped. Run the worker without --once to poll continuously; stop it with Ctrl+C.

This teaching adapter supports ONE worker. It does not implement multi-worker claiming, leases, dead-letter handling or broker-style subscriptions. Replace messaging/broker.py with a real queue integration when learning those features. An unacknowledged job remains pending; the stable output filename makes repeating this particular write safe for the same order data. This is not payment processing or a general exactly-once guarantee.

Generated state lives in var/. Python queues in memory would not connect these two separate commands.

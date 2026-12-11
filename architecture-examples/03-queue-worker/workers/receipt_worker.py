import sys
from time import sleep
from messaging.broker import DATA, next_job, acknowledge

def process_one():
    job = next_job()
    if job is None:
        return False
    job_id, order = job
    receipts = DATA / 'receipts'
    receipts.mkdir(parents=True, exist_ok=True)
    (receipts / f"order-{order['order_id']}.txt").write_text(
        f"Total cents: {order['total_cents']}\n", encoding='utf-8')
    acknowledge(job_id)
    print('Finished receipt for order', order['order_id'], flush=True)
    return True

if __name__ == '__main__':
    if '--once' in sys.argv:
        process_one()
    else:
        while True:
            if not process_one():
                sleep(1)

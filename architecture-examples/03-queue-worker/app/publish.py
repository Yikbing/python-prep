from messaging.broker import publish

if __name__ == '__main__':
    job_id = publish({'order_id': 42, 'total_cents': 2400})
    print('Queued receipt job', job_id)

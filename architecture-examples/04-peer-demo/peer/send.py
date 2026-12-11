import argparse
from peer.transport import send

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--to', required=True)
    parser.add_argument('--text', required=True)
    args = parser.parse_args()
    print('Status:', send(args.to, args.text))

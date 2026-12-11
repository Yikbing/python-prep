# Two local peers

Requires Python 3.10+. From this folder, in two terminals:

1. `python -m peer.main --port 8011`
2. `python -m peer.main --port 8012`

From another terminal, send to either peer:

`python -m peer.send --to http://127.0.0.1:8012 --text "Hello from peer A"`

`python -m peer.send --to http://127.0.0.1:8011 --text "Reply from peer B"`

Each receiver prints its message. This demonstrates directly addressed peer-to-peer messaging on one machine: each peer software package contains sending and receiving capabilities. It is not a full file-sharing or WebRTC system. Real peer applications need identity, discovery, transport security and connection handling; the earlier conceptual tree shows where those responsibilities can grow.

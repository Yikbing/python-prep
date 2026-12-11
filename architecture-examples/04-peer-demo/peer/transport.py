import json
from urllib.request import Request, urlopen
from peer.protocol import validate

def send(base_url, text):
    body = json.dumps(validate({'text': text})).encode()
    request = Request(base_url + '/messages', data=body,
                      headers={'Content-Type': 'application/json'})
    with urlopen(request, timeout=3) as response:
        return response.status

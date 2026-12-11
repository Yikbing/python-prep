import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'functions' / 'greeting'))
from handler import handler

class HandlerTests(unittest.TestCase):
    def test_greeting_event(self):
        event = json.loads((ROOT / 'events' / 'request.json').read_text())
        response = handler(event, None)
        self.assertEqual(response['statusCode'], 200)
        self.assertEqual(json.loads(response['body']), {'message': 'Hello, reader!'})

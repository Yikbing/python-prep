import json
import os
from urllib.request import urlopen

BASE_URL = os.environ.get('BOOKS_URL', 'http://127.0.0.1:8001')

def get_book(book_id):
    with urlopen(f'{BASE_URL}/books/{book_id}', timeout=3) as response:
        return json.load(response)

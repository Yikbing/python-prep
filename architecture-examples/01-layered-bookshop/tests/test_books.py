import unittest
from unittest.mock import patch
from server.app.db.connection import initialise
from server.app.infrastructure.cache import entries
from server.app.repositories.book_repo import all_books
from server.app.services.book_service import available_books

class BookTests(unittest.TestCase):
    def test_available_books_excludes_zero_stock(self):
        entries.clear()
        with patch('server.app.services.book_service.all_books', return_value=[
            {'id': 1, 'title': 'A', 'stock': 0},
            {'id': 2, 'title': 'B', 'stock': 2},
        ]):
            self.assertEqual([b['id'] for b in available_books()], [2])

    def test_real_repository_reads_seeded_books(self):
        initialise()
        self.assertIn(7, [b['id'] for b in all_books()])

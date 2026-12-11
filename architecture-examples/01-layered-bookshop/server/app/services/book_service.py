from server.app.repositories.book_repo import all_books
from server.app.infrastructure.cache import remember

def available_books():
    def load():
        return [book for book in all_books() if book['stock'] > 0]
    return remember('available-books', load, seconds=5)

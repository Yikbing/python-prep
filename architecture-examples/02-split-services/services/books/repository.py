BOOKS = {7: {'id': 7, 'title': 'Dune', 'price_cents': 1200}}

def find(book_id):
    return BOOKS.get(book_id)

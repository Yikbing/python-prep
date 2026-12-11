from services.orders.book_client import get_book

def quote(book_id, quantity):
    if type(book_id) is not int or type(quantity) is not int or quantity < 1:
        raise ValueError('book_id and a positive integer quantity are required')
    book = get_book(book_id)
    return {'book_id': book_id, 'quantity': quantity,
            'total_cents': book['price_cents'] * quantity}

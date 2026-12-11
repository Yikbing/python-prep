from server.app.services.book_service import available_books

def list_books():
    return 200, available_books()

import { getBooks } from '../api/books.js';

export async function showBooks() {
  const status = document.querySelector('#status');
  const list = document.querySelector('#books');
  try {
    const books = await getBooks();
    list.replaceChildren();
    for (const book of books) {
      const item = document.createElement('li');
      item.textContent = book.title;
      list.append(item);
    }
    status.textContent = `${books.length} available books`;
  } catch (error) {
    status.textContent = error.message;
  }
}

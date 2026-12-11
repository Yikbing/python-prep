export async function getBooks() {
  const response = await fetch('/api/books');
  if (!response.ok) throw new Error(`Could not load books (${response.status})`);
  return response.json();
}

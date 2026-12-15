-- Paid line detail; each result row is one order item.
SELECT o.order_id, c.name, b.title, i.qty, i.unit_price_cents
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN order_items AS i ON i.order_id = o.order_id
JOIN books AS b ON b.book_id = i.book_id
WHERE o.status = 'paid'
ORDER BY o.order_id, b.book_id;

-- Customers without a paid order remain, with a zero count.
SELECT c.name, COUNT(o.order_id) AS paid_orders
FROM customers AS c
LEFT JOIN orders AS o
  ON o.customer_id = c.customer_id AND o.status = 'paid'
GROUP BY c.customer_id, c.name
ORDER BY c.customer_id;

-- Rank books inside each genre. ROW_NUMBER chooses one deterministic winner.
WITH ranked AS (
  SELECT genre, title, list_price_cents,
         ROW_NUMBER() OVER (
           PARTITION BY genre ORDER BY list_price_cents DESC, book_id
         ) AS rn
  FROM books
)
SELECT genre, title, list_price_cents
FROM ranked
WHERE rn = 1
ORDER BY genre;

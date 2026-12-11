# Two separate services

Requires Python 3.10+. Run both commands from this project root, in separate terminals:

1. `python -m services.books.main` (port 8001)
2. `python -m services.orders.main` (port 8002)

In a third PowerShell terminal:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8002/quotes -ContentType application/json -Body '{"book_id":7,"quantity":2}'
```

Expect total_cents 2400. Stop the books service and repeat: orders returns 502.

This demonstrates separate entry points and HTTP communication. A production service would own persistent data, tests, dependency/build configuration and deployment configuration. The small dictionaries and standard-library servers keep those operational concerns out of this local read-only quote demo.

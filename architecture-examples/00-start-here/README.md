# Architecture build companions

Start with 01-layered-bookshop. It combines client-server, layers and a monolithic backend. Follow a browser action through actual files, then change one file at a time.

02-split-services moves a call across an HTTP boundary. 03-queue-worker moves work to a separate process. 04-peer-demo runs the same peer package at both ends. 05-serverless-function replaces a custom server entry point with a managed function handler and deployment template.

Every example is intentionally small. Python servers bind to localhost for local study. Except for optional AWS SAM tooling in example 05, the examples use Python's standard library. Each README lists commands to run from that example's root folder.

Read architecture.html for the folder roles and file-by-file walkthroughs. These examples are generic and contain no application credentials.

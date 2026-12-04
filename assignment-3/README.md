# Assignment 3

**Project Link:** [Citely - RAG Document Q&A](https://github.com/ansu-032/RAG-doc-Q-A)

**Why it was hard:**

1. Balancing the vector searches across all the uploaded files (pdf, docx, markdown) such that the answers used all the right docs with the correct page numbers vs just guessing.

2. Rewriting the follow up questions based on the chat history and making sure the question gets routed to the right place (docsearch, multisearch, or websearch).

3. Running all the pieces (file parse, local embeddings, postgresql/pgvector, minio storage, session clean-up) together without slowing down the api.
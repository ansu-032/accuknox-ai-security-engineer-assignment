# Assignment 2

---

## 1. Self-Rating (LLM, Deep Learning, AI, ML)

- **LLM:** A (Can code independently)
- **Deep Learning:** A (Can code independently)
- **AI:** A (Can code independently)
- **ML:** A (Can code independently)

---

## 2. Key Architectural Components of an LLM-Based Chatbot

### High-Level Approach

The LLM chatbot takes the question from the user, adds some context (previous chats and any docs that may be relevant) and sends this to an LLM which generates a response. The response is then returned to the user.

```mermaid
flowchart LR
    U["User (Chat UI)"] --> API["Backend API"]
    API --> MEM["Chat History"]
    API --> VDB["Vector Database (Documents)"]
    MEM --> PB["Prompt Builder"]
    VDB --> PB
    PB --> LLM["LLM"]
    LLM --> API
    API --> U
```

### Key Components

1. `User Interface` : Where a person inputs and views information; could be a web, mobile or chat application.

2. `Backend` : A system (such as FastAPI) which acts as an intermediary between the UI, databases and the LLM.

3. `Chat History` : A record of recent chat information which allows a bot to refer back to previous discussion and therefore respond to further queries.

4. `Knowledge base and Retrieval (RAG)` : If a chatbot needs to source information from certain documents (such as company guidelines or handbooks), these are broken up into sections, turned into ‘vectors’ and then uploaded to a vector database. Upon receiving a query, only the most pertinent sections are retrieved.

5. `Prompt creation` : The bot’s guidelines, chat history, relevant document sections and the query itself are all amalgamated together to form a prompt which is then supplied to the LLM.

6. `LLM` : An artificial intelligence model (through an external API such as OpenAI/Gemini or internally hosted) which analyses prompts and produces responses.

7. `Data protection and logging` : Simple procedures to ensure data security and suitable responses are provided. Information such as how quickly responses are generated and any issues encountered are also logged.

---

## 3. Vector Databases and Selection for a Hypothetical Problem

### What is a Vector Database?

Normal databases search for exact matches e.g. the word "laptop" or a user id. Someone searching for "portable computer" might be missed.

Vector databases search by meaning:

1. An AI embedding model turns text/images/audio into a list of numbers (a vector). Things with similar meaning have numbers close to each other (e.g. "forgot password", "cannot log in").

2. So when a user asks a question, this gets turned into a vector and the vector db can find the stored item(s) which are closest in meaning.


### Hypothetical problem

**Internal Company Policy Assistant** : A company wants a chatbot where 1000s of employees can ask questions (e.g. “can I use a personal USB drive on my laptop”) regarding IT rules/HR/security policy etc. They want the answer to come back from the internal docs but also want to make sure that the employee sees the answer based upon their permission levels (i.e. what docs are they allowed to see).

**Vector DB chosen and why?**

`PostgreSQL with pgvector` : One DB for everything! User details, permission details, doc metadata and the vector all live within the one PostgreSQL db meaning no extra work needed to sync two different dbs.

- With standard SQL ‘where’ clauses the system can check the users role and therefore only look for the docs they are allowed to see in the same query.

- It will also perform very quickly (tens of thousands/millions of docs/chunks) due to the vector index.

- Postgres is a well-known/reliable db which is easy to backup/deploy so keeps the infrastructure simple/cost-effective


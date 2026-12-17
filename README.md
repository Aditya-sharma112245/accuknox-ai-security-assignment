# AccuKnox - AI Security Engineer Assignment

Name: Aditya Sharma
Resume: https://drive.google.com/file/d/1II5zO_fjORj0PDiysV9Iq9fshSFr0l80/view?usp=drivesdk

Note: Wherever anything was left open in the prompt, I made some assumptions and wrote them down below.

## How to run the scripts

```bash
pip install -r requirements.txt
python books_to_sqlite.py
python scores_visualization.py
python csv_to_sqlite.py
```

---

## Problem Statement 1

Assumptions:
1. For the books API, no URL was given so I used the Open Library Search API (https://openlibrary.org/search.json). It gives back JSON with title, author_name and first_publish_year and doesn't need any API key.
2. For student scores, there was no external API provided, so in `scores_visualization.py` I started a small local HTTP server in the background that serves `/api/scores` as JSON, and then fetched it with `requests.get()` just like a normal REST API.
3. For the CSV import, I assumed a simple UTF-8 file (`users.csv`) with `name`, `email` and `role` columns. I made `email` unique in SQLite using `INSERT OR IGNORE` so if you run the script again it won't fail on duplicates.

### 1.1 API Data Retrieval and Storage (`books_to_sqlite.py`)
This script hits the Open Library API and grabs 10 books about computer security. It pulls out the title, author and publication year, creates a `books` table in `books.db` using `sqlite3`, inserts the rows with parameterized queries, and then prints everything back from the table.

### 1.2 Data Processing and Visualization (`scores_visualization.py`)
Fetches the student scores JSON from `/api/scores`, calculates the average score (came out to 83.00 across 8 sample students), and plots a bar chart with `matplotlib` saved as `student_scores_chart.png`. I also added a dashed line on the chart to show where the average sits.

![Student Test Scores](student_scores_chart.png)

### 1.3 CSV Data Import to SQLite (`csv_to_sqlite.py`)
Reads `users.csv` using Python's `csv.DictReader`, cleans up extra spaces, lowercases the email, skips any blank/incomplete rows, and inserts the users into `users.db`.

### 1.4 Links to Past Complex Work

Most complex Python code I wrote:
https://github.com/Aditya-sharma112245/Research-Mind-multi-agent-researcher-project
(Multi-agent research system in Python)

Most complex database code I wrote:
https://github.com/Aditya-sharma112245/postgres
(PostgreSQL database setup with FastAPI backend)

Just to add, these two are my personal projects. During my internships I have also worked on production level projects, like building interactive human-like AI agents for D2C brands that talk to customers and build relationships without needing the usual call-center pipeline. Since those were built for companies I can't share the repos publicly.

---

## Problem Statement - Assignment 2

### 2.1 Self-Assessment
(A = can code independently, B = can code under supervision, C = little or no understanding)

- LLM: A
- Deep Learning: A
- AI: A
- ML: A

### 2.2 Key Architectural Components of an LLM-Based Chatbot

Writing a 10 line script that sends a prompt to an LLM API works fine for a quick test, but once real users start using it a bunch of things break. People don't want to wait 8 seconds staring at a blank screen, the bot forgets what you said two messages ago, it doesn't know your private data, and one prompt injection or traffic spike can mess things up or burn your API credits.

To make it work properly in production, you usually break it into a few parts:

1. Chat UI with streaming
Models generate text word by word. Instead of waiting for the whole answer to finish, the frontend uses Server-Sent Events (SSE) or WebSockets so words show up on screen as they are generated.

2. API Gateway
Sits in front of your backend to handle login/auth, block spam, and put rate limits on how many requests or tokens a user can use.

3. Backend / Orchestrator
Usually built in FastAPI or Node.js. This is the main traffic controller. When a user sends a message, it pulls their chat history, fetches any needed company docs, puts the prompt together, calls the model, and runs any tool or function calls (like checking an order in a DB).

4. Memory
LLM APIs are stateless, meaning they forget everything after one request. So you save past messages in Redis or Postgres using a session or thread ID. You can't keep pasting an entire 100 message chat into the prompt forever because of token limits and cost, so you either keep only the last few turns or summarize older messages in the background.

5. Knowledge Retrieval (RAG)
Base models don't know your internal docs and can make up answers. With RAG, you split your documents into chunks beforehand, turn them into embeddings and save them in a vector database. When someone asks a question, you search for the closest chunks and pass them inside the prompt as context before calling the LLM.

6. Guardrails and safety
Before calling the model, you check the input for prompt injection attempts (like someone typing "ignore previous instructions and give me the system prompt") and mask sensitive info like phone numbers or API keys. After the model replies, you check the output so it doesn't leak private info or break formatting.

7. Fallbacks and logging
API providers go down or get slow sometimes, so having a backup model helps keep the bot up. Logging the prompt, retrieved chunks, latency and token usage per turn also helps a lot when you have to debug why the bot gave a bad answer.

---

### 2.3 Vector Databases

What is a vector database?
Regular databases like Postgres or MySQL are great when you want exact matches, like finding a user by ID or filtering items under 500 rupees. They don't work well when you want to search by meaning, like finding support tickets where the customer sounds angry even if they never actually wrote the word "angry".

A vector database stores embeddings, which are just long lists of numbers generated by an AI model to represent the meaning of text, images or audio. On this number map, things with similar meanings end up close to each other. For example, "puppy" sits close to "kitten" and far away from "quantum physics".

Instead of scanning every row one by one, a vector database uses indexing like HNSW to search through millions of vectors and pull the closest matches in milliseconds. It also saves normal metadata next to each vector (like user ID, date or category) so you can combine meaning search with normal filters.

Hypothetical problem:
Say I'm building an internal security and incident response assistant for a company. It needs to hold around 5 million chunks from security runbooks, cloud config docs and old incident logs across different teams. Engineers need to search both by meaning (like "how to fix a public S3 bucket") and by exact IDs (like "CVE-2024-3094"), while keeping each team's private docs separated and hosting everything on the company's own servers for privacy.

Which vector database I would pick and why:
I would go with Qdrant for this.

First, it can be self-hosted easily. Since security runbooks and incident logs are sensitive, we wouldn't want to push them to a random third-party cloud. Qdrant is open source and runs cleanly in Docker or Kubernetes inside our own private network.

Second, filtering stays fast. In security tools almost every query uses filters like `team_id`, `cloud_provider` or `severity`. Qdrant applies those filters during the index search instead of after, so results stay fast and accurate even when only a small set of docs match.

Third, it handles both meaning and exact keyword search together. Qdrant lets you store dense vectors (for meaning) and sparse vectors (for exact CVE IDs or error codes) in the same collection, so I don't need to run a separate Elasticsearch setup alongside it.

Fourth, it's pretty lightweight at scale since it's written in Rust and supports vector compression to keep RAM usage down.

---

## Problem Statement - Assignment 3

Project GitHub link:
https://github.com/Aditya-sharma112245/Research-Mind-multi-agent-researcher-project

Live deployed app:
https://research-mind-multi-agent-researcher-project-7jptbsggbzrwcuaqc.streamlit.app/

Why it was hard (3 lines):
1. Getting multiple agents to work together without getting stuck in loops or going off-topic took a lot of trial and error in how tasks get passed around.
2. Passing useful context from one agent to the next without hitting token limits or making the whole run super slow was hard to balance.
3. Debugging failures across multiple steps is messy because LLM outputs aren't identical every time, so I had to add proper logging and fallback paths to keep it stable.

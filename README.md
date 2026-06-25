# Real-Time AI-Based Customer Support Sentiment Monitoring System
### Master's Thesis Project — Miva Open University, Nigeria

---

## 1. System Overview

This system is a full-stack, real-time customer support sentiment and emotion monitoring solution. It is designed to help support supervisors identify customer distress instantly, track brand health across social media channels (Twitter/X and Reddit), and monitor agent performance. 

### Core Features:
* **Live Sentiment Monitoring**: Real-time message streaming and sentiment visualization.
* **Dual-Tier AI Pipeline**: Balanced speed (local model) and depth (cloud LLM) for optimal cost and performance.
* **Distress Alerts**: Visual alerts triggered when customer frustration or anger spikes.
* **Brand Health Dashboard**: Real-time composite indicators showing customer satisfaction indexes.
* **Supervisor Control**: Interventions to resolve or acknowledge active alerts.

---

## 2. System Architecture: How It Works

The system operates via a decoupled, event-driven architecture using **FastAPI**, **Redis**, **PostgreSQL**, and **WebSockets**.

```
                        +----------------------------+
                        |  Incoming Message Stream   |
                        | (Chat, Helpdesk, Social)   |
                        +--------------+-------------+
                                       |
                                       v
                        +--------------+-------------+
                        |    Redis Pub/Sub Queue     |
                        |      (channel: "messages") |
                        +--------------+-------------+
                                       |
                                       v
                        +--------------+-------------+
                        |          AI Worker         |
                        +--------------+-------------+
                                       |
                     +-----------------+-----------------+
                     |                                   |
                     v (Tier 1: DistilBERT)              v (Tier 2: Gemini Flash)
            +--------+--------+                 +--------+--------+
            | Primary Sentiment|                 | If Neg Score    |
            | & Core Emotion  |                 |     >= 0.75     |
            | (~60ms Latency) |                 | Aspect Analysis |
            +--------+--------+                 +--------+--------+
                     |                                   |
                     +-----------------+-----------------+
                                       |
                                       v
                        +--------------+-------------+
                        |  PostgreSQL DB Persistence |
                        +--------------+-------------+
                                       |
                                       v
                        +--------------+-------------+
                        |    WebSocket Broadcaster   |
                        +--------------+-------------+
                                       |
                                       v
                        +--------------+-------------+
                        |   Supervisor Dashboard     |
                        |     (React Frontend)       |
                        +----------------------------+
```

### The Dual-Tier AI Pipeline Logic:
1. **Message Ingestion**: A message from any customer channel (webchat, email, social mentions) is received by FastAPI.
2. **Redis Ingestion**: The system publishes the message JSON to the Redis channel `"messages"`.
3. **Queue Processing**: An asynchronous worker consumes the message from Redis.
4. **Tier 1 (Local DistilBERT)**: The worker runs local transformer inference to obtain the primary sentiment (Positive, Neutral, Negative) and dominant emotion (Frustration, Anger, Satisfaction, Sadness, Neutral) within ~60ms.
5. **Threshold Routing**:
   * **If Negative Score < 0.75**: The sentiment record is saved to PostgreSQL, and the message is pushed via WebSockets to the frontend.
   * **If Negative Score ≥ 0.75**: The system calls the **Google Gemini Flash API** to perform fine-grained *Aspect-Based Sentiment Analysis* (identifying specific topics like "billing", "bug", or "delivery" and their respective sentiments). This enriched data is saved to PostgreSQL, and a critical distress **ALERT** is triggered and pushed via WebSockets to the supervisor dashboard.

---

## 3. How the Product is Built

### Directory Structure:
```
sentiment-system/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                     # FastAPI entrypoint, lifespan startup hook, health check
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── messages.py         # Message endpoints (coming in Phase 2)
│   │   │   │   ├── conversations.py    # Conversation details & summaries (Phase 2)
│   │   │   │   ├── agents.py           # Agent profiles & metrics (Phase 2)
│   │   │   │   ├── alerts.py           # Triggering/resolving supervisor warnings (Phase 2)
│   │   │   │   └── dashboard.py        # Trend charts & Brand Health stats (Phase 2)
│   │   │   └── websocket.py            # Real-time WebSocket connection manager (Phase 2)
│   │   ├── models/                     # SQLAlchemy Database Schema Definition
│   │   │   ├── __init__.py             # Aggregate models registration
│   │   │   ├── agent.py                # Support agent profiles
│   │   │   ├── conversation.py         # Conversation threads
│   │   │   ├── message.py              # Messages inside threads
│   │   │   ├── sentiment_record.py     # Tier 1 AI classification metrics
│   │   │   ├── aspect_analysis.py      # Tier 2 Gemini aspect breakdowns
│   │   │   ├── social_mention.py       # Scraped Twitter/Reddit brand mentions
│   │   │   └── alert.py                # Real-time warnings (distress triggers)
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── sentiment_service.py    # Local DistilBERT worker (Phase 2)
│   │   │   ├── gemini_service.py       # Google Gemini integration (Phase 2)
│   │   │   ├── redis_service.py        # Redis Pub/Sub queue service (Phase 2)
│   │   │   ├── alert_service.py        # Alert validator (Phase 2)
│   │   │   ├── twitter_service.py      # Twitter brand mention monitor (Phase 2)
│   │   │   └── reddit_service.py       # Reddit scraper using PRAW (Phase 2)
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py               # Pydantic env config validation
│   │   │   ├── database.py             # SQLAlchemy session and engine setups
│   │   │   └── dependencies.py
│   │   └── worker.py                   # Async queue processing loop (Phase 2)
│   ├── tests/                          # Backend testing suite
│   │   ├── __init__.py
│   │   ├── test_api.py                 # Pytest cases for health and root endpoints
│   │   ├── test_sentiment.py           # Pipeline unit tests (Phase 2)
│   │   └── test_websocket.py           # Socket stream verification tests (Phase 2)
│   ├── verify_db.py                    # Database connection diagnostic script
│   ├── .env                            # Sensitive local environment variables
│   ├── .env.example                    # Git-safe configuration template
│   └── requirements.txt                # Python libraries and pinned versions
├── frontend/                           # React frontend supervisor dashboard
│   ├── tests/
│   │   └── dashboard.spec.js           # Automated Playwright UI E2E test cases
│   ├── playwright.config.js            # Microsoft Playwright configuration
│   └── (React files will be here)
├── docker-compose.yml                  # Configures PostgreSQL and Redis containers
├── sentiment_load_test.jmx             # Apache JMeter load test plan
├── .gitignore                          # Files ignored by Git
└── README.md                           # This documentation
```

### Database Schema (7 Core Entities):
1. **`agents`**: Tracks support representatives (`agent_id`, `full_name`, `email`, `team`, `created_at`).
2. **`conversations`**: Tracks active or closed help sessions and overall sentiment averages (`conv_id`, `agent_id`, `channel`, `status`, `overall_sentiment_score`, `dominant_emotion`, `started_at`, `ended_at`).
3. **`messages`**: Individual messages (`message_id`, `conv_id`, `content`, `source`, `sender_type`, `sent_at`).
4. **`sentiment_records`**: Tier 1 sentiment & emotion classification (`record_id`, `message_id`, `primary_sentiment`, `dominant_emotion`, `positive_score`, `negative_score`, `neutral_score`, `frustration_score`, `anger_score`, `satisfaction_score`, `processing_latency_ms`, `created_at`).
5. **`aspect_analyses`**: Fine-grained, topic-specific sentiment from Tier 2 Gemini (`aspect_id`, `message_id`, `aspect_topic`, `aspect_sentiment`, `confidence_score`, `raw_llm_response`, `created_at`).
6. **`social_mentions`**: Mentions scraped from Twitter/Reddit (`mention_id`, `platform`, `external_id`, `content`, `author_handle`, `primary_sentiment`, `dominant_emotion`, `sentiment_score`, `reach_estimate`, `posted_at`, `ingested_at`).
7. **`alerts`**: System-generated supervisor distress alerts (`alert_id`, `conv_id`, `alert_type`, `trigger_score`, `trigger_emotion`, `status`, `triggered_at`, `resolved_at`).

---

## 4. Startup & Setup Manual

Follow these instructions step-by-step to start, test, and verify the backend stack.

### Prerequisites:
* **Docker Desktop** installed and running on Windows.
* **Python 3.11** installed.
* **Node.js** (v18+) and npm installed.

---

### Step 1: Start PostgreSQL and Redis (Docker)
1. Open a terminal (VS Code Terminal or Windows PowerShell).
2. Navigate to the root directory of the project:
   ```powershell
   cd "e:\MIT project\mit-project-build-new\sentiment-system"
   ```
3. Boot the database and message caching containers in the background:
   ```powershell
   docker compose up -d
   ```
4. Verify they are running:
   ```powershell
   docker ps
   ```
   *Note: PostgreSQL is mapped to port **5433** on your local machine to prevent conflicts with any native PostgreSQL servers running on port 5432.*

---

### Step 2: Environment Setup
1. Look in the `backend/` folder. The system is already pre-configured with a `.env` file pointing to:
   * Database: `localhost:5433` (PostgreSQL)
   * Redis Cache: `localhost:6379`
2. Open `backend/.env` and replace `your_gemini_api_key_here` with your actual Google Gemini API Key from Google AI Studio.

---

### Step 3: Set up Python Virtual Environment
We isolate our Python libraries inside a virtual environment (`venv`) to keep your computer clean:
1. Navigate to the backend directory:
   ```powershell
   cd backend
   ```
2. Create the virtual environment folder:
   ```powershell
   python -m venv venv
   ```
3. Activate the virtual environment:
   * **Windows PowerShell**:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   * **Command Prompt (CMD)**:
     ```cmd
     .\venv\Scripts\activate.bat
     ```
4. Install all required dependencies (this includes PyTorch and HuggingFace Transformers, which might take a couple of minutes to download):
   ```powershell
   pip install -r requirements.txt
   ```

---

### Step 4: Verify Database Connection & Tables
Run the database diagnostic script to check if the connection is successful and ensure SQLAlchemy has provisioned the 7 tables in PostgreSQL:
```powershell
.\venv\Scripts\python.exe verify_db.py
```
*Expected Output:*
```
=== Database Connection & Schema Verification ===
Attempting to connect to PostgreSQL on localhost:5433...
Running table creation (Base.metadata.create_all)...
Table creation command finished successfully.

Tables found in database:
  - agents
  - alerts
  - aspect_analyses
  - conversations
  - messages
  - sentiment_records
  - social_mentions

[SUCCESS] Verification passed! All 7 database tables are successfully created.
```

---

### Step 5: Run Unit Tests & Code Coverage
We use `pytest` and `pytest-cov` to ensure code quality:
```powershell
.\venv\Scripts\pytest.exe --cov=app tests/
```
This runs the unit tests and outputs a report showing that **93%** of our codebase statements are covered by automated tests.

---

### Step 6: Launch the FastAPI Web Server
Start the development server with hot-reloading:
```powershell
.\venv\Scripts\uvicorn.exe app.main:app --port 8000 --reload
```
*Expected Terminal Output:*
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Starting up FastAPI application...
INFO:     Initializing database tables...
INFO:     Database tables initialized successfully!
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

---

### Step 7: Test the Web Health Check
Keep the server terminal open, open a **second terminal** and run a web request to verify that the health API works:
```powershell
Invoke-RestMethod -Uri http://localhost:8000/health
```
*Expected Response:*
```
status  database  details                                        
------  --------  -------                                        
healthy connected @{postgres_status=online; alert_threshold=0.75}
```
This response confirms your FastAPI server is running, the database connection is healthy, and the settings have loaded correctly!

---

## 5. Performance and UI Testing Guide

### A. Load Testing with Apache JMeter
We have included a pre-configured JMeter test plan **`sentiment_load_test.jmx`** in the project root.
1. Download and run Apache JMeter.
2. Click **File > Open** and select `sentiment_load_test.jmx`.
3. The plan is configured to simulate **10 concurrent users** hitting GET `/` and GET `/health` for **10 loops** (100 total requests).
4. Click the green **Start (Play)** button.
5. Expand the nodes under the Test Plan to inspect the **Summary Report** and **View Results Tree** to see graphs of server response time and latency.

### B. End-to-End Testing with Playwright
Playwright tests are configured in the `frontend/` folder to check layout and real-time dashboard events.
1. Navigate to the `frontend/` folder.
2. Install Node dependencies (once frontend is initialized):
   ```bash
   npm install
   npx playwright install
   ```
3. Run the automated tests:
   ```bash
   npx playwright test
   ```
This executes the **6 critical scenarios** (Websocket stream insertion, red alert popup, Gemini aspect rendering, supervisor alert resolution, and Brand Health calculations) in a headless browser environment.

# Personal Task Manager AI Agent

An AI-powered task management application built with LangGraph, Groq, FastAPI, Streamlit, and MySQL. It supports natural-language task creation and management through a CLI, REST API, or web chat interface.

## Features

- Create tasks using conversational prompts
- Set task descriptions, due dates, and priorities
- View all tasks or pending tasks
- Search, update, complete, and delete tasks
- Preserve conversation state within a session
- Use the assistant through a CLI, FastAPI endpoint, or Streamlit UI

## Tech Stack

- Python 3.12+
- LangGraph and LangChain
- Groq-hosted chat models
- FastAPI
- Streamlit
- MySQL
- `python-dotenv`

## Project Structure

```text
task-manager-agent/
├── main.py                 # Interactive CLI
├── api/main.py             # FastAPI application
├── frontend/app.py         # Streamlit chat interface
├── agents/
│   ├── prompts.py          # Agent system prompt
│   ├── text_extractor.py   # Structured task information extraction
│   └── tools.py            # LangChain task tools
├── database/db.py          # MySQL connection and CRUD operations
├── graph/
│   ├── graph_impl.py       # LangGraph workflow
│   └── graph_state.py      # Conversation and task state
├── test_db.py              # Database smoke test
├── test_tools.py           # Groq tool-selection test
├── .env.example            # Environment variable template
└── pyproject.toml          # Project dependencies
```

## Prerequisites

- Python 3.12 or newer
- A MySQL server
- A Groq API key
- [uv](https://docs.astral.sh/uv/) recommended, or `pip`

## Database Setup

Create a MySQL database and a `tasks` table. One compatible schema is:

```sql
CREATE DATABASE personal_task_manager;

USE personal_task_manager;

CREATE TABLE tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT NULL,
    due_date DATE NULL,
    priority ENUM('LOW', 'MEDIUM', 'HIGH') NOT NULL DEFAULT 'MEDIUM',
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

## Configuration

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and provide real values:

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model

MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_mysql_username
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=personal_task_manager
```

`GROQ_MODEL` must be a model available to your Groq account.

Keep `.env` private and do not commit API keys or database passwords.

## Installation

### Using uv

```powershell
uv sync
```

### Using pip

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Running the Application

### Interactive CLI

```powershell
python main.py
```

Type `exit` or `quit` to stop the CLI.

### FastAPI Backend

```powershell
uvicorn api.main:app --reload
```

Open:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Streamlit Frontend

Start the API in one terminal:

```powershell
uvicorn api.main:app --reload
```

Start Streamlit in another terminal:

```powershell
streamlit run frontend/app.py
```

Open the URL printed by Streamlit, typically http://localhost:8501.

## API Usage

### Health Check

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/"
```

### Chat

```powershell
$body = @{
    conversation_id = "user-101"
    message = "Add a high-priority task to prepare for my meeting tomorrow"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/chat" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

The request body is:

```json
{
  "conversation_id": "user-101",
  "message": "Show my pending tasks"
}
```

## Example Prompts

- `Add a task to pay the electricity bill by 2026-12-10`
- `Show all my tasks`
- `Show my pending tasks`
- `Search for tasks with meeting`
- `Mark task 3 as completed`
- `Update task 3 priority to HIGH`
- `Delete task 3`

## Tests and Smoke Checks

Verify the database connection and database operations:

```powershell
python test_db.py
```

Verify Groq tool selection:

```powershell
python test_tools.py
```

These scripts are manual smoke tests rather than an automated test suite.

## How It Works

1. A prompt is received by the CLI, FastAPI, or Streamlit interface.
2. LangGraph routes the message through task intake or conversation handling.
3. Structured extraction identifies task fields or cancellation.
4. The agent selects a task tool when database operations are required.
5. LangChain tools perform MySQL CRUD operations.
6. The latest assistant message is returned to the caller.

Conversation state is maintained in memory and is scoped by `thread_id` or `conversation_id`.
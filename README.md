# SJCEM College Assistant Chatbot

A **Streamlit + LangChain + ChromaDB** AI chatbot for **St. John College of Engineering & Management (SJCEM), Palghar** (B.Tech AI&ML department focus). It answers student questions using the provided college knowledge base in `data/college_info.txt`.

## Features

- College-branded chat UI (blue/white theme)
- Chat history in-session
- Suggested question buttons
- Clear chat button
- Retrieval-Augmented Generation (RAG) using **ChromaDB**
- Uses **Gemini (Google Generative AI)** via API key from environment variables

## Folder structure

```
college-chatbot/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── college_info.txt
```

## Setup (Windows)

### 1) Create a virtual environment (recommended)

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Set your Gemini API key (DO NOT hardcode it)

PowerShell:

```powershell
$env:GOOGLE_API_KEY="YOUR_GEMINI_API_KEY"
```

CMD:

```bat
set GOOGLE_API_KEY=YOUR_GEMINI_API_KEY
```

### 4) Run the app

```bash
streamlit run app.py
```

## Deploy for free on Streamlit Community Cloud

- Push this folder to a GitHub repo.
- In Streamlit Cloud:
  - **App file**: `college-chatbot/app.py`
  - **Python requirements**: `college-chatbot/requirements.txt`
  - **Secrets**: add `GOOGLE_API_KEY` in Streamlit Cloud Secrets.

## If Streamlit asks for an email in the terminal

Some Streamlit versions show an onboarding prompt in the terminal which can break non-interactive runs.
To skip it, run:

```powershell
$env:STREAMLIT_SUPPRESS_CONFIG_WARNINGS="1"
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS="false"
python -m streamlit run app.py
```

## Sample questions to test

- What are the fees for B.Tech AI&ML and hostel/library?
- When are the mid sem and end sem exams?
- What is the result date and backlog exam schedule?
- How can I apply and what are the admission deadlines?
- What are the college and library timings?
- Give me hostel details and contact email.
- What is the admission office phone number?


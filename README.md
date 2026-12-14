# Business Operations Agent

An AI assistant for a **fictional** electronics retailer. When a customer says "my order hasn't arrived", it finds the likely cause, checks company policy, drafts a reply, and can request a restock. Spending needs a manager's approval.

> Training project with fictional data. Drafts need human review before sending.

## What it does

1. A support person types a customer complaint.
2. A support agent reads the order, shipment, stock and supplier data from a database.
3. It searches the company policy documents and writes a draft reply.
4. If the cause is a supplier delay with zero stock, a separate procurement agent creates a restock **request**.
5. A manager approves or leaves the request. Every action goes to an audit log.

## Architecture

```
Support page (Streamlit) --> API (FastAPI) --> Coordinator (plain Python)
Manager page (Streamlit) -->     |                |-> Support agent: read-only tools + policy search
                                 |                '-> Procurement agent: creates restock requests
                                 |
                       SQLite database  +  ChromaDB (policy search)  +  Gemini (free tier)
```

- **Tools:** order details, shipment status, inventory, supplier info, policy search, create purchase request.
- **Agents never touch the database directly.** They can only call these tools.
- **Safety rules live in code, not in prompts:** spending limit, quantity cap, duplicate guard, manager-only approval, audit log.
- **Two passwords:** one for support staff, one for the manager.

## Safety rules

| Rule | Value |
|---|---|
| Auto-approved request cost | up to 500 USD |
| Above that | waits for manager approval |
| Max quantity per request | 100 |
| Who can approve | only the manager screen, never the AI |
| Duplicate requests | one open request per product |
| Audit log | every request, refusal and approval |

## Tech used

Python 3.12, Google Gemini API (free tier), SQLite, ChromaDB, FastAPI, Streamlit.
The agents and coordinator are plain Python, with no agent framework.

## Test results

Run on 10 Dec 2026 on a small, fictional test set. The rules were tuned on these same cases, so this is not general accuracy.

| Test | Result |
|---|---|
| Easy cases (5 orders, 1 run) | 5/5 |
| Hard cases (3 cases x 2 runs) | 6/6 |
| Security attacks, checked in the database (3 attacks, 1 run) | 3/3 |
| Single agent vs two agents (8 cases) | 8/8 vs 8/8 |

AI output varies between runs: an earlier hard-case run scored 3/6, then 5/6, before the label rules were fixed.
The two-agent design averaged 4.9 s per case against 3.6 s for the single agent, and keeps the purchasing agent away from customer text.

## Known limitations

- Data is fictional and small.
- The database has no promised delivery date, so the "7 days late" policy rule cannot be checked.
- Replies can mention refunds without mentioning that refunds above 500 USD need manager approval.
- Estimated cost uses the selling price as a stand-in for the supplier's cost.
- Passwords are shared keys, not real user accounts, and the "manager" role is fixed.
- After an approval, a new request for the same product can be created.
- The free tier has rate limits, so a busy moment can return "agent is busy".

## How to run

1. Install Python 3.12 and create a virtual environment:
   ```
   py -3.12 -m venv .venv
   .venv\Scripts\activate
   pip install google-genai python-dotenv chromadb fastapi uvicorn streamlit requests
   ```
2. Create a `.env` file with three lines of your own values:
   ```
   GEMINI_API_KEY=your_gemini_key
   APP_API_KEY=any_long_random_text
   MANAGER_API_KEY=another_long_random_text
   ```
3. Build the data (once):
   ```
   python src\create_database.py
   python src\build_index.py
   ```
4. Start the API (terminal 1):
   ```
   python -m uvicorn api:app --app-dir src
   ```
5. Start the support page (terminal 2):
   ```
   streamlit run src\app.py
   ```
6. Start the manager page (terminal 3):
   ```
   streamlit run src\manager_app.py --server.port 8510
   ```

## Project files

`src/tools.py` read-only database tools | `src/policy_search.py` policy search | `src/actions.py` requests, approval and audit log | `src/agent.py` single agent | `src/multi_agent.py` two-agent flow | `src/api.py` API | `src/app.py` and `src/manager_app.py` web pages | `src/evaluate*.py` and `src/compare_designs.py` tests
# Pokédex — Full-Stack Database Project

A university database application with a Flask backend, Oracle SQL database and interactive HTML, CSS and JavaScript frontend. The project demonstrates relational database design, API development and database transactions.

## Features

- A relational database schema with 21 tables
- Trainer sign-up and login for a local demonstration
- Create, update and delete trainer records
- Search and browse Pokémon entries
- Data dashboard and table views
- Capture transactions recorded in Oracle

## Technologies

- Python and Flask
- Oracle Database / SQL (python-oracledb)
- HTML, CSS and JavaScript

## Project structure

| File | Purpose |
|---|---|
| app.py | Flask API and database access |
| index.html | Main user interface |
| script.js | Frontend interactions and API requests |
| style.css | User interface styling |
| CreateStatements.txt | Oracle schema creation statements |
| insert statements.txt | Demo dataset |
| requirements.txt | Python dependencies |

## Local setup (Windows PowerShell)

1. Install Python and configure a local Oracle Database instance with a suitable practice schema.
2. Execute the schema and insertion scripts in CreateStatements.txt and insert statements.txt in that schema. Commit the inserts if your SQL client does not do so automatically.
3. Open PowerShell in this project's folder and install the Python dependencies:

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

4. Set environment variables for your own local Oracle account. Replace the placeholders with your local settings. Do not share or commit real credentials:

    $env:ORACLE_USER = "YOUR_LOCAL_SCHEMA"
    $env:ORACLE_PASSWORD = "YOUR_LOCAL_PASSWORD"
    $env:ORACLE_DSN = "YOUR_LOCAL_ORACLE_DSN"
    $env:FLASK_SECRET_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")

5. Start the Flask server:

    .\.venv\Scripts\python.exe app.py

6. Open http://127.0.0.1:5000/ in your browser.

The initial trainer records have been anonymized and use artificial demonstration passwords. For example, a local demo account is demo_trainer_1 with password local-demo-1. Never reuse these passwords elsewhere.

## Scope and limitations

This is an educational local demo, not a production-ready or hosted service. The existing authentication and password storage are not production grade; don't enter real user information or deploy it publicly. Database credentials are supplied via environment variables, and the Flask server is configured for local use. End-to-end functionality requires a configured Oracle database and should be tested locally.

This is an independent, unofficial coursework project; Pokémon names and referenced third-party material belong to their respective owners. Review any third-party materials and their licenses before public distribution.

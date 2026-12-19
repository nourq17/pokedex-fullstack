
## Local Setup (Windows PowerShell)

### 1. Database Setup

Configure a local Oracle Database instance and execute the following scripts:

- `CreateStatements.txt`
- `insert statements.txt`

### 2. Install Dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Configure Environment Variables

```powershell
$env:ORACLE_USER = "YOUR_LOCAL_SCHEMA"
$env:ORACLE_PASSWORD = "YOUR_LOCAL_PASSWORD"
$env:ORACLE_DSN = "YOUR_LOCAL_ORACLE_DSN"
$env:FLASK_SECRET_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
```

Use your local database credentials. Never commit actual credentials.

### 4. Run the Application

```powershell
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000/ in your browser.

### Demo Account

- Username: `demo_trainer_1`
- Password: `local-demo-1`

This account is intended for local testing only.


## Scope and limitations

This is an educational local demo, not a production-ready or hosted service. The existing authentication and password storage are not production grade; don't enter real user information or deploy it publicly. Database credentials are supplied via environment variables, and the Flask server is configured for local use. End-to-end functionality requires a configured Oracle database and should be tested locally.

This is an independent, unofficial coursework project; Pokémon names and referenced third-party material belong to their respective owners. Review any third-party materials and their licenses before public distribution.

# WattWise — Transparent Electricity Sub-Metering Audit Platform

**Proponent:** Daniel Ken A. Paumba  
**Tech Stack:** Python (Flask) · MySQL 8.0 (InnoDB) · Firebase Cloud Messaging (FCM) · HTML5 / CSS3 / JavaScript

WattWise is a web-based platform that enables tenants and landlords to record electricity sub-meter bills, compare charged rates against official ERC-approved Distribution Utility (DU) rate schedules (e.g., VECO, Meralco, MECO), automatically flag overcharges beyond a configurable tolerance, and resolve billing disputes through atomic two-actor MySQL transactions.

---

## Core Website UI Requirements

| Requirement | Route | Description |
|---|---|---|
| **Registration** | `/register` | Tenant or Landlord account creation with password hashing and atomic profile insertion |
| **Login** | `/login` | Role-aware authentication against `USER_ACCOUNT` |
| **Display Interfaces** | `/dashboard`, `/bills`, `/rates`, `/disputes` | Live MySQL retrieval, KPI cards, search/filter, official DU rates, and dispute logs |
| **Data Entry (1)** | `/bills/new` | Captures sub-meter bill fields with live kWh & total calculation and inserts into `SUBMETER_BILL` |
| **Update (1)** | `/bills/<id>/edit` | Edits existing bill readings/rates and saves recalculated totals to MySQL |
| **Delete (1)** | `/bills/<id>/delete` | Confirmation screen displaying linked audit/dispute counts before cascade deletion |
| **Transaction (1 — 2 Actors)** | `/transactions` | **Tenant ↔ Landlord** atomic `BEGIN / COMMIT / ROLLBACK` transactions across `AUDIT`, `DISPUTE`, `DISPUTE_EVENT`, and `SUBMETER_BILL` |
| **Alerts (Firebase FCM)** | `/notifications` | Push notification status, device token registration (`USER_DEVICE_TOKEN`), and `NOTIFICATION_LOG` |

---

## Two-Actor ACID Transaction Workflow (`/transactions`)

1. **Actor 1 — Tenant (`POST /transactions/file-dispute`):**
   - Locks the target `SUBMETER_BILL` row (`SELECT ... FOR UPDATE`), recomputes expected cost against the selected `DU_RATE_SCHEDULE`, and atomically inserts into `AUDIT`, `DISPUTE`, and `DISPUTE_EVENT` (`ACTOR_ROLE = 'TENANT'`).
2. **Actor 2 — Landlord (`POST /transactions/resolve-dispute`):**
   - Locks the `DISPUTE` row, updates `DISPUTE` status/resolution notes, optionally adjusts `SUBMETER_BILL` to the official DU rate, and logs `DISPUTE_EVENT` (`ACTOR_ROLE = 'LANDLORD'`).
   - Rolls back all changes automatically if any step fails.

---

## Project Structure

```text
WattWise/
├── app.py                  # Flask application, auth, CRUD routes, and ACID transactions
├── config.py               # Environment configuration loader
├── db.py                   # PyMySQL connection helper
├── firebase_service.py     # Firebase Cloud Messaging (FCM) service (live + simulated fallback)
├── init_db.py              # Initializes MySQL schema, reference rates, and demo accounts
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template (safe for Git)
├── DOCUMENTATION.md        # Complete project documentation (Cover Page through Developer Profile)
├── database/
│   ├── schema.sql          # 18-table InnoDB MySQL schema
│   └── seed.sql            # Official DU, customer class, and rate schedule seed data
├── static/
│   ├── css/style.css       # Responsive UI stylesheet
│   └── firebase-messaging-sw.js
└── templates/              # Jinja2 HTML templates
```

---

## Local Setup & Run (Windows PowerShell)

1. **Install dependencies:**
   ```powershell
   python -m pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   ```powershell
   Copy-Item .env.example .env
   ```
   Edit `.env` and set your MySQL credentials (`MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DB=wattwise_db`).

3. **Initialize MySQL database & demo data:**
   ```powershell
   python init_db.py
   ```

4. **Start the application:**
   ```powershell
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

---

## Demo Login Accounts

| Role | Email | Password |
|---|---|---|
| **Tenant** | `tenant@wattwise.ph` | `Tenant123!` |
| **Landlord** | `landlord@wattwise.ph` | `Landlord123!` |
| **Admin** | `admin@wattwise.ph` | `Admin123!` |

---

## Documentation

Full project documentation (Cover Page, Concept Paper, Problem, Solution, Features, Objectives, Program Workflow, Market Validation Questionnaire, Technology Stack, Crow's Foot ERD, Data Dictionary, Core UI, and Developer's Profile) is available in [DOCUMENTATION.md](DOCUMENTATION.md).

# WattWise — Python + MySQL Web Application

A web-based platform for auditing and verifying tenant electricity sub-metering charges against official ERC-approved Distribution Utility (DU) rates.

## Core UI Included
1. **Registration** (`/register`) — Tenant or Landlord signup (atomic MySQL transaction)
2. **Login** (`/login`) — Role-aware authentication against `USER_ACCOUNT`
3. **Display Interfaces** (`/dashboard`, `/bills`, `/rates`, `/disputes`) — Live MySQL retrieval, KPI cards, search & filter
4. **Data Entry** (`/bills/new`) — Record new sub-meter bill with live kWh & total calculation
5. **Update** (`/bills/<id>/edit`) — Edit and recalculate existing sub-meter bills
6. **Delete** (`/bills/<id>/delete`) — Confirmation-guarded delete from MySQL
7. **Transaction (2 Actors: Tenant ↔ Landlord)** (`/transactions`) — Atomic `BEGIN / COMMIT / ROLLBACK` across `AUDIT`, `DISPUTE`, `DISPUTE_EVENT`, and `SUBMETER_BILL`

Complete required documentation is in [DOCUMENTATION.md](DOCUMENTATION.md).

## Setup & Run (Windows PowerShell)

1. **Install Python dependencies:**
   ```powershell
   python -m pip install -r requirements.txt
   ```

2. **Configure MySQL credentials:**
   Copy `.env.example` to `.env` and update `MYSQL_USER` / `MYSQL_PASSWORD`:
   ```powershell
   Copy-Item .env.example .env
   ```

3. **Initialize MySQL database & demo data:**
   Make sure MySQL Server 8.0 is running, then run:
   ```powershell
   python init_db.py
   ```

4. **Start the Flask web app:**
   ```powershell
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

## Demo Accounts (created by `init_db.py`)
| Role | Email | Password |
|---|---|---|
| **Tenant** | `tenant@wattwise.ph` | `Tenant123!` |
| **Landlord** | `landlord@wattwise.ph` | `Landlord123!` |
| **Admin** | `admin@wattwise.ph` | `Admin123!` |

## Optional: Enable Live Firebase Cloud Messaging (Push Notifications)
WattWise works in **simulated/logged mode** out of the box (saving every alert to `NOTIFICATION_LOG`). To enable live browser push notifications:
1. Create a project in the [Firebase Console](https://console.firebase.google.com/).
2. Go to **Project Settings → Service accounts → Generate new private key**, save it as `firebase-service-account.json` in the project root (or set `FIREBASE_CREDENTIALS_PATH` in `.env`).
3. Go to **Project Settings → General → Your apps (Web)** and copy the web config values into `.env` (`FIREBASE_API_KEY`, `FIREBASE_AUTH_DOMAIN`, `FIREBASE_PROJECT_ID`, `FIREBASE_STORAGE_BUCKET`, `FIREBASE_MESSAGING_SENDER_ID`, `FIREBASE_APP_ID`).
4. Go to **Project Settings → Cloud Messaging → Web Push certificates**, generate a key pair, and set `FIREBASE_VAPID_KEY` in `.env`.
5. Restart `python app.py`, visit `/notifications`, and click **Enable Browser Push**.

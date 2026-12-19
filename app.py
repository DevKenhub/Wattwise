from datetime import date, datetime
from decimal import Decimal
from functools import wraps
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify,
)
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from db import get_connection, test_connection
from firebase_service import (
    get_firebase_status,
    get_web_config,
    send_to_tokens,
    send_to_topic,
)

app = Flask(__name__)
app.config.from_object(Config)


# ---------------------------------------------------------------------------
# Helpers & Decorators
# ---------------------------------------------------------------------------

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access WattWise.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def safe_float(val, default=0.0):
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def decimal_to_float(value):
    if isinstance(value, Decimal):
        return float(value)
    return value


def _notify_user(user_id, title: str, body: str, data: dict = None) -> dict:
    """Send an FCM notification to a user's registered devices and log it in MySQL."""
    tokens = []
    conn = None
    try:
        conn = get_connection(autocommit=True)
        with conn.cursor() as cur:
            if user_id:
                cur.execute(
                    "SELECT FCM_TOKEN FROM USER_DEVICE_TOKEN WHERE USER_ID = %s",
                    (user_id,),
                )
                tokens = [row["FCM_TOKEN"] for row in cur.fetchall()]
    except Exception:
        tokens = []
    finally:
        if conn:
            conn.close()

    result = send_to_tokens(tokens, title, body, data=data)
    mode = result.get("mode", "simulated")

    try:
        conn = get_connection(autocommit=True)
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO NOTIFICATION_LOG (USER_ID, TITLE, BODY, CHANNEL, DELIVERY_MODE)
                   VALUES (%s, %s, %s, 'FCM', %s)""",
                (user_id, title[:100], body[:255], mode),
            )
    except Exception:
        pass
    finally:
        if conn:
            conn.close()

    return result


@app.context_processor
def inject_globals():
    return {
        "current_user": {
            "user_id": session.get("user_id"),
            "email": session.get("user_email"),
            "role": session.get("role"),
            "name": session.get("display_name"),
            "tenant_id": session.get("tenant_id"),
            "landlord_id": session.get("landlord_id"),
        } if "user_id" in session else None,
        "now_year": datetime.now().year,
    }


# ---------------------------------------------------------------------------
# Health Check
# ---------------------------------------------------------------------------

@app.route("/favicon.ico")
def favicon():
    return redirect(url_for("static", filename="favicon.svg"))


@app.route("/api/health")
def api_health():
    ok, message = test_connection()
    status_code = 200 if ok else 503
    return jsonify({"status": "ok" if ok else "error", "database": message}), status_code


# ---------------------------------------------------------------------------
# Authentication: Registration & Login
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        role = request.form.get("role", "TENANT").upper().strip()
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        phone = request.form.get("phone", "").strip() or None
        tin = request.form.get("tin", "").strip() or None
        unit_id = request.form.get("unit_id") or None
        move_in_date = request.form.get("move_in_date") or date.today().isoformat()

        if role not in ("TENANT", "LANDLORD"):
            flash("Please select a valid role (Tenant or Landlord).", "danger")
            return redirect(url_for("register"))
        if not full_name or not email or not password:
            flash("Full name, email, and password are required.", "danger")
            return redirect(url_for("register"))
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))
        if len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
            return redirect(url_for("register"))

        conn = None
        try:
            conn = get_connection(autocommit=False)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT USER_ID FROM USER_ACCOUNT WHERE USER_EMAIL = %s",
                    (email,),
                )
                if cur.fetchone():
                    flash("An account with that email already exists.", "danger")
                    return redirect(url_for("register"))

                pw_hash = generate_password_hash(password)
                cur.execute(
                    """INSERT INTO USER_ACCOUNT (USER_EMAIL, PASSWORD_HASH, ROLE, IS_ACTIVE)
                       VALUES (%s, %s, %s, 'Y')""",
                    (email, pw_hash, role),
                )
                user_id = cur.lastrowid

                if role == "TENANT":
                    cur.execute(
                        """INSERT INTO TENANT (USER_ID, UNIT_ID, TENANT_NAME, TENANT_EMAIL, MOVE_IN_DATE)
                           VALUES (%s, %s, %s, %s, %s)""",
                        (user_id, unit_id, full_name, email, move_in_date),
                    )
                else:
                    cur.execute(
                        """INSERT INTO LANDLORD (USER_ID, LANDLORD_NAME, LANDLORD_EMAIL, LANDLORD_PHONE, TIN)
                           VALUES (%s, %s, %s, %s, %s)""",
                        (user_id, full_name, email, phone, tin),
                    )

            conn.commit()
            flash("Registration successful! You can now sign in.", "success")
            return redirect(url_for("login"))
        except Exception as exc:
            if conn:
                conn.rollback()
            flash(f"Registration failed (transaction rolled back): {exc}", "danger")
        finally:
            if conn:
                conn.close()

    # Load available units for tenant registration dropdown
    units = []
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                """SELECT u.UNIT_ID, u.UNIT_NUMBER, u.UNIT_TYPE, p.PROPERTY_NAME
                   FROM UNIT u
                   JOIN PROPERTY p ON u.PROPERTY_ID = p.PROPERTY_ID
                   ORDER BY p.PROPERTY_NAME, u.UNIT_NUMBER"""
            )
            units = cur.fetchall()
        conn.close()
    except Exception:
        pass

    return render_template("register.html", units=units, today=date.today().isoformat())


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = None
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT USER_ID, USER_EMAIL, PASSWORD_HASH, ROLE, IS_ACTIVE
                       FROM USER_ACCOUNT
                       WHERE USER_EMAIL = %s""",
                    (email,),
                )
                user = cur.fetchone()

                if not user or not check_password_hash(user["PASSWORD_HASH"], password):
                    flash("Invalid email or password.", "danger")
                    return render_template("login.html")

                if user["IS_ACTIVE"] != "Y":
                    flash("Your account is inactive. Please contact the administrator.", "warning")
                    return render_template("login.html")

                display_name = user["USER_EMAIL"]
                tenant_id = None
                landlord_id = None

                if user["ROLE"] == "TENANT":
                    cur.execute(
                        "SELECT TENANT_ID, TENANT_NAME FROM TENANT WHERE USER_ID = %s",
                        (user["USER_ID"],),
                    )
                    t = cur.fetchone()
                    if t:
                        tenant_id = t["TENANT_ID"]
                        display_name = t["TENANT_NAME"]
                elif user["ROLE"] == "LANDLORD":
                    cur.execute(
                        "SELECT LANDLORD_ID, LANDLORD_NAME FROM LANDLORD WHERE USER_ID = %s",
                        (user["USER_ID"],),
                    )
                    l = cur.fetchone()
                    if l:
                        landlord_id = l["LANDLORD_ID"]
                        display_name = l["LANDLORD_NAME"]
                elif user["ROLE"] == "ADMIN":
                    cur.execute(
                        "SELECT ADMIN_NAME FROM ADMIN WHERE USER_ID = %s",
                        (user["USER_ID"],),
                    )
                    a = cur.fetchone()
                    if a:
                        display_name = a["ADMIN_NAME"]

            session.clear()
            session["user_id"] = user["USER_ID"]
            session["user_email"] = user["USER_EMAIL"]
            session["role"] = user["ROLE"]
            session["display_name"] = display_name
            session["tenant_id"] = tenant_id
            session["landlord_id"] = landlord_id

            flash(f"Welcome back, {display_name}!", "success")
            return redirect(url_for("dashboard"))
        except Exception as exc:
            flash(f"Database connection error: {exc}", "danger")
        finally:
            if conn:
                conn.close()

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Display Interface: Dashboard
# ---------------------------------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS cnt FROM SUBMETER_BILL")
            total_bills = cur.fetchone()["cnt"]

            cur.execute("SELECT COUNT(*) AS cnt FROM AUDIT WHERE OVERCHARGE_FLAG = 'Y'")
            flagged_audits = cur.fetchone()["cnt"]

            cur.execute("SELECT COUNT(*) AS cnt FROM DISPUTE WHERE DISPUTE_STATUS IN ('OPEN', 'IN_REVIEW')")
            open_disputes = cur.fetchone()["cnt"]

            cur.execute("SELECT COALESCE(SUM(VARIANCE_AMOUNT), 0) AS total_overcharge FROM AUDIT WHERE OVERCHARGE_FLAG = 'Y'")
            total_overcharge = float(cur.fetchone()["total_overcharge"] or 0)

            cur.execute(
                """SELECT sb.SUB_BILL_ID, t.TENANT_NAME, l.LANDLORD_NAME, u.UNIT_NUMBER,
                          p.PROPERTY_NAME, sb.BILLING_PERIOD_START, sb.BILLING_PERIOD_END,
                          sb.KWH_CONSUMED, sb.CHARGED_RATE_PER_KWH, sb.CHARGED_TOTAL,
                          sb.DATE_ISSUED,
                          a.AUDIT_ID, a.AUDIT_STATUS, a.VARIANCE_AMOUNT, a.OVERCHARGE_FLAG
                   FROM SUBMETER_BILL sb
                   JOIN TENANT t ON sb.TENANT_ID = t.TENANT_ID
                   JOIN LANDLORD l ON sb.LANDLORD_ID = l.LANDLORD_ID
                   JOIN UNIT u ON sb.UNIT_ID = u.UNIT_ID
                   JOIN PROPERTY p ON u.PROPERTY_ID = p.PROPERTY_ID
                   LEFT JOIN AUDIT a ON a.AUDIT_ID = (
                       SELECT MAX(a2.AUDIT_ID) FROM AUDIT a2 WHERE a2.SUB_BILL_ID = sb.SUB_BILL_ID
                   )
                   ORDER BY sb.SUB_BILL_ID DESC
                   LIMIT 8"""
            )
            recent_bills = cur.fetchall()

            cur.execute(
                """SELECT r.RATE_ID, r.DU_CODE, du.DU_NAME, r.CLASS_CODE, cc.CLASS_NAME,
                          r.RATE_PER_KWH, r.EFFECTIVE_DATE, r.SOURCE_REF, r.IS_CURRENT
                   FROM DU_RATE_SCHEDULE r
                   JOIN DISTRIBUTION_UTILITY du ON r.DU_CODE = du.DU_CODE
                   JOIN CUSTOMER_CLASS cc ON r.CLASS_CODE = cc.CLASS_CODE
                   WHERE r.IS_CURRENT = 'Y'
                   ORDER BY r.DU_CODE, r.CLASS_CODE"""
            )
            active_rates = cur.fetchall()

            cur.execute(
                """SELECT d.DISPUTE_ID, d.DISPUTE_STATUS, d.FILED_TO, d.DATE_FILED,
                          t.TENANT_NAME, l.LANDLORD_NAME, a.VARIANCE_AMOUNT, a.SUB_BILL_ID
                   FROM DISPUTE d
                   JOIN AUDIT a ON d.AUDIT_ID = a.AUDIT_ID
                   JOIN TENANT t ON d.TENANT_ID = t.TENANT_ID
                   JOIN LANDLORD l ON d.LANDLORD_ID = l.LANDLORD_ID
                   ORDER BY d.DISPUTE_ID DESC
                   LIMIT 5"""
            )
            recent_disputes = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "dashboard.html",
        stats={
            "total_bills": total_bills,
            "flagged_audits": flagged_audits,
            "open_disputes": open_disputes,
            "total_overcharge": total_overcharge,
        },
        recent_bills=recent_bills,
        active_rates=active_rates,
        recent_disputes=recent_disputes,
    )


# ---------------------------------------------------------------------------
# Display Interface: All Sub-Meter Bills
# ---------------------------------------------------------------------------

@app.route("/bills")
@login_required
def list_bills():
    q = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "").strip().upper()

    sql = """SELECT sb.SUB_BILL_ID, t.TENANT_NAME, l.LANDLORD_NAME, u.UNIT_NUMBER,
                    p.PROPERTY_NAME, sb.BILLING_PERIOD_START, sb.BILLING_PERIOD_END,
                    sb.PREV_READING, sb.CURR_READING, sb.KWH_CONSUMED,
                    sb.CHARGED_RATE_PER_KWH, sb.CHARGED_TOTAL, sb.DATE_ISSUED,
                    sb.BILL_FILE_REF,
                    a.AUDIT_ID, a.AUDIT_STATUS, a.EXPECTED_AMOUNT,
                    a.VARIANCE_AMOUNT, a.VARIANCE_PCT, a.OVERCHARGE_FLAG
             FROM SUBMETER_BILL sb
             JOIN TENANT t ON sb.TENANT_ID = t.TENANT_ID
             JOIN LANDLORD l ON sb.LANDLORD_ID = l.LANDLORD_ID
             JOIN UNIT u ON sb.UNIT_ID = u.UNIT_ID
             JOIN PROPERTY p ON u.PROPERTY_ID = p.PROPERTY_ID
             LEFT JOIN AUDIT a ON a.AUDIT_ID = (
                 SELECT MAX(a2.AUDIT_ID) FROM AUDIT a2 WHERE a2.SUB_BILL_ID = sb.SUB_BILL_ID
             )
             WHERE 1=1"""
    params = []

    if q:
        like = f"%{q}%"
        sql += " AND (t.TENANT_NAME LIKE %s OR l.LANDLORD_NAME LIKE %s OR p.PROPERTY_NAME LIKE %s OR u.UNIT_NUMBER LIKE %s)"
        params.extend([like, like, like, like])

    if status_filter == "FLAGGED":
        sql += " AND a.AUDIT_STATUS = 'FLAGGED'"
    elif status_filter == "OK":
        sql += " AND a.AUDIT_STATUS = 'OK'"
    elif status_filter == "UNAUDITED":
        sql += " AND a.AUDIT_ID IS NULL"

    sql += " ORDER BY sb.SUB_BILL_ID DESC"

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            bills = cur.fetchall()
    finally:
        conn.close()

    return render_template("bills.html", bills=bills, q=q, status_filter=status_filter)


# ---------------------------------------------------------------------------
# Data Entry Interface: Create New Sub-Meter Bill
# ---------------------------------------------------------------------------

def _load_bill_form_options(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT TENANT_ID, TENANT_NAME, UNIT_ID FROM TENANT ORDER BY TENANT_NAME")
        tenants = cur.fetchall()
        cur.execute("SELECT LANDLORD_ID, LANDLORD_NAME FROM LANDLORD ORDER BY LANDLORD_NAME")
        landlords = cur.fetchall()
        cur.execute(
            """SELECT u.UNIT_ID, u.UNIT_NUMBER, p.PROPERTY_NAME, p.LANDLORD_ID
               FROM UNIT u
               JOIN PROPERTY p ON u.PROPERTY_ID = p.PROPERTY_ID
               ORDER BY p.PROPERTY_NAME, u.UNIT_NUMBER"""
        )
        units = cur.fetchall()
        cur.execute(
            """SELECT RATE_ID, DU_CODE, CLASS_CODE, RATE_PER_KWH, SOURCE_REF
               FROM DU_RATE_SCHEDULE
               WHERE IS_CURRENT = 'Y'
               ORDER BY DU_CODE, CLASS_CODE"""
        )
        rates = cur.fetchall()
    return tenants, landlords, units, rates


@app.route("/bills/new", methods=["GET", "POST"])
@login_required
def create_bill():
    if request.method == "POST":
        tenant_id = request.form.get("tenant_id")
        landlord_id = request.form.get("landlord_id")
        unit_id = request.form.get("unit_id")
        period_start = request.form.get("billing_period_start")
        period_end = request.form.get("billing_period_end")
        prev_reading = safe_float(request.form.get("prev_reading"))
        curr_reading = safe_float(request.form.get("curr_reading"))
        charged_rate = safe_float(request.form.get("charged_rate_per_kwh"))
        date_issued = request.form.get("date_issued") or date.today().isoformat()
        bill_file_ref = request.form.get("bill_file_ref", "").strip() or None

        if curr_reading < prev_reading:
            flash("Current meter reading must be greater than or equal to previous reading.", "danger")
            return redirect(url_for("create_bill"))
        if charged_rate <= 0:
            flash("Charged rate per kWh must be greater than zero.", "danger")
            return redirect(url_for("create_bill"))

        kwh_consumed = round(curr_reading - prev_reading, 2)
        charged_total = round(kwh_consumed * charged_rate, 2)

        conn = None
        try:
            conn = get_connection(autocommit=False)
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO SUBMETER_BILL
                       (TENANT_ID, LANDLORD_ID, UNIT_ID, BILLING_PERIOD_START, BILLING_PERIOD_END,
                        PREV_READING, CURR_READING, KWH_CONSUMED, CHARGED_RATE_PER_KWH,
                        CHARGED_TOTAL, BILL_FILE_REF, DATE_ISSUED)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (
                        tenant_id,
                        landlord_id,
                        unit_id,
                        period_start,
                        period_end,
                        prev_reading,
                        curr_reading,
                        kwh_consumed,
                        charged_rate,
                        charged_total,
                        bill_file_ref,
                        date_issued,
                    ),
                )
                new_id = cur.lastrowid
            conn.commit()
            flash(f"Sub-meter bill #{new_id} saved ({kwh_consumed:.2f} kWh, ₱{charged_total:,.2f}).", "success")
            return redirect(url_for("list_bills"))
        except Exception as exc:
            if conn:
                conn.rollback()
            flash(f"Failed to save sub-meter bill: {exc}", "danger")
        finally:
            if conn:
                conn.close()

    conn = get_connection()
    try:
        tenants, landlords, units, rates = _load_bill_form_options(conn)
    finally:
        conn.close()

    return render_template(
        "bill_form.html",
        mode="create",
        bill=None,
        tenants=tenants,
        landlords=landlords,
        units=units,
        rates=rates,
        today=date.today().isoformat(),
    )


# ---------------------------------------------------------------------------
# Update Interface: Edit Existing Sub-Meter Bill
# ---------------------------------------------------------------------------

@app.route("/bills/<int:sub_bill_id>/edit", methods=["GET", "POST"])
@login_required
def edit_bill(sub_bill_id: int):
    conn = get_connection(autocommit=False)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM SUBMETER_BILL WHERE SUB_BILL_ID = %s", (sub_bill_id,))
            bill = cur.fetchone()
            if not bill:
                flash(f"Sub-meter bill #{sub_bill_id} was not found.", "warning")
                return redirect(url_for("list_bills"))

        if request.method == "POST":
            tenant_id = request.form.get("tenant_id")
            landlord_id = request.form.get("landlord_id")
            unit_id = request.form.get("unit_id")
            period_start = request.form.get("billing_period_start")
            period_end = request.form.get("billing_period_end")
            prev_reading = safe_float(request.form.get("prev_reading"))
            curr_reading = safe_float(request.form.get("curr_reading"))
            charged_rate = safe_float(request.form.get("charged_rate_per_kwh"))
            date_issued = request.form.get("date_issued") or date.today().isoformat()
            bill_file_ref = request.form.get("bill_file_ref", "").strip() or None

            if curr_reading < prev_reading:
                flash("Current meter reading must be greater than or equal to previous reading.", "danger")
                return redirect(url_for("edit_bill", sub_bill_id=sub_bill_id))
            if charged_rate <= 0:
                flash("Charged rate per kWh must be greater than zero.", "danger")
                return redirect(url_for("edit_bill", sub_bill_id=sub_bill_id))

            kwh_consumed = round(curr_reading - prev_reading, 2)
            charged_total = round(kwh_consumed * charged_rate, 2)

            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE SUBMETER_BILL
                       SET TENANT_ID = %s,
                           LANDLORD_ID = %s,
                           UNIT_ID = %s,
                           BILLING_PERIOD_START = %s,
                           BILLING_PERIOD_END = %s,
                           PREV_READING = %s,
                           CURR_READING = %s,
                           KWH_CONSUMED = %s,
                           CHARGED_RATE_PER_KWH = %s,
                           CHARGED_TOTAL = %s,
                           BILL_FILE_REF = %s,
                           DATE_ISSUED = %s
                       WHERE SUB_BILL_ID = %s""",
                    (
                        tenant_id,
                        landlord_id,
                        unit_id,
                        period_start,
                        period_end,
                        prev_reading,
                        curr_reading,
                        kwh_consumed,
                        charged_rate,
                        charged_total,
                        bill_file_ref,
                        date_issued,
                        sub_bill_id,
                    ),
                )
            conn.commit()
            flash(f"Sub-meter bill #{sub_bill_id} updated successfully.", "success")
            return redirect(url_for("list_bills"))

        tenants, landlords, units, rates = _load_bill_form_options(conn)
        return render_template(
            "bill_form.html",
            mode="edit",
            bill=bill,
            tenants=tenants,
            landlords=landlords,
            units=units,
            rates=rates,
            today=date.today().isoformat(),
        )
    except Exception as exc:
        conn.rollback()
        flash(f"Failed to update sub-meter bill: {exc}", "danger")
        return redirect(url_for("list_bills"))
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Delete Interface: Confirm & Delete Sub-Meter Bill
# ---------------------------------------------------------------------------

@app.route("/bills/<int:sub_bill_id>/delete", methods=["GET", "POST"])
@login_required
def delete_bill(sub_bill_id: int):
    conn = get_connection(autocommit=False)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT sb.*, t.TENANT_NAME, l.LANDLORD_NAME, u.UNIT_NUMBER, p.PROPERTY_NAME,
                          (SELECT COUNT(*) FROM AUDIT a WHERE a.SUB_BILL_ID = sb.SUB_BILL_ID) AS audit_count,
                          (SELECT COUNT(*) FROM DISPUTE d JOIN AUDIT a ON d.AUDIT_ID = a.AUDIT_ID WHERE a.SUB_BILL_ID = sb.SUB_BILL_ID) AS dispute_count
                   FROM SUBMETER_BILL sb
                   JOIN TENANT t ON sb.TENANT_ID = t.TENANT_ID
                   JOIN LANDLORD l ON sb.LANDLORD_ID = l.LANDLORD_ID
                   JOIN UNIT u ON sb.UNIT_ID = u.UNIT_ID
                   JOIN PROPERTY p ON u.PROPERTY_ID = p.PROPERTY_ID
                   WHERE sb.SUB_BILL_ID = %s""",
                (sub_bill_id,),
            )
            bill = cur.fetchone()
            if not bill:
                flash(f"Sub-meter bill #{sub_bill_id} was not found.", "warning")
                return redirect(url_for("list_bills"))

        if request.method == "POST":
            with conn.cursor() as cur:
                cur.execute("DELETE FROM SUBMETER_BILL WHERE SUB_BILL_ID = %s", (sub_bill_id,))
            conn.commit()
            flash(f"Sub-meter bill #{sub_bill_id} and linked records were deleted.", "success")
            return redirect(url_for("list_bills"))

        return render_template("bill_delete.html", bill=bill)
    except Exception as exc:
        conn.rollback()
        flash(f"Failed to delete sub-meter bill: {exc}", "danger")
        return redirect(url_for("list_bills"))
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Display Interface: Official DU Rate Schedules
# ---------------------------------------------------------------------------

@app.route("/rates")
@login_required
def list_rates():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT r.RATE_ID, r.DU_CODE, du.DU_NAME, du.DU_REGION,
                          r.CLASS_CODE, cc.CLASS_NAME, r.RATE_PER_KWH,
                          r.EFFECTIVE_DATE, r.EXPIRY_DATE, r.SOURCE_REF, r.IS_CURRENT
                   FROM DU_RATE_SCHEDULE r
                   JOIN DISTRIBUTION_UTILITY du ON r.DU_CODE = du.DU_CODE
                   JOIN CUSTOMER_CLASS cc ON r.CLASS_CODE = cc.CLASS_CODE
                   ORDER BY r.IS_CURRENT DESC, r.EFFECTIVE_DATE DESC, r.DU_CODE"""
            )
            rates = cur.fetchall()
    finally:
        conn.close()
    return render_template("rates.html", rates=rates)


# ---------------------------------------------------------------------------
# Display Interface: Disputes & Event Trail
# ---------------------------------------------------------------------------

@app.route("/disputes")
@login_required
def list_disputes():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT d.DISPUTE_ID, d.AUDIT_ID, d.DISPUTE_STATUS, d.FILED_TO,
                          d.COMPLAINT_REPORT_REF, d.DATE_FILED, d.DATE_RESOLVED, d.RESOLUTION_NOTES,
                          t.TENANT_NAME, l.LANDLORD_NAME,
                          a.SUB_BILL_ID, a.EXPECTED_AMOUNT, a.CHARGED_AMOUNT, a.VARIANCE_AMOUNT, a.VARIANCE_PCT
                   FROM DISPUTE d
                   JOIN AUDIT a ON d.AUDIT_ID = a.AUDIT_ID
                   JOIN TENANT t ON d.TENANT_ID = t.TENANT_ID
                   JOIN LANDLORD l ON d.LANDLORD_ID = l.LANDLORD_ID
                   ORDER BY d.DISPUTE_ID DESC"""
            )
            disputes = cur.fetchall()

            cur.execute(
                """SELECT EVENT_ID, DISPUTE_ID, EVENT_TYPE, EVENT_DATE, EVENT_NOTES, ACTOR_ROLE
                   FROM DISPUTE_EVENT
                   ORDER BY EVENT_ID DESC
                   LIMIT 20"""
            )
            events = cur.fetchall()
    finally:
        conn.close()
    return render_template("disputes.html", disputes=disputes, events=events)


# ---------------------------------------------------------------------------
# Transaction Interface: ONLY 2 Actors Interaction (TENANT <-> LANDLORD)
# Atomic multi-table ACID transactions across AUDIT, DISPUTE, DISPUTE_EVENT,
# and optionally SUBMETER_BILL.
# ---------------------------------------------------------------------------

@app.route("/transactions")
@login_required
def transactions():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT sb.SUB_BILL_ID, sb.TENANT_ID, t.TENANT_NAME, sb.LANDLORD_ID, l.LANDLORD_NAME,
                          u.UNIT_NUMBER, p.PROPERTY_NAME, sb.BILLING_PERIOD_START, sb.BILLING_PERIOD_END,
                          sb.KWH_CONSUMED, sb.CHARGED_RATE_PER_KWH, sb.CHARGED_TOTAL
                   FROM SUBMETER_BILL sb
                   JOIN TENANT t ON sb.TENANT_ID = t.TENANT_ID
                   JOIN LANDLORD l ON sb.LANDLORD_ID = l.LANDLORD_ID
                   JOIN UNIT u ON sb.UNIT_ID = u.UNIT_ID
                   JOIN PROPERTY p ON u.PROPERTY_ID = p.PROPERTY_ID
                   ORDER BY sb.SUB_BILL_ID DESC"""
            )
            bills = cur.fetchall()

            cur.execute(
                """SELECT r.RATE_ID, r.DU_CODE, r.CLASS_CODE, r.RATE_PER_KWH, r.SOURCE_REF
                   FROM DU_RATE_SCHEDULE r
                   WHERE r.IS_CURRENT = 'Y'
                   ORDER BY r.DU_CODE, r.CLASS_CODE"""
            )
            rates = cur.fetchall()

            cur.execute(
                """SELECT d.DISPUTE_ID, d.DISPUTE_STATUS, d.FILED_TO, d.DATE_FILED,
                          t.TENANT_NAME, l.LANDLORD_NAME,
                          a.SUB_BILL_ID, a.EXPECTED_AMOUNT, a.CHARGED_AMOUNT, a.VARIANCE_AMOUNT,
                          r.RATE_PER_KWH AS OFFICIAL_RATE
                   FROM DISPUTE d
                   JOIN AUDIT a ON d.AUDIT_ID = a.AUDIT_ID
                   JOIN DU_RATE_SCHEDULE r ON a.RATE_ID = r.RATE_ID
                   JOIN TENANT t ON d.TENANT_ID = t.TENANT_ID
                   JOIN LANDLORD l ON d.LANDLORD_ID = l.LANDLORD_ID
                   WHERE d.DISPUTE_STATUS IN ('OPEN', 'IN_REVIEW')
                   ORDER BY d.DISPUTE_ID DESC"""
            )
            active_disputes = cur.fetchall()

            cur.execute(
                """SELECT e.EVENT_ID, e.DISPUTE_ID, e.EVENT_TYPE, e.EVENT_DATE, e.EVENT_NOTES, e.ACTOR_ROLE
                   FROM DISPUTE_EVENT e
                   ORDER BY e.EVENT_ID DESC
                   LIMIT 15"""
            )
            events = cur.fetchall()
    finally:
        conn.close()

    return render_template(
        "transactions.html",
        bills=bills,
        rates=rates,
        active_disputes=active_disputes,
        events=events,
    )


@app.route("/transactions/file-dispute", methods=["POST"])
@login_required
def tx_file_dispute():
    """
    ACTOR 1: TENANT
    Executes a single ACID MySQL transaction spanning 3 tables:
      1) INSERT INTO AUDIT
      2) INSERT INTO DISPUTE
      3) INSERT INTO DISPUTE_EVENT (ACTOR_ROLE='TENANT')
    Rolls back all changes if any step fails.
    """
    sub_bill_id = request.form.get("sub_bill_id")
    rate_id = request.form.get("rate_id")
    filed_to = request.form.get("filed_to", "LANDLORD").upper().strip()
    tolerance_pct = safe_float(request.form.get("tolerance_pct"), 2.0)
    tenant_notes = request.form.get("tenant_notes", "").strip()

    if filed_to not in ("LANDLORD", "BARANGAY", "ERC"):
        filed_to = "LANDLORD"

    conn = None
    try:
        conn = get_connection(autocommit=False)
        conn.begin()
        with conn.cursor() as cur:
            # Lock and read bill
            cur.execute(
                "SELECT * FROM SUBMETER_BILL WHERE SUB_BILL_ID = %s FOR UPDATE",
                (sub_bill_id,),
            )
            bill = cur.fetchone()
            if not bill:
                raise ValueError(f"Sub-meter bill #{sub_bill_id} does not exist.")

            # Read official rate
            cur.execute(
                "SELECT * FROM DU_RATE_SCHEDULE WHERE RATE_ID = %s",
                (rate_id,),
            )
            rate = cur.fetchone()
            if not rate:
                raise ValueError(f"DU Rate Schedule #{rate_id} does not exist.")

            kwh = float(bill["KWH_CONSUMED"])
            official_rate = float(rate["RATE_PER_KWH"])
            charged_amount = float(bill["CHARGED_TOTAL"])
            expected_amount = round(kwh * official_rate, 2)
            variance_amount = round(charged_amount - expected_amount, 2)
            variance_pct = round((variance_amount / expected_amount) * 100, 2) if expected_amount > 0 else 0.0
            overcharge_flag = "Y" if variance_pct > tolerance_pct else "N"
            audit_status = "FLAGGED" if overcharge_flag == "Y" else "OK"

            # Step 1: Insert AUDIT
            cur.execute(
                """INSERT INTO AUDIT
                   (SUB_BILL_ID, RATE_ID, ADMIN_USER_ID, EXPECTED_KWH, EXPECTED_AMOUNT,
                    CHARGED_AMOUNT, VARIANCE_AMOUNT, VARIANCE_PCT, TOLERANCE_PCT,
                    AUDIT_STATUS, OVERCHARGE_FLAG)
                   VALUES (%s, %s, NULL, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (
                    sub_bill_id,
                    rate_id,
                    kwh,
                    expected_amount,
                    charged_amount,
                    variance_amount,
                    variance_pct,
                    tolerance_pct,
                    audit_status,
                    overcharge_flag,
                ),
            )
            audit_id = cur.lastrowid

            # Step 2: Insert DISPUTE
            report_ref = f"reports/complaint_bill_{sub_bill_id}_audit_{audit_id}.pdf"
            cur.execute(
                """INSERT INTO DISPUTE
                   (AUDIT_ID, TENANT_ID, LANDLORD_ID, DISPUTE_STATUS, FILED_TO,
                    COMPLAINT_REPORT_REF, DATE_FILED)
                   VALUES (%s, %s, %s, 'OPEN', %s, %s, %s)""",
                (
                    audit_id,
                    bill["TENANT_ID"],
                    bill["LANDLORD_ID"],
                    filed_to,
                    report_ref,
                    date.today().isoformat(),
                ),
            )
            dispute_id = cur.lastrowid

            # Step 3: Insert DISPUTE_EVENT (ACTOR_ROLE='TENANT')
            note = tenant_notes or (
                f"Audit #{audit_id} compared ₱{charged_amount:,.2f} vs official expected "
                f"₱{expected_amount:,.2f} ({rate['DU_CODE']} {rate['CLASS_CODE']}: ₱{official_rate:.4f}/kWh). "
                f"Variance: ₱{variance_amount:,.2f} ({variance_pct:.2f}%)."
            )
            cur.execute(
                """INSERT INTO DISPUTE_EVENT (DISPUTE_ID, EVENT_TYPE, EVENT_NOTES, ACTOR_ROLE)
                   VALUES (%s, 'DISPUTE_FILED', %s, 'TENANT')""",
                (dispute_id, note[:255]),
            )

        conn.commit()

        # Look up Landlord's USER_ID to send Firebase push notification (after commit)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT USER_ID FROM LANDLORD WHERE LANDLORD_ID = %s",
                    (bill["LANDLORD_ID"],),
                )
                ll_row = cur.fetchone()
            if ll_row:
                _notify_user(
                    ll_row["USER_ID"],
                    f"New Dispute #{dispute_id} Filed",
                    f"Bill #{sub_bill_id} audited ({audit_status}). Variance: ₱{variance_amount:,.2f}.",
                    data={"dispute_id": dispute_id, "sub_bill_id": sub_bill_id},
                )
        except Exception:
            pass

        flash(
            f"TRANSACTION COMMITTED (Tenant): Audit #{audit_id}, Dispute #{dispute_id}, and Tenant Event logged. "
            f"Status: {audit_status} | Variance: ₱{variance_amount:,.2f} ({variance_pct:.2f}%).",
            "success",
        )
    except Exception as exc:
        if conn:
            conn.rollback()
        flash(f"TRANSACTION ROLLED BACK (Tenant): {exc}", "danger")
    finally:
        if conn:
            conn.close()

    return redirect(url_for("transactions"))


@app.route("/transactions/resolve-dispute", methods=["POST"])
@login_required
def tx_resolve_dispute():
    """
    ACTOR 2: LANDLORD
    Executes a single ACID MySQL transaction spanning up to 3 tables:
      1) UPDATE DISPUTE (status, resolution date, notes)
      2) Optionally UPDATE SUBMETER_BILL (adjust rate & total to official DU rate)
      3) INSERT INTO DISPUTE_EVENT (ACTOR_ROLE='LANDLORD')
    Rolls back all changes if any step fails.
    """
    dispute_id = request.form.get("dispute_id")
    new_status = request.form.get("dispute_status", "RESOLVED").upper().strip()
    adjust_bill = request.form.get("adjust_bill") == "yes"
    resolution_notes = request.form.get("resolution_notes", "").strip()

    if new_status not in ("IN_REVIEW", "RESOLVED", "CLOSED"):
        new_status = "RESOLVED"

    conn = None
    try:
        conn = get_connection(autocommit=False)
        conn.begin()
        with conn.cursor() as cur:
            cur.execute(
                """SELECT d.*, a.SUB_BILL_ID, a.RATE_ID, r.RATE_PER_KWH AS OFFICIAL_RATE,
                          sb.KWH_CONSUMED
                   FROM DISPUTE d
                   JOIN AUDIT a ON d.AUDIT_ID = a.AUDIT_ID
                   JOIN DU_RATE_SCHEDULE r ON a.RATE_ID = r.RATE_ID
                   JOIN SUBMETER_BILL sb ON a.SUB_BILL_ID = sb.SUB_BILL_ID
                   WHERE d.DISPUTE_ID = %s
                   FOR UPDATE""",
                (dispute_id,),
            )
            row = cur.fetchone()
            if not row:
                raise ValueError(f"Dispute #{dispute_id} does not exist.")

            resolved_date = date.today().isoformat() if new_status in ("RESOLVED", "CLOSED") else None
            note_text = resolution_notes or f"Landlord updated dispute status to {new_status}."

            # Step 1: Update DISPUTE
            cur.execute(
                """UPDATE DISPUTE
                   SET DISPUTE_STATUS = %s,
                       DATE_RESOLVED = %s,
                       RESOLUTION_NOTES = %s
                   WHERE DISPUTE_ID = %s""",
                (new_status, resolved_date, note_text[:255], dispute_id),
            )

            # Step 2 (optional): Adjust SUBMETER_BILL to official rate
            adjusted_msg = ""
            if adjust_bill:
                official_rate = float(row["OFFICIAL_RATE"])
                kwh = float(row["KWH_CONSUMED"])
                adjusted_total = round(kwh * official_rate, 2)
                cur.execute(
                    """UPDATE SUBMETER_BILL
                       SET CHARGED_RATE_PER_KWH = %s,
                           CHARGED_TOTAL = %s
                       WHERE SUB_BILL_ID = %s""",
                    (official_rate, adjusted_total, row["SUB_BILL_ID"]),
                )
                adjusted_msg = f" Sub-meter bill #{row['SUB_BILL_ID']} adjusted to ₱{official_rate:.4f}/kWh (₱{adjusted_total:,.2f})."

            # Step 3: Insert DISPUTE_EVENT (ACTOR_ROLE='LANDLORD')
            event_notes = (note_text + adjusted_msg)[:255]
            cur.execute(
                """INSERT INTO DISPUTE_EVENT (DISPUTE_ID, EVENT_TYPE, EVENT_NOTES, ACTOR_ROLE)
                   VALUES (%s, 'LANDLORD_RESPONSE', %s, 'LANDLORD')""",
                (dispute_id, event_notes),
            )

        conn.commit()

        # Look up Tenant's USER_ID to send Firebase push notification (after commit)
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT USER_ID FROM TENANT WHERE TENANT_ID = %s",
                    (row["TENANT_ID"],),
                )
                t_row = cur.fetchone()
            if t_row:
                _notify_user(
                    t_row["USER_ID"],
                    f"Dispute #{dispute_id} Updated: {new_status}",
                    (note_text + adjusted_msg)[:200],
                    data={"dispute_id": dispute_id, "status": new_status},
                )
        except Exception:
            pass

        flash(
            f"TRANSACTION COMMITTED (Landlord): Dispute #{dispute_id} set to {new_status} and Landlord Event logged.{adjusted_msg}",
            "success",
        )
    except Exception as exc:
        if conn:
            conn.rollback()
        flash(f"TRANSACTION ROLLED BACK (Landlord): {exc}", "danger")
    finally:
        if conn:
            conn.close()

    return redirect(url_for("transactions"))


# ---------------------------------------------------------------------------
# Firebase Cloud Messaging (Push Notifications)
# ---------------------------------------------------------------------------

@app.route("/api/notifications/status")
def api_notifications_status():
    return jsonify(get_firebase_status())


@app.route("/api/notifications/register-token", methods=["POST"])
@login_required
def api_register_fcm_token():
    payload = request.get_json(silent=True) or {}
    token = (payload.get("token") or "").strip()
    device_label = (payload.get("device_label") or "Web Browser").strip()[:80]
    if not token:
        return jsonify({"ok": False, "error": "FCM token is required."}), 400

    conn = get_connection(autocommit=True)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO USER_DEVICE_TOKEN (USER_ID, FCM_TOKEN, DEVICE_LABEL)
                   VALUES (%s, %s, %s)
                   ON DUPLICATE KEY UPDATE
                       USER_ID = VALUES(USER_ID),
                       DEVICE_LABEL = VALUES(DEVICE_LABEL),
                       LAST_SEEN_AT = CURRENT_TIMESTAMP""",
                (session["user_id"], token, device_label),
            )
        return jsonify({"ok": True, "message": "Device token saved for push notifications."})
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500
    finally:
        conn.close()


@app.route("/notifications")
@login_required
def notifications():
    fb_status = get_firebase_status()
    web_config = get_web_config()
    devices = []
    logs = []
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT TOKEN_ID, DEVICE_LABEL, LEFT(FCM_TOKEN, 24) AS TOKEN_PREVIEW, LAST_SEEN_AT
                   FROM USER_DEVICE_TOKEN
                   WHERE USER_ID = %s
                   ORDER BY LAST_SEEN_AT DESC""",
                (session["user_id"],),
            )
            devices = cur.fetchall()

            cur.execute(
                """SELECT n.NOTIF_ID, n.TITLE, n.BODY, n.CHANNEL, n.DELIVERY_MODE, n.SENT_AT,
                          u.USER_EMAIL
                   FROM NOTIFICATION_LOG n
                   LEFT JOIN USER_ACCOUNT u ON n.USER_ID = u.USER_ID
                   ORDER BY n.NOTIF_ID DESC
                   LIMIT 20"""
            )
            logs = cur.fetchall()
    except Exception:
        pass
    finally:
        conn.close()

    return render_template(
        "notifications.html",
        fb_status=fb_status,
        web_config=web_config,
        devices=devices,
        logs=logs,
    )


@app.route("/notifications/test", methods=["POST"])
@login_required
def notifications_test():
    res = _notify_user(
        session["user_id"],
        "WattWise Test Alert",
        f"Hello {session.get('display_name', 'User')}! Firebase push notifications are wired up.",
        data={"type": "test"},
    )
    flash(
        f"Test notification processed ({res.get('mode', 'simulated')}): {res.get('detail', 'Logged to NOTIFICATION_LOG.')}",
        "success" if res.get("mode") == "live" else "info",
    )
    return redirect(url_for("notifications"))


@app.route("/notifications/rate-alert", methods=["POST"])
@login_required
def notifications_rate_alert():
    du_code = request.form.get("du_code", "VECO").strip().upper()
    new_rate = request.form.get("new_rate", "").strip()
    message = request.form.get("message", "").strip() or f"New ERC-approved {du_code} rate: ₱{new_rate}/kWh."

    res = send_to_topic(
        "rate_alerts",
        f"{du_code} Rate Change Alert",
        message,
        data={"type": "rate_alert", "du_code": du_code},
    )

    conn = None
    try:
        conn = get_connection(autocommit=True)
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO NOTIFICATION_LOG (USER_ID, TITLE, BODY, CHANNEL, DELIVERY_MODE)
                   VALUES (%s, %s, %s, 'FCM_TOPIC', %s)""",
                (session["user_id"], f"{du_code} Rate Change Alert"[:100], message[:255], res.get("mode", "simulated")),
            )
    except Exception:
        pass
    finally:
        if conn:
            conn.close()

    flash(
        f"Rate change alert broadcast ({res.get('mode', 'simulated')}): {message}",
        "success" if res.get("mode") == "live" else "info",
    )
    return redirect(url_for("notifications"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=Config.DEBUG)

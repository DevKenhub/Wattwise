"""
Initialize the WattWise MySQL database schema and realistic demo data.
Usage:
    python init_db.py
"""
from pathlib import Path
from werkzeug.security import generate_password_hash
from db import get_connection
from config import Config

BASE_DIR = Path(__file__).resolve().parent


def run_sql_file(conn, path: Path):
    sql_text = path.read_text(encoding="utf-8")
    # Remove single-line comments starting with -- or #
    lines = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("--") or stripped.startswith("#"):
            continue
        lines.append(line)
    cleaned = "\n".join(lines)
    statements = [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]
    with conn.cursor() as cur:
        for stmt in statements:
            upper = stmt.upper()
            # Database creation and selection are handled in main() using Config.MYSQL_DB
            if upper.startswith("CREATE DATABASE") or upper.startswith("USE "):
                continue
            cur.execute(stmt)


def seed_demo_actors(conn):
    with conn.cursor() as cur:
        # Check if demo users already exist
        cur.execute("SELECT COUNT(*) AS cnt FROM USER_ACCOUNT")
        if cur.fetchone()["cnt"] > 0:
            print("Demo accounts already seeded — skipping actor seed.")
            return

        # 1. Admin Account
        cur.execute(
            "INSERT INTO USER_ACCOUNT (USER_EMAIL, PASSWORD_HASH, ROLE, IS_ACTIVE) VALUES (%s, %s, 'ADMIN', 'Y')",
            ("admin@wattwise.ph", generate_password_hash("Admin123!")),
        )
        admin_user_id = cur.lastrowid
        cur.execute(
            "INSERT INTO ADMIN (USER_ID, ADMIN_NAME, ADMIN_ROLE) VALUES (%s, %s, %s)",
            (admin_user_id, "Daniel Ken A. Paumba", "System Administrator"),
        )

        # 2. Landlord Account (Actor 2 in Transaction)
        cur.execute(
            "INSERT INTO USER_ACCOUNT (USER_EMAIL, PASSWORD_HASH, ROLE, IS_ACTIVE) VALUES (%s, %s, 'LANDLORD', 'Y')",
            ("landlord@wattwise.ph", generate_password_hash("Landlord123!")),
        )
        ll_user_id = cur.lastrowid
        cur.execute(
            """INSERT INTO LANDLORD (USER_ID, LANDLORD_NAME, LANDLORD_EMAIL, LANDLORD_PHONE, TIN)
               VALUES (%s, %s, %s, %s, %s)""",
            (ll_user_id, "Roberto Santos", "landlord@wattwise.ph", "0917-555-0102", "123-456-789-000"),
        )
        landlord_id = cur.lastrowid

        # Property & Units
        cur.execute(
            """INSERT INTO PROPERTY (LANDLORD_ID, PROPERTY_NAME, PROPERTY_ADDRESS, CITY_MUNICIPALITY, BARANGAY, LATITUDE, LONGITUDE)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (landlord_id, "Santos Residences", "45 Gov. M. Cuenco Ave", "Cebu City", "Banilad", 10.338900, 123.911400),
        )
        property_id = cur.lastrowid

        cur.execute(
            "INSERT INTO UNIT (PROPERTY_ID, UNIT_NUMBER, UNIT_TYPE, FLOOR_AREA) VALUES (%s, '101', 'Apartment', 28.50)",
            (property_id,),
        )
        unit_101 = cur.lastrowid

        cur.execute(
            "INSERT INTO UNIT (PROPERTY_ID, UNIT_NUMBER, UNIT_TYPE, FLOOR_AREA) VALUES (%s, '102', 'Boarding House Room', 18.00)",
            (property_id,),
        )
        unit_102 = cur.lastrowid

        # 3. Tenant Accounts (Actor 1 in Transaction)
        cur.execute(
            "INSERT INTO USER_ACCOUNT (USER_EMAIL, PASSWORD_HASH, ROLE, IS_ACTIVE) VALUES (%s, %s, 'TENANT', 'Y')",
            ("tenant@wattwise.ph", generate_password_hash("Tenant123!")),
        )
        t1_user_id = cur.lastrowid
        cur.execute(
            """INSERT INTO TENANT (USER_ID, UNIT_ID, TENANT_NAME, TENANT_EMAIL, MOVE_IN_DATE)
               VALUES (%s, %s, %s, %s, %s)""",
            (t1_user_id, unit_101, "Maria Clara Reyes", "tenant@wattwise.ph", "2026-01-15"),
        )
        tenant_1_id = cur.lastrowid

        cur.execute(
            "INSERT INTO USER_ACCOUNT (USER_EMAIL, PASSWORD_HASH, ROLE, IS_ACTIVE) VALUES (%s, %s, 'TENANT', 'Y')",
            ("juan@wattwise.ph", generate_password_hash("Tenant123!")),
        )
        t2_user_id = cur.lastrowid
        cur.execute(
            """INSERT INTO TENANT (USER_ID, UNIT_ID, TENANT_NAME, TENANT_EMAIL, MOVE_IN_DATE)
               VALUES (%s, %s, %s, %s, %s)""",
            (t2_user_id, unit_102, "Juan Dela Cruz", "juan@wattwise.ph", "2026-03-01"),
        )
        tenant_2_id = cur.lastrowid

        # Master DU Bill & Common Area Charges
        cur.execute(
            """INSERT INTO MASTER_DU_BILL
               (LANDLORD_ID, PROPERTY_ID, BILLING_PERIOD_START, BILLING_PERIOD_END, TOTAL_KWH, TOTAL_AMOUNT, DU_BILL_NO, FILE_REF)
               VALUES (%s, %s, '2026-11-01', '2026-11-30', 1240.00, 14694.00, 'VECO-2026-11-8892', 'uploads/master_veco_nov2026.pdf')""",
            (landlord_id, property_id),
        )
        master_bill_id = cur.lastrowid

        cur.execute(
            """INSERT INTO COMMON_AREA_CHARGE (MASTER_BILL_ID, CHARGE_TYPE, CHARGE_DESCRIPTION, CHARGE_AMOUNT, IS_METERED)
               VALUES (%s, 'Hallway Lighting', 'Common hallway and staircase LED fixtures', 850.00, 'Y')""",
            (master_bill_id,),
        )
        cur.execute(
            """INSERT INTO COMMON_AREA_CHARGE (MASTER_BILL_ID, CHARGE_TYPE, CHARGE_DESCRIPTION, CHARGE_AMOUNT, IS_METERED)
               VALUES (%s, 'Water Pump', 'Booster pump shared electricity', 620.00, 'N')""",
            (master_bill_id,),
        )

        # Sample Sub-Meter Bills
        # Bill 1: Overcharged (charged P15.00/kWh vs official VECO RES P11.85/kWh)
        cur.execute(
            """INSERT INTO SUBMETER_BILL
               (TENANT_ID, LANDLORD_ID, UNIT_ID, BILLING_PERIOD_START, BILLING_PERIOD_END,
                PREV_READING, CURR_READING, KWH_CONSUMED, CHARGED_RATE_PER_KWH, CHARGED_TOTAL,
                BILL_FILE_REF, DATE_ISSUED)
               VALUES (%s, %s, %s, '2026-11-01', '2026-11-30', 1020.00, 1170.00, 150.00, 15.0000, 2250.00,
                       'uploads/subbill_101_nov2026.jpg', '2026-12-02')""",
            (tenant_1_id, landlord_id, unit_101),
        )
        sub_bill_1 = cur.lastrowid

        # Bill 2: Compliant (charged P11.85/kWh vs official VECO RES P11.85/kWh)
        cur.execute(
            """INSERT INTO SUBMETER_BILL
               (TENANT_ID, LANDLORD_ID, UNIT_ID, BILLING_PERIOD_START, BILLING_PERIOD_END,
                PREV_READING, CURR_READING, KWH_CONSUMED, CHARGED_RATE_PER_KWH, CHARGED_TOTAL,
                BILL_FILE_REF, DATE_ISSUED)
               VALUES (%s, %s, %s, '2026-11-01', '2026-11-30', 410.00, 510.00, 100.00, 11.8500, 1185.00,
                       'uploads/subbill_102_nov2026.jpg', '2026-12-02')""",
            (tenant_2_id, landlord_id, unit_102),
        )
        sub_bill_2 = cur.lastrowid

        # Bill 3: Unaudited overcharged bill ready for live Tenant Transaction demo
        cur.execute(
            """INSERT INTO SUBMETER_BILL
               (TENANT_ID, LANDLORD_ID, UNIT_ID, BILLING_PERIOD_START, BILLING_PERIOD_END,
                PREV_READING, CURR_READING, KWH_CONSUMED, CHARGED_RATE_PER_KWH, CHARGED_TOTAL,
                BILL_FILE_REF, DATE_ISSUED)
               VALUES (%s, %s, %s, '2026-12-01', '2026-12-18', 1170.00, 1290.00, 120.00, 14.5000, 1740.00,
                       'uploads/subbill_101_dec2026.jpg', '2026-12-18')""",
            (tenant_1_id, landlord_id, unit_101),
        )

        # Look up current VECO RES rate
        cur.execute(
            "SELECT RATE_ID, RATE_PER_KWH FROM DU_RATE_SCHEDULE WHERE DU_CODE='VECO' AND CLASS_CODE='RES' AND IS_CURRENT='Y' LIMIT 1"
        )
        veco_rate = cur.fetchone()
        rate_id = veco_rate["RATE_ID"]
        official_rate = float(veco_rate["RATE_PER_KWH"])

        # Sample OCR Extractions
        cur.execute(
            """INSERT INTO OCR_EXTRACTION
               (SUB_BILL_ID, EXTRACTED_KWH, EXTRACTED_RATE, EXTRACTED_TOTAL, EXTRACTED_DATES, CONFIDENCE_SCORE, OCR_ENGINE, MANUAL_CORRECTION_FLAG)
               VALUES (%s, 150.00, 15.0000, 2250.00, '2026-11-01 to 2026-11-30', 96.40, 'Tesseract', 'N')""",
            (sub_bill_1,),
        )
        cur.execute(
            """INSERT INTO OCR_EXTRACTION
               (SUB_BILL_ID, EXTRACTED_KWH, EXTRACTED_RATE, EXTRACTED_TOTAL, EXTRACTED_DATES, CONFIDENCE_SCORE, OCR_ENGINE, MANUAL_CORRECTION_FLAG)
               VALUES (%s, 100.00, 11.8500, 1185.00, '2026-11-01 to 2026-11-30', 98.10, 'Tesseract', 'N')""",
            (sub_bill_2,),
        )

        # Sample Audit 1 (FLAGGED)
        expected_1 = round(150.00 * official_rate, 2)
        variance_1 = round(2250.00 - expected_1, 2)
        var_pct_1 = round((variance_1 / expected_1) * 100, 2)
        cur.execute(
            """INSERT INTO AUDIT
               (SUB_BILL_ID, RATE_ID, ADMIN_USER_ID, EXPECTED_KWH, EXPECTED_AMOUNT, CHARGED_AMOUNT,
                VARIANCE_AMOUNT, VARIANCE_PCT, TOLERANCE_PCT, AUDIT_STATUS, OVERCHARGE_FLAG)
               VALUES (%s, %s, %s, 150.00, %s, 2250.00, %s, %s, 2.00, 'FLAGGED', 'Y')""",
            (sub_bill_1, rate_id, admin_user_id, expected_1, variance_1, var_pct_1),
        )
        audit_1_id = cur.lastrowid

        # Sample Audit 2 (OK)
        expected_2 = round(100.00 * official_rate, 2)
        cur.execute(
            """INSERT INTO AUDIT
               (SUB_BILL_ID, RATE_ID, ADMIN_USER_ID, EXPECTED_KWH, EXPECTED_AMOUNT, CHARGED_AMOUNT,
                VARIANCE_AMOUNT, VARIANCE_PCT, TOLERANCE_PCT, AUDIT_STATUS, OVERCHARGE_FLAG)
               VALUES (%s, %s, %s, 100.00, %s, 1185.00, 0.00, 0.00, 2.00, 'OK', 'N')""",
            (sub_bill_2, rate_id, admin_user_id, expected_2),
        )

        # Sample Open Dispute from Audit 1
        cur.execute(
            """INSERT INTO DISPUTE
               (AUDIT_ID, TENANT_ID, LANDLORD_ID, DISPUTE_STATUS, FILED_TO, COMPLAINT_REPORT_REF, DATE_FILED)
               VALUES (%s, %s, %s, 'OPEN', 'LANDLORD', 'reports/complaint_subbill_1.pdf', '2026-12-03')""",
            (audit_1_id, tenant_1_id, landlord_id),
        )
        dispute_1_id = cur.lastrowid

        cur.execute(
            """INSERT INTO DISPUTE_EVENT (DISPUTE_ID, EVENT_TYPE, EVENT_NOTES, ACTOR_ROLE)
               VALUES (%s, 'DISPUTE_FILED', 'Tenant filed overcharge complaint citing ₱15.00/kWh vs official VECO ₱11.85/kWh rate.', 'TENANT')""",
            (dispute_1_id,),
        )

        print("Seeded demo accounts, properties, units, master bill, sub-meter bills, audits, and dispute.")


def main():
    print(f"Initializing MySQL database '{Config.MYSQL_DB}' at {Config.MYSQL_HOST}:{Config.MYSQL_PORT}...")
    try:
        # Works directly on hosted MySQL (e.g., PythonAnywhere) where DB is pre-created
        conn = get_connection(include_db=True, autocommit=False)
    except Exception:
        conn = get_connection(include_db=False, autocommit=False)
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DB}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            cur.execute(f"USE `{Config.MYSQL_DB}`")
        conn.commit()
    try:
        run_sql_file(conn, BASE_DIR / "database" / "schema.sql")
        conn.commit()
        print("Schema created/verified successfully.")

        run_sql_file(conn, BASE_DIR / "database" / "seed.sql")
        conn.commit()
        print("Reference data (DUs, customer classes, rates) seeded.")

        seed_demo_actors(conn)
        conn.commit()
        print("\nWattWise database initialization complete!")
        print("Demo logins:")
        print("  Tenant   : tenant@wattwise.ph   / Tenant123!")
        print("  Landlord : landlord@wattwise.ph / Landlord123!")
        print("  Admin    : admin@wattwise.ph    / Admin123!")
    except Exception as exc:
        conn.rollback()
        print(f"ERROR initializing database: {exc}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()

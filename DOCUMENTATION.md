# WattWise: Complete Project Documentation

---

## 1. Cover Page

# **WattWise**
### *A Web-Based Platform for Auditing and Verifying Tenant Electricity Sub-Metering Charges*

---

**Course / Project Requirement:** Web Application with MySQL Relational Database  
**Proponent / Developer:** Daniel Ken A. Paumba  
**Role:** Project Manager & Lead Developer  
**Date Submitted:** December 19, 2026  

---

> *I certify to the best of my knowledge that the idea submitted is original.*  
> **Daniel Ken A. Paumba**  
> *Signature over printed name of Project Manager*  
> *12-19-2026*

---

## 2. Ideation Project / Concept Paper

**Project Title:** WattWise: A Mobile and Web Platform for Auditing and Verifying Tenant Electricity Sub-Metering Charges  
**Proponent:** Daniel Ken A. Paumba  

### Concept Summary
In the Philippines, millions of tenants in boarding houses, apartments, dormitories, and condominium units pay electricity through **landlord-managed sub-meters** rather than direct accounts with Distribution Utilities (DUs) such as Visayan Electric Company (VECO) or Manila Electric Company (Meralco). Under Energy Regulatory Commission (ERC) rules, landlords are not distribution utilities and are prohibited from profiting from electricity redistribution; every peso charged must function as a lawful **pass-through** of the DU's billed rate in proportion to the tenant's actual consumption.

Despite these regulations, tenants frequently encounter opaque flat per-kWh rates, blended common-area charges, undisclosed administrative fees, and sudden unexplained spikes in their monthly bills. Manually validating these charges requires tracking monthly tariff changes, understanding unbundled bill components, and assembling evidence-heavy documentation before raising a dispute.

**WattWise** bridges this gap between regulation and everyday billing. Implemented as a Python web application backed by a normalized **MySQL** relational database, WattWise enables tenants and landlords to record sub-meter bills, compare charged rates against official versioned ERC/DU rate schedules, automatically flag overcharges beyond a configurable tolerance, and execute transparent, atomic two-actor dispute-resolution transactions directly within a shared platform.

---

## 3. The Problem

1. **Tenants are billed more than the actual cost of the electricity they consume.**  
   The Energy Regulatory Commission (ERC) previously ordered a probe of building, mall, and condominium owners after tenants complained of being charged amounts above the actual cost of electricity consumed through sub-meters (Philstar, *"ERC orders probe on electricity overcharging by building, mall owners"*). Legal commentary likewise affirms that every peso billed to a tenant must mirror the distribution utility's lawful tariff (Respicio & Co., `lawyer-philippines.com`).

2. **Landlords are legally barred from profiting on electricity, yet markups still occur.**  
   Because landlords are not distribution utilities, they may not add a markup or service fee; sub-metered charges are treated as a "pass-through" of the utility's billed rate in proportion to the tenant's use (Respicio & Co., *"Legal Actions Against Landlords Overcharging for Electricity and Sub-metering"*). Profiting from electricity resale would require a Retail Electricity Supplier license and ERC approval, which most small landlords do not undertake (Respicio & Co., *"Excessive Electricity Charges by Landlord in the Philippines"*).

3. **Tenants lack the tools and knowledge to verify whether the rate charged matches the official utility rate.**  
   Practical guidance instructs tenants to learn the utility's rates and manually compare them with their sub-meter charges, placing the burden of verification on ordinary renters (Respicio & Co., *"High Charges on Submeter Usage in the Philippines"*). Because rates change monthly and vary by customer class, manual checks are difficult to perform consistently.

4. **Billing is opaque, with sudden and unexplained high bills.**  
   Common overcharging practices include flat "all-in" per-kWh rates well above the utility's rate, and flat per-head or per-unit electricity fees disconnected from actual kWh used (Respicio & Co., *"Legal Remedies for Overcharging of Electricity Rates by Landlords"*). Tenants must first demand a breakdown of charges, which many do not know they are entitled to request.

5. **Common-area charges are blended into tenants' per-kWh rates without proper segregation.**  
   The ERC probe noted that sub-metered electricity charges are distinct from dues paid for common areas (Philstar). Averaging unmetered common-area consumption into tenants' kWh double-charges them and distorts the effective rate (Respicio & Co., *"Landlord Electricity Overcharge on Sub-Metered Commercial Space"*).

6. **Hidden charges and computation errors go undetected.**  
   Documented practices include billing tenants for system losses or VAT higher than those appearing on the DU's master bill, as well as adding undisclosed administrative fees. Without the utility bill and computation sheet, tenants cannot detect these discrepancies.

7. **Filing a complaint or disputing a charge is complex, manual, and evidence-heavy.**  
   Although the ERC accepts sub-metering complaints, tenants must submit detailed evidence such as billing statements and landlord communications. Because remedies are spread across the ERC, barangay conciliation, small claims, and civil action, tenants lack one accessible starting point.

8. **The affected population is very large and enforcement does not reach individual tenants.**  
   Meralco alone serves roughly 7.7 to 8 million customers across Metro Manila and nearby provinces (Power Philippines, 2025; Philippine Star), and many multi-tenant buildings rely on sub-meters. A tenant-side verification tool fills the gap between regulation and everyday billing.

---

## 4. The Solution

WattWise addresses the identified problems through eight integrated solution components:

1. **Photo/PDF Bill Scanner with OCR** — Tenants upload a photo or PDF of their landlord's sub-meter bill and meter reading. Optical Character Recognition (OCR) extracts kWh consumed, rate per kWh, total amount due, and billing dates, reducing manual transcription errors and building an auditable evidence base.
2. **Live DU Rate Feed** — Stores current and historical ERC-approved rates from Distribution Utilities (e.g., VECO, Meralco, MECO) by customer class with effective and expiry dates, enabling accurate auditing of both current and past bills.
3. **Compliance Calculation Engine** — Recomputes the tenant's expected bill using the official DU rate, flags variances beyond a configurable tolerance (default `2.00%`), and quantifies the exact peso overcharge when charged rates exceed the lawful pass-through rate.
4. **Per-Unit Billing Ledger** — Provides a structured billing timeline per unit showing consumption, charged rate, total amount, audit status, and variance trends over time to expose sudden unexplained spikes.
5. **Shared Billing Workspace** — A counterpart portal where landlords can upload master DU bills and segregated common-area charge breakdowns, making transparency the default and reducing disputes.
6. **Auto-Generated Complaint Report** — Assembles audit results, bill references, and relevant ERC rule citations into a standardized complaint package ready for submission to the landlord, barangay, or ERC.
7. **ERC Rules Explainer** — Translates ERC resolutions on sub-metering and redistribution into plain-language summaries so tenants understand their rights without legal counsel.
8. **Anonymous Overcharge Heatmap** — Aggregates anonymized building-level audit data to identify areas with frequent overcharging, empowering tenant associations and regulators with statistical evidence.

---

## 5. The Features

| # | Feature | Description |
|---|---------|-------------|
| 1 | **Photo/PDF Bill Scanner** | Upload bill photos/PDFs and extract kWh consumed, rate/kWh, and total due via OCR. |
| 2 | **Live DU Rate Feed** | Tracks ERC-approved DU rates (e.g., Meralco, VECO) by customer class with effective dates. |
| 3 | **Compliance Calculation Engine** | Recomputes expected bills, flags variances beyond tolerance, and computes peso overcharges. |
| 4 | **Per-Unit Billing Ledger** | Displays historical consumption, official vs. charged rates, and overcharge trends per unit. |
| 5 | **Shared Billing Workspace** | Enables landlords to record master DU bills and segregate common-area charges from tenant kWh. |
| 6 | **Auto-Generated Complaint Report** | Creates formatted complaint references citing audit results and ERC rules for escalation. |
| 7 | **ERC Rules Explainer** | Plain-language guidance on pass-through billing rights and rate change notifications. |
| 8 | **Anonymous Overcharge Heatmap** | Aggregates anonymized audit results to highlight frequent overcharging locations. |

**Implemented Core Web Application Modules (Python + MySQL):**
- User Registration & Login (`USER_ACCOUNT`, `TENANT`, `LANDLORD`, `ADMIN`)
- Display Interfaces (Dashboard KPIs, Sub-Meter Bills Ledger, Official DU Rate Schedules, Disputes & Event Trail)
- Data Entry Interface (Record New Sub-Meter Bill with live kWh & total calculation)
- Update Interface (Edit Sub-Meter Bill readings, period, rate, and references)
- Delete Interface (Confirmation-guarded cascade deletion of Sub-Meter Bill)
- Two-Actor ACID Transaction Interface (Tenant files Audit + Dispute + Event ↔ Landlord resolves Dispute + optionally adjusts Bill + logs Event)

---

## 6. The Objectives

This study aims to develop **WattWise**, a web-based platform that audits electricity sub-metering charges for tenants and verifies landlord compliance with ERC regulations against profiteering from power redistribution. Specifically, the objectives of the study are:

1. To gather data on the current billing practices, processes, and pain points encountered by tenants and landlords in sub-metered rental properties, including common overcharging schemes and dispute scenarios;
2. To determine the business rules and regulatory parameters governing electricity redistribution under ERC resolutions—such as allowable rates, common-area charge segregation, and billing cycle requirements—that will serve as the rule engine for the audit system;
3. To design and develop a normalized relational data model integrating tenant records, meter readings, Distribution Utility rate schedules, and audit results, ensuring accurate per-unit billing verification and historical traceability;
4. To integrate Optical Character Recognition (OCR) and a DU rate synchronization module for automated capture of bill data and validation against official VECO/ERC rate schedules;
5. To implement an automated discrepancy detection algorithm that recomputes expected bills, flags overcharges beyond a configurable tolerance, and generates evidence-based complaint reports for dispute resolution; and
6. To evaluate the accuracy, usability, and effectiveness of the platform in detecting billing discrepancies and supporting tenants in resolving overcharging cases, using test data and pilot user feedback.

---

## 7. The Program Workflow

### Figure 1. Tenant Workflow — Bill Audit Journey
```mermaid
flowchart TD
    A(["START"]) --> B["Tenant registers / logs in to WattWise"]
    B --> C["Records sub-meter bill & readings\n(Data Entry / Photo OCR)"]
    C --> D{"Data valid?"}
    D -- "No" --> E["Tenant corrects manually"]
    E --> C
    D -- "Yes" --> F["System pulls official ERC/DU rate\nfor the billing period"]
    F --> G["Compliance Engine recomputes\nexpected bill vs. charged bill"]
    G --> H{"Variance within\ntolerance?"}
    H -- "Yes" --> I["Display 'OK / Compliant'"]
    I --> Z(["END"])
    H -- "No" --> J["Flag overcharge;\ncompute peso variance"]
    J --> K{"File dispute?"}
    K -- "No" --> L["Store audit in ledger"]
    L --> Z
    K -- "Yes" --> M["ACID Transaction: Insert AUDIT,\nDISPUTE & DISPUTE_EVENT"]
    M --> N["System tracks case status until resolved"]
    N --> Z
```

### Figure 2. Landlord Workflow — Transparency & Compliance Journey
```mermaid
flowchart TD
    A(["START"]) --> B["Landlord registers / logs in to portal"]
    B --> C["Uploads master DU bill +\ncommon-area charge breakdown"]
    C --> D["System parses charges and\nvalidates against ERC rules"]
    D --> E{"Charges compliant?"}
    E -- "No" --> F["System flags violation;\nnotify landlord"]
    E -- "Yes" --> G["Publish verified breakdown\nto shared billing space"]
    F --> G
    G --> H{"Dispute raised\nby tenant?"}
    H -- "No" --> Z(["END"])
    H -- "Yes" --> I["Landlord reviews tenant's\naudit report in Transaction UI"]
    I --> J["ACID Transaction: Update DISPUTE,\noptionally adjust SUBMETER_BILL,\nlog DISPUTE_EVENT"]
    J --> Z
```

### Figure 3. End-to-End Two-Actor Transaction Interaction (Tenant ↔ Landlord)
```mermaid
sequenceDiagram
    actor Tenant as Actor 1: Tenant
    participant App as WattWise Flask App
    participant DB as MySQL Database (ACID)
    actor Landlord as Actor 2: Landlord

    Tenant->>App: Submit Audit & File Dispute (POST /transactions/file-dispute)
    App->>DB: BEGIN TRANSACTION
    App->>DB: SELECT SUBMETER_BILL ... FOR UPDATE
    App->>DB: INSERT INTO AUDIT (variance & flag)
    App->>DB: INSERT INTO DISPUTE (status='OPEN')
    App->>DB: INSERT INTO DISPUTE_EVENT (ACTOR_ROLE='TENANT')
    App->>DB: COMMIT
    DB-->>App: Transaction committed
    App-->>Tenant: Display variance & Dispute ID

    Landlord->>App: Review & Resolve Dispute (POST /transactions/resolve-dispute)
    App->>DB: BEGIN TRANSACTION
    App->>DB: SELECT DISPUTE & SUBMETER_BILL ... FOR UPDATE
    App->>DB: UPDATE DISPUTE (status='RESOLVED', notes)
    opt Adjust Bill to Official Rate
        App->>DB: UPDATE SUBMETER_BILL (CHARGED_RATE, CHARGED_TOTAL)
    end
    App->>DB: INSERT INTO DISPUTE_EVENT (ACTOR_ROLE='LANDLORD')
    App->>DB: COMMIT
    DB-->>App: Transaction committed
    App-->>Landlord: Confirm resolution & updated ledger
```

---

## 8. The Market Validation Questionnaire

**Introduction:**  
*Good day! We are developing WattWise, a web-based platform that helps tenants verify whether their electricity sub-meter billing complies with Energy Regulatory Commission (ERC) rules. This questionnaire aims to validate the market need, user behavior, and willingness to adopt such a solution. Your responses will be kept confidential and used for academic/research purposes only.*

**Screening Question:**  
Are you currently renting an apartment, boarding house room, dormitory, or condo unit where electricity is billed through a sub-meter (not a direct VECO account)?
- [ ] Yes *(continue)*
- [ ] No *(thank you, end of survey)*

### Part I: Respondent Profile
1. **Age:** `[ ] 18–24` `[ ] 25–34` `[ ] 35–44` `[ ] 45–54` `[ ] 55 and above`
2. **Monthly Income Range:** `[ ] Below ₱15,000` `[ ] ₱15,001–₱30,000` `[ ] ₱30,001–₱50,000` `[ ] ₱50,001–₱80,000` `[ ] Above ₱80,000`
3. **Type of Rental Unit:** `[ ] Boarding house room` `[ ] Apartment` `[ ] Dormitory` `[ ] Condominium` `[ ] Bed spacer` `[ ] Other: _______`
4. **Location (City/Municipality):** `___________________________`
5. **How long have you been renting in your current unit?** `[ ] Less than 6 months` `[ ] 6–12 months` `[ ] 1–3 years` `[ ] More than 3 years`

### Part II: Current Electricity Billing Experience
6. **How is your electricity billed?**
   - [ ] Landlord reads a sub-meter and charges per kWh
   - [ ] Fixed monthly amount included in rent
   - [ ] Landlord divides the total bill equally among tenants
   - [ ] I have my own direct VECO account
   - [ ] Other: `_________________`
7. **Do you know the current official electricity rate (per kWh) of VECO (Visayan Electric Company)?**
   - [ ] Yes, I know the exact rate
   - [ ] I have a rough idea
   - [ ] No, I don't know
8. **Have you ever suspected that your electricity bill was higher than it should be?**
   - [ ] Yes, frequently  `[ ] Yes, occasionally`  `[ ] No, never`  `[ ] I haven't thought about it`
9. **If yes, what made you suspect overcharging?** *(Check all that apply)*
   - [ ] The rate per kWh seemed higher than the published VECO rate
   - [ ] My bill suddenly spiked without explanation
   - [ ] Neighbors with similar usage paid less
   - [ ] No breakdown of charges was provided
   - [ ] Common-area charges were vague
   - [ ] Other: `_________________`
10. **Have you ever asked your landlord for a copy of the master VECO bill or a breakdown of charges?**
    - [ ] Yes, and they provided it  `[ ] Yes, but they refused`  `[ ] No, I didn't know I could ask`  `[ ] No, I was afraid to ask`
11. **Have you ever filed a complaint about electricity billing?**
    - [ ] Yes, with the landlord  `[ ] Yes, with the barangay`  `[ ] Yes, with the ERC`  `[ ] No, never`  `[ ] I wanted to but didn't know how`

### Part III: Awareness of Rights and Regulations
12. **Are you aware that under ERC rules, landlords are prohibited from earning a profit from redistributing electricity to tenants?**
    - [ ] Yes, I am aware  `[ ] I have heard of it but I'm not sure`  `[ ] No, I was not aware`
13. **Are you aware that tenants have the right to demand a billing statement with the same detailed, unbundled information as an ERC-approved customer bill?**
    - [ ] Yes  `[ ] No`
14. **On a scale of 1–5, how confident are you in checking whether your electricity bill is correct?**
    - [ ] 1 (Not confident at all)  `[ ] 2`  `[ ] 3`  `[ ] 4`  `[ ] 5 (Very confident)`

### Part IV: Pain Points and Willingness to Adopt
15. **On a scale of 1–5, how much of a problem is electricity billing in your rental situation?**
    - [ ] 1 (Not a problem)  `[ ] 2`  `[ ] 3`  `[ ] 4`  `[ ] 5 (A major problem)`
16. **If a free web-based tool could automatically check your sub-meter bill against official VECO rates and flag overcharges, would you use it?**
    - [ ] Definitely yes  `[ ] Probably yes`  `[ ] Not sure`  `[ ] Probably no`  `[ ] Definitely no`
17. **What features would be most important to you?** *(Rank top 3)*
    - [ ] Automatic comparison with official VECO rate
    - [ ] Bill photo upload with automatic reading (OCR)
    - [ ] Overcharge calculator showing exact peso amount
    - [ ] Auto-generated complaint letter with ERC rules cited
    - [ ] Billing history and trend graphs
    - [ ] Landlord transparency ratings
    - [ ] Community forum/heatmap of overcharging areas
    - [ ] Rate change alerts
18. **Would you be willing to pay a small fee (e.g., ₱50–₱100 per month) for this service?**
    - [ ] Yes  `[ ] Maybe, if it saves me more than the fee`  `[ ] No, I expect it to be free`  `[ ] No, I cannot afford it`
19. **How much would you estimate you have lost to electricity overcharging in the past year?**
    - [ ] None that I know of  `[ ] Less than ₱500`  `[ ] ₱500–₱1,000`  `[ ] ₱1,001–₱2,000`  `[ ] More than ₱2,000`  `[ ] I don't know`
20. **Would you recommend this tool to other tenants?**
    - [ ] Definitely yes  `[ ] Probably yes`  `[ ] Not sure`  `[ ] Probably no`  `[ ] Definitely no`

### Part V: Open-Ended
21. *What is the biggest frustration you have experienced regarding electricity billing in your rental unit?*
22. *What would make you trust a tool like WattWise enough to use it and act on its results?*
23. *Any other comments or suggestions?*

---

## 9. The Technology Stack

### Implemented Web Application Stack (Python + MySQL)

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Frontend** | HTML5, CSS3, Jinja2 Templates, Vanilla JavaScript | Responsive UI for auth, CRUD forms, display tables, live kWh/total calculators, and 2-actor transactions. |
| **Backend** | Python 3.13, Flask 3.1, Werkzeug | RESTful routes, session authentication, password hashing (`pbkdf2`/`scrypt`), input validation, and ACID transaction control. |
| **Database** | MySQL Server 8.0 (InnoDB), PyMySQL, Cryptography | Relational storage for all 16 normalized tables with foreign keys, check constraints, and `BEGIN / COMMIT / ROLLBACK` transactions. |
| **Configuration** | `python-dotenv` (`.env`) | Externalized database credentials and Flask configuration. |

### Target Startup / Future Scaling Stack (from Concept Document)

| Frontend (PWA) | Backend Development | Database & Storage | Third-Party APIs & Future |
|---|---|---|---|
| React.js | Node.js / Express.js | PostgreSQL / MySQL | Google Cloud Vision API (OCR) |
| HTML5 / CSS3 | RESTful API | Redis (Caching) | ERC / DU Rate Scraper |
| JavaScript (ES6+) | JSON Web Tokens (JWT) | Firebase Cloud Messaging | iOS / Android Native Apps |
| Tailwind CSS | | | Payment Gateway API |

---

## 10. The Crow's Foot ERD

Complete relational model with **Primary Keys (PK)**, **Foreign Keys (FK)**, **relationship names**, and **relationship strength (Strong / Weak)**.

```mermaid
erDiagram
    DISTRIBUTION_UTILITY ||--o{ DU_RATE_SCHEDULE : "publishes (strong)"
    CUSTOMER_CLASS ||--o{ DU_RATE_SCHEDULE : "classifies (strong)"
    DU_RATE_SCHEDULE ||--o{ AUDIT : "validates (weak)"
    USER_ACCOUNT ||--|| ADMIN : "login for (strong)"
    USER_ACCOUNT ||--|| LANDLORD : "login for (strong)"
    USER_ACCOUNT ||--|| TENANT : "login for (strong)"
    USER_ACCOUNT ||--o{ AUDIT : "audited by (weak)"
    LANDLORD ||--o{ PROPERTY : "owns (strong)"
    PROPERTY ||--|{ UNIT : "contains (strong)"
    UNIT ||--o{ TENANT : "occupied by (weak)"
    LANDLORD ||--o{ MASTER_DU_BILL : "uploads (weak)"
    PROPERTY ||--o{ MASTER_DU_BILL : "billed on (strong)"
    MASTER_DU_BILL ||--o{ COMMON_AREA_CHARGE : "itemizes (strong)"
    TENANT ||--o{ SUBMETER_BILL : "submits (weak)"
    LANDLORD ||--o{ SUBMETER_BILL : "issues (weak)"
    UNIT ||--o{ SUBMETER_BILL : "metered for (weak)"
    SUBMETER_BILL ||--o{ OCR_EXTRACTION : "parsed by (strong)"
    SUBMETER_BILL ||--o{ AUDIT : "evaluated by (strong)"
    AUDIT ||--o| DISPUTE : "escalated to (strong)"
    TENANT ||--o{ DISPUTE : "files (weak)"
    LANDLORD ||--o{ DISPUTE : "responds to (weak)"
    DISPUTE ||--|{ DISPUTE_EVENT : "logged as (strong)"

    DISTRIBUTION_UTILITY {
        VARCHAR_10 DU_CODE PK
        VARCHAR_60 DU_NAME
        VARCHAR_40 DU_REGION
        VARCHAR_50 DU_CONTACT
    }
    CUSTOMER_CLASS {
        VARCHAR_10 CLASS_CODE PK
        VARCHAR_30 CLASS_NAME
        VARCHAR_100 CLASS_DESCRIPTION
    }
    DU_RATE_SCHEDULE {
        INT RATE_ID PK
        VARCHAR_10 DU_CODE FK
        VARCHAR_10 CLASS_CODE FK
        DECIMAL RATE_PER_KWH
        DATE EFFECTIVE_DATE
        DATE EXPIRY_DATE
        VARCHAR_60 SOURCE_REF
        CHAR_1 IS_CURRENT
    }
    USER_ACCOUNT {
        INT USER_ID PK
        VARCHAR_60 USER_EMAIL
        VARCHAR_255 PASSWORD_HASH
        VARCHAR_15 ROLE
        CHAR_1 IS_ACTIVE
        DATETIME CREATED_AT
    }
    ADMIN {
        INT ADMIN_ID PK
        INT USER_ID FK
        VARCHAR_50 ADMIN_NAME
        VARCHAR_30 ADMIN_ROLE
    }
    LANDLORD {
        INT LANDLORD_ID PK
        INT USER_ID FK
        VARCHAR_50 LANDLORD_NAME
        VARCHAR_60 LANDLORD_EMAIL
        VARCHAR_15 LANDLORD_PHONE
        VARCHAR_15 TIN
    }
    PROPERTY {
        INT PROPERTY_ID PK
        INT LANDLORD_ID FK
        VARCHAR_60 PROPERTY_NAME
        VARCHAR_100 PROPERTY_ADDRESS
        VARCHAR_40 CITY_MUNICIPALITY
        VARCHAR_40 BARANGAY
        DECIMAL LATITUDE
        DECIMAL LONGITUDE
    }
    UNIT {
        INT UNIT_ID PK
        INT PROPERTY_ID FK
        VARCHAR_10 UNIT_NUMBER
        VARCHAR_30 UNIT_TYPE
        DECIMAL FLOOR_AREA
    }
    TENANT {
        INT TENANT_ID PK
        INT USER_ID FK
        INT UNIT_ID FK
        VARCHAR_50 TENANT_NAME
        VARCHAR_60 TENANT_EMAIL
        DATE MOVE_IN_DATE
        DATE MOVE_OUT_DATE
    }
    MASTER_DU_BILL {
        INT MASTER_BILL_ID PK
        INT LANDLORD_ID FK
        INT PROPERTY_ID FK
        DATE BILLING_PERIOD_START
        DATE BILLING_PERIOD_END
        DECIMAL TOTAL_KWH
        DECIMAL TOTAL_AMOUNT
        VARCHAR_30 DU_BILL_NO
        VARCHAR_255 FILE_REF
    }
    COMMON_AREA_CHARGE {
        INT CAC_ID PK
        INT MASTER_BILL_ID FK
        VARCHAR_30 CHARGE_TYPE
        VARCHAR_100 CHARGE_DESCRIPTION
        DECIMAL CHARGE_AMOUNT
        CHAR_1 IS_METERED
    }
    SUBMETER_BILL {
        INT SUB_BILL_ID PK
        INT TENANT_ID FK
        INT LANDLORD_ID FK
        INT UNIT_ID FK
        DATE BILLING_PERIOD_START
        DATE BILLING_PERIOD_END
        DECIMAL PREV_READING
        DECIMAL CURR_READING
        DECIMAL KWH_CONSUMED
        DECIMAL CHARGED_RATE_PER_KWH
        DECIMAL CHARGED_TOTAL
        VARCHAR_255 BILL_FILE_REF
        DATE DATE_ISSUED
    }
    OCR_EXTRACTION {
        INT OCR_ID PK
        INT SUB_BILL_ID FK
        DECIMAL EXTRACTED_KWH
        DECIMAL EXTRACTED_RATE
        DECIMAL EXTRACTED_TOTAL
        VARCHAR_50 EXTRACTED_DATES
        DECIMAL CONFIDENCE_SCORE
        VARCHAR_30 OCR_ENGINE
        CHAR_1 MANUAL_CORRECTION_FLAG
        DATETIME CREATED_AT
    }
    AUDIT {
        INT AUDIT_ID PK
        INT SUB_BILL_ID FK
        INT RATE_ID FK
        INT ADMIN_USER_ID FK
        DECIMAL EXPECTED_KWH
        DECIMAL EXPECTED_AMOUNT
        DECIMAL CHARGED_AMOUNT
        DECIMAL VARIANCE_AMOUNT
        DECIMAL VARIANCE_PCT
        DECIMAL TOLERANCE_PCT
        VARCHAR_20 AUDIT_STATUS
        CHAR_1 OVERCHARGE_FLAG
        DATETIME AUDIT_DATE
    }
    DISPUTE {
        INT DISPUTE_ID PK
        INT AUDIT_ID FK
        INT TENANT_ID FK
        INT LANDLORD_ID FK
        VARCHAR_20 DISPUTE_STATUS
        VARCHAR_20 FILED_TO
        VARCHAR_255 COMPLAINT_REPORT_REF
        DATE DATE_FILED
        DATE DATE_RESOLVED
        VARCHAR_255 RESOLUTION_NOTES
    }
    DISPUTE_EVENT {
        INT EVENT_ID PK
        INT DISPUTE_ID FK
        VARCHAR_30 EVENT_TYPE
        DATETIME EVENT_DATE
        VARCHAR_255 EVENT_NOTES
        VARCHAR_15 ACTOR_ROLE
    }
```

### Relationship Strength & Cardinality Summary

| Parent Entity | Child Entity | Relationship Name | Cardinality | Relationship Strength |
|---|---|---|---|---|
| `DISTRIBUTION_UTILITY` | `DU_RATE_SCHEDULE` | publishes | 1 : 0..N | **Strong** |
| `CUSTOMER_CLASS` | `DU_RATE_SCHEDULE` | classifies | 1 : 0..N | **Strong** |
| `DU_RATE_SCHEDULE` | `AUDIT` | validates | 1 : 0..N | **Weak** (non-identifying FK) |
| `USER_ACCOUNT` | `ADMIN` | login for | 1 : 0..1 | **Strong** (`ON DELETE CASCADE`) |
| `USER_ACCOUNT` | `LANDLORD` | login for | 1 : 0..1 | **Strong** (`ON DELETE CASCADE`) |
| `USER_ACCOUNT` | `TENANT` | login for | 1 : 0..1 | **Strong** (`ON DELETE CASCADE`) |
| `USER_ACCOUNT` | `AUDIT` | audited by | 0..1 : 0..N | **Weak** (nullable FK, `SET NULL`) |
| `LANDLORD` | `PROPERTY` | owns | 1 : 0..N | **Strong** |
| `PROPERTY` | `UNIT` | contains | 1 : 1..N | **Strong** (`ON DELETE CASCADE`) |
| `UNIT` | `TENANT` | occupied by | 0..1 : 0..N | **Weak** (nullable FK, `SET NULL`) |
| `LANDLORD` | `MASTER_DU_BILL` | uploads | 1 : 0..N | **Weak** (non-identifying FK) |
| `PROPERTY` | `MASTER_DU_BILL` | billed on | 1 : 0..N | **Strong** (`ON DELETE CASCADE`) |
| `MASTER_DU_BILL` | `COMMON_AREA_CHARGE` | itemizes | 1 : 0..N | **Strong** (`ON DELETE CASCADE`) |
| `TENANT` | `SUBMETER_BILL` | submits | 1 : 0..N | **Weak** (non-identifying FK) |
| `LANDLORD` | `SUBMETER_BILL` | issues | 1 : 0..N | **Weak** (non-identifying FK) |
| `UNIT` | `SUBMETER_BILL` | metered for | 1 : 0..N | **Weak** (non-identifying FK) |
| `SUBMETER_BILL` | `OCR_EXTRACTION` | parsed by | 1 : 0..N | **Strong** (`ON DELETE CASCADE`) |
| `SUBMETER_BILL` | `AUDIT` | evaluated by | 1 : 0..N | **Strong** (`ON DELETE CASCADE`) |
| `AUDIT` | `DISPUTE` | escalated to | 1 : 0..1 | **Strong** (`ON DELETE CASCADE`) |
| `TENANT` | `DISPUTE` | files | 1 : 0..N | **Weak** (non-identifying FK) |
| `LANDLORD` | `DISPUTE` | responds to | 1 : 0..N | **Weak** (non-identifying FK) |
| `DISPUTE` | `DISPUTE_EVENT` | logged as | 1 : 1..N | **Strong** (`ON DELETE CASCADE`) |

---

## 11. The Data Dictionary

| Table Name | Attribute Name | Contents | Type | Format | Range | Required | PK/FK | Referenced Table |
|---|---|---|---|---|---|---|---|---|
| **DISTRIBUTION_UTILITY** | `DU_CODE` | Distribution utility code | VARCHAR(10) | XXXXXXXXXX | NA | Y | PK | |
| | `DU_NAME` | Utility company name | VARCHAR(60) | Xxxxx xxxxx | NA | Y | | |
| | `DU_REGION` | Service region | VARCHAR(40) | Xxxxx xxxxx | NA | Y | | |
| | `DU_CONTACT` | Utility contact info | VARCHAR(50) | Xxxxx xxxxx | NA | N | | |
| **CUSTOMER_CLASS** | `CLASS_CODE` | Customer class code | VARCHAR(10) | XXXXXXXXXX | NA | Y | PK | |
| | `CLASS_NAME` | Class name (e.g., Residential) | VARCHAR(30) | Xxxxx xxxxx | NA | Y | | |
| | `CLASS_DESCRIPTION` | Class description | VARCHAR(100) | Xxxxx xxxxx | NA | N | | |
| **DU_RATE_SCHEDULE** | `RATE_ID` | Rate schedule record ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `DU_CODE` | Distribution utility code | VARCHAR(10) | XXXXXXXXXX | NA | Y | FK | DISTRIBUTION_UTILITY |
| | `CLASS_CODE` | Customer class code | VARCHAR(10) | XXXXXXXXXX | NA | Y | FK | CUSTOMER_CLASS |
| | `RATE_PER_KWH` | Approved rate per kWh | DECIMAL(10,4) | ####.#### | 0.0000–99.9999 | Y | | |
| | `EFFECTIVE_DATE` | Rate effectivity start date | DATE | YYYY-MM-DD | NA | Y | | |
| | `EXPIRY_DATE` | Rate effectivity end date | DATE | YYYY-MM-DD | NA | N | | |
| | `SOURCE_REF` | ERC/DU order reference | VARCHAR(60) | Xxxxx xxxxx | NA | Y | | |
| | `IS_CURRENT` | Current rate flag | CHAR(1) | X | Y or N | Y | | |
| **USER_ACCOUNT** | `USER_ID` | User account ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `USER_EMAIL` | Login email address | VARCHAR(60) | xxxx@xxxx.xxx | NA | Y | | |
| | `PASSWORD_HASH` | Hashed password | VARCHAR(255) | Xxxxx xxxxx | NA | Y | | |
| | `ROLE` | Account role | VARCHAR(15) | Xxxxx | TENANT / LANDLORD / ADMIN | Y | | |
| | `IS_ACTIVE` | Account active flag | CHAR(1) | X | Y or N | Y | | |
| | `CREATED_AT` | Account creation timestamp | DATETIME | YYYY-MM-DD HH:MM:SS | NA | Y | | |
| **ADMIN** | `ADMIN_ID` | Administrator ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `USER_ID` | Linked user account ID | INTEGER | ###### | 1–999999 | Y | FK | USER_ACCOUNT |
| | `ADMIN_NAME` | Administrator full name | VARCHAR(50) | Xxxxx xxxxx | NA | Y | | |
| | `ADMIN_ROLE` | Administrative role | VARCHAR(30) | Xxxxx xxxxx | NA | Y | | |
| **LANDLORD** | `LANDLORD_ID` | Landlord ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `USER_ID` | Linked user account ID | INTEGER | ###### | 1–999999 | Y | FK | USER_ACCOUNT |
| | `LANDLORD_NAME` | Landlord full name | VARCHAR(50) | Xxxxx xxxxx | NA | Y | | |
| | `LANDLORD_EMAIL` | Landlord email | VARCHAR(60) | xxxx@xxxx.xxx | NA | Y | | |
| | `LANDLORD_PHONE` | Landlord phone number | VARCHAR(15) | 09XX-XXX-XXXX | NA | N | | |
| | `TIN` | Tax identification number | VARCHAR(15) | XXX-XXX-XXX-XXX | NA | N | | |
| **PROPERTY** | `PROPERTY_ID` | Property ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `LANDLORD_ID` | Owning landlord ID | INTEGER | ###### | 1–999999 | Y | FK | LANDLORD |
| | `PROPERTY_NAME` | Building/property name | VARCHAR(60) | Xxxxx xxxxx | NA | Y | | |
| | `PROPERTY_ADDRESS` | Street address | VARCHAR(100) | Xxxxx xxxxx | NA | Y | | |
| | `CITY_MUNICIPALITY` | City or municipality | VARCHAR(40) | Xxxxx xxxxx | NA | Y | | |
| | `BARANGAY` | Barangay name | VARCHAR(40) | Xxxxx xxxxx | NA | Y | | |
| | `LATITUDE` | GPS latitude | DECIMAL(9,6) | ##.###### | -90.000000–90.000000 | N | | |
| | `LONGITUDE` | GPS longitude | DECIMAL(9,6) | ###.###### | -180.000000–180.000000 | N | | |
| **UNIT** | `UNIT_ID` | Rental unit ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `PROPERTY_ID` | Parent property ID | INTEGER | ###### | 1–999999 | Y | FK | PROPERTY |
| | `UNIT_NUMBER` | Unit/door number | VARCHAR(10) | XXXXXXXXXX | NA | Y | | |
| | `UNIT_TYPE` | Unit category | VARCHAR(30) | Xxxxx xxxxx | NA | Y | | |
| | `FLOOR_AREA` | Unit floor area (sqm) | DECIMAL(6,2) | ####.## | 0.00–9999.99 | N | | |
| **TENANT** | `TENANT_ID` | Tenant ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `USER_ID` | Linked user account ID | INTEGER | ###### | 1–999999 | Y | FK | USER_ACCOUNT |
| | `UNIT_ID` | Rented unit ID | INTEGER | ###### | 1–999999 | N | FK | UNIT |
| | `TENANT_NAME` | Tenant full name | VARCHAR(50) | Xxxxx xxxxx | NA | Y | | |
| | `TENANT_EMAIL` | Tenant email | VARCHAR(60) | xxxx@xxxx.xxx | NA | Y | | |
| | `MOVE_IN_DATE` | Lease start date | DATE | YYYY-MM-DD | NA | Y | | |
| | `MOVE_OUT_DATE` | Lease end date | DATE | YYYY-MM-DD | NA | N | | |
| **MASTER_DU_BILL** | `MASTER_BILL_ID` | Master DU bill ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `LANDLORD_ID` | Uploading landlord ID | INTEGER | ###### | 1–999999 | Y | FK | LANDLORD |
| | `PROPERTY_ID` | Billed property ID | INTEGER | ###### | 1–999999 | Y | FK | PROPERTY |
| | `BILLING_PERIOD_START` | Billing period start date | DATE | YYYY-MM-DD | NA | Y | | |
| | `BILLING_PERIOD_END` | Billing period end date | DATE | YYYY-MM-DD | NA | Y | | |
| | `TOTAL_KWH` | Total utility kWh billed | DECIMAL(10,2) | ######.## | 0.00–99999999.99 | Y | | |
| | `TOTAL_AMOUNT` | Total utility bill amount | DECIMAL(12,2) | ########.## | 0.00–9999999999.99 | Y | | |
| | `DU_BILL_NO` | Official DU bill number | VARCHAR(30) | Xxxxx xxxxx | NA | Y | | |
| | `FILE_REF` | Uploaded bill file path | VARCHAR(255) | Xxxxx xxxxx | NA | Y | | |
| **COMMON_AREA_CHARGE** | `CAC_ID` | Common-area charge ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `MASTER_BILL_ID` | Parent master DU bill ID | INTEGER | ###### | 1–999999 | Y | FK | MASTER_DU_BILL |
| | `CHARGE_TYPE` | Charge category | VARCHAR(30) | Xxxxx xxxxx | NA | Y | | |
| | `CHARGE_DESCRIPTION` | Charge description | VARCHAR(100) | Xxxxx xxxxx | NA | N | | |
| | `CHARGE_AMOUNT` | Charge amount in pesos | DECIMAL(10,2) | ######.## | 0.00–99999999.99 | Y | | |
| | `IS_METERED` | Metered consumption flag | CHAR(1) | X | Y or N | Y | | |
| **SUBMETER_BILL** | `SUB_BILL_ID` | Sub-meter bill ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `TENANT_ID` | Billed tenant ID | INTEGER | ###### | 1–999999 | Y | FK | TENANT |
| | `LANDLORD_ID` | Issuing landlord ID | INTEGER | ###### | 1–999999 | Y | FK | LANDLORD |
| | `UNIT_ID` | Metered unit ID | INTEGER | ###### | 1–999999 | Y | FK | UNIT |
| | `BILLING_PERIOD_START` | Billing period start date | DATE | YYYY-MM-DD | NA | Y | | |
| | `BILLING_PERIOD_END` | Billing period end date | DATE | YYYY-MM-DD | NA | Y | | |
| | `PREV_READING` | Previous meter reading | DECIMAL(10,2) | ######.## | 0.00–99999999.99 | Y | | |
| | `CURR_READING` | Current meter reading | DECIMAL(10,2) | ######.## | 0.00–99999999.99 | Y | | |
| | `KWH_CONSUMED` | kWh consumed | DECIMAL(10,2) | ######.## | 0.00–99999999.99 | Y | | |
| | `CHARGED_RATE_PER_KWH` | Landlord charged rate per kWh | DECIMAL(10,4) | ####.#### | 0.0000–99.9999 | Y | | |
| | `CHARGED_TOTAL` | Total amount charged | DECIMAL(12,2) | ########.## | 0.00–9999999999.99 | Y | | |
| | `BILL_FILE_REF` | Uploaded sub-meter bill file | VARCHAR(255) | Xxxxx xxxxx | NA | N | | |
| | `DATE_ISSUED` | Bill issuance date | DATE | YYYY-MM-DD | NA | Y | | |
| **OCR_EXTRACTION** | `OCR_ID` | OCR extraction ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `SUB_BILL_ID` | Parsed sub-meter bill ID | INTEGER | ###### | 1–999999 | Y | FK | SUBMETER_BILL |
| | `EXTRACTED_KWH` | OCR-extracted kWh | DECIMAL(10,2) | ######.## | 0.00–99999999.99 | Y | | |
| | `EXTRACTED_RATE` | OCR-extracted rate | DECIMAL(10,4) | ####.#### | 0.0000–99.9999 | Y | | |
| | `EXTRACTED_TOTAL` | OCR-extracted total amount | DECIMAL(12,2) | ########.## | 0.00–9999999999.99 | Y | | |
| | `EXTRACTED_DATES` | OCR-extracted billing dates | VARCHAR(50) | Xxxxx xxxxx | NA | Y | | |
| | `CONFIDENCE_SCORE` | OCR confidence percentage | DECIMAL(5,2) | ###.## | 0.00–100.00 | Y | | |
| | `OCR_ENGINE` | OCR engine used | VARCHAR(30) | Xxxxx xxxxx | NA | Y | | |
| | `MANUAL_CORRECTION_FLAG` | Manual override flag | CHAR(1) | X | Y or N | Y | | |
| | `CREATED_AT` | Extraction timestamp | DATETIME | YYYY-MM-DD HH:MM:SS | NA | Y | | |
| **AUDIT** | `AUDIT_ID` | Audit record ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `SUB_BILL_ID` | Audited sub-meter bill ID | INTEGER | ###### | 1–999999 | Y | FK | SUBMETER_BILL |
| | `RATE_ID` | Applied DU rate schedule ID | INTEGER | ###### | 1–999999 | Y | FK | DU_RATE_SCHEDULE |
| | `ADMIN_USER_ID` | Reviewing admin user ID | INTEGER | ###### | 1–999999 | N | FK | USER_ACCOUNT |
| | `EXPECTED_KWH` | Computed kWh | DECIMAL(10,2) | ######.## | 0.00–99999999.99 | Y | | |
| | `EXPECTED_AMOUNT` | Recomputed compliant bill | DECIMAL(12,2) | ########.## | 0.00–9999999999.99 | Y | | |
| | `CHARGED_AMOUNT` | Actual charged amount | DECIMAL(12,2) | ########.## | 0.00–9999999999.99 | Y | | |
| | `VARIANCE_AMOUNT` | Peso overcharge/undercharge | DECIMAL(12,2) | ########.## | -9999999999.99–9999999999.99 | Y | | |
| | `VARIANCE_PCT` | Variance percentage | DECIMAL(6,2) | ###.## | -999.99–999.99 | Y | | |
| | `TOLERANCE_PCT` | Allowed variance tolerance | DECIMAL(5,2) | ##.## | 0.00–100.00 | Y | | |
| | `AUDIT_STATUS` | Audit outcome status | VARCHAR(20) | Xxxxx | OK / FLAGGED / REVIEW | Y | | |
| | `OVERCHARGE_FLAG` | Overcharge detected flag | CHAR(1) | X | Y or N | Y | | |
| | `AUDIT_DATE` | Audit run timestamp | DATETIME | YYYY-MM-DD HH:MM:SS | NA | Y | | |
| **DISPUTE** | `DISPUTE_ID` | Dispute ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `AUDIT_ID` | Linked audit ID | INTEGER | ###### | 1–999999 | Y | FK | AUDIT |
| | `TENANT_ID` | Filing tenant ID | INTEGER | ###### | 1–999999 | Y | FK | TENANT |
| | `LANDLORD_ID` | Responding landlord ID | INTEGER | ###### | 1–999999 | Y | FK | LANDLORD |
| | `DISPUTE_STATUS` | Case status | VARCHAR(20) | Xxxxx | OPEN / IN_REVIEW / RESOLVED / CLOSED | Y | | |
| | `FILED_TO` | Recipient of complaint | VARCHAR(20) | Xxxxx | LANDLORD / BARANGAY / ERC | Y | | |
| | `COMPLAINT_REPORT_REF` | Generated report file path | VARCHAR(255) | Xxxxx xxxxx | NA | Y | | |
| | `DATE_FILED` | Filing date | DATE | YYYY-MM-DD | NA | Y | | |
| | `DATE_RESOLVED` | Resolution date | DATE | YYYY-MM-DD | NA | N | | |
| | `RESOLUTION_NOTES` | Outcome remarks | VARCHAR(255) | Xxxxx xxxxx | NA | N | | |
| **DISPUTE_EVENT** | `EVENT_ID` | Dispute event ID | INTEGER | ###### | 1–999999 | Y | PK | |
| | `DISPUTE_ID` | Parent dispute ID | INTEGER | ###### | 1–999999 | Y | FK | DISPUTE |
| | `EVENT_TYPE` | Event classification | VARCHAR(30) | Xxxxx xxxxx | NA | Y | | |
| | `EVENT_DATE` | Event timestamp | DATETIME | YYYY-MM-DD HH:MM:SS | NA | Y | | |
| | `EVENT_NOTES` | Event details | VARCHAR(255) | Xxxxx xxxxx | NA | N | | |
| | `ACTOR_ROLE` | Role of user who acted | VARCHAR(15) | Xxxxx | TENANT / LANDLORD / ADMIN | Y | | |

---

## 12. The User Interface (UI) — Core UI Only

| Core UI Requirement | Route | Template File | MySQL Tables Accessed | Description |
|---|---|---|---|---|
| **Registration** | `/register` | `templates/register.html` | `USER_ACCOUNT`, `TENANT`, `LANDLORD`, `UNIT` | Registers a new Tenant or Landlord atomically with hashed password (`Werkzeug`). |
| **Login** | `/login` | `templates/login.html` | `USER_ACCOUNT`, `TENANT`, `LANDLORD`, `ADMIN` | Verifies credentials and initializes role-aware session. |
| **Display Interface** | `/dashboard`, `/bills`, `/rates`, `/disputes` | `dashboard.html`, `bills.html`, `rates.html`, `disputes.html` | `SUBMETER_BILL`, `AUDIT`, `DU_RATE_SCHEDULE`, `DISPUTE`, `DISPUTE_EVENT` | Retrieves and presents live records, KPIs, search/filtering, and audit statuses. |
| **Data Entry (1)** | `/bills/new` | `templates/bill_form.html` | `SUBMETER_BILL` | Captures Tenant, Landlord, Unit, billing period, readings, and charged rate with live kWh & total computation. |
| **Update (1)** | `/bills/<id>/edit` | `templates/bill_form.html` | `SUBMETER_BILL` | Loads an existing bill into editable fields and commits recalculated updates to MySQL. |
| **Delete (1)** | `/bills/<id>/delete` | `templates/bill_delete.html` | `SUBMETER_BILL` (cascades to `AUDIT`, `OCR_EXTRACTION`, `DISPUTE`, `DISPUTE_EVENT`) | Displays full record details and dependent counts before performing confirmed deletion. |
| **Transaction (1 — 2 Actors)** | `/transactions` | `templates/transactions.html` | `AUDIT`, `DISPUTE`, `DISPUTE_EVENT`, `SUBMETER_BILL`, `DU_RATE_SCHEDULE` | **Actor 1 (Tenant):** Audits a bill against official DU rate and atomically inserts `AUDIT`, `DISPUTE`, and `DISPUTE_EVENT`. **Actor 2 (Landlord):** Updates `DISPUTE`, optionally adjusts `SUBMETER_BILL` to official rate, and logs `DISPUTE_EVENT`. |

---

## 13. The Developer's Profile

- **Name:** Daniel Ken A. Paumba  
- **Project Role:** Project Manager & Full-Stack Developer  
- **Project:** WattWise — Transparent Electricity Sub-Metering Audit Platform  
- **Technical Skills:** Python (Flask), MySQL Relational Database Design & Normalization, Crow's Foot ERD & Data Dictionary Modeling, HTML5 / CSS3 / JavaScript, Web Application Development, Requirements Analysis & Regulatory Research (ERC/DU pass-through billing).  
- **Location:** Cebu, Philippines  
- **Certification:** *I certify to the best of my knowledge that the project and documentation submitted are original.*

# Antigravity Demo Project: GreenGrid Analytics

## Session Context
**Title:** Scaling Context with Knowledge Catalog: How Aggregation and Enrichment Drive Agentic AI
**Duration:** 30 Minutes (15 min pitch / 15 min demo)
**Target Audience:** Enterprise Data Architects, Governance Leads, AI Engineers (Nordics Summit)
**Core Narrative:** Moving beyond traditional governance—proving that metadata propagation and enriched context are the foundational engines for safe, scalable Agentic AI.

---

## 1. Data Generation Module Requirements

To run this in Antigravity, we need to generate mock data spanning two distinct domains (IoT and CRM) and create a downstream joined view to demonstrate lineage and propagation. 

### Source A: IoT Telemetry (Data Warehouse / Lakehouse)
*Represents raw, unenriched technical data.*
*   **Table Name:** `raw_turbine_telemetry`
*   **Schema:**
    *   `trb_id` (STRING) - Turbine ID
    *   `ts` (TIMESTAMP) - Event time
    *   `wnd_spd_ms` (FLOAT) - Obscure column name for wind speed
    *   `rot_rpm` (FLOAT) - Rotor speed
    *   `tmp_c` (FLOAT) - Component temperature
    *   `err_cd` (STRING) - Error code if anomaly detected

### Source B: CRM System (Transactional DB)
*Represents customer data containing sensitive PII.*
*   **Table Name:** `commercial_accounts`
*   **Schema:**
    *   `account_id` (STRING) - Customer ID
    *   `company_name` (STRING) - Client Name
    *   `contact_email` (STRING) - PII 
    *   `contact_phone` (STRING) - PII
    *   `assigned_trb_id` (STRING) - Foreign key mapping customer to turbine power allocation
    *   `region` (STRING) - Geographic sector (e.g., "Norrland", "Svealand")

### Downstream Data Asset: The Joined Table
*Represents the curated asset that business users and AI Agents query.*
*   **Table Name:** `maintenance_impact_table`
*   **Logic:** Joins `raw_turbine_telemetry` (where `err_cd` is not null) with `commercial_accounts` on `trb_id` = `assigned_trb_id`.

---

## 2. Knowledge Catalog Setup & Configurations

Once the data is generated, configure the Knowledge Catalog in Antigravity to showcase the "Three Pillars" (Aggregation, Enrichment, Discovery).

### Step 2.1: Aggregation
*   Configure Antigravity connectors to ingest metadata and lineage from both the IoT Telemetry datastore and the CRM datastore.
*   Ensure the lineage graph correctly maps `raw_turbine_telemetry` and `commercial_accounts` into `maintenance_impact_table`.

### Step 2.2: Enrichment
*   **Business Glossary:** Map `wnd_spd_ms` to a term "Average Wind Speed (m/s)".
*   **Metric Formula:** Add a business rule for maintenance cost estimation (e.g., "Standard turbine fault inspection costs 15,000 SEK base + 500 SEK per hour of downtime").

### Step 2.3: Tagging & Metadata Propagation
*   **Action:** Apply a `PII_RESTRICTED` policy tag to `contact_email` and `contact_phone` in the `commercial_accounts` source table.
*   **Demo Effect:** Ensure the propagation engine runs so that the downstream `maintenance_impact_table` automatically inherits the `PII_RESTRICTED` tag on those inherited columns.

---

## 3. Demo Run of Show (15 Minutes)

### Part 1: The Context Foundation & Propagation (5-7 mins)
1.  **Show Aggregation & Enrichment:** Briefly show the Antigravity UI. Search for `wnd_spd_ms` and show how the catalog enriches it with human-readable definitions and metrics.
2.  **Show Propagation:** Navigate to the Lineage view for `maintenance_impact_table`. 
3.  **The "Aha" Moment:** Highlight that even though the data engineer who built the view didn't tag it, the catalog automatically pushed the `PII_RESTRICTED` tag down from the CRM source. Governance at scale.

### Part 2: Agentic Consumption (8-10 mins)
**The Scenario:** An internal operations agent needs to assess maintenance impacts.

1.  **The "Blind" Agent Query:**
    *   *Prompt:* "Which turbines in the Svealand sector need maintenance, what is the estimated cost, and who are the contacts?"
    *   *Result:* Agent hallucinates the cost, doesn't understand the `err_cd` mappings, and attempts to print raw email addresses.
2.  **The Context-Aware Agent (Catalog-Connected):**
    *   *Behind the scenes:* The Agent queries the Antigravity Knowledge Catalog API to pull schema definitions, metrics, and policy tags before querying the data.
    *   *Prompt:* Run the exact same query.
    *   *Result:* 
        *   Calculates cost correctly in SEK using the catalog's metric formula.
        *   **Crucial Output:** *"I found 3 turbines requiring maintenance. Note: Contact details in this dataset are tagged as PII_RESTRICTED. I have masked the emails for compliance. Would you like me to trigger an automated secure notification workflow instead?"*

---

## Next Steps for the Demo Team
- [ ] Initialize Antigravity Data Generation Module with the schemas above.
- [ ] Configure the lineage parser to pick up the `maintenance_impact_table`.
- [ ] Setup the two Agent personas (one with direct DB access, one with DB + Catalog API access).

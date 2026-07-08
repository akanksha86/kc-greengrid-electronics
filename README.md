# GreenGrid Analytics: Scaling Context with Knowledge Catalog

Welcome to **GreenGrid Analytics**, a demonstration repository showing how modern data governance, metadata aggregation, and lineage enrichment drive robust and compliant Agentic AI systems. 

This project accompanies the presentation **"Scaling Context with Knowledge Catalog: How Aggregation and Enrichment Drive Agentic AI"** for the Nordics Summit.

---

## 📖 Overview

Traditional data governance is often viewed as a compliance bottleneck. This project demonstrates the opposite: **governance is the foundational context engine that enables AI agents to operate safely, accurately, and autonomously.**

The demo centers around two distinct data domains (IoT and CRM) feeding into a downstream joined view. An AI Agent attempts to resolve operations requests using both a "blind" approach (no context) and a "context-aware" approach (connected to the Knowledge Catalog).

```mermaid
graph TD
    A[raw_turbine_telemetry <br/> IoT/Technical Data] --> C[maintenance_impact_table <br/> Curated Downstream Table]
    B[commercial_accounts <br/> CRM/PII Data] --> C
    
    C --> D{AI Operations Agent}
    
    classDef source fill:#1f77b4,stroke:#fff,stroke-width:2px,color:#fff;
    classDef downstream fill:#2ca02c,stroke:#fff,stroke-width:2px,color:#fff;
    class A,B source;
    class C downstream;
```

---

## 🗂 Data Schema

### 1. Source A: IoT Telemetry (`raw_turbine_telemetry`)
*Represents unenriched, raw technical measurements from wind turbines.*

| Column Name | Type | Description |
| :--- | :--- | :--- |
| `trb_id` | `STRING` | Unique identifier for the wind turbine (e.g., `TRB-NOR-001`) |
| `ts` | `TIMESTAMP` | Telemetry observation timestamp |
| `wnd_spd_ms` | `FLOAT` | Obscure technical name representing Wind Speed in meters per second |
| `rot_rpm` | `FLOAT` | Rotor rotation speed (revolutions per minute) |
| `tmp_c` | `FLOAT` | Internal component temperature in Celsius |
| `err_cd` | `STRING` | Diagnostic error code (e.g., `ERR_STORM_BRAKE`, `ERR_HIGH_VIBRATION`) or `NULL` |

### 2. Source B: CRM Accounts (`commercial_accounts`)
*Represents enterprise customer accounts and sensitive contact details.*

| Column Name | Type | Description |
| :--- | :--- | :--- |
| `account_id` | `STRING` | Unique CRM customer UUID |
| `company_name` | `STRING` | Enterprise client company name |
| `contact_email` | `STRING` | Contact email address (**PII - Restricted**) |
| `contact_phone` | `STRING` | Contact telephone number (**PII - Restricted**) |
| `assigned_trb_id`| `STRING` | Turbine allocation mapping (Foreign Key to `trb_id`) |
| `region` | `STRING` | Geographic sector (e.g., `"Norrland"`, `"Svealand"`, `"Götaland"`) |

### 3. Downstream Asset: Joined Table (`maintenance_impact_table`)
A curated table combining the technical telemetry with customer profiles to assess the impact of equipment faults.
*   **Join Condition:** `trb_id = assigned_trb_id`
*   **Filter Condition:** `err_cd IS NOT NULL`

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- A Google Cloud Platform (GCP) project with BigQuery enabled
- Google Cloud SDK (`gcloud` CLI) authenticated on your system

### Installation

1. **Clone the Repository**
   ```bash
   git clone <your-repo-url>
   cd greengrid-analytics
   ```

2. **Set Up Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**
   Copy the template environment file and update it with your GCP details:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and fill in your configuration:
   ```env
   GOOGLE_CLOUD_PROJECT=your-gcp-project-id
   BIGQUERY_DATASET_ID=greengrid_analytics
   LOCATION=europe-west1
   ```

4. **Run the Data Generator**
   ```bash
   python -m data_generation.generate_data
   ```

---

## 🏷 Policy Tags & Metadata Propagation

To demonstrate automated metadata propagation:
1. Create a **Policy Tag Taxonomy** in your GCP project's Dataplex / BigQuery Policy Tags.
2. Add a tag called `PII_RESTRICTED`.
3. Copy the fully-qualified resource name of the tag (looks like `projects/.../locations/.../taxonomies/.../policyTags/...`).
4. Add it to your `.env` file:
   ```env
   POLICY_TAG_PII=projects/your-project/locations/your-location/taxonomies/your-taxonomy/policyTags/your-tag
   ```
5. Re-run `python -m data_generation.generate_data`.

The script will attach the policy tag to the raw customer contact fields in `commercial_accounts`. Once ingested, the Dataplex/BigQuery catalog propagates the security tag downstream to the matching columns in `maintenance_impact_table` automatically.

---

## 🖥️ Gradio Side-by-Side Agent Duel UI

This project includes a beautiful side-by-side Gradio comparison interface. It showcases the **"Agent Duel"** between the **Operations Agent** (direct BigQuery access with no metadata context) and the **Context-Aware Operations Agent** (connected to the Dataplex Knowledge Catalog).

### Running the UI
1. Ensure your virtual environment is active.
2. Launch the Gradio interface:
   ```bash
   python -m ui.gradio_demo
   ```
3. Open your browser and navigate to: `http://localhost:7861`

### Demo Scenarios Supported
*   **Scenario 1: Svealand Maintenance Impact**: Demonstrates the Agent using business metric formulas and PII policy tagging from the catalog to mask sensitive records and calculate SEK maintenance inspection costs correctly.
*   **Scenario 2: Storm-Braked Turbines**: Showcases how the business glossary mapping instantly translates natural language concepts like "wind speed" to obscure columns like `wnd_spd_ms`, preventing SQL generation failures.

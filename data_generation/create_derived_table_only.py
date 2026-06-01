import os
import sys
from google.cloud import bigquery
from dotenv import load_dotenv

# Load environment configuration from .env
# Since the script runs inside KC Demo NS/data_generation/, let's locate .env in parent directory
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
env_path = os.path.join(parent_dir, '.env')
load_dotenv(dotenv_path=env_path, override=True)

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
DATASET_ID = os.environ.get("BIGQUERY_DATASET_ID", "greengrid_analytics")

if not PROJECT_ID:
    print("Error: GOOGLE_CLOUD_PROJECT is not set in your .env file.")
    sys.exit(1)

client = bigquery.Client(project=PROJECT_ID)

table_id = f"{PROJECT_ID}.{DATASET_ID}.maintenance_impact_table"
view_id = f"{PROJECT_ID}.{DATASET_ID}.maintenance_impact_view"

print(f"=== GreenGrid Analytics - Derived Table Creator Only ===")

# 1. Clean up the old view if it exists to avoid name collisions
try:
    client.delete_table(view_id, not_found_ok=True)
    print(f"Successfully cleaned up view: {view_id}")
except Exception as e:
    print(f"Notice: Old view cleanup skipped: {e}")

# 2. Execute CTAS to create physical table (triggers automatic Dataplex lineage)
joined_query = f"""
CREATE OR REPLACE TABLE `{table_id}` AS
SELECT 
    t.trb_id,
    t.ts,
    t.wnd_spd_ms,
    t.rot_rpm,
    t.tmp_c,
    t.err_cd,
    c.account_id,
    c.company_name,
    c.contact_email,
    c.contact_phone,
    c.region
FROM `{PROJECT_ID}.{DATASET_ID}.raw_turbine_telemetry` t
INNER JOIN `{PROJECT_ID}.{DATASET_ID}.commercial_accounts` c
ON t.trb_id = c.assigned_trb_id
WHERE t.err_cd IS NOT NULL
"""

print(f"Creating physical derived table '{table_id}' via CTAS...")
try:
    # Clean up existing table if any
    client.delete_table(table_id, not_found_ok=True)
    
    query_job = client.query(joined_query)
    query_job.result() # Wait for execution to finish
    print(f"\nSUCCESS: Derived table '{table_id}' is ready!")
    print("Lineage from base tables to 'maintenance_impact_table' is now registered in Dataplex!")
except Exception as e:
    print(f"\nError executing query: {e}")
    sys.exit(1)

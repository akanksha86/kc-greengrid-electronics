import os
import random
import sys
import uuid
from typing import Dict
from datetime import datetime, timedelta, timezone
from google.cloud import bigquery
import pandas as pd
from dotenv import load_dotenv

# Load environment configuration
load_dotenv(override=True)

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
DATASET_ID = os.environ.get("BIGQUERY_DATASET_ID", "greengrid_analytics")
LOCATION = os.environ.get("LOCATION", "europe-west1")

# Initialize BigQuery client
if not PROJECT_ID:
    print("Error: GOOGLE_CLOUD_PROJECT environment variable is not set. Please configure it in your .env file.")
    sys.exit(1)

client = bigquery.Client(project=PROJECT_ID)

# Helper functions for generating realistic mock enterprise customer profiles without Faker
def get_random_company_name():
    prefixes = ["Nordic", "Svea", "Baltic", "Scania", "Polar", "Apex", "Eco", "Green", "Nova", "Vind", "Stockholm", "Malmö", "Gothenburg"]
    mid = ["Wind", "Energy", "Power", "Grid", "Turbine", "Systems", "Utilities", "Elektriska", "Kraft"]
    suffixes = ["AB", "Group", "AS", "Holdings"]
    return f"{random.choice(prefixes)} {random.choice(mid)} {random.choice(suffixes)}"

def get_random_phone():
    return f"+46 {random.randint(70, 79)} {random.randint(100, 999)} {random.randint(10, 99)} {random.randint(10, 99)}"


def create_dataset(dataset_name):
    dataset_id = f"{PROJECT_ID}.{dataset_name}"
    dataset = bigquery.Dataset(dataset_id)
    dataset.location = LOCATION
    try:
        client.create_dataset(dataset, exists_ok=True, timeout=30)
        print(f"Dataset {dataset_id} is ready (created or already exists).")
    except Exception as e:
        print(f"Error preparing dataset {dataset_id}: {e}")


def generate_turbines(num_turbines=15):
    """Generates a metadata list of turbines across different regions."""
    regions = ["Norrland", "Svealand", "Götaland"]
    region_codes = {"Norrland": "NOR", "Svealand": "SVE", "Götaland": "GOT"}
    turbines = []
    for i in range(num_turbines):
        region = random.choice(regions)
        code = region_codes[region]
        trb_id = f"TRB-{code}-{i+1:03d}"
        turbines.append({
            "trb_id": trb_id,
            "region": region
        })
    return turbines

def generate_turbine_telemetry(turbines, days_back=3):
    """Generates raw, unenriched IoT telemetry for wind turbines."""
    data = []
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=days_back)
    
    # Generate hourly telemetry data
    current_time = start_time
    while current_time <= end_time:
        for turbine in turbines:
            trb_id = turbine["trb_id"]
            
            # Obscure wind speed measurement (wnd_spd_ms)
            wnd_spd = round(random.uniform(3.0, 25.0), 2)
            
            # Correlate rotor speed (RPM) with wind speed
            if wnd_spd > 22.0:
                # Storm/High wind condition: auto-braking mode activated
                rot_rpm = round(random.uniform(1.0, 3.0), 2)
                err_cd = "ERR_STORM_BRAKE"
                tmp_c = round(random.uniform(45.0, 55.0), 2)
            elif wnd_spd < 4.0:
                # Calm wind: Turbine idle
                rot_rpm = 0.0
                err_cd = None
                tmp_c = round(random.uniform(15.0, 22.0), 2)
            else:
                # Normal operational range
                rot_rpm = round(wnd_spd * 7.5 + random.uniform(-1.5, 1.5), 2)
                tmp_c = round(20.0 + (rot_rpm * 0.12) + random.uniform(-2.0, 2.0), 2)
                
                # Randomly introduce technical anomalies (2-3% probability)
                anomaly_roll = random.random()
                if anomaly_roll > 0.98:
                    err_cd = "ERR_HIGH_VIBRATION"
                    tmp_c += round(random.uniform(20.0, 35.0), 2)  # Sudden friction temperature spike
                elif anomaly_roll > 0.96:
                    err_cd = "ERR_GEARBOX_OVERHEAT"
                    tmp_c = round(random.uniform(85.0, 105.0), 2)
                else:
                    err_cd = None
                    
            data.append({
                "trb_id": trb_id,
                "ts": current_time.strftime("%Y-%m-%d %H:%M:%S"),
                "wnd_spd_ms": wnd_spd,
                "rot_rpm": rot_rpm,
                "tmp_c": tmp_c,
                "err_cd": err_cd
            })
        current_time += timedelta(hours=1)
        
    return pd.DataFrame(data)

def generate_commercial_accounts(turbines):
    """Generates CRM commercial account data containing sensitive PII."""
    data = []
    # Map each turbine to a specific enterprise commercial account
    for turbine in turbines:
        trb_id = turbine["trb_id"]
        region = turbine["region"]
        
        company_name = get_random_company_name()
        # Generate matching professional Swedish-style email and phone
        clean_company = company_name.lower().replace(" ", "").replace(",", "").replace(".", "").replace("-", "")
        contact_email = f"operations@{clean_company}.se"
        contact_phone = get_random_phone()
        
        data.append({
            "account_id": str(uuid.uuid4()),
            "company_name": company_name,
            "contact_email": contact_email,
            "contact_phone": contact_phone,
            "assigned_trb_id": trb_id,
            "region": region
        })
        
    return pd.DataFrame(data)


def load_to_bigquery(df, table_name):
    """Loads a pandas DataFrame into BigQuery."""
    table_id = f"{PROJECT_ID}.{DATASET_ID}.{table_name}"
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE",
    )
    job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
    job.result()
    print(f"Successfully loaded {len(df)} rows into {table_id}")

def create_derived_table(table_name, query):
    """Creates or replaces a BigQuery table using CTAS to establish physical lineage."""
    table_id = f"{PROJECT_ID}.{DATASET_ID}.{table_name}"
    ctas_query = f"CREATE OR REPLACE TABLE `{table_id}` AS {query}"
    try:
        # Delete table if it exists as a view to prevent conflicts
        client.delete_table(table_id.replace("`", ""), not_found_ok=True)
        query_job = client.query(ctas_query)
        query_job.result()
        print(f"Successfully created derived table {table_id} (Lineage established)")
    except Exception as e:
        print(f"Error creating derived table {table_id}: {e}")

def attach_policy_tags(table_id, column_tags: Dict[str, str]):
    """Attaches policy tags to columns in a BigQuery table for PII demonstration."""
    try:
        table = client.get_table(table_id)
        schema = list(table.schema)
        new_schema = []
        for field in schema:
            if field.name in column_tags:
                field_dict = field.to_api_repr()
                field_dict['policyTags'] = {'names': [column_tags[field.name]]}
                new_schema.append(bigquery.SchemaField.from_api_repr(field_dict))
            else:
                new_schema.append(field)
        
        table.schema = new_schema
        client.update_table(table, ["schema"])
        print(f"Attached policy tags to {table_id}: {list(column_tags.keys())}")
    except Exception as e:
        print(f"Warning: Failed to attach policy tags to {table_id}. Ensure tags exist. Error: {e}")

if __name__ == "__main__":
    print("=== GreenGrid Analytics - Data Generation Module ===")
    
    # 1. Initialize dataset
    create_dataset(DATASET_ID)
    
    # 2. Generate structure metadata
    print("\nGenerating mock layout...")
    turbines = generate_turbines(num_turbines=100)
    
    # 3. Generate source tables
    print("Generating turbine telemetry data (Source A)...")
    telemetry_df = generate_turbine_telemetry(turbines, days_back=2)

    
    print("Generating commercial account data (Source B)...")
    accounts_df = generate_commercial_accounts(turbines)
    
    # 4. Load raw datasets into BigQuery
    print("\nLoading tables to BigQuery...")
    load_to_bigquery(telemetry_df, "raw_turbine_telemetry")
    load_to_bigquery(accounts_df, "commercial_accounts")
    
    # 5. Create downstream joined table establishing lineage
    print("\nCreating downstream lineage table (maintenance_impact_table)...")
    joined_query = f"""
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
    create_derived_table("maintenance_impact_table", joined_query)
    
    # 6. Attach policy tags if configured
    POLICY_TAG_PII = os.environ.get("POLICY_TAG_PII")
    if POLICY_TAG_PII and "your-gcp-project-id" not in POLICY_TAG_PII:
        print("\nAttaching PII restricted policy tags for compliance simulation...")
        accounts_table_id = f"{PROJECT_ID}.{DATASET_ID}.commercial_accounts"
        attach_policy_tags(accounts_table_id, {
            "contact_email": POLICY_TAG_PII,
            "contact_phone": POLICY_TAG_PII
        })
    else:
        print("\n[SKIP] PII policy tags attachment skipped. Configure POLICY_TAG_PII in .env to test propagation.")
        
    print("\n=== Data Generation Complete ===")


import os
import logging
import sys
from google.cloud import dataplex_v1
from google.api_core import exceptions
from dotenv import load_dotenv

# Load environment configuration
load_dotenv(override=True)

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
LOCATION = os.environ.get("LOCATION", "europe-west1")
GLOSSARY_ID = "greengrid-common-glossary"

logger = logging.getLogger(__name__)

def create_greengrid_glossary():
    if not PROJECT_ID:
        print("Error: GOOGLE_CLOUD_PROJECT environment variable is not set in .env.")
        sys.exit(1)

    client = dataplex_v1.BusinessGlossaryServiceClient()
    parent = f"projects/{PROJECT_ID}/locations/{LOCATION}"
    glossary_name = f"{parent}/glossaries/{GLOSSARY_ID}"
    
    # 1. Create Business Glossary
    try:
        glossary = dataplex_v1.Glossary()
        glossary.display_name = "GreenGrid Common Glossary"
        glossary.description = "Business terms for wind energy IoT telemetry and commercial CRM data domains"
        
        print(f"Creating Dataplex Glossary '{GLOSSARY_ID}' in {LOCATION}...")
        op = client.create_glossary(parent=parent, glossary=glossary, glossary_id=GLOSSARY_ID)
        op.result()
        print("Successfully created Business Glossary.")
    except exceptions.AlreadyExists:
        print(f"Glossary '{GLOSSARY_ID}' already exists.")
    except Exception as e:
        print(f"Error creating glossary: {e}")
        return

    # 2. Define and Create Terms
    terms = [
        {
            "id": "turbine-id",
            "display": "Turbine Identifier",
            "desc": "Unique enterprise asset identifier code assigned to a physical wind turbine (e.g., TRB-NOR-001)."
        },
        {
            "id": "average-wind-speed",
            "display": "Average Wind Speed (m/s)",
            "desc": "The average speed of the wind measured in meters per second at turbine hub height, used to forecast power output."
        },
        {
            "id": "operating-error-code",
            "display": "Operating Error Code",
            "desc": "Standard diagnostic diagnostic error code raised by a turbine controller when fault/braking states occur."
        },
        {
            "id": "pii-restricted-contact",
            "display": "PII Restricted Contact Details",
            "desc": "Direct client contact identifiers (emails/phone numbers) designated as high-sensitivity PII under privacy regulations."
        },
        {
            "id": "geographic-region-code",
            "display": "Geographic Region Code",
            "desc": "The regional power market sector grid designation (e.g., Norrland, Svealand, Götaland)."
        }
    ]

    print("\nPopulating Glossary Terms...")
    for t in terms:
        term_id = t['id']
        try:
            term = dataplex_v1.GlossaryTerm()
            term.display_name = t['display']
            term.description = t['desc']
            term.parent = glossary_name
            
            print(f" -> Creating term: {term_id}...")
            client.create_glossary_term(parent=glossary_name, term=term, term_id=term_id)
            print(f"    Created term '{term_id}'.")
        except exceptions.AlreadyExists:
            print(f"    Term '{term_id}' already exists.")
        except Exception as e:
            print(f"    Error creating term '{term_id}': {e}")

if __name__ == "__main__":
    print("=== GreenGrid Analytics - Business Glossary Setup ===")
    create_greengrid_glossary()
    print("=== Glossary Setup Complete ===")

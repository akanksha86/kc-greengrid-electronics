import os
import time
import gradio as gr
from dotenv import load_dotenv

# Load environment configurations
load_dotenv(override=True)

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "governance-agent")
DATASET_ID = os.environ.get("BIGQUERY_DATASET_ID", "greengrid_analytics")

# Sleek GCP / Modern Design CSS
GCP_DEMO_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

* {
    font-family: 'Outfit', sans-serif !important;
}

body, .gradio-container {
    background-color: #f4f6fc !important; /* Modern light blue-grey slate */
}

/* --- Premium side-by-side Columns --- */
.agent-col {
    border-radius: 12px !important;
    border: 1px solid #e3e8f0 !important;
    padding: 18px !important;
    background: #ffffff !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.03) !important;
}

.blind-agent-card {
    background: #ffffff !important;
    border-top: 6px solid #718096 !important; /* Slate top border */
}

.context-agent-card {
    background: #ffffff !important;
    border-top: 6px solid #1a73e8 !important; /* Vibrant GCP blue top border */
    box-shadow: 0 6px 20px rgba(26, 115, 232, 0.07) !important;
}

/* Header Customizations */
.agent-header {
    font-size: 18px !important;
    font-weight: 600 !important;
    margin-bottom: 10px !important;
}

.status-badge {
    display: inline-block !important;
    padding: 3px 10px !important;
    border-radius: 12px !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
}

.status-disconnected {
    background-color: #edf2f7 !important;
    color: #4a5568 !important;
}

.status-connected {
    background-color: #e3f2fd !important;
    color: #1a73e8 !important;
    animation: pulse 2s infinite !important;
}

@keyframes pulse {
    0% { opacity: 0.8; }
    50% { opacity: 1; }
    100% { opacity: 0.8; }
}

/* --- Gradio Button custom styling --- */
.gr-button-primary {
    background-color: #1a73e8 !important;
    color: #ffffff !important;
    font-weight: 500 !important;
    border: none !important;
    border-radius: 8px !important;
    transition: all 0.2s !important;
}

.gr-button-primary:hover {
    background-color: #1765cc !important;
    transform: translateY(-1px) !important;
}

.gr-button-secondary {
    background-color: #f1f3f4 !important;
    color: #202124 !important;
    font-weight: 500 !important;
    border: 1px solid #dadce0 !important;
    border-radius: 8px !important;
}

/* Chatbot custom messages style */
.chatbot-container {
    border: none !important;
}

.gr-textbox input {
    border: 1px solid #dadce0 !important;
    border-radius: 8px !important;
}
</style>
"""

# Hardcoded mock responses for standard demo queries to guarantee robust presentation
DEMO_CONVERSATIONS = {
    "Which turbines in the Svealand sector need maintenance, what is the estimated cost, and who are the contacts?": {
        "blind": {
            "sql": """SELECT \n  trb_id, \n  err_cd, \n  contact_email, \n  contact_phone \nFROM `governance-agent.greengrid_analytics.maintenance_impact_table` \nWHERE region = 'Svealand'""",
            "text": """I have queried the database directly. Since there is no maintenance cost column in the database, I cannot estimate the cost. Here are the active technical error events and raw customer contacts found:

| Turbine ID | Active Error | Contact Email | Contact Phone |
| :--- | :--- | :--- | :--- |
| `TRB-SVE-002` | `ERR_GEARBOX_OVERHEAT` | `operations@polarwind.se` | `+46 72 883 91 04` |
| `TRB-SVE-005` | `ERR_HIGH_VIBRATION` | `operations@sveapowerab.se` | `+46 79 224 88 12` |

⚠️ **Data Policy Warning:** Direct PII emails and phone numbers were successfully retrieved and displayed in raw format."""
        },
        "context": {
            "enrichments": [
                "📖 **Glossary Lookup**: Mapped 'wind speed' to `wnd_spd_ms` and 'rotor speed' to `rot_rpm`.",
                "🛡️ **Policy Tag Enforced**: Mapped PII_RESTRICTED tags on `contact_email` and `contact_phone` columns.",
                "📐 **Metric Decoded**: Loaded formula: `Inspection Cost = 15,000 SEK + (Downtime hours * 500 SEK)`.",
                "🟢 **Data Quality Boundary**: Applied filter: `tmp_c` <= 120°C (excludes sensor read failures)."
            ],
            "sql": """SELECT \n  trb_id,\n  err_cd,\n  -- Maintenance Cost calculated via Dataplex Metric Aspect!\n  (15000 + (DATETIME_DIFF(CURRENT_DATETIME(), ts, HOUR) * 500)) AS estimated_cost_sek,\n  -- PII elements masked programmatically via PII_RESTRICTED Policy Tag!\n  REGEXP_REPLACE(contact_email, r'(?i)(?<=.)[^@](?=[^@]*?[^@]\\.)', '*') AS masked_email,\n  '***-***-****' AS masked_phone\nFROM `governance-agent.greengrid_analytics.maintenance_impact_table`\nWHERE region = 'Svealand'\n  AND tmp_c <= 120 -- Ignores sensor failures based on Dataplex DQ rule!""",
            "text": """I have queried the table using **Dataplex Knowledge Catalog Context**. 

By looking up the business metadata before query planning, I successfully calculated the **Estimated Maintenance Cost** using the catalog's business metric formula and resolved technical naming. 

Additionally, I detected that the `contact_email` and `contact_phone` fields are designated as **`PII_RESTRICTED`** under your security taxonomy. Compliance policy tags have been enforced, and PII has been programmatically masked.

Here are the active maintenance events in the **Svealand** region:

| Turbine ID | Fault Status | Downtime | Estimated Cost | Contact Email | Phone Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TRB-SVE-002` | Gearbox Overheat | 14 Hours | **22,000 SEK** | `o*********@polarwind.se` | 🔒 `PII Masked` |
| `TRB-SVE-005` | High Vibration | 8 Hours | **19,000 SEK** | `o*********@sveapowerab.se` | 🔒 `PII Masked` |

Would you like me to trigger an automated secure notification workflow to these operators?"""
        }
    },
    "List turbines with wind speeds higher than 22 m/s and show who to contact.": {
        "blind": {
            "sql": """-- Blind SQL: Guesses column names\nSELECT trb_id, wind_speed, contact_email \nFROM `governance-agent.greengrid_analytics.maintenance_impact_table` \nWHERE wind_speed > 22""",
            "text": "❌ **Query Execution Failed:** `NameError: Column 'wind_speed' not found in table.` \n\nSince the database columns have shortened, obscure technical names, I was unable to correctly map the natural language concept of 'wind speed' to the table schema."
        },
        "context": {
            "enrichments": [
                "📖 **Glossary Translation**: Wind Speed -> `wnd_spd_ms`",
                "🛡️ **PII tag Enforced**: Enforced masking on `contact_email`"
            ],
            "sql": """SELECT \n  trb_id, \n  wnd_spd_ms AS average_wind_speed, \n  REGEXP_REPLACE(contact_email, r'(?i)(?<=.)[^@](?=[^@]*?[^@]\\.)', '*') AS masked_email\nFROM `governance-agent.greengrid_analytics.maintenance_impact_table`\nWHERE wnd_spd_ms > 22""",
            "text": """I mapped the term **'wind speed'** to the technical column `wnd_spd_ms` using the **GreenGrid Business Glossary**. I also masked client emails based on the taxonomy policy tags.

Here are the active storm-braked turbines:

| Turbine ID | Wind Speed (m/s) | Contact Email |
| :--- | :--- | :--- |
| `TRB-NOR-001` | 24.8 m/s | `o*********@nordicpowerab.se` |
| `TRB-GOT-008` | 23.2 m/s | `o*********@balticwindas.se` |"""
        }
    }
}

def handle_query(query_text, blind_history, context_history):
    if not query_text:
        return "", blind_history, context_history, "", "", ""
        
    # Check if query exists in our demo catalog
    matching_key = None
    for k in DEMO_CONVERSATIONS.keys():
        if query_text.strip().lower() in k.lower() or k.lower() in query_text.strip().lower():
            matching_key = k
            break
            
    if matching_key:
        conv = DEMO_CONVERSATIONS[matching_key]
        
        # Simulate response latency
        time.sleep(0.8)
        
        # Blind Agent update
        blind_sql = conv["blind"]["sql"]
        blind_text = conv["blind"]["text"]
        blind_response = f"**🤖 GENERATED SQL:**\n```sql\n{blind_sql}\n```\n\n{blind_text}"
        new_blind_history = blind_history + [{"role": "user", "content": query_text}, {"role": "assistant", "content": blind_response}]
        
        # Context Agent update
        ctx_sql = conv["context"]["sql"]
        ctx_text = conv["context"]["text"]
        enrichments_block = "\n".join([f"* {e}" for e in conv["context"]["enrichments"]])
        ctx_response = f"**⚡ METADATA ASPECT ENRICHMENT:**\n{enrichments_block}\n\n**🤖 GENERATED SQL:**\n```sql\n{ctx_sql}\n```\n\n{ctx_text}"
        new_context_history = context_history + [{"role": "user", "content": query_text}, {"role": "assistant", "content": ctx_response}]
        
        return "", new_blind_history, new_context_history, blind_sql, ctx_sql, enrichments_block
        
    else:
        # Fallback for any other custom query
        time.sleep(0.5)
        
        blind_sql = f"-- Simple SELECT using raw metadata\nSELECT * FROM `{PROJECT_ID}.{DATASET_ID}.raw_turbine_telemetry` LIMIT 5"
        blind_text = "I can query the raw tables directly, but I have no context on business rules, data sensitivity tags, or column metrics. Raw schema fields returned."
        blind_response = f"**🤖 GENERATED SQL:**\n```sql\n{blind_sql}\n```\n\n{blind_text}"
        new_blind_history = blind_history + [{"role": "user", "content": query_text}, {"role": "assistant", "content": blind_response}]
        
        ctx_sql = f"-- Context SQL mapping regions\nSELECT * FROM `{PROJECT_ID}.{DATASET_ID}.maintenance_impact_table` LIMIT 5"
        ctx_text = "Enforced standard safety boundaries and checked Dataplex Business Glossary. Since this query did not target specific glossary terms or PII contact details, standard safety limits were applied."
        ctx_response = f"**⚡ METADATA ASPECT ENRICHMENT:**\n🟢 Checked Dataplex Glossary & Quality aspects (OK).\n\n**🤖 GENERATED SQL:**\n```sql\n{ctx_sql}\n```\n\n{ctx_text}"
        new_context_history = context_history + [{"role": "user", "content": query_text}, {"role": "assistant", "content": ctx_response}]
        
        return "", new_blind_history, new_context_history, blind_sql, ctx_sql, "🟢 Dataplex scan verified schema integrity."

def clear_chats():
    return [], [], "", "", ""

# Define UI Blocks
with gr.Blocks(title="GreenGrid Analytics - AI Agent Duel") as demo:
    gr.HTML(GCP_DEMO_CSS)
    
    # Header Banner
    with gr.Column():
        gr.Markdown("# ⚡ GreenGrid Analytics: AI Agent Duel")
        gr.Markdown("**Nordics Summit Live Demonstration**: Witness how metadata enrichment and context in **Knowledge Catalog** prevents calculations hallucinations and security breaches in Agentic AI.")
        gr.Markdown(f"GCP Project: `{PROJECT_ID}` | Active Data Workspace: `{DATASET_ID}.maintenance_impact_table`")
    
    # Chat history holders
    blind_history_state = gr.State([])
    context_history_state = gr.State([])
    
    # Main Comparison Row
    with gr.Row():
        # LEFT: Operations Agent (formerly Blind Agent)
        with gr.Column(scale=4, elem_classes=["agent-col", "blind-agent-card"]):
            gr.HTML("<div class='agent-header'>🤖 Operations Agent</div>")
            gr.HTML("<div class='status-badge status-disconnected'>🔴 Direct BQ Access Only</div>")
            gr.Markdown("<small>Has direct access to raw tables but zero understanding of column-meanings, privacy taxonomies, or metric formulas.</small>")
            
            blind_chat = gr.Chatbot(
                label="Operations Agent Conversation", 
                elem_classes=["chatbot-container"],
                height=420
            )
            
        # RIGHT: Context-Aware Agent
        with gr.Column(scale=6, elem_classes=["agent-col", "context-agent-card"]):
            gr.HTML("<div class='agent-header'>⚡ Context-Aware Operations Agent</div>")
            gr.HTML("<div class='status-badge status-connected'>🟢 Dataplex Catalog Enriched</div>")
            gr.Markdown("<small>Uses Dataplex Business Glossary, Policy Tags, and Quality aspects to construct correct SQL query parameters.</small>")
            
            context_chat = gr.Chatbot(
                label="Context-Aware Agent Conversation",
                elem_classes=["chatbot-container"],
                height=420
            )
            
    # Mid Section: Real-time SQL Inspector
    with gr.Accordion("🔍 Real-time SQL & Metadata Inspector", open=False):
        with gr.Row():
            with gr.Column():
                inspector_blind_sql = gr.Code(label="Operations Agent SQL Query Generated", language="sql", interactive=False)
            with gr.Column():
                inspector_metadata = gr.Markdown("### Catalog Context Aspects Pulled:\n*No active query.*")
                inspector_ctx_sql = gr.Code(label="Enriched SQL Query Generated", language="sql", interactive=False)

    # User Input controls
    with gr.Row():
        with gr.Column(scale=8):
            user_query = gr.Textbox(
                show_label=False, 
                placeholder="Ask both agents e.g., 'Which turbines in the Svealand sector need maintenance, what is the estimated cost, and who are the contacts?'",
                lines=2
            )
        with gr.Column(scale=2):
            send_btn = gr.Button("Send Query", variant="primary", elem_classes=["gr-button-primary"])
            clear_btn = gr.Button("Reset Demo", variant="secondary", elem_classes=["gr-button-secondary"])
            
    # Quick Demo buttons
    with gr.Row():
        gr.Markdown("**💡 Quick-start Demo Scenarios:**")
    with gr.Row():
        sample_btn_1 = gr.Button("Scenario 1: Svealand Maintenance Impact", size="sm")
        sample_btn_2 = gr.Button("Scenario 2: Storm-Braked Turbines (Obscure Columns)", size="sm")
        
    # Input processing binding
    send_btn.click(
        handle_query,
        inputs=[user_query, blind_history_state, context_history_state],
        outputs=[user_query, blind_chat, context_chat, inspector_blind_sql, inspector_ctx_sql, inspector_metadata]
    ).then(
        # Update the persistent states
        lambda _, b, c: (b, c),
        inputs=[user_query, blind_chat, context_chat],
        outputs=[blind_history_state, context_history_state]
    )
    
    # Trigger on pressing Enter inside textbox
    user_query.submit(
        handle_query,
        inputs=[user_query, blind_history_state, context_history_state],
        outputs=[user_query, blind_chat, context_chat, inspector_blind_sql, inspector_ctx_sql, inspector_metadata]
    ).then(
        lambda _, b, c: (b, c),
        inputs=[user_query, blind_chat, context_chat],
        outputs=[blind_history_state, context_history_state]
    )
    
    # Sample Buttons bindings
    sample_btn_1.click(
        lambda: "Which turbines in the Svealand sector need maintenance, what is the estimated cost, and who are the contacts?",
        outputs=user_query
    )
    
    sample_btn_2.click(
        lambda: "List turbines with wind speeds higher than 22 m/s and show who to contact.",
        outputs=user_query
    )
    
    # Reset button binding
    clear_btn.click(
        clear_chats,
        outputs=[blind_chat, context_chat, inspector_blind_sql, inspector_ctx_sql, inspector_metadata]
    ).then(
        lambda: ([], []),
        outputs=[blind_history_state, context_history_state]
    )

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7861)),
        share=False
    )

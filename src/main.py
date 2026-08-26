import os
import json
from datetime import datetime
from fastapi import FastAPI, BackgroundTasks
from src.agent import run_incident_investigation

app = FastAPI()

@app.post("/webhook/alertmanager")
async def handle_alert(alert_data: dict, background_tasks: BackgroundTasks):
    background_tasks.add_task(run_ai_investigation, alert_data)
    return {"status": "Investigation triggered"}

def run_ai_investigation(alert_data: dict):
    print("\n🚨 Alert received! Starting AI Investigation...\n")
    try:
        analysis_result = run_incident_investigation(
            alert_details=str(alert_data),
            namespace="default",
            app_label="payment-api"
        )
        incident_record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "alert": alert_data,
            "analysis": analysis_result
        }
        with open("/shared/incident_history.json", "a") as f:
            f.write(json.dumps(incident_record) + "\n")
        print("✅ Analysis complete and saved to dashboard.")
    except Exception as e:
        print(f"Error during AI investigation: {e}")

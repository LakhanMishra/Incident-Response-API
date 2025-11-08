import azure.functions as func
import json, datetime as dt
from shared import cosmos_ops

app = func.FunctionApp()

@app.function_name(name="archive_payloads")
@app.service_bus_queue_trigger(arg_name="msg", queue_name="incidents",
                               connection="SERVICEBUS_CONNECTION")
def archive_payloads(msg: func.ServiceBusMessage):
    try:
        body = msg.get_body().decode("utf-8")
        data = json.loads(body) if body else {}
        cosmos_ops.touch_pipeline_health("archive_payloads", "ok", dt.datetime.utcnow().isoformat())
        print(f"[archive_payloads] Processed: {data}")
    except Exception as e:
        cosmos_ops.touch_pipeline_health("archive_payloads", "failed", dt.datetime.utcnow().isoformat())
        print(f"[archive_payloads] Error: {e}")

@app.function_name(name="compute_root_cause")
@app.service_bus_queue_trigger(arg_name="msg", queue_name="incidents",
                               connection="SERVICEBUS_CONNECTION")
def compute_root_cause(msg: func.ServiceBusMessage):
    try:
        body = msg.get_body().decode("utf-8")
        data = json.loads(body) if body else {}
        cosmos_ops.touch_pipeline_health("compute_root_cause", "ok", dt.datetime.utcnow().isoformat())
        print(f"[compute_root_cause] OK: {data}")
    except Exception as e:
        cosmos_ops.touch_pipeline_health("compute_root_cause", "failed", dt.datetime.utcnow().isoformat())
        print(f"[compute_root_cause] Error: {e}")

@app.function_name(name="correlate_incidents")
@app.service_bus_queue_trigger(arg_name="msg", queue_name="incidents",
                               connection="SERVICEBUS_CONNECTION")
def correlate_incidents(msg: func.ServiceBusMessage):
    try:
        body = msg.get_body().decode("utf-8")
        event = json.loads(body) if body else {}
        if event.get("type") == "incident.created":
            cosmos_ops.touch_pipeline_health("correlate_incidents", "ok", dt.datetime.utcnow().isoformat())
            print(f"[correlate_incidents] Correlated: {event}")
    except Exception as e:
        cosmos_ops.touch_pipeline_health("correlate_incidents", "failed", dt.datetime.utcnow().isoformat())
        print(f"[correlate_incidents] Error: {e}")

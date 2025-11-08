import azure.functions as func
import json, datetime as dt
from ..shared import cosmos_ops

def register_correlate(app: func.FunctionApp):
    @app.service_bus_queue_trigger(arg_name="msg", queue_name="incidents",
                                   connection="SERVICEBUS_CONNECTION")
    def correlate_incidents(msg: func.ServiceBusMessage):
        try:
            body = msg.get_body().decode("utf-8")
            event = json.loads(body) if body else {}
            if event.get("type") == "incident.created":
                cosmos_ops.touch_pipeline_health("correlate_incidents", "ok", dt.datetime.utcnow().isoformat())
                print(f"[correlate_incidents] Correlated incident: {event}")
        except Exception as e:
            cosmos_ops.touch_pipeline_health("correlate_incidents", "failed", dt.datetime.utcnow().isoformat())
            print(f"[correlate_incidents] Error: {e}")

import azure.functions as func
import json, datetime as dt
from ..shared import cosmos_ops

def register_archive(app: func.FunctionApp):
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

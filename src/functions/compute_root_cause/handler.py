import azure.functions as func
import json, datetime as dt
from ..shared import cosmos_ops

def register_compute(app: func.FunctionApp):
    @app.service_bus_queue_trigger(arg_name="msg", queue_name="incidents",
                                   connection="SERVICEBUS_CONNECTION")
    def compute_root_cause(msg: func.ServiceBusMessage):
        try:
            body = msg.get_body().decode("utf-8")
            data = json.loads(body) if body else {}
            cosmos_ops.touch_pipeline_health("compute_root_cause", "ok", dt.datetime.utcnow().isoformat())
            print(f"[compute_root_cause] Message processed successfully: {data}")
        except Exception as e:
            cosmos_ops.touch_pipeline_health("compute_root_cause", "failed", dt.datetime.utcnow().isoformat())
            print(f"[compute_root_cause] Error: {e}")

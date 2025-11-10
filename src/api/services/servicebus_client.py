# src/api/services/servicebus_client.py
import json
from azure.servicebus import ServiceBusClient, ServiceBusMessage
# ✅ FIXED IMPORT (removed dots)
from configs import settings

def _get_sb_client():
    """
    Initializes Service Bus client.
    Prefers explicit connection string (local dev).
    Falls back to managed identity if running in Azure.
    """
    if settings.servicebus_connection_string:
        return ServiceBusClient.from_connection_string(settings.servicebus_connection_string)
    if settings.servicebus_fqns:
        try:
            from azure.identity import DefaultAzureCredential
            return ServiceBusClient(
                fully_qualified_namespace=settings.servicebus_fqns,
                credential=DefaultAzureCredential()
            )
        except Exception as e:
            print(f"[WARN] Managed identity auth failed: {e}")
            return None
    return None

def send_incident_event(payload: dict):
    """
    Sends incident event to Service Bus queue.
    """
    client = _get_sb_client()
    if not client:
        print("[WARN] Service Bus client not configured; skipping event send.")
        return

    try:
        with client:
            sender = client.get_queue_sender(queue_name=settings.servicebus_queue)
            with sender:
                message = ServiceBusMessage(json.dumps(payload))
                sender.send_messages(message)
                print(f"[INFO] Incident event sent to Service Bus queue: {settings.servicebus_queue}")
    except Exception as e:
        print(f"[ERROR] Failed to send message to Service Bus: {e}")
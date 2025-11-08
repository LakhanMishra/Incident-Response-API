import requests
import json
import random
import time

API_URL = "http://127.0.0.1:8000/incidents"

#list of realistic microservices
services = [
    "payments-api",
    "orders-api",
    "auth-service",
    "inventory-api",
    "shipping-api",
    "cart-service",
    "user-profile-api",
    "notification-service",
    "analytics-service",
    "product-catalog-api",
    "search-service",
    "review-service",
    "recommendation-engine",
    "gateway-api",
    "billing-service",
    "email-service",
    "image-processor-api",
    "reporting-service",
    "customer-support-api",
    "fraud-detection-service"
]

severities = ["Low", "Medium", "High", "Critical"]

#Generate 20 random incidents
incidents = []
for i in range(40):
    incident = {
        "correlation_id": f"bulk-{i+1}",
        "service": random.choice(services),
        "severity": random.choice(severities),
        "signals": {
            "cpu": random.randint(30, 95),
            "db_timeouts": random.randint(0, 6),
            "latency_p95": random.randint(200, 2500)
        },
        "payload": {
            "error": random.choice([
                "Database timeout",
                "High latency detected",
                "Memory leak suspected",
                "Disk usage threshold exceeded",
                "Cache miss rate too high",
                "Network connection reset",
                "Thread pool exhaustion",
                "Service dependency failure"
            ])
        }
    }
    incidents.append(incident)

#Send incidents to API
for inc in incidents:
    try:
        resp = requests.post(API_URL, json=inc)
        print(f"Sent {inc['correlation_id']} ({inc['service']}) -> Status: {resp.status_code}")
        time.sleep(0.2)  # Small delay for stability
    except Exception as e:
        print(f"Failed to send {inc['correlation_id']}: {e}")

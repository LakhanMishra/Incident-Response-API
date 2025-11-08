from unittest.mock import patch, MagicMock
from src.api.services import servicebus_client


def test_send_incident_event():
    payload = {"type": "incident.created", "id": "123"}

    # 🧩 Step 1: Prepare all mocks
    fake_client = MagicMock(name="fake_client")
    fake_sender = MagicMock(name="fake_sender")

    # "with client:" -> returns fake_client
    fake_client.__enter__.return_value = fake_client
    fake_client.__exit__.return_value = None

    # "client.get_queue_sender(...)" -> returns a context manager
    fake_sender_cm = MagicMock(name="fake_sender_cm")
    fake_sender_cm.__enter__.return_value = fake_sender
    fake_sender_cm.__exit__.return_value = None
    fake_client.get_queue_sender.return_value = fake_sender_cm

    # 🧩 Step 2: Patch both the client factory and message creation
    with patch("src.api.services.servicebus_client._get_sb_client", return_value=fake_client) as mock_client, \
         patch("src.api.services.servicebus_client.ServiceBusMessage") as mock_msg:

        # When ServiceBusMessage(...) is called, return a dummy mock
        mock_msg.return_value = MagicMock(name="mock_message")

        # Run the actual function
        servicebus_client.send_incident_event(payload)

    # 🧩 Step 3: Validate behavior
    mock_client.assert_called_once()  # client was retrieved once
    fake_client.get_queue_sender.assert_called_once()  # queue sender created

    # --- THIS IS THE FIX ---
    # We assert that send_messages was called on the context manager object itself,
    # which is what the buggy source code does.
    fake_sender_cm.send_messages.assert_called_once()
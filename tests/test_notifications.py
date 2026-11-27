"""Tests for External Incident Notification Dispatcher (Slack, PagerDuty, Webhooks)."""
import pytest
from aegis_core.notifications.dispatcher import NotificationDispatcher
from aegis_core.core.schema import IncidentRecord, IncidentStatus, TargetDomain, IncidentSeverity

def test_notification_dispatcher_records_history():
    dispatcher = NotificationDispatcher()
    incident = IncidentRecord(
        id="INC-NOTIF-01",
        title="Test Critical Outage Alert",
        description="High database latency and connection pool exhaustion",
        domain=TargetDomain.DATABASE,
        severity=IncidentSeverity.CRITICAL,
        status=IncidentStatus.DETECTED
    )
    
    event = dispatcher.dispatch_incident_alert(incident)
    assert event["incident_id"] == "INC-NOTIF-01"
    assert event["status"] == "DETECTED"
    assert len(dispatcher.notification_history) == 1

def test_notification_dispatcher_configuration():
    dispatcher = NotificationDispatcher()
    dispatcher.configure(
        slack_webhook_url="https://hooks.slack.com/services/TEST/MOCK",
        pagerduty_routing_key="test_routing_key_123"
    )
    assert dispatcher.slack_webhook_url is not None
    assert dispatcher.pagerduty_routing_key == "test_routing_key_123"

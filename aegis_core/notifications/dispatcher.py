"""External Incident Notification Dispatcher for AegisOps.
Supports sending alerts, escalations, and remediation audit summaries to:
- Slack (Incoming Webhooks)
- PagerDuty (Events API v2)
- Generic Webhooks (for custom SIEM / IT Service Management)
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import requests
from aegis_core.core.schema import IncidentRecord, IncidentStatus

class NotificationDispatcher:
    def __init__(self):
        self.notification_history: List[Dict[str, Any]] = []
        self.slack_webhook_url: Optional[str] = None
        self.pagerduty_routing_key: Optional[str] = None
        self.generic_webhook_url: Optional[str] = None

    def get_status(self) -> Dict[str, Any]:
        """Returns the configuration status and notification count."""
        return {
            "slack_configured": bool(self.slack_webhook_url),
            "pagerduty_configured": bool(self.pagerduty_routing_key),
            "webhook_configured": bool(self.generic_webhook_url),
            "total_dispatches": len(self.notification_history)
        }

    def configure(
        self,
        slack_webhook_url: Optional[str] = None,
        pagerduty_routing_key: Optional[str] = None,
        generic_webhook_url: Optional[str] = None
    ):
        """Configures external notification channels."""
        self.slack_webhook_url = slack_webhook_url
        self.pagerduty_routing_key = pagerduty_routing_key
        self.generic_webhook_url = generic_webhook_url

    def dispatch_incident_alert(self, incident: IncidentRecord) -> Dict[str, Any]:
        """Dispatches an incident alert to all configured integration channels."""
        timestamp = datetime.utcnow().isoformat() + "Z"
        channels_notified = []

        payload = {
            "incident_id": incident.id,
            "title": incident.title,
            "domain": incident.domain.value,
            "severity": incident.severity.value,
            "status": incident.status.value,
            "root_cause": incident.root_cause or "Investigating...",
            "action_executed": incident.action_executed or "Pending",
            "verification_passed": incident.verification_passed,
            "timestamp": timestamp
        }

        # 1. Dispatch to Slack Webhook if configured
        if self.slack_webhook_url:
            try:
                slack_msg = {
                    "text": f"🛡️ *AegisOps Alert* [{incident.severity.value}]: {incident.title}",
                    "blocks": [
                        {
                            "type": "section",
                            "text": {
                                "type": "mrkdwn",
                                "text": f"*{incident.title}*\n*Domain:* {incident.domain.value} | *Status:* `{incident.status.value}`\n*Root Cause:* {incident.root_cause}\n*Action Executed:* `{incident.action_executed}`"
                            }
                        }
                    ]
                }
                res = requests.post(self.slack_webhook_url, json=slack_msg, timeout=3)
                if res.status_code == 200:
                    channels_notified.append("slack")
            except Exception:
                pass

        # 2. Dispatch to PagerDuty Events v2 if configured
        if self.pagerduty_routing_key:
            try:
                pd_payload = {
                    "routing_key": self.pagerduty_routing_key,
                    "event_action": "trigger" if incident.status != IncidentStatus.RESOLVED else "resolve",
                    "dedup_key": incident.id,
                    "payload": {
                        "summary": incident.title,
                        "source": "AegisOps-Autonomous-Platform",
                        "severity": "critical" if incident.severity.value == "CRITICAL" else "error",
                        "custom_details": payload
                    }
                }
                res = requests.post("https://events.pagerduty.com/v2/enqueue", json=pd_payload, timeout=3)
                if res.status_code in [200, 202]:
                    channels_notified.append("pagerduty")
            except Exception:
                pass

        # 3. Dispatch to Generic Custom Webhook if configured
        if self.generic_webhook_url:
            try:
                res = requests.post(self.generic_webhook_url, json=payload, timeout=3)
                if res.status_code in [200, 201, 202]:
                    channels_notified.append("webhook")
            except Exception:
                pass

        event_record = {
            "incident_id": incident.id,
            "status": incident.status.value,
            "channels_notified": channels_notified,
            "payload": payload,
            "dispatched_at": timestamp
        }
        self.notification_history.append(event_record)
        return event_record

from aegis_core.memory.store import IncidentMemoryStore

class MemoryLearningLoop:
    def __init__(self):
        self.memory_store = IncidentMemoryStore()

    def update_from_incident(self, incident):
        """Extracts learning from resolved or resolved incidents.
        Records both successful remediation actions and failed attempts with consequences
        for strategy ranking and avoidance of repeated failed fixes.
        """
        action = incident.action_executed
        if not action:
            return

        # Record with verification result and extract consequences from description/context
        consequences = []
        if incident.verification_passed is False:
            # Draw consequences from incident details
            desc = incident.description.lower()
            if "regression" in desc or "revert" in desc:
                consequences.append("regression introduced")
            if "latency" in desc:
                consequences.append("performance degradation")
            if "downtime" in desc or "outage" in desc:
                consequences.append("service downtime")
            if "data" in desc:
                consequences.append("potential data inconsistency")
            consequences.append("failed remediation attempt")
        else:
            consequences.append("remediation verified successfully")

        self.memory_store.add_incident_knowledge(
            incident_id=incident.id,
            root_cause=incident.root_cause,
            action=action,
            verification_result=incident.verification_passed,
            error_message=incident.evidence.get("safety_evaluation", {}).get("explanation", "") if incident.verification_passed is False else "",
            consequences=consequences
        )
from aegis_core.memory.store import IncidentMemoryStore

class MemoryLearningLoop:
    def __init__(self):
        self.memory_store = IncidentMemoryStore()

    def update_from_incident(self, incident):
        # Extract knowledge from resolved incidents
        if incident.status == 'RESOLVED':
            self.memory_store.add_incident_knowledge(
                incident_id=incident.id,
                root_cause=incident.root_cause,
                action=incident.action_executed,
                verification_result=incident.verification_passed
            )
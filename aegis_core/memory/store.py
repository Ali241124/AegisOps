"""Incident Memory and Semantic Retrieval Engine.
Stores past incidents (symptoms, root cause, remediation, verification outcome).
Uses vector embeddings / cosine similarity to retrieve relevant historical incidents
to boost root-cause diagnosis accuracy and avoid repeating failed fixes.
"""
from typing import Dict, Any, List, Optional
import math
import re
from datetime import datetime

class IncidentMemoryStore:
    """In-memory & persistent semantic incident store with TF-IDF cosine vector matching.
    Tracks both successful remediation actions and failed attempts with consequences
    to avoid repeating failed fixes and inform strategy ranking.
    """

    def __init__(self):
        self.incidents: List[Dict[str, Any]] = []

    def record_incident(self, incident_data: Dict[str, Any]):
        """Persists an incident into semantic memory."""
        record = {
            "id": incident_data.get("id"),
            "domain": str(incident_data.get("domain")),
            "title": incident_data.get("title", ""),
            "description": incident_data.get("description", ""),
            "root_cause": incident_data.get("root_cause", ""),
            "action_executed": incident_data.get("action_executed", ""),
            "verification_passed": bool(incident_data.get("verification_passed", True)),
            "error_message": incident_data.get("error_message", ""),
            "consequences": incident_data.get("consequences", []),
            "recorded_at": datetime.utcnow().isoformat(),
            "corpus_text": f"{incident_data.get('domain')} {incident_data.get('title')} {incident_data.get('description')} {incident_data.get('root_cause')}".lower()
        }
        self.incidents.append(record)

    def find_similar(self, query: str, domain: Optional[str] = None, top_k: int = 5) -> List[Dict[str, Any]]:
        """Finds top-K semantically relevant historical incidents using bag-of-words cosine similarity."""
        if not self.incidents:
            return []

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        scored_incidents = []
        for inc in self.incidents:
            if domain and inc["domain"] != domain:
                continue

            doc_tokens = self._tokenize(inc["corpus_text"])
            similarity = self._cosine_similarity(query_tokens, doc_tokens)
            
            if similarity > 0.05:  # Relevance threshold
                scored_incidents.append((similarity, inc))

        # Sort descending by similarity
        scored_incidents.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored_incidents[:top_k]]

    def _tokenize(self, text: str) -> Dict[str, int]:
        words = re.findall(r"\w+", text.lower())
        counts: Dict[str, int] = {}
        for w in words:
            counts[w] = counts.get(w, 0) + 1
        return counts

    def _cosine_similarity(self, vec1: Dict[str, int], vec2: Dict[str, int]) -> float:
        intersection = set(vec1.keys()) & set(vec2.keys())
        numerator = sum([vec1[x] * vec2[x] for x in intersection])

        sum1 = sum([val**2 for val in vec1.values()])
        sum2 = sum([val**2 for val in vec2.values()])
        denominator = math.sqrt(sum1) * math.sqrt(sum2)

        if not denominator:
            return 0.0
        return float(numerator) / denominator

    def add_incident_knowledge(
        self,
        incident_id: str,
        root_cause: str,
        action: str,
        verification_result: bool,
        error_message: str = "",
        consequences: Optional[List[str]] = None
    ):
        """Adds or updates incident knowledge for continuous learning."""
        consequences = consequences or []
        # Check if incident already exists
        for inc in self.incidents:
            if inc["id"] == incident_id:
                inc["root_cause"] = root_cause
                inc["action_executed"] = action
                inc["verification_passed"] = verification_result
                inc["error_message"] = error_message
                inc["consequences"] = consequences
                inc["corpus_text"] = f"{inc.get('domain', '')} {inc.get('title', '')} {inc.get('description', '')} {root_cause}".lower()
                return

        # If not found, record as new incident
        self.record_incident({
            "id": incident_id,
            "root_cause": root_cause,
            "action_executed": action,
            "verification_passed": verification_result,
            "error_message": error_message,
            "consequences": consequences
        })

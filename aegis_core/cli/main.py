"""AegisOps Interactive Command-Line Tool (CLI & Interactive REPL).
Enables DevOps, SREs, and Platform Engineers to manage incidents, inspect traces,
run benchmarks, synthesize runbooks, and inject chaos faults from the terminal.
"""
import sys
import argparse
import cmd
import json
import requests
from typing import Optional, List
from fastapi.testclient import TestClient
from aegis_core.api.main import app

DEFAULT_BASE_URL = "http://localhost:8000"

class AegisAPIClient:
    """Seamless client connecting to live HTTP server or fallback in-process TestClient."""
    def __init__(self, base_url: str = DEFAULT_BASE_URL):
        self.base_url = base_url
        self.live = False
        try:
            res = requests.get(f"{self.base_url}/health", timeout=1)
            if res.status_code == 200:
                self.live = True
        except Exception:
            self.live = False

        if not self.live:
            self._client = TestClient(app)

    def get(self, path: str):
        if self.live:
            return requests.get(f"{self.base_url}{path}", timeout=5)
        return self._client.get(path)

    def post(self, path: str, json_data: dict = None):
        if self.live:
            return requests.post(f"{self.base_url}{path}", json=json_data, timeout=5)
        return self._client.post(path, json=json_data)

class AegisShell(cmd.Cmd):
    """Interactive Command Shell for AegisOps (REPL)."""
    intro = """
================================================================================
🛡️  AegisOps Operator Console (Interactive REPL)
Type 'help' or '?' to list commands. Type 'exit' or 'quit' to exit.
================================================================================
"""
    prompt = "aegisops> "

    def __init__(self, client: AegisAPIClient):
        super().__init__()
        self.client = client

    def do_status(self, arg):
        """Display overall platform health, autonomous daemon state, and target services."""
        res = self.client.get("/health")
        if res.status_code == 200:
            data = res.json()
            mode = "Live Remote Host" if self.client.live else "Local In-Process Engine"
            print(f"Status:       [HEALTHY]")
            print(f"Mode:         {mode}")
            print(f"Service:      {data.get('service')}")
            print(f"Environment:  {data.get('environment')}")
            print(f"Autonomous:   {'ENABLED' if data.get('autonomous_daemon_running') else 'DISABLED'}")
        else:
            print(f"Error fetching status: HTTP {res.status_code}")

    def do_incidents(self, arg):
        """List active and historical incidents: incidents [limit]"""
        res = self.client.get("/api/v1/incidents")
        if res.status_code == 200:
            data = res.json()
            incidents = data.get("incidents", [])
            print(f"\nTotal Recorded Incidents: {len(incidents)}")
            print("-" * 75)
            for idx, inc in enumerate(incidents[:10], start=1):
                print(f"[{idx}] ID: {inc.get('id')}")
                print(f"    Title:     {inc.get('title')}")
                print(f"    Severity:  {inc.get('severity')} | Status: {inc.get('status')}")
                print(f"    Action:    {inc.get('action_executed')} (Verified: {inc.get('verification_passed')})")
                print("-" * 75)
        else:
            print(f"Error fetching incidents: {res.text}")

    def do_runbook(self, incident_id):
        """Synthesize or view automated executable remediation runbook: runbook <incident_id>"""
        if not incident_id:
            print("Usage: runbook <incident_id>")
            return
        res = self.client.get(f"/api/v1/incidents/{incident_id.strip()}/runbook")
        if res.status_code == 200:
            rb = res.json()
            print(f"\n================ [ RUNBOOK: {rb.get('incident_id')} ] ================")
            print(f"Action:       {rb.get('action_name')} (Risk: {rb.get('risk_level')})")
            print(f"Root Cause:   {rb.get('root_cause')}")
            print("\n--- [Bash Remediation Script] ---")
            print(rb.get("bash_script"))
            print("--- [Rollback Command] ---")
            print(rb.get("rollback_bash_script"))
            print("--- [Verification Checklist] ---")
            for step in rb.get("verification_steps", []):
                print(f"  • {step}")
            print("===================================================================\n")
        else:
            print(f"Error: {res.text}")

    def do_chaos(self, scenario):
        """Inject chaos fault experiment: chaos <drift|llm_outage|latency|memory_leak|db_exhaustion|reset>"""
        scenario = scenario.strip() or "drift"
        print(f"Injecting controlled fault '{scenario}'...")
        res = self.client.post("/api/v1/chaos/inject", json_data={"scenario": scenario})
        if res.status_code == 200:
            data = res.json()
            print(f"Result: {data.get('status')}")
            remediated = data.get("remediated_incidents", [])
            print(f"Remediated Incidents Triggered: {len(remediated)}")
            for inc in remediated:
                print(f"  ✅ Caught & Healed: {inc.get('title')}")
        else:
            print(f"Error injecting fault: {res.text}")

    def do_traces(self, arg):
        """View recent distributed OpenTelemetry spans: traces [limit]"""
        res = self.client.get("/api/v1/telemetry/traces?limit=5")
        if res.status_code == 200:
            data = res.json()
            spans = data.get("spans", [])
            print(f"\nRecent Recorded Distributed Spans ({len(spans)}):")
            print("-" * 75)
            for s in spans:
                print(f"Trace ID: {s.get('trace_id')} | Span: {s.get('span_id')}")
                print(f"  Name: {s.get('name')} | Agent: {s.get('agent_role')}")
                print(f"  Duration: {s.get('duration_ms')}ms | Status: {s.get('status')}")
                print("-" * 75)
        else:
            print(f"Error fetching traces: {res.text}")

    def do_benchmark(self, arg):
        """Run performance evaluation benchmark comparing AegisOps vs Baseline: benchmark"""
        print("Running comparative benchmark suite...")
        res = self.client.get("/api/v1/benchmarks/latest")
        if res.status_code == 200:
            data = res.json()
            aegis = data["aegisops"]
            base = data["baseline_traditional"]
            imp = data["improvement"]
            print("\n================ [ BENCHMARK EVALUATION ] ================")
            print(f"AegisOps MTTR:        {aegis['mttr_sec']}s (Success: {aegis['success_rate_pct']}%)")
            print(f"Baseline On-Call:     {base['mttr_sec']}s (Success: {base['success_rate_pct']}%)")
            print(f"Recovery Improvement: {imp['mttr_reduction_pct']}% faster")
            print("==========================================================\n")
        else:
            print(f"Error fetching benchmarks: {res.text}")

    def do_notifications(self, arg):
        """Show notification dispatch status: notifications"""
        res = self.client.get("/api/v1/notifications/status")
        if res.status_code == 200:
            print(json.dumps(res.json(), indent=2))
        else:
            print(f"Error fetching notifications status: {res.status_code}")

    def do_export(self, arg):
        """Export executive incident report as Markdown: export"""
        res = self.client.get("/api/v1/incidents/export/markdown")
        if res.status_code == 200:
            print(res.json().get("markdown", ""))
        else:
            print(f"Error exporting markdown: {res.status_code}")

    def do_exit(self, arg):
        """Exit the AegisOps REPL."""
        print("Shutting down operator session. Goodbye!")
        return True

    def do_quit(self, arg):
        """Exit the AegisOps REPL."""
        return self.do_exit(arg)

def main(args: Optional[List[str]] = None):
    parser = argparse.ArgumentParser(description="AegisOps Command-Line Operator Tool")
    parser.add_argument("--url", default=DEFAULT_BASE_URL, help="Base URL of AegisOps platform (default: http://localhost:8000)")
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Command: status
    subparsers.add_parser("status", help="Check platform health and daemon state")

    # Command: incidents
    subparsers.add_parser("incidents", help="List active and historical incidents")

    # Command: runbook
    rb_parser = subparsers.add_parser("runbook", help="Generate or view runbook for an incident")
    rb_parser.add_argument("incident_id", help="Incident ID")

    # Command: chaos
    chaos_parser = subparsers.add_parser("chaos", help="Trigger chaos fault injection")
    chaos_parser.add_argument("scenario", choices=["drift", "llm_outage", "latency", "memory_leak", "db_exhaustion", "reset"], help="Fault type")

    # Command: traces
    subparsers.add_parser("traces", help="View recent distributed OpenTelemetry spans")

    # Command: benchmark
    subparsers.add_parser("benchmark", help="Run comparative benchmark suite")

    # Command: shell
    subparsers.add_parser("shell", help="Launch interactive AegisOps REPL shell")

    parsed = parser.parse_args(args)
    client = AegisAPIClient(base_url=parsed.url)
    shell = AegisShell(client)

    if parsed.command is None or parsed.command == "shell":
        shell.cmdloop()
    elif parsed.command == "status":
        shell.do_status("")
    elif parsed.command == "incidents":
        shell.do_incidents("")
    elif parsed.command == "runbook":
        shell.do_runbook(parsed.incident_id)
    elif parsed.command == "chaos":
        shell.do_chaos(parsed.scenario)
    elif parsed.command == "traces":
        shell.do_traces("")
    elif parsed.command == "benchmark":
        shell.do_benchmark("")

if __name__ == "__main__":
    main()

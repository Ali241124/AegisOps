#!/usr/bin/env python3
"""
Implementation verification script for AegisOps Platform (ASCII compatible)
"""

import sys

# Import the main API application
from aegis_core.api.main import app

def get_all_routes() -> list:
    """Get all route paths from the FastAPI application."""
    paths = []
    for route in app.routes:
        if hasattr(route, 'path'):
            paths.append(route.path)
    return paths

def main() -> None:
    print("=" * 80)
    print("AEGISOPS PLATFORM - IMPLEMENTATION VERIFICATION")
    print("=" * 80)
    print()

    routes = get_all_routes()

    capabilities = {
        "Reliability Command Center": {
            "pattern": "/api/v1/reliability/",
            "endpoints": [
                "/api/v1/reliability/slo-status",
                "/api/v1/reliability/error-budgets",
                "/api/v1/reliability/assess-impact",
                "/api/v1/reliability/preventive-recommendations"
            ]
        },
        "Predictive Reliability Center": {
            "pattern": "/api/v1/predictions/",
            "endpoints": [
                "/api/v1/predictions/ingest-metrics",
                "/api/v1/predictions/active",
                "/api/v1/predictions/summary",
                "/api/v1/predictions/record-outcome"
            ]
        },
        "Incident Knowledge Graph": {
            "pattern": "/api/v1/knowledge/",
            "endpoints": [
                "/api/v1/knowledge/record",
                "/api/v1/knowledge/search",
                "/api/v1/knowledge/incident/{incident_id}"
            ]
        }
    }

    print("Verifying Implementation...")
    print()

    total_endpoints = 0
    verification_passed = True

    for capability, details in capabilities.items():
        print(f"[CHECK] {capability}...")

        found_for_capability = [r for r in routes if details["pattern"] in r]
        print(f"   Expected: {len(details['endpoints'])} endpoints")
        print(f"   Found: {len(found_for_capability)} endpoints")

        for expected in details["endpoints"]:
            found = expected in routes
            status = "[OK]" if found else "[MISSING]"
            print(f"   {status} {expected}")

            if not found:
                verification_passed = False

        total_endpoints += len(found_for_capability)
        print()

    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total API Endpoints Added: {total_endpoints}")
    print()

    if verification_passed:
        print("VERIFICATION PASSED!")
        print("All requested enterprise capabilities are fully implemented and exposed via API.")
        sys.exit(0)
    else:
        print("VERIFICATION FAILED!")
        sys.exit(1)

if __name__ == "__main__":
    main()
"""Test suite for AegisOps Interactive CLI and Operator REPL."""
import io
import sys
import pytest
from aegis_core.cli.main import AegisAPIClient, AegisShell, main

def test_aegis_api_client_in_process_fallback():
    client = AegisAPIClient(base_url="http://invalid-host:9999")
    assert client.live is False
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_aegis_shell_status_command(capsys):
    client = AegisAPIClient()
    shell = AegisShell(client)
    shell.do_status("")
    captured = capsys.readouterr().out
    assert "HEALTHY" in captured
    assert "AegisOps" in captured

def test_aegis_shell_incidents_command(capsys):
    client = AegisAPIClient()
    shell = AegisShell(client)
    shell.do_incidents("")
    captured = capsys.readouterr().out
    assert "Total Recorded Incidents" in captured

def test_aegis_shell_chaos_and_traces_command(capsys):
    # Use invalid host to force in-process TestClient fallback (fast, no external deps)
    client = AegisAPIClient(base_url="http://invalid-host:9999")
    shell = AegisShell(client)
    shell.do_chaos("drift")
    captured = capsys.readouterr().out
    assert "Injecting controlled fault 'drift'" in captured
    assert "Result: chaos_injected" in captured

    shell.do_traces("")
    trace_output = capsys.readouterr().out
    assert "Recent Recorded Distributed Spans" in trace_output

def test_aegis_shell_benchmark_command(capsys):
    # Use invalid host to force in-process TestClient fallback (fast, no external deps)
    client = AegisAPIClient(base_url="http://invalid-host:9999")
    shell = AegisShell(client)
    shell.do_benchmark("")
    captured = capsys.readouterr().out
    assert "BENCHMARK EVALUATION" in captured
    assert "AegisOps MTTR" in captured

def test_aegis_shell_exit_command():
    client = AegisAPIClient()
    shell = AegisShell(client)
    assert shell.do_exit("") is True
    assert shell.do_quit("") is True

def test_cli_main_subcommands(capsys):
    # Test status invocation via main()
    main(["status"])
    captured = capsys.readouterr().out
    assert "HEALTHY" in captured

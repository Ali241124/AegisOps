"""Validation test suite for Kubernetes and Helm deployment manifests."""
import os
import yaml
import glob

def test_kubernetes_manifests_valid_yaml():
    manifests = glob.glob("deployments/kubernetes/*.yaml")
    assert len(manifests) >= 4, f"Expected at least 4 manifests, found {len(manifests)}"

    for mf in manifests:
        with open(mf, "r", encoding="utf-8") as f:
            docs = list(yaml.safe_load_all(f))
            assert len(docs) > 0, f"No valid YAML documents in {mf}"
            for doc in docs:
                if doc:
                    assert "apiVersion" in doc
                    assert "kind" in doc
                    assert "metadata" in doc

def test_helm_chart_and_values():
    chart_path = "deployments/helm/Chart.yaml"
    values_path = "deployments/helm/values.yaml"
    assert os.path.exists(chart_path)
    assert os.path.exists(values_path)

    with open(chart_path, "r", encoding="utf-8") as f:
        chart_data = yaml.safe_load(f)
        assert chart_data["name"] == "aegisops"
        assert chart_data["apiVersion"] == "v2"

    with open(values_path, "r", encoding="utf-8") as f:
        values_data = yaml.safe_load(f)
        assert "image" in values_data
        assert "resources" in values_data
        assert "env" in values_data

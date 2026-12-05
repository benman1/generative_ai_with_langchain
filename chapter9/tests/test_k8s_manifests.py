from pathlib import Path

import yaml

K8S = Path(__file__).resolve().parents[1] / "k8s"


def load(name):
    return yaml.safe_load((K8S / name).read_text())


def test_deployment_reads_the_secret_and_probes_ready():
    spec = load("deployment.yaml")["spec"]["template"]["spec"]
    container = spec["containers"][0]
    assert container["envFrom"][0]["secretRef"]["name"] == "langchain-secrets"
    assert container["readinessProbe"]["httpGet"]["path"] == "/ready"


def test_service_selects_the_deployment_pods_and_port():
    deployment = load("deployment.yaml")
    service = load("service.yaml")
    labels = deployment["spec"]["template"]["metadata"]["labels"]
    port = deployment["spec"]["template"]["spec"]["containers"][0]["ports"][0]
    assert service["spec"]["selector"] == labels
    assert service["spec"]["ports"][0]["targetPort"] == port["containerPort"]

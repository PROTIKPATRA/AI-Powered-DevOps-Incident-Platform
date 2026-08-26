# 🚨 AI-Powered DevOps Incident Platform

An autonomous Site Reliability Engineering (SRE) agent that integrates with Kubernetes and Prometheus to perform real-time Root Cause Analysis (RCA) on production alerts. 

Built with **LangGraph, FastAPI, Streamlit, and Kubernetes**, this platform demonstrates how Generative AI can be used to drastically reduce Mean Time to Resolution (MTTR) by automatically investigating pod failures, executing cluster queries, and delivering human-readable incident reports.

## 🏗 Architecture & Workflow

This platform utilizes a **Sidecar Pattern** deployment within a Kubernetes cluster and operates via the following workflow:

1. **Alert Generation:** A failing microservice triggers a Prometheus metric anomaly.
2. **Webhook Trigger:** Alertmanager sends the incident payload to the FastAPI backend.
3. **Agentic Investigation:** A LangGraph AI agent is deployed with read-only RBAC permissions. It dynamically decides which tools to use:
    - Executes PromQL queries to check CPU/Memory spikes.
    - Runs secure, read-only `kubectl` commands (e.g., `kubectl get pods`, `kubectl describe`, `kubectl logs`) to inspect cluster state.
4. **Visualization:** The agent compiles its findings, determines the root cause, and writes the RCA to a shared volume (`emptyDir`). A Streamlit frontend sidecar reads this volume and displays the incident report in a real-time dashboard.

## 🛠 Tech Stack
* **Cloud Native:** Kubernetes, Minikube, Helm, Docker
* **Observability:** Prometheus, Alertmanager, PromQL
* **Backend & AI:** Python, FastAPI, LangChain, LangGraph, OpenAI GPT-4
* **Frontend:** Streamlit
* **CI/CD:** GitHub Actions (configured for Azure Container Registry)

## 🚀 Quick Start (Local Cluster)

### 1. Prerequisites
- Docker & Minikube
- Helm & Kubectl
- OpenAI API Key

### 2. Infrastructure Setup
Start a Minikube cluster and install the Prometheus observability stack:
bash
minikube start --memory=3072 --cpus=4
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install observability prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace




### 3. Build the Application
Point your terminal to Minikube's internal Docker daemon and build the sidecar images:
bash
eval $(minikube docker-env)
docker build -t local/incident-api:latest -f Dockerfile.api .
docker build -t local/incident-ui:latest -f Dockerfile.ui .




### 4. Deploy and Authenticate
Create a Kubernetes Secret for your API key, then apply the deployment:
bash
kubectl create secret generic openai-secret --from-literal=OPENAI_API_KEY="your-api-key"
kubectl apply -f k8s/incident-platform.yaml




### 5. Grant Agent Permissions (RBAC)
Give the AI agent read-only access to inspect the cluster:
bash
kubectl create clusterrolebinding ai-agent-view --clusterrole=view --serviceaccount=default:default




### 6. View the Dashboard
Open the Streamlit UI in your browser:
bash
minikube service incident-ui-svc




## 🔒 Security & Guardrails
The AI agent is restricted at two levels to prevent hallucinated destructive commands:
1. **Application Level:** The Python execution tool explicitly blocks mutating commands (`delete`, `apply`, `edit`, `exec`, `scale`).
2. **Cluster Level:** The Kubernetes Service Account is bound strictly to the native `view` ClusterRole, enforcing read-only RBAC access at the API server level.

---
*Designed to bridge the gap between traditional cloud infrastructure and modern AI automation.*
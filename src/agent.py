import os
import requests
import subprocess
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

@tool
def check_cpu_usage(namespace: str) -> str:
    """Queries Prometheus for CPU usage in a specific Kubernetes namespace over the last 5 minutes."""
    query = f'sum(rate(container_cpu_usage_seconds_total{{namespace="{namespace}"}}[5m])) by (pod)'
    try:
        response = requests.get("http://observability-kube-prometh-prometheus.monitoring:9090/api/v1/query", params={"query": query})
        return str(response.json())
    except Exception as e:
        return f"Error querying Prometheus: {str(e)}"

@tool
def check_pod_restarts(namespace: str) -> str:
    """Queries Prometheus to check if any pods have restarted recently."""
    query = f'changes(kube_pod_container_status_restarts_total{{namespace="{namespace}"}}[10m]) > 0'
    try:
        response = requests.get("http://observability-kube-prometh-prometheus.monitoring:9090/api/v1/query", params={"query": query})
        return str(response.json())
    except Exception as e:
        return f"Error querying Prometheus: {str(e)}"

@tool
def execute_kubectl_command(command: str) -> str:
    """Executes a read-only kubectl command."""
    if not command.startswith("kubectl "): return "Error: Only kubectl commands are allowed."
    if any(word in command.lower() for word in ["delete", "apply", "create", "edit", "scale", "exec", "run"]): return "Error: Mutating commands forbidden."
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True, timeout=10)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Command failed:\n{e.stderr}"

def run_incident_investigation(alert_details: str, namespace: str = "default", app_label: str = "payment-api") -> str:
    llm = ChatOpenAI(model="gpt-4-turbo", temperature=0.2)
    tools = [check_cpu_usage, check_pod_restarts, execute_kubectl_command]
    agent_executor = create_react_agent(llm, tools)
    system_msg = """You are an expert DevOps and SRE investigator. 
    An alert has triggered in production. Investigate metrics, logs, and cluster state.
    Provide your final output:
    ✓ [Key Finding 1]
    ✓ [Key Finding 2]
    Probable Root Cause: [Your analysis]
    Confidence: [1-100]%
    Suggested Action: [Specific fix]"""
    user_msg = f"Alert Details: {alert_details}\nNamespace: {namespace}\nApp: {app_label}\nInvestigate this incident."
    result = agent_executor.invoke({"messages": [("system", system_msg), ("user", user_msg)]})
    return result["messages"][-1].content

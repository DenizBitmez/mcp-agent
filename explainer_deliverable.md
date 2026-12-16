# Architectural Analysis: Workflows, Autonomous Agents, and Model Context Protocol (MCP)

**Author**: Deniz Bitmez  
**Phase**: Build (core)  
**Deliverable**: Technical Explainer Essay & MCP Execution Evidence  

---

## 1. Distinguishing Workflows from Autonomous Agents

In Anthropic’s foundational essay *Building Effective Agents*, the core distinction between a **workflow** and an **agent** centers on **control flow governance**. 

A **workflow** is an orchestrated system where Large Language Models (LLMs) and computational tools execute through predefined, deterministic code paths. Human engineers explicitly design the control logic—such as sequential prompt chaining, hardcoded conditional branching, parallel fan-out/fan-in routing, or evaluator-optimizer loops. In a workflow, the LLM operates as a specialized reasoning module within fixed execution steps; it does not decide *what step comes next*, nor does it select which tools to call. The application code retains strict control over the execution graph.

Conversely, an **agent** is an autonomous system where the LLM dynamically directs its own control flow. Given an open-ended goal and a registry of available tools, the agent operates in an iterative reasoning loop (e.g., ReAct: Reason, Act, Observe). The model inspects environmental state, decides which tools to invoke, evaluates tool execution outputs, reflects on progress, and determines when the goal has been accomplished or if a change in strategy is required. Control flow is model-driven rather than hardcoded in application logic.

---

## 2. Classification of the FL-04 Pipeline

The **FL-04 pipeline** is accurately classified as a **workflow**, not an agent.

Specifically, FL-04 processes input data through a fixed Directed Acyclic Graph (DAG) or prompt chain: raw context ingestion $\rightarrow$ field extraction $\rightarrow$ LLM summarization $\rightarrow$ structured JSON report formatting. At no point during runtime does the FL-04 pipeline autonomously alter its execution path, decide to invoke external tools outside its coded sequence, or dynamically retry failing steps using alternate strategies. Because human code governs the step-by-step routing and execution boundaries, FL-04 is a textbook deterministic workflow.

---

## 3. Understanding Model Context Protocol (MCP) and Its Primitives

As AI systems transition from isolated chat windows to integrated software environments, connecting LLMs to external data sources and tools traditionally required bespoke, fragmented API connectors. The **Model Context Protocol (MCP)**, open-sourced by Anthropic, solves this fragmentation by serving as the universal "USB-C standard for AI applications"—establishing an open, JSON-RPC protocol for secure context exchange between client applications (such as Claude Desktop, IDEs, or custom harnesses) and tool-providing servers.

MCP is structured around three foundational primitives:

1. **Tools**: Executable functions exposed by the server that empower the LLM to perform external computation or side-effects (e.g., reading disk files, querying REST APIs, or modifying databases). Tools require explicit parameter schemas and client invocation permissions.
2. **Resources**: Standardized data endpoints exposed via URIs (e.g., `file://`, `config://`, `db://`) that allow clients to read context or attach static/dynamic documents directly into the model's context window without triggering computational side-effects.
3. **Prompts**: Pre-configured, parameterized prompt templates defined on the server side that standardize common multi-step tasks, system instructions, and user interactions across diverse client interfaces.

---

## 4. Concrete Agent Upgrade for FL-04

To transform the deterministic FL-04 pipeline into a true autonomous agent, we must implement an **Autonomous Goal-State Evaluator & Reflection Loop**.

Currently, if an intermediate step in FL-04 fails or yields incomplete data, the fixed workflow crashes or outputs a truncated result. Under the agent upgrade:
- FL-04 would be equipped with a dynamic ReAct execution loop and access to an MCP tool registry (`fetch_data`, `parse_document`, `web_search`, `validate_schema`).
- Given an objective (e.g., *"Generate a verified summary report for dataset X"*), the agent autonomously selects data retrieval tools, inspects extraction quality against a JSON schema validator tool, and if data is missing or invalid, *autonomously decides* to issue a web query tool call or retry parsing with revised parameters.
- Execution continues until a self-reflection evaluator step confirms all completion criteria are satisfied, shifting control flow from hardcoded Python lines to model-driven goal resolution.

---

## 5. Working MCP Setup & Execution Evidence

To demonstrate a functional MCP integration, an official stdio MCP server (`mcp_server.py`) and client runner (`mcp_client_runner.py`) were built using the `mcp` SDK (Python 3.13). The client connects to the server, discovers all three primitives (**Tools**, **Resources**, **Prompts**), and successfully executes **three tasks chat alone could not perform**.

### Task 1: Host Local Filesystem Audit
* **Requirement**: Access and audit host disk files (chat alone cannot inspect local host file system).
* **Tool Called**: `audit_workspace_dir(target_dir='.')`
* **Output Trace**:
```json
{
  "status": "success",
  "directory": "<workspace>/mcp-agent",
  "total_items": 3,
  "files": [
    {"name": ".git", "is_file": false, "size_bytes": "DIR"},
    {"name": "mcp_client_runner.py", "is_file": true, "size_bytes": 3881},
    {"name": "mcp_server.py", "is_file": true, "size_bytes": 4543}
  ]
}
```

### Task 2: Live Network Weather Query
* **Requirement**: Retrieve real-time data from an external HTTP endpoint (chat alone cannot make live HTTP GET requests).
* **Tool Called**: `fetch_live_weather(city='Istanbul')`
* **Output Trace**:
```json
{
  "city": "Istanbul",
  "temperature_c": 27.7,
  "windspeed_kmh": 16.0,
  "weathercode": 2,
  "timestamp": "2026-08-17T11:30",
  "source": "Open-Meteo Live API"
}
```

### Task 3: Host Hardware & System Health Metrics
* **Requirement**: Evaluate host OS kernel, CPU, and process metrics (chat alone cannot query host OS kernel hardware).
* **Tool Called**: `compute_system_metrics()`
* **Output Trace**:
```json
{
  "status": "success",
  "system_metrics": {
    "os_platform": "Windows-11-10.0.26200-SP0",
    "python_version": "3.13.7",
    "processor": "Intel64 Family 6 Model 140 Stepping 1, GenuineIntel",
    "cpu_count": 8,
    "current_working_directory": "<workspace>/mcp-agent",
    "environment_vars_count": 59
  }
}
```

### Resource Primitive Inspection
* **Resource URI Read**: `config://fl04/pipeline`
* **Output Content**:
```json
{
  "pipeline_id": "FL-04",
  "name": "Deterministic Data Ingestion & Summarization Pipeline",
  "architecture_type": "Workflow (Prompt Chaining / Sequential DAG)",
  "inputs": ["raw_text", "user_query"],
  "outputs": ["structured_summary", "json_report"],
  "version": "1.0.0"
}
```

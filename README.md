# MCP Agent — Model Context Protocol (MCP) Reference Implementation

A Python reference implementation of the **Model Context Protocol (MCP)** over `stdio` transport, demonstrating all three core MCP primitives (**Tools**, **Resources**, and **Prompts**) with an end-to-end async client runner and an architectural analysis of **Workflows vs. Autonomous Agents**.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/Protocol-MCP_(stdio)-111827?style=flat)

---

## Architecture

```mermaid
flowchart LR
    Client["MCP Client Runner\n(mcp_client_runner.py)"] <-->|"JSON-RPC over stdio"| Server["MCP Server\n(mcp_server.py)"]
    Server --> Tools["Tools\n(Filesystem, Open-Meteo API, System Metrics)"]
    Server --> Resources["Resources\n(config://fl04/pipeline)"]
    Server --> Prompts["Prompts\n(audit_fl04_pipeline)"]
```

---

## Exposed MCP Primitives

### 1. Tools (Executable Actions)
| Tool | Parameters | Description |
| :--- | :--- | :--- |
| `audit_workspace_dir` | `target_dir: str = "."` | Inspects local directory structure, file types, and byte sizes. |
| `fetch_live_weather` | `city: str = "Istanbul"` | Fetches real-time weather (`Istanbul`, `London`, `New York`) from the Open-Meteo live API. |
| `compute_system_metrics` | *(none)* | Collects host OS platform, Python runtime, CPU count, working directory, and environment stats. |

### 2. Resources (Read-Only Context)
| Resource URI | Description |
| :--- | :--- |
| `config://fl04/pipeline` | Exposes structured metadata and DAG configuration for the deterministic `FL-04` data ingestion & summarization pipeline. |

### 3. Prompts (Reusable Templates)
| Prompt | Parameters | Description |
| :--- | :--- | :--- |
| `audit_fl04_pipeline` | `pipeline_id: str = "FL-04"` | Pre-configured audit prompt to classify pipeline control flow (workflow vs. agent) and required MCP tools. |

---

## Quick Start

### Prerequisites
- Python **3.11+** *(tested on Python 3.13)*

### Installation & Run
```bash
git clone https://github.com/DenizBitmez/mcp-agent.git
cd mcp-agent

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
python mcp_client_runner.py
```

`mcp_client_runner.py` spawns `mcp_server.py` over `stdio`, initializes an MCP `ClientSession`, discovers all registered primitives (`list_tools`, `list_resources`, `list_prompts`), executes all three tool calls, and reads the `config://fl04/pipeline` resource.

---

## Project Structure

```text
mcp-agent/
├── mcp_server.py             # MCP server exposing Tools, Resources, and Prompts over stdio
├── mcp_client_runner.py      # Async MCP client demonstrating discovery and tool/resource execution
├── explainer_deliverable.md  # Architectural essay: Workflows vs. Agents & execution trace evidence
├── requirements.txt          # Python dependencies
└── README.md
```

---

## Architectural Deep Dive

See [`explainer_deliverable.md`](./explainer_deliverable.md) for a technical breakdown of:
- Control-flow differences between deterministic **Workflows** and **Autonomous Agents** (ReAct loops)
- Why the `FL-04` pipeline is classified as a workflow and how to upgrade it into an autonomous agent
- Captured execution traces from the live MCP `stdio` session

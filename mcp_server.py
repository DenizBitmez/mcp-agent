"""
Standard Model Context Protocol (MCP) Server Implementation
Built with MCP 2.0 MCPServer. Exposes 3 Primitives: Tools, Resources, and Prompts.
"""

import asyncio
import json
import os
import platform
import urllib.request

from mcp.server import MCPServer

# Initialize MCPServer instance
app = MCPServer("FL04-MCP-Server")

# ==========================================
# 1. TOOLS PRIMITIVE
# ==========================================

@app.tool()
def audit_workspace_dir(target_dir: str = ".") -> str:
    """
    Tool Task 1: Inspects host filesystem structure, files, and sizes.
    Chat alone CANNOT view or read host local disk files without tool calling.
    """
    try:
        abs_path = os.path.abspath(target_dir)
        items = os.listdir(abs_path)
        file_summary = []
        for item in items:
            full_item = os.path.join(abs_path, item)
            size = os.path.getsize(full_item) if os.path.isfile(full_item) else "DIR"
            file_summary.append({"name": item, "is_file": os.path.isfile(full_item), "size_bytes": size})
        
        return json.dumps({
            "status": "success",
            "directory": abs_path,
            "total_items": len(items),
            "files": file_summary
        }, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})

@app.tool()
def fetch_live_weather(city: str = "Istanbul") -> str:
    """
    Tool Task 2: Fetches real-time weather from Open-Meteo live API over HTTP GET.
    Chat alone CANNOT access live external services without tool calling.
    """
    coords = {
        "Istanbul": {"lat": 41.0082, "lon": 28.9784},
        "London": {"lat": 51.5074, "lon": -0.1278},
        "New York": {"lat": 40.7128, "lon": -74.0060}
    }
    loc = coords.get(city, coords["Istanbul"])
    url = f"https://api.open-meteo.com/v1/forecast?latitude={loc['lat']}&longitude={loc['lon']}&current_weather=true"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            current = data.get("current_weather", {})
            return json.dumps({
                "city": city,
                "temperature_c": current.get("temperature"),
                "windspeed_kmh": current.get("windspeed"),
                "weathercode": current.get("weathercode"),
                "timestamp": current.get("time"),
                "source": "Open-Meteo Live API"
            }, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})

@app.tool()
def compute_system_metrics() -> str:
    """
    Tool Task 3: Queries host machine CPU, RAM, and system environment metrics.
    Chat alone CANNOT inspect host hardware or process state.
    """
    try:
        metrics = {
            "os_platform": platform.platform(),
            "python_version": platform.python_version(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count(),
            "current_working_directory": os.getcwd(),
            "environment_vars_count": len(os.environ)
        }
        return json.dumps({"status": "success", "system_metrics": metrics}, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})

# ==========================================
# 2. RESOURCES PRIMITIVE
# ==========================================

@app.resource("config://fl04/pipeline")
def get_fl04_pipeline_config() -> str:
    """
    Resource Primitive: Exposes structured state/config document to the LLM.
    """
    return json.dumps({
        "pipeline_id": "FL-04",
        "name": "Deterministic Data Ingestion & Summarization Pipeline",
        "architecture_type": "Workflow (Prompt Chaining / Sequential DAG)",
        "inputs": ["raw_text", "user_query"],
        "outputs": ["structured_summary", "json_report"],
        "version": "1.0.0"
    }, indent=2)

# ==========================================
# 3. PROMPTS PRIMITIVE
# ==========================================

@app.prompt()
def audit_fl04_pipeline(pipeline_id: str = "FL-04") -> str:
    """
    Prompt Primitive: Pre-configured prompt template for pipeline assessment.
    """
    return f"Audit the {pipeline_id} pipeline architecture. Classify whether it operates as a deterministic workflow or an agent, and specify required MCP tools."

if __name__ == "__main__":
    asyncio.run(app.run_stdio_async())

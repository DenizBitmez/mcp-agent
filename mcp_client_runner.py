"""
MCP Client Runner Implementation
Connects to mcp_server.py via stdio, demonstrates all 3 primitives,
and runs 3 tasks that chat alone cannot do.
"""

import asyncio
import sys
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run_mcp_tasks():
    # Setup stdio server connection parameters
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server.py"],
        env=os.environ.copy()
    )

    print("==================================================")
    print("  MODEL CONTEXT PROTOCOL (MCP) CONNECTOR CLIENT  ")
    print("==================================================")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # 1. Initialize session with server
            await session.initialize()
            print("\n[SUCCESS] Connected to MCP Server via stdio.")

            # 2. Discover MCP Primitives
            tools_resp = await session.list_tools()
            tools = tools_resp.tools
            print(f"\n[MCP PRIMITIVE: TOOLS] Discovered {len(tools)} tools:")
            for t in tools:
                print(f"  - {t.name}: {t.description}")

            resources_resp = await session.list_resources()
            resources = resources_resp.resources
            print(f"\n[MCP PRIMITIVE: RESOURCES] Discovered {len(resources)} resources:")
            for r in resources:
                print(f"  - {r.uri}: {r.name}")

            prompts_resp = await session.list_prompts()
            prompts = prompts_resp.prompts
            print(f"\n[MCP PRIMITIVE: PROMPTS] Discovered {len(prompts)} prompts:")
            for p in prompts:
                print(f"  - {p.name}: {p.description}")

            print("\n" + "=" * 60)
            print(" EXECUTING 3 TASKS THAT CHAT ALONE COULD NOT DO ")
            print("=" * 60)

            # TASK 1: Reading host local disk files
            print("\n[TASK 1: LOCAL FILESYSTEM INSPECTION]")
            print("Requirement: Access host disk files (Chat alone cannot read host filesystem)")
            print("Calling Tool: audit_workspace_dir(target_dir='.')")
            t1_res = await session.call_tool("audit_workspace_dir", {"target_dir": "."})
            print("Result Output:")
            print(t1_res.content[0].text)

            # TASK 2: Live Network Service Query
            print("\n[TASK 2: LIVE EXTERNAL SERVICE QUERY]")
            print("Requirement: Live API request (Chat alone cannot execute live HTTP GET calls)")
            print("Calling Tool: fetch_live_weather(city='Istanbul')")
            t2_res = await session.call_tool("fetch_live_weather", {"city": "Istanbul"})
            print("Result Output:")
            print(t2_res.content[0].text)

            # TASK 3: Host System Health Diagnostic
            print("\n[TASK 3: HOST SYSTEM DIAGNOSTICS & HARDWARE METRICS]")
            print("Requirement: Hardware metrics (Chat alone cannot query host OS kernel/CPU)")
            print("Calling Tool: compute_system_metrics()")
            t3_res = await session.call_tool("compute_system_metrics", {})
            print("Result Output:")
            print(t3_res.content[0].text)

            # READING RESOURCE PRIMITIVE
            print("\n[RESOURCE INSPECTION]")
            print("Reading Resource URI: config://fl04/pipeline")
            res_content = await session.read_resource("config://fl04/pipeline")
            print("Resource Output:")
            print(res_content.contents[0].text)

            print("\n==================================================")
            print("   ALL 3 MCP TASKS COMPLETED SUCCESSFULLY        ")
            print("==================================================")

if __name__ == "__main__":
    asyncio.run(run_mcp_tasks())

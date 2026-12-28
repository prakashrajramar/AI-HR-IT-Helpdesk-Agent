import sys
import json
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def fetch_leave_balance(employee_id: str):

    backend_dir = Path(__file__).resolve().parents[1]

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.server"],
        cwd=str(backend_dir)
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "check_leave_balance",
                arguments={"employee_id": employee_id}
            )

            if result.isError:
                return {"error": "MCP tool failed."}

            if result.structuredContent is not None:

                data = result.structuredContent

                if isinstance(data.get("result"), dict):
                    return data["result"]

                return data

            for content in result.content:

                if content.type == "text":
                    try:
                        data = json.loads(content.text)

                        if isinstance(data, dict):
                            return data

                    except json.JSONDecodeError:
                        continue

            return {"error": "Invalid MCP response."}
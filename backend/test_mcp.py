import asyncio
import sys
from pathlib import Path
from unittest import result
from unittest import result

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    backend_dir = Path(__file__).resolve().parent

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.server"],
        cwd=str(backend_dir)
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("MCP Server connected successfully!")

            tools = await session.list_tools()

            print("\nAvailable Tools:")

            for tool in tools.tools:
                print("-", tool.name)

            result = await session.call_tool(
                "check_leave_balance",
                arguments={"employee_id": "E102"}
            )

            print("\nMCP Response:")

            if result.isError:
                print("Tool execution failed:", result.content)
                
            elif result.structuredContent is not None:
                print(result.structuredContent)
            
            else:
                for content in result.content:
                    if content.type == "text":
                        print(content.text)


if __name__ == "__main__":
    asyncio.run(main())
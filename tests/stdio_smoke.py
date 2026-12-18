"""Verify the installed CLI or Docker entrypoint speaks MCP over stdio."""

from __future__ import annotations

import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def smoke_test(command: str, args: list[str]) -> None:
    parameters = StdioServerParameters(command=command, args=args, env={})
    async with (
        asyncio.timeout(20),
        stdio_client(parameters) as (reader, writer),
        ClientSession(reader, writer) as session,
    ):
        initialized = await session.initialize()
        assert initialized.serverInfo.name == "mcp-proxmox"
        tools = await session.list_tools()
        names = {tool.name for tool in tools.tools}
        assert {"list_nodes", "list_vms", "exec_command"} <= names
        print(f"MCP initialize and tools/list succeeded ({len(names)} tools)")


if __name__ == "__main__":
    command, *arguments = sys.argv[1:] or ["mcp-proxmox"]
    asyncio.run(smoke_test(command, arguments))

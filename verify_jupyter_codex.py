"""Run against the project's open JupyterLab and its registered HTTP MCP server."""

import argparse
import asyncio
import json
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from urllib.request import Request, urlopen

from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from jupyter_server.serverapp import list_running_servers


async def check_transport(label, transport):
    async with Client(transport) as client:
        names = {tool.name for tool in await client.list_tools()}
    print(f"{label}: {len(names)} tools", flush=True)
    required = {"create_notebook", "add_cell", "run_cell", "read_notebook"}
    if required - names:
        raise RuntimeError(f"Missing {sorted(required - names)}")


async def check_output(endpoint, filename):
    async with Client(endpoint) as client:
        result = await client.call_tool("read_notebook", {"file_path": filename, "include_outputs": True})
    content = "\n".join(block.text for block in result.content if hasattr(block, "text"))
    if not re.search(r"6\s*\*\s*7\s*```\s*#### Output\s*```\s*42\s*```", content):
        raise RuntimeError("Live notebook readback did not contain both the test expression and 42")
    print("Verified live notebook expression and result: 6*7 = 42")


async def wait_for_frontend(endpoint):
    command = "jupyterlab-ai-commands:add-cell"
    async with Client(endpoint) as client:
        for _ in range(12):
            result = await client.call_tool("list_all_commands", {"query": command})
            if command in str(result.data) and result.data.get("success"):
                return
            await asyncio.sleep(2)
    raise RuntimeError("Open this server in JupyterLab and wait for its notebook commands to load")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab-port", type=int, default=8897)
    args = parser.parse_args()
    server = next(
        s for s in list_running_servers()
        if s["port"] == args.lab_port and Path(s["root_dir"]).resolve() == Path.cwd()
    )
    endpoint = "http://127.0.0.1:3001/mcp"
    asyncio.run(check_transport("HTTP", endpoint))
    proxy = StdioTransport(sys.executable, ["-m", "jupyter_server_mcp.proxy", "--url", endpoint])
    asyncio.run(check_transport("stdio proxy", proxy))

    marker = "ACP_" + uuid.uuid4().hex[:12]
    request = Request(
        f"http://127.0.0.1:{args.lab_port}/api/ai/message/Codex",
        data=json.dumps({"message": f"Reply with exactly {marker} and no other text."}).encode(),
        headers={"Authorization": "token " + server["token"], "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=180) as response:
        if json.load(response)["response"].strip() != marker:
            raise RuntimeError("Codex persona did not return the requested marker")
    print("ACP marker matched", flush=True)

    asyncio.run(wait_for_frontend(endpoint))
    filename = f"codex-smoke-{uuid.uuid4().hex[:12]}.ipynb"
    allowed = ["create_notebook", "add_cell", "get_cell_id_from_index", "run_cell", "read_notebook"]
    command = [shutil.which("codex.exe") or "codex", "exec", "--ephemeral", "--skip-git-repo-check"]
    settings = {"enabled_tools": allowed, "required": True}
    settings.update({f"tools.{name}.approval_mode": "approve" for name in allowed})
    for key, value in settings.items():
        command.extend(["-c", f"mcp_servers.jupyter-project-http.{key}={json.dumps(value)}"])
    command.append(
        f"Use only jupyter-project-http MCP tools on a new disposable notebook {filename}. "
        "Create it, add a code cell containing 6*7, run it, and read it with outputs. "
        "If a command times out, read back before retrying because execution can still complete. "
        "Report the observed output or exact failure. Do not use shell or modify other files."
    )
    print(f"Disposable notebook: {filename}", flush=True)
    subprocess.run(command, check=True, timeout=360)
    asyncio.run(check_output(endpoint, filename))


if __name__ == "__main__":
    main()


import asyncio
import shutil
import sys
from pathlib import Path

if sys.platform == "win32":
    asyncio.set_event_loop_policy(
        asyncio.WindowsProactorEventLoopPolicy()
    )

    # Prevent Jupyter Server from replacing
    # the Windows Proactor event loop.
    import jupyter_server.serverapp as serverapp

    if hasattr(serverapp.ServerApp, "_init_asyncio_patch"):
        serverapp.ServerApp._init_asyncio_patch = lambda self: None

    if hasattr(serverapp, "maybe_patch_ioloop"):
        serverapp.maybe_patch_ioloop = lambda *args, **kwargs: None

    # asyncio launches native executables directly. Resolve npm's JS entry
    # point without invoking PowerShell or cmd.exe.
    shim = shutil.which("codex-acp.cmd")
    node = shutil.which("node.exe")
    if shim and node and not shutil.which("codex-acp.exe"):
        entry = Path(shim).parent / "node_modules/@agentclientprotocol/codex-acp/dist/index.js"
        if entry.is_file():
            from jupyter_ai_acp_client.acp_personas.codex import CodexAcpPersona

            original_init = CodexAcpPersona.__init__

            def init_codex(self, *args, **kwargs):
                original_init(self, *args, **kwargs)
                if self._executable == ["codex-acp"]:
                    self._executable = [node, str(entry)]

            CodexAcpPersona.__init__ = init_codex

from jupyterlab.labapp import LabApp

LabApp.launch_instance()

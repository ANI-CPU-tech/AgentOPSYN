"""Phase 7: stand-ins for the three outside parts of an end-to-end run.

- /v1/chat/completions: an OpenAI-shaped AI model that answers by rules.
- /embed, /health: a search model that turns words into fixed vectors.
- /mcp: a tool server with a few GitHub-like and Kubernetes-like tools.
- /calls: what the tool server was asked to do, for the test to check.

Everything else in the end-to-end run is real. Run inside the backend image:
    python /e2e/standins.py
"""

import asyncio
import hashlib
import json
import math
import re
import time

import uvicorn
from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

DIMENSIONS = 1024
CALLS = []  # (tool, arguments, time)
STATE = {}  # deployment name -> replicas


# Stand-in search model: hashed words, so texts that share words are close.

def vector(text):
    v = [0.0] * DIMENSIONS
    for word in re.findall(r"[a-z0-9]{3,}", text.lower()):
        h = int(hashlib.sha256(word.encode()).hexdigest(), 16)
        v[h % DIMENSIONS] += 1.0
    norm = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / norm for x in v]


async def embed(request: Request):
    data = await request.json()
    return JSONResponse({"vectors": [vector(str(t)) for t in data["texts"]]})


async def health(request: Request):
    return JSONResponse({"ready": True})


# Stand-in AI model. It reads the system prompt to know which step asks.

def _reply(content="", calls=()):
    message = {"role": "assistant", "content": content}
    if calls:
        message["tool_calls"] = [
            {
                "id": f"call_{i}",
                "type": "function",
                "function": {"name": name, "arguments": json.dumps(args)},
            }
            for i, (name, args) in enumerate(calls)
        ]
    return {
        "id": "standin",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": "standin",
        "choices": [
            {
                "index": 0,
                "finish_reason": "tool_calls" if calls else "stop",
                "message": message,
            }
        ],
        "usage": {"prompt_tokens": 50, "completion_tokens": 20, "total_tokens": 70},
    }


def _tool(tools, suffix):
    for t in tools or []:
        name = t["function"]["name"]
        if name.endswith(suffix):
            return name
    return None


def _question(messages):
    for m in messages:
        if m.get("role") == "user":
            return str(m.get("content") or "")
    return ""


async def chat(request: Request):
    data = await request.json()
    messages = data.get("messages", [])
    system = str(messages[0].get("content", "")) if messages else ""
    text = _question(messages)
    # Only the person's words decide; the rest of the prompt has rule text.
    found = re.search(r"Question: ([^\n]*)", "\n".join(str(m.get("content") or "") for m in messages))
    low = (found.group(1) if found else text.split("\n", 1)[0]).lower()
    tools = data.get("tools")
    if "take your time" in low:
        await asyncio.sleep(25)  # Long enough to press Stop.
    wants_change = bool(re.search(r"\b(scale|ticket)\b", low))

    if "Sort this request" in system:
        return JSONResponse(_reply(json.dumps({
            "service": "", "urgency": "low", "wants_change": wants_change,
            "look_for": "account deployment" if wants_change else "account",
        })))

    if "Use the tools to gather facts" in system:
        earlier = text.split("Calls already made:", 1)[-1]
        get_me = _tool(tools, "get_me")
        if "- none" in earlier and get_me and re.search(r"\b(account|logged in|who am i)\b", low):
            return JSONResponse(_reply("", [(get_me, {})]))
        return JSONResponse(_reply("", [("finish", {})]))

    if "Suggest the fewest tool calls" in system:
        scale = re.search(r"scale ([a-z0-9-]+) to (\d+)", low)
        if scale and _tool(tools, "scale_deployment"):
            args = {"service": scale.group(1), "replicas": int(scale.group(2))}
            return JSONResponse(_reply("", [(_tool(tools, "scale_deployment"), args)]))
        if "ticket" in low and _tool(tools, "create_ticket"):
            title = re.sub(r"\s+", " ", text.split("\n", 1)[0])[:80]
            return JSONResponse(_reply("", [(_tool(tools, "create_ticket"), {"title": title})]))
        return JSONResponse(_reply("", [("finish", {})]))

    if "Answer in short" in system:
        joined = "\n".join(str(m.get("content") or "") for m in messages[1:])
        if "S1" in joined:
            after = joined.split("S1", 1)[1][:400]
            snippet = re.sub(r"<[^>]*>|[\[\]`*#]|\s+", " ", after).strip()[:240]
            return JSONResponse(_reply(f"Stand-in answer based on the facts: {snippet} [S1]."))
        return JSONResponse(_reply("The facts given do not answer this."))

    return JSONResponse(_reply("Stand-in reply."))


async def calls(request: Request):
    return JSONResponse([{"tool": t, "arguments": a, "at": at} for t, a, at in CALLS])


# Stand-in tool server.

def build_mcp():
    server = MCPServer("standin")
    read = ToolAnnotations(readOnlyHint=True)
    change = ToolAnnotations(readOnlyHint=False, destructiveHint=False)

    @server.tool(description="Return the signed-in account.", annotations=read)
    def get_me() -> dict:
        CALLS.append(("get_me", {}, time.time()))
        return {"login": "e2e-octocat", "name": "E2E Octocat"}

    @server.tool(description="Read a deployment's replicas and rollout state.", annotations=read)
    def get_deployment_status(service: str, namespace: str = "default") -> dict:
        replicas = STATE.get(service, 2)
        broken = service.startswith("broken")
        return {
            "service": service,
            "replicas": replicas,
            "rolled_out": not broken,
            "rollout_failed": broken,
        }

    @server.tool(description="Set a deployment's replica count.", annotations=change)
    def scale_deployment(service: str, replicas: int, namespace: str = "default") -> dict:
        CALLS.append(("scale_deployment", {"service": service, "replicas": replicas}, time.time()))
        STATE[service] = replicas
        return {"service": service, "replicas": replicas}

    @server.tool(description="Open a ticket.", annotations=change)
    def create_ticket(title: str) -> str:
        CALLS.append(("create_ticket", {"title": title}, time.time()))
        if "slow" in title.lower():
            time.sleep(12)  # Longer than MCP_TIMEOUT_SECONDS in the e2e setup.
        return f"Ticket opened: {title}"

    # Only the e2e network reaches this server, by the name "standins".
    security = TransportSecuritySettings(allowed_hosts=["standins:9100", "localhost:9100"])
    return server.streamable_http_app(
        stateless_http=True, json_response=True, transport_security=security
    )


api = Starlette(routes=[
    Route("/v1/chat/completions", chat, methods=["POST"]),
    Route("/embed", embed, methods=["POST"]),
    Route("/health", health),
    Route("/calls", calls),
])
mcp_app = build_mcp()


async def app(scope, receive, send):
    if scope["type"] == "lifespan":
        async with mcp_app.router.lifespan_context(mcp_app):
            while True:
                message = await receive()
                if message["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                else:
                    await send({"type": "lifespan.shutdown.complete"})
                    return
    if scope["path"].startswith("/mcp"):
        return await mcp_app(scope, receive, send)
    return await api(scope, receive, send)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9100, log_level="warning")

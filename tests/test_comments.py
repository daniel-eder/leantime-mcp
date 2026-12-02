# SPDX-FileCopyrightText: 2026 Pixel Nomad
#
# SPDX-License-Identifier: MIT

"""Comment tools send Leantime's parameter names and return what Leantime returns. No live Leantime."""

import asyncio
import json

import httpx
from fastmcp import Client

from leantime_mcp import client as client_mod
from leantime_mcp import server
from leantime_mcp.client import LeantimeClient

COMMENTS = [
    {"id": 1, "text": "first", "moduleId": 2850, "commentParent": 0},
    {"id": 2, "text": "second", "moduleId": 2850, "commentParent": 0},
]


def fake_leantime(monkeypatch, result):
    """Route the client's real HTTP call to a fake JSON-RPC endpoint; return the list of requests."""
    seen = []

    def handler(request):
        body = json.loads(request.content)
        seen.append(body)
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": body["id"], "result": result})

    real = httpx.AsyncClient
    monkeypatch.setattr(client_mod.httpx, "AsyncClient",
                        lambda *a, **k: real(transport=httpx.MockTransport(handler)))
    return seen


def test_get_comments_sends_entityid(monkeypatch):
    seen = fake_leantime(monkeypatch, COMMENTS)
    c = LeantimeClient("https://leantime.invalid", "test-key")
    result = asyncio.run(c.get_comments("ticket", 2850))
    assert seen[0]["method"] == "leantime.rpc.Comments.getComments"
    assert seen[0]["params"]["module"] == "ticket"
    assert seen[0]["params"]["entityId"] == 2850
    assert "moduleId" not in seen[0]["params"]
    assert result == COMMENTS


def test_add_comment_sends_values_text_and_entityid(monkeypatch):
    seen = fake_leantime(monkeypatch, True)
    c = LeantimeClient("https://leantime.invalid", "test-key")
    asyncio.run(c.add_comment("ticket", 2850, "hello"))
    assert seen[0]["method"] == "leantime.rpc.Comments.addComment"
    assert seen[0]["params"] == {"values": {"text": "hello"}, "module": "ticket", "entityId": 2850}


def test_get_comments_tool_end_to_end(monkeypatch):
    """Call the MCP tool the way Claude does and check the comments come back."""
    seen = fake_leantime(monkeypatch, COMMENTS)
    monkeypatch.setattr(server, "leantime_client", LeantimeClient("https://leantime.invalid", "k"))

    async def run():
        async with Client(server.app) as mcp:
            return await mcp.call_tool("get_comments", {"module": "ticket", "module_id": 2850})

    out = asyncio.run(run())
    assert seen[0]["params"]["entityId"] == 2850
    assert json.loads(out.content[0].text) == COMMENTS


def test_get_comments_tool_empty_ticket(monkeypatch):
    fake_leantime(monkeypatch, [])
    monkeypatch.setattr(server, "leantime_client", LeantimeClient("https://leantime.invalid", "k"))

    async def run():
        async with Client(server.app) as mcp:
            return await mcp.call_tool("get_comments", {"module": "ticket", "module_id": 1})

    out = asyncio.run(run())
    assert json.loads(out.content[0].text) == []

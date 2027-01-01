#!/usr/bin/env python3
"""SMAI MCP server — zero-dependency stdio MCP (JSON-RPC 2.0).
Tools for https://smai-network.github.io : pages, visitor counts,
recent visits (IP/country), data files, site status.
Run: python3 smai_mcp.py   (speaks MCP on stdin/stdout)
"""
import json, sys, urllib.request, urllib.error, re

SITE = "https://smai-network.github.io"
SB = "https://czfyzzzpjcedjpddmtag.supabase.co"
KEY = "sb_publishable_7_iOOa79lG4C0jOoeKjACQ_c2YyouPa"
PAGES = ["/", "/dashboarda/", "/dashboardb/", "/yield/", "/yield/photo/",
         "/yield/etch/", "/yield/deposition/", "/yield/implant/", "/yield/cmp/",
         "/yield/test/", "/process/", "/process/front/", "/process/middle/",
         "/process/back/", "/sitemap/", "/tracking/"]
DATA = {"data_a": "/dashboarda/data_a.md", "data_b": "/dashboardb/data_b.md",
        "data_yield": "/yield/data_yield.md", "data_process": "/process/data_process.md"}

def fetch(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, r.read().decode("utf-8", "replace")

def count(page):
    body = json.dumps({"p": page}).encode()
    _, t = fetch(SB + "/rest/v1/rpc/smai_visit_count", body,
                 {"apikey": KEY, "Authorization": "Bearer " + KEY,
                  "Content-Type": "application/json"})
    return json.loads(t)

TOOLS = [
 {"name": "smai_list_pages", "description": "List all SMAI pages with URLs",
  "inputSchema": {"type": "object", "properties": {}}},
 {"name": "smai_site_status", "description": "Check HTTP status of every SMAI page",
  "inputSchema": {"type": "object", "properties": {}}},
 {"name": "smai_visitor_count", "description": "Visitor count for one page path e.g. /dashboardb/",
  "inputSchema": {"type": "object", "properties": {"page": {"type": "string"}}, "required": ["page"]}},
 {"name": "smai_visitor_counts_all", "description": "Visitor counts for all SMAI pages",
  "inputSchema": {"type": "object", "properties": {}}},
 {"name": "smai_recent_visits", "description": "Recent visits: user, page, city, country, IP, time",
  "inputSchema": {"type": "object", "properties": {"limit": {"type": "integer", "default": 20}}}},
 {"name": "smai_get_data", "description": "Get a data file: data_a, data_b, data_yield, data_process",
  "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}},
 {"name": "smai_get_page", "description": "Fetch a page's visible text by path e.g. /yield/",
  "inputSchema": {"type": "object", "properties": {"page": {"type": "string"}}, "required": ["page"]}},
]

def call(name, a):
    if name == "smai_list_pages":
        return "\n".join(SITE + p for p in PAGES)
    if name == "smai_site_status":
        out = []
        for p in PAGES:
            try: out.append(f"{fetch(SITE+p)[0]} {p}")
            except Exception as e: out.append(f"ERR {p} {e}")
        return "\n".join(out)
    if name == "smai_visitor_count":
        return f"{a['page']}: {count(a['page'])} visitors"
    if name == "smai_visitor_counts_all":
        return "\n".join(f"{p} {count(p)}" for p in PAGES)
    if name == "smai_recent_visits":
        lim = int(a.get("limit", 20))
        _, t = fetch(f"{SB}/rest/v1/smai_visits?select=smai_user,page,city,region,country,ip,created_at&order=id.desc&limit={lim}",
                     headers={"apikey": KEY, "Authorization": "Bearer " + KEY})
        return t
    if name == "smai_get_data":
        return fetch(SITE + DATA[a["name"]])[1]
    if name == "smai_get_page":
        html = fetch(SITE + a["page"])[1]
        html = re.sub(r"<(script|style).*?</\1>", " ", html, flags=re.S)
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()[:6000]
    raise ValueError("unknown tool " + name)

def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n"); sys.stdout.flush()

for line in sys.stdin:
    line = line.strip()
    if not line: continue
    try: msg = json.loads(line)
    except Exception: continue
    mid, method = msg.get("id"), msg.get("method", "")
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
            "serverInfo": {"name": "smai", "version": "1.0.0"}}})
    elif method == "tools/list":
        send({"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}})
    elif method == "tools/call":
        p = msg.get("params", {})
        try:
            text = call(p["name"], p.get("arguments") or {})
            send({"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text", "text": text}], "isError": False}})
        except Exception as e:
            send({"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text", "text": f"Error: {e}"}], "isError": True}})
    elif mid is not None:
        send({"jsonrpc": "2.0", "id": mid, "result": {}})

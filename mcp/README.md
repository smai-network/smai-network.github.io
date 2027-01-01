# SMAI MCP Server

MCP server for https://smai-network.github.io — zero dependencies, Python 3 stdlib only.

## Tools
- smai_list_pages — all 16 page URLs
- smai_site_status — HTTP status of every page
- smai_visitor_count — count for one page, e.g. /dashboardb/
- smai_visitor_counts_all — counts for all pages
- smai_recent_visits — recent visits (user, page, city, country, IP, time)
- smai_get_data — data_a / data_b / data_yield / data_process markdown
- smai_get_page — visible text of a page

## Install (Claude Code / Claude Desktop / Cursor)
Add to MCP config: {"mcpServers":{"smai":{"command":"python3","args":["/path/to/smai_mcp.py"]}}}

Then ask: "Use smai visitor counts all" / "Show recent SMAI visits".

Note: read-only. Visitor data uses the site's public publishable key (same as page source).

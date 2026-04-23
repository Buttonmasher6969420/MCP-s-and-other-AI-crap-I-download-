#!/usr/bin/env python3
"""GitHub Issue MCP server — submit, list, and search GitHub issues from Claude Code."""

import os
import sys
import json
import requests
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

GITHUB_API = "https://api.github.com"

app = Server("github-issue-mcp")


def _token() -> str:
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise ValueError("GITHUB_TOKEN environment variable is not set")
    return token


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {_token()}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def _github_get(path: str, params: dict = None) -> dict | list:
    resp = requests.get(f"{GITHUB_API}{path}", headers=_headers(), params=params, timeout=15)
    resp.raise_for_status()
    return resp.json()


def _github_post(path: str, body: dict) -> dict:
    resp = requests.post(f"{GITHUB_API}{path}", headers=_headers(), json=body, timeout=15)
    resp.raise_for_status()
    return resp.json()


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="submit_github_issue",
            description=(
                "Create a new GitHub issue on any repository. "
                "Use this to file bug reports, feature requests, or feedback. "
                "Requires GITHUB_TOKEN env var with repo scope."
            ),
            inputSchema={
                "type": "object",
                "required": ["repo", "title", "body"],
                "properties": {
                    "repo": {
                        "type": "string",
                        "description": "Owner/repo, e.g. 'anthropics/claude-code'",
                    },
                    "title": {
                        "type": "string",
                        "description": "Issue title (be specific and descriptive)",
                    },
                    "body": {
                        "type": "string",
                        "description": "Full issue body in Markdown. Include steps to reproduce, expected vs actual behavior, environment details.",
                    },
                    "labels": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional list of label names to apply",
                    },
                },
            },
        ),
        types.Tool(
            name="list_github_issues",
            description="List open (or closed) issues on a GitHub repository.",
            inputSchema={
                "type": "object",
                "required": ["repo"],
                "properties": {
                    "repo": {
                        "type": "string",
                        "description": "Owner/repo, e.g. 'anthropics/claude-code'",
                    },
                    "state": {
                        "type": "string",
                        "enum": ["open", "closed", "all"],
                        "description": "Filter by issue state (default: open)",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max issues to return (default 20, max 100)",
                    },
                },
            },
        ),
        types.Tool(
            name="search_github_issues",
            description="Search GitHub issues across a repository using a query string.",
            inputSchema={
                "type": "object",
                "required": ["repo", "query"],
                "properties": {
                    "repo": {
                        "type": "string",
                        "description": "Owner/repo to scope the search, e.g. 'anthropics/claude-code'",
                    },
                    "query": {
                        "type": "string",
                        "description": "Search keywords or GitHub search syntax (without repo: qualifier — that is added automatically)",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max results to return (default 10, max 30)",
                    },
                },
            },
        ),
        types.Tool(
            name="get_github_issue",
            description="Get details of a specific GitHub issue by number.",
            inputSchema={
                "type": "object",
                "required": ["repo", "issue_number"],
                "properties": {
                    "repo": {
                        "type": "string",
                        "description": "Owner/repo, e.g. 'anthropics/claude-code'",
                    },
                    "issue_number": {
                        "type": "integer",
                        "description": "The issue number",
                    },
                },
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    try:
        if name == "submit_github_issue":
            result = _submit_issue(arguments)
        elif name == "list_github_issues":
            result = _list_issues(arguments)
        elif name == "search_github_issues":
            result = _search_issues(arguments)
        elif name == "get_github_issue":
            result = _get_issue(arguments)
        else:
            result = {"error": f"Unknown tool: {name}"}
    except ValueError as e:
        result = {"error": str(e)}
    except requests.HTTPError as e:
        body = {}
        try:
            body = e.response.json()
        except Exception:
            pass
        result = {"error": f"GitHub API error {e.response.status_code}: {body.get('message', str(e))}"}
    except Exception as e:
        result = {"error": str(e)}

    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]


def _submit_issue(args: dict) -> dict:
    repo = args["repo"]
    payload = {
        "title": args["title"],
        "body": args["body"],
    }
    if labels := args.get("labels"):
        payload["labels"] = labels

    data = _github_post(f"/repos/{repo}/issues", payload)
    return {
        "success": True,
        "issue_number": data["number"],
        "url": data["html_url"],
        "title": data["title"],
        "state": data["state"],
    }


def _list_issues(args: dict) -> dict:
    repo = args["repo"]
    limit = min(int(args.get("limit", 20)), 100)
    state = args.get("state", "open")

    data = _github_get(
        f"/repos/{repo}/issues",
        params={"state": state, "per_page": limit, "sort": "created", "direction": "desc"},
    )
    issues = [i for i in data if "pull_request" not in i]  # exclude PRs
    return {
        "repo": repo,
        "count": len(issues),
        "issues": [
            {
                "number": i["number"],
                "title": i["title"],
                "state": i["state"],
                "url": i["html_url"],
                "created_at": i["created_at"],
                "labels": [l["name"] for l in i.get("labels", [])],
            }
            for i in issues
        ],
    }


def _search_issues(args: dict) -> dict:
    repo = args["repo"]
    query = args["query"]
    limit = min(int(args.get("limit", 10)), 30)

    full_query = f"repo:{repo} is:issue {query}"
    data = _github_get("/search/issues", params={"q": full_query, "per_page": limit})

    return {
        "repo": repo,
        "query": query,
        "total_count": data["total_count"],
        "results": [
            {
                "number": i["number"],
                "title": i["title"],
                "state": i["state"],
                "url": i["html_url"],
                "created_at": i["created_at"],
                "labels": [l["name"] for l in i.get("labels", [])],
            }
            for i in data["items"]
        ],
    }


def _get_issue(args: dict) -> dict:
    repo = args["repo"]
    number = args["issue_number"]
    i = _github_get(f"/repos/{repo}/issues/{number}")
    return {
        "number": i["number"],
        "title": i["title"],
        "state": i["state"],
        "url": i["html_url"],
        "body": i["body"],
        "created_at": i["created_at"],
        "updated_at": i["updated_at"],
        "labels": [l["name"] for l in i.get("labels", [])],
        "comments": i["comments"],
    }


if __name__ == "__main__":
    import asyncio
    asyncio.run(stdio_server(app))

"""Example: Connect an AI agent to all 7 francogb Actors via Apify MCP Server."""

from __future__ import annotations

import asyncio
import os

from langchain_mcp_adapters.client import MultiServerMCPClient

MCP_URL = (
    "https://mcp.apify.com/?actors="
    "francogb/eu-public-tenders-aggregator,"
    "francogb/eu-company-vat-lei-verifier,"
    "francogb/us-stock-insider-darkpool-altdata,"
    "francogb/b2b-domain-techstack-dns-email-intel,"
    "francogb/clinical-trials-openfda-pharma-api,"
    "francogb/us-federal-contracts-grants-api,"
    "francogb/global-sanctions-kyc-screening-api"
)


async def main() -> None:
    token = os.environ["APIFY_TOKEN"]
    client = MultiServerMCPClient(
        {
            "apify_official_data_suite": {
                "transport": "streamable_http",
                "url": MCP_URL,
                "headers": {"Authorization": f"Bearer {token}"},
            }
        }
    )

    tools = await client.get_tools()
    print(f"Loaded {len(tools)} MCP tools from Apify:")
    for tool in tools:
        print(f" - {tool.name}")

    # Pass `tools` directly into LangGraph's `create_react_agent(model, tools)`.


if __name__ == "__main__":
    asyncio.run(main())

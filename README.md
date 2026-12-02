# Official-API B2B, Financial, GovCon & Compliance Suite (MCP Server & n8n)

[![Glama.ai MCP Server](https://glama.ai/mcp/servers/francogb/apify-official-data-mcp-n8n-suite/badge)](https://glama.ai/mcp/servers/francogb/apify-official-data-mcp-n8n-suite)

An installable **Python MCP Server (`apify-official-data-mcp`)**, hosted Apify MCP config, and **7 importable n8n workflow templates** exposing **7 fast, browserless, official-API Apify Actors** for autonomous AI agents (**Claude Desktop**, **Cursor**, **LangGraph**) and workflow automation (**n8n**, **Make**, **Zapier**, **Python**).

Every underlying Actor queries primary government, regulatory, or DNS/HTTP sources directly—**zero Playwright, zero residential proxies, ~1–4s latency**, and strict `maxTotalChargeUsd` budget enforcement.

Listed on [Glama.ai MCP Servers](https://glama.ai/mcp/servers/francogb/apify-official-data-mcp-n8n-suite).

---

## 7 Included Tools & Official-API Actors

| # | MCP Tool Name | Official Sources | Apify Actor | Starting Cost (PPE) |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `search_eu_public_tenders` | TED Europa v3, TenderNed (NL), BOAMP (FR), UK Contracts Finder | [`francogb/eu-public-tenders-aggregator`](https://apify.com/francogb/eu-public-tenders-aggregator) | `$0.005` start + `$0.002/item` (`$0.0014` Gold+) |
| 2 | `verify_eu_company_vat_lei` | European Commission VIES REST, GLEIF LEI v1, Website HTML | [`francogb/eu-company-vat-lei-verifier`](https://apify.com/francogb/eu-company-vat-lei-verifier) | `$0.005` start + `$0.004/item` (`$0.0025` Gold+) |
| 3 | `scan_us_stock_insider_darkpool` | SEC EDGAR Form 4 XML, SEC EFTS Odd-Lots, FINRA RegSHO | [`francogb/us-stock-insider-darkpool-altdata`](https://apify.com/francogb/us-stock-insider-darkpool-altdata) | `$0.005` start + `$0.004/item` (`$0.0025` Gold+) |
| 4 | `audit_b2b_domain_email_techstack` | Cloudflare/Google DoH, RDAP (`rdap.org`), HTTP headers/HTML | [`francogb/b2b-domain-techstack-dns-email-intel`](https://apify.com/francogb/b2b-domain-techstack-dns-email-intel) | `$0.005` start + `$0.003/item` (`$0.0015` Gold+) |
| 5 | `search_clinical_trials_openfda` | ClinicalTrials.gov v2, openFDA Drugs@FDA, openFDA Recalls | [`francogb/clinical-trials-openfda-pharma-api`](https://apify.com/francogb/clinical-trials-openfda-pharma-api) | `$0.005` start + `$0.004/item` (`$0.0025` Gold+) |
| 6 | `search_us_federal_contracts_grants` | USASpending.gov v2, Grants.gov Search2 API | [`francogb/us-federal-contracts-grants-api`](https://apify.com/francogb/us-federal-contracts-grants-api) | `$0.005` start + `$0.003/item` (`$0.0015` Gold+) |
| 7 | `screen_global_sanctions_kyc` | US OFAC SDN/Consolidated, EU FSF, UN XML, GLEIF LEI v1 | [`francogb/global-sanctions-kyc-screening-api`](https://apify.com/francogb/global-sanctions-kyc-screening-api) | `$0.005` start + `$0.004/item` (`$0.0025` Gold+) |

---

## MCP Installation (Choose Local Stdio or Hosted Remote)

### Option A — Local MCP Server via `uvx` / `pip` (Recommended for Claude Desktop & Cursor)

Config file ready in [`mcp/local_stdio_mcp_config.json`](mcp/local_stdio_mcp_config.json):

```json
{
  "mcpServers": {
    "apify-official-data-suite": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/francogb/apify-official-data-mcp-n8n-suite",
        "apify-official-data-mcp"
      ],
      "env": {
        "APIFY_TOKEN": "<YOUR_APIFY_TOKEN>"
      }
    }
  }
}
```

Or install directly with `pip`:

```bash
pip install git+https://github.com/francogb/apify-official-data-mcp-n8n-suite
export APIFY_TOKEN="YOUR_APIFY_TOKEN"
apify-official-data-mcp
```

### Option B — Hosted Remote MCP Server (`mcp.apify.com`)

Preload all 7 Actors directly without installing anything locally ([`mcp/claude_desktop_config.json`](mcp/claude_desktop_config.json) / [`mcp/cursor_mcp.json`](mcp/cursor_mcp.json)):

```json
{
  "mcpServers": {
    "apify-official-data-suite": {
      "url": "https://mcp.apify.com/?actors=francogb/eu-public-tenders-aggregator,francogb/eu-company-vat-lei-verifier,francogb/us-stock-insider-darkpool-altdata,francogb/b2b-domain-techstack-dns-email-intel,francogb/clinical-trials-openfda-pharma-api,francogb/us-federal-contracts-grants-api,francogb/global-sanctions-kyc-screening-api"
    }
  }
}
```

### Example Prompts Once Connected
- *"Use `search_eu_public_tenders` to find active Dutch and French cybersecurity tenders published in the last 14 days."*
- *"Verify EU VAT `ESA15075062` and resolve GLEIF legal entity details for `ASML Holding` in `NL`."*
- *"Scan `AAPL` and `NVDA` for SEC Form 4 insider trades and FINRA dark pool short-volume ratios."*
- *"Check `bunq.com` and `stripe.com` for tech stack, MX records, DMARC policy, and domain age."*
- *"Pull recruiting Phase 3 oncology clinical trials from industry sponsors along with PI contact emails."*
- *"Find 2026 US federal cybersecurity contracts over `$100,000` plus open Grants.gov funding calls."*
- *"Screen `Sberbank` and `ASML Holding` against OFAC, EU, and UN sanctions lists with GLEIF LEI lookup."*

---

## Importable n8n Workflow Templates (`n8n/`)

All 7 workflows include full canvas **Sticky Notes** (overview, setup guide, token warning, and section labels) and synchronous `run-sync-get-dataset-items` HTTP calls—ready to import into n8n (**Workflows -> Import from File**) or submit to the n8n Creators Library:

| Template File | Trigger | Pipeline Logic |
| :--- | :--- | :--- |
| [`n8n/01-eu-public-tenders-daily-alerts.json`](n8n/01-eu-public-tenders-daily-alerts.json) | Daily Schedule (`08:00`) | **End-to-End RFP Pipeline**: Fetch EU/UK tenders -> Deduplicate vs. Google Sheets -> OpenAI Bid/No-Bid Fit Score (`1–10`) -> Save Tracker -> 3-Way Slack Priority Routing |
| [`n8n/02-eu-kyb-vat-lei-crm-enrichment.json`](n8n/02-eu-kyb-vat-lei-crm-enrichment.json) | Webhook (`POST`) | Validate VAT & LEI via VIES + GLEIF -> Branch `Verified` vs. `Needs Review` |
| [`n8n/03-us-stock-insider-darkpool-daily-brief.json`](n8n/03-us-stock-insider-darkpool-daily-brief.json) | Weekdays (`22:30`) | Fetch SEC Form 4 + FINRA + Odd-Lots -> Filter `INSIDER_BUY`, `HIGH_SHORT_RATIO`, `ODD_LOT_TENDER` -> Alert digest |
| [`n8n/04-b2b-domain-techstack-lead-qualifier.json`](n8n/04-b2b-domain-techstack-lead-qualifier.json) | Webhook (`POST`) | Audit domain/email -> Filter `hasValidMx && emailSecurityScore >= 50` -> Qualified Lead payload |
| [`n8n/05-pharma-phase3-biotech-catalyst-monitor.json`](n8n/05-pharma-phase3-biotech-catalyst-monitor.json) | Weekly Monday (`08:00`) | Query Phase 3 industry trials -> Filter trials with `contactEmails` -> Biotech BD digest |
| [`n8n/06-us-federal-contracts-grants-monitor.json`](n8n/06-us-federal-contracts-grants-monitor.json) | Weekly Monday (`09:00`) | Query USASpending contracts + Grants.gov opportunities -> Format GovCon digest |
| [`n8n/07-global-sanctions-kyc-webhook-screening.json`](n8n/07-global-sanctions-kyc-webhook-screening.json) | Webhook (`POST`) | Screen onboarding entities vs. OFAC/EU/UN/GLEIF -> Branch `CLEAR` vs. `COMPLIANCE_ESCALATION` |
| [`n8n/08-eu-kyb-aml-sanctions-ai-onboarding-pipeline.json`](n8n/08-eu-kyb-aml-sanctions-ai-onboarding-pipeline.json) | Webhook (`POST`) | **Flagship End-to-End Pipeline**: Input validation -> EU VIES VAT + GLEIF LEI -> OFAC/EU/UN Sanctions -> Deterministic Risk Engine -> OpenAI Compliance Memo -> Google Sheets Audit Log -> 3-Way Slack & HTTP Routing (`200`/`202`/`403`) |

---

## Python & LangChain Quickstarts (`examples/`)

```bash
export APIFY_TOKEN="YOUR_APIFY_TOKEN"
pip install apify-client
python examples/python_apify_client_quickstart.py --actor federal
```

Valid `--actor` options: `tenders`, `kyb`, `stocks`, `domains`, `pharma`, `federal`, `sanctions`, or `all`.

See [`examples/langchain_mcp_agent.py`](examples/langchain_mcp_agent.py) for LangGraph + Apify MCP integration.

---

## License

MIT ([`LICENSE`](LICENSE))

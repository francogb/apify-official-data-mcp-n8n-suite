# Official-API B2B, Financial, GovCon & Compliance Suite for AI Agents (MCP) & n8n

A curated suite of **7 fast, browserless, official-API Apify Actors** built for autonomous AI agents (**Claude Desktop**, **Cursor**, **LangGraph**, **MCP**) and workflow automation (**n8n**, **Make**, **Zapier**, **Python**).

Every Actor queries primary government, regulatory, or DNS/HTTP sources directly—**zero Playwright, zero residential proxies, ~1–4s latency**, and strict `maxTotalChargeUsd` budget enforcement.

---

## 7 Included Apify Actors (Official APIs Only)

| # | Actor | Official Sources | Core Use Cases | Starting Cost (PPE) | Store Link |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `francogb/eu-public-tenders-aggregator` | TED Europa v3, TenderNed (NL), BOAMP (FR), UK Contracts Finder | Daily RFP & B2B government tender alerts | `$0.005` start + `$0.002/item` (`$0.0014` Gold+) | [View on Apify](https://apify.com/francogb/eu-public-tenders-aggregator) |
| 2 | `francogb/eu-company-vat-lei-verifier` | European Commission VIES REST, GLEIF LEI v1, Website HTML | EU KYB/VAT validation, KvK/BORME IDs, CRM enrichment | `$0.005` start + `$0.004/item` (`$0.0025` Gold+) | [View on Apify](https://apify.com/francogb/eu-company-vat-lei-verifier) |
| 3 | `francogb/us-stock-insider-darkpool-altdata` | SEC EDGAR Form 4 XML, SEC EFTS Odd-Lots, FINRA RegSHO | Quant alt-data, insider buying & dark pool signals | `$0.005` start + `$0.004/item` (`$0.0025` Gold+) | [View on Apify](https://apify.com/francogb/us-stock-insider-darkpool-altdata) |
| 4 | `francogb/b2b-domain-techstack-dns-email-intel` | Cloudflare/Google DoH, RDAP (`rdap.org`), HTTP headers/HTML | Outbound lead qualification, 45+ tech stack & DMARC checks | `$0.005` start + `$0.003/item` (`$0.0015` Gold+) | [View on Apify](https://apify.com/francogb/b2b-domain-techstack-dns-email-intel) |
| 5 | `francogb/clinical-trials-openfda-pharma-api` | ClinicalTrials.gov v2, openFDA Drugs@FDA, openFDA Recalls | Biotech catalyst tracking, Phase 3 trials & PI emails | `$0.005` start + `$0.004/item` (`$0.0025` Gold+) | [View on Apify](https://apify.com/francogb/clinical-trials-openfda-pharma-api) |
| 6 | `francogb/us-federal-contracts-grants-api` | USASpending.gov v2, Grants.gov Search2 API | US federal GovCon contracts, grants & open RFPs | `$0.005` start + `$0.003/item` (`$0.0015` Gold+) | [View on Apify](https://apify.com/francogb/us-federal-contracts-grants-api) |
| 7 | `francogb/global-sanctions-kyc-screening-api` | US OFAC SDN/Consolidated, EU FSF, UN XML, GLEIF LEI v1 | AML/KYC sanctions screening & LEI verification | `$0.005` start + `$0.004/item` (`$0.0025` Gold+) | [View on Apify](https://apify.com/francogb/global-sanctions-kyc-screening-api) |

---

## 1-Click AI Agent Setup (Apify MCP Server)

Preload all 7 Actors simultaneously in **Claude Desktop** (`mcp/claude_desktop_config.json`, OAuth) or **Cursor** (`mcp/cursor_mcp.json`):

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
- *"Find active Dutch and French cybersecurity tenders published in the last 14 days via `eu-public-tenders-aggregator`."*
- *"Verify EU VAT `ESA15075062` and resolve GLEIF legal entity details for `ASML Holding` in `NL`."*
- *"Scan `AAPL` and `NVDA` for SEC Form 4 insider trades and FINRA dark pool short-volume ratios."*
- *"Check `bunq.com` and `stripe.com` for tech stack, Google/M365 MX records, DMARC policy, and domain age."*
- *"Pull recruiting Phase 3 oncology clinical trials from industry sponsors along with PI contact emails."*
- *"Find 2026 US federal cybersecurity contracts over `$100,000` plus open Grants.gov funding calls."*
- *"Screen `Sberbank` and `ASML Holding` against OFAC, EU, and UN sanctions lists with GLEIF LEI lookup."*

---

## Importable n8n Workflow Templates (`n8n/`)

All 7 workflows use synchronous `run-sync-get-dataset-items` HTTP calls with placeholder `YOUR_APIFY_TOKEN` headers—import directly into n8n (**Workflows -> Import from File**):

| Template File | Trigger | Pipeline Logic |
| :--- | :--- | :--- |
| [`n8n/01-eu-public-tenders-daily-alerts.json`](n8n/01-eu-public-tenders-daily-alerts.json) | Daily Schedule (`08:00`) | Fetch active EU/UK tenders -> Filter active/high-value -> Format digest -> Webhook/Slack alert |
| [`n8n/02-eu-kyb-vat-lei-crm-enrichment.json`](n8n/02-eu-kyb-vat-lei-crm-enrichment.json) | Webhook (`POST`) | Validate VAT & LEI via VIES + GLEIF -> Branch `Verified` vs. `Needs Review` |
| [`n8n/03-us-stock-insider-darkpool-daily-brief.json`](n8n/03-us-stock-insider-darkpool-daily-brief.json) | Weekdays (`22:30`) | Fetch SEC Form 4 + FINRA + Odd-Lots -> Filter `INSIDER_BUY`, `HIGH_SHORT_RATIO`, `ODD_LOT_TENDER` -> Alert digest |
| [`n8n/04-b2b-domain-techstack-lead-qualifier.json`](n8n/04-b2b-domain-techstack-lead-qualifier.json) | Webhook (`POST`) | Audit domain/email -> Filter `hasValidMx && emailSecurityScore >= 50` -> Qualified Lead payload |
| [`n8n/05-pharma-phase3-biotech-catalyst-monitor.json`](n8n/05-pharma-phase3-biotech-catalyst-monitor.json) | Weekly Monday (`08:00`) | Query Phase 3 industry trials -> Filter trials with `contactEmails` -> Biotech BD digest |
| [`n8n/06-us-federal-contracts-grants-monitor.json`](n8n/06-us-federal-contracts-grants-monitor.json) | Weekly Monday (`09:00`) | Query USASpending contracts + Grants.gov opportunities -> Format GovCon digest |
| [`n8n/07-global-sanctions-kyc-webhook-screening.json`](n8n/07-global-sanctions-kyc-webhook-screening.json) | Webhook (`POST`) | Screen onboarding entities vs. OFAC/EU/UN/GLEIF -> Branch `CLEAR` vs. `COMPLIANCE_ESCALATION` |

---

## Python & LangChain Quickstarts (`examples/`)

### Standard `apify-client`

```bash
export APIFY_TOKEN="YOUR_APIFY_TOKEN"
pip install apify-client
python examples/python_apify_client_quickstart.py --actor federal
```

Valid `--actor` options: `tenders`, `kyb`, `stocks`, `domains`, `pharma`, `federal`, `sanctions`, or `all`.

### LangChain / MCP Streamable HTTP Client

```bash
export APIFY_TOKEN="YOUR_APIFY_TOKEN"
pip install mcp langchain-mcp-adapters langchain-openai langgraph
python examples/langchain_mcp_agent.py
```

---

## License

MIT

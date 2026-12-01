"""MCP Server exposing 7 browserless official-API Apify Actors via FastMCP."""

from __future__ import annotations

import os
from typing import Any

import httpx
try:
    from mcp.server.mcpserver import MCPServer
except ImportError:  # mcp 1.x fallback
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[assignment,no-redef]

APIFY_SYNC_URL = "https://api.apify.com/v2/acts/francogb~{slug}/run-sync-get-dataset-items"

mcp = MCPServer("apify-official-data-mcp")


async def _call_apify_actor(
    slug: str,
    payload: dict[str, Any],
    *,
    max_total_charge_usd: float | None = None,
    timeout_seconds: float = 120.0,
) -> list[dict[str, Any]]:
    """Run an Apify Actor synchronously and return its normalized dataset JSON items."""
    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        raise ValueError(
            "Missing APIFY_TOKEN environment variable. Create a free token at "
            "https://console.apify.com/settings/integrations and pass APIFY_TOKEN."
        )

    params: dict[str, Any] = {}
    if max_total_charge_usd is not None and max_total_charge_usd > 0:
        params["maxTotalChargeUsd"] = round(float(max_total_charge_usd), 4)

    url = APIFY_SYNC_URL.format(slug=slug)
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=timeout_seconds) as client:
        resp = await client.post(url, params=params, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data if isinstance(data, list) else [data]


@mcp.tool()
async def search_eu_public_tenders(
    sources: list[str] | None = None,
    countries: list[str] | None = None,
    keywords: list[str] | None = None,
    cpv_codes: list[str] | None = None,
    published_since_days: int = 14,
    only_active: bool = True,
    min_estimated_value: float = 0.0,
    max_results_per_source: int = 25,
    max_total_charge_usd: float | None = None,
) -> list[dict[str, Any]]:
    """Search live EU & UK public procurement tenders (TED Europa, TenderNed NL, BOAMP FR, UK Contracts Finder)."""
    payload: dict[str, Any] = {
        "sources": sources or ["TED_EU", "TENDERNED_NL", "BOAMP_FR", "UK_CONTRACTS_FINDER"],
        "countries": countries or [],
        "keywords": keywords or [],
        "cpvCodes": cpv_codes or [],
        "publishedSinceDays": published_since_days,
        "onlyActive": only_active,
        "minEstimatedValue": min_estimated_value,
        "maxResultsPerSource": max_results_per_source,
    }
    return await _call_apify_actor(
        "eu-public-tenders-aggregator",
        payload,
        max_total_charge_usd=max_total_charge_usd,
    )


@mcp.tool()
async def verify_eu_company_vat_lei(
    vat_numbers: list[str] | None = None,
    lei_codes: list[str] | None = None,
    companies: list[str] | None = None,
    default_country: str = "",
    requester_vat_number: str = "",
    enrich_website: bool = True,
    include_funds: bool = False,
    max_total_charge_usd: float | None = None,
) -> list[dict[str, Any]]:
    """Validate EU VAT numbers via EC VIES, resolve legal entities/KvK/BORME IDs via GLEIF LEI, and enrich websites."""
    payload: dict[str, Any] = {
        "vatNumbers": vat_numbers or [],
        "leiCodes": lei_codes or [],
        "companies": companies or [],
        "defaultCountry": default_country,
        "requesterVatNumber": requester_vat_number,
        "enrichWebsite": enrich_website,
        "includeFunds": include_funds,
    }
    return await _call_apify_actor(
        "eu-company-vat-lei-verifier",
        payload,
        max_total_charge_usd=max_total_charge_usd,
    )


@mcp.tool()
async def scan_us_stock_insider_darkpool(
    tickers: list[str] | None = None,
    datasets: list[str] | None = None,
    lookback_days: int = 14,
    finra_trading_days: int = 5,
    only_open_market_form4: bool = True,
    min_total_volume_finra: int = 500000,
    max_results: int = 50,
    max_total_charge_usd: float | None = None,
) -> list[dict[str, Any]]:
    """Fetch US equity alternative data: SEC EDGAR Form 4 insider trades, FINRA RegSHO Dark Pools, and SEC Odd-Lots."""
    payload: dict[str, Any] = {
        "tickers": tickers or [],
        "datasets": datasets or ["FINRA_DARK_POOL", "SEC_FORM_4", "SEC_ODD_LOT"],
        "lookbackDays": lookback_days,
        "finraTradingDays": finra_trading_days,
        "onlyOpenMarketForm4": only_open_market_form4,
        "minTotalVolumeFinra": min_total_volume_finra,
        "maxResults": max_results,
    }
    return await _call_apify_actor(
        "us-stock-insider-darkpool-altdata",
        payload,
        max_total_charge_usd=max_total_charge_usd,
    )


@mcp.tool()
async def audit_b2b_domain_email_techstack(
    targets: list[str],
    check_tech_stack_and_meta: bool = True,
    check_dns_and_email: bool = True,
    check_rdap_whois: bool = True,
    max_concurrency: int = 8,
    max_total_charge_usd: float | None = None,
) -> list[dict[str, Any]]:
    """Audit B2B domains, URLs, or emails for 45+ tech stack tools, DNS/MX/SPF/DMARC deliverability, and RDAP age."""
    payload: dict[str, Any] = {
        "targets": targets,
        "checkTechStackAndMeta": check_tech_stack_and_meta,
        "checkDnsAndEmail": check_dns_and_email,
        "checkRdapWhois": check_rdap_whois,
        "maxConcurrency": max_concurrency,
    }
    return await _call_apify_actor(
        "b2b-domain-techstack-dns-email-intel",
        payload,
        max_total_charge_usd=max_total_charge_usd,
    )


@mcp.tool()
async def search_clinical_trials_openfda(
    datasets: list[str] | None = None,
    condition_or_disease: str = "oncology",
    drug_or_intervention: str = "",
    sponsor: str = "",
    trial_statuses: list[str] | None = None,
    phases: list[str] | None = None,
    industry_sponsors_only: bool = False,
    country: str = "",
    max_results_per_dataset: int = 25,
    max_total_charge_usd: float | None = None,
) -> list[dict[str, Any]]:
    """Query ClinicalTrials.gov v2 studies (with PI contacts), openFDA Drugs@FDA approvals, and FDA drug recalls."""
    payload: dict[str, Any] = {
        "datasets": datasets or ["CLINICAL_TRIALS", "FDA_APPROVALS", "FDA_RECALLS"],
        "conditionOrDisease": condition_or_disease,
        "drugOrIntervention": drug_or_intervention,
        "sponsor": sponsor,
        "trialStatuses": trial_statuses or ["RECRUITING"],
        "phases": phases or [],
        "industrySponsorsOnly": industry_sponsors_only,
        "country": country,
        "maxResultsPerDataset": max_results_per_dataset,
    }
    return await _call_apify_actor(
        "clinical-trials-openfda-pharma-api",
        payload,
        max_total_charge_usd=max_total_charge_usd,
    )


@mcp.tool()
async def search_us_federal_contracts_grants(
    datasets: list[str] | None = None,
    keywords: list[str] | None = None,
    recipient_or_company: str = "",
    agency: str = "",
    state_code: str = "",
    naics_codes: list[str] | None = None,
    min_award_amount: float = 0.0,
    start_date: str = "2026-01-01",
    end_date: str = "2026-12-31",
    grant_statuses: list[str] | None = None,
    max_results_per_dataset: int = 25,
    max_total_charge_usd: float | None = None,
) -> list[dict[str, Any]]:
    """Query USASpending.gov v2 federal contracts/grants and live Grants.gov funding opportunities."""
    payload: dict[str, Any] = {
        "datasets": datasets
        or ["USASPENDING_CONTRACTS", "USASPENDING_GRANTS", "GRANTS_GOV_OPPORTUNITIES"],
        "keywords": keywords or ["cloud"],
        "recipientOrCompany": recipient_or_company,
        "agency": agency,
        "stateCode": state_code,
        "naicsCodes": naics_codes or [],
        "minAwardAmount": min_award_amount,
        "startDate": start_date,
        "endDate": end_date,
        "grantStatuses": grant_statuses or ["posted", "forecasted"],
        "maxResultsPerDataset": max_results_per_dataset,
    }
    return await _call_apify_actor(
        "us-federal-contracts-grants-api",
        payload,
        max_total_charge_usd=max_total_charge_usd,
    )


@mcp.tool()
async def screen_global_sanctions_kyc(
    queries: list[str],
    lists: list[str] | None = None,
    entity_type: str = "ALL",
    min_match_score: int = 82,
    max_matches_per_query: int = 5,
    enrich_with_gleif: bool = True,
    max_total_charge_usd: float | None = None,
) -> list[dict[str, Any]]:
    """Screen people and entities against official OFAC SDN/Consolidated, EU FSF, UN XML, and GLEIF LEI."""
    payload: dict[str, Any] = {
        "queries": queries,
        "lists": lists or ["OFAC_SDN", "OFAC_CONSOLIDATED", "EU_SANCTIONS", "UN_SANCTIONS"],
        "entityType": entity_type,
        "minMatchScore": min_match_score,
        "maxMatchesPerQuery": max_matches_per_query,
        "enrichWithGleif": enrich_with_gleif,
    }
    return await _call_apify_actor(
        "global-sanctions-kyc-screening-api",
        payload,
        max_total_charge_usd=max_total_charge_usd,
    )


def main() -> None:
    """Start the FastMCP stdio server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

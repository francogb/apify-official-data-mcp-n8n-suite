"""MCP Server exposing 7 browserless official-API Apify Actors with full TDQS schemas."""

from __future__ import annotations

import os
from typing import Annotated, Any, Literal

import httpx
from mcp.types import ToolAnnotations
from pydantic import Field

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:  # mcp 1.x fallback
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[assignment,no-redef]

APIFY_SYNC_URL = "https://api.apify.com/v2/acts/francogb~{slug}/run-sync-get-dataset-items"

READ_ONLY_ANNOTATIONS = ToolAnnotations(
    readOnlyHint=True,
    destructiveHint=False,
    idempotentHint=True,
    openWorldHint=True,
)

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


@mcp.tool(annotations=READ_ONLY_ANNOTATIONS)
async def search_eu_public_tenders(
    sources: Annotated[
        list[Literal["TED_EU", "TENDERNED_NL", "BOAMP_FR", "UK_CONTRACTS_FINDER"]] | None,
        Field(
            description="Official European/UK procurement portals to query concurrently. Defaults to all 4 portals.",
        ),
    ] = None,
    countries: Annotated[
        list[str] | None,
        Field(
            description="Optional uppercase ISO 3166-1 alpha-2 country codes (e.g. ['NL', 'FR', 'DE', 'ES', 'GB']). Leave None for all countries.",
        ),
    ] = None,
    keywords: Annotated[
        list[str] | None,
        Field(
            description="Optional case-insensitive keywords matched against tender title, description, and buyer name (e.g. ['cloud', 'cybersecurity']).",
        ),
    ] = None,
    cpv_codes: Annotated[
        list[str] | None,
        Field(
            description="Optional CPV procurement code prefixes (e.g. ['72', '48'] for IT & software).",
        ),
    ] = None,
    published_since_days: Annotated[
        int,
        Field(
            ge=1,
            le=365,
            description="Lookback window in calendar days from today (1-365).",
        ),
    ] = 14,
    only_active: Annotated[
        bool,
        Field(
            description="When true, excludes tenders whose submission deadline has already passed.",
        ),
    ] = True,
    min_estimated_value: Annotated[
        float,
        Field(
            ge=0.0,
            description="Minimum estimated contract value in the notice's local currency (0 for no minimum).",
        ),
    ] = 0.0,
    max_results_per_source: Annotated[
        int,
        Field(
            ge=1,
            le=2000,
            description="Maximum matching tender notices to return per selected portal (1-2000).",
        ),
    ] = 25,
    max_total_charge_usd: Annotated[
        float | None,
        Field(
            gt=0.0,
            description="Optional hard spending cap in USD for this Apify Pay-Per-Event run (e.g. 0.25).",
        ),
    ] = None,
) -> list[dict[str, Any]]:
    """Search live European and UK government procurement tenders across TED Europa, TenderNed, BOAMP, and UK Contracts Finder.

    When to use: Discovering active RFPs, buyer organizations, deadlines, CPV codes, and contract values in Europe or the UK.
    When NOT to use: Do NOT use for US federal contracts or grants (use search_us_federal_contracts_grants), or for validating private company VAT/LEI IDs (use verify_eu_company_vat_lei).
    Behavior: Read-only remote API lookup via Apify Pay-Per-Event ($0.005 start + $0.002/item Free, $0.0014 Gold+); requires APIFY_TOKEN and honors max_total_charge_usd.
    Returns: Normalized list of tender dicts with id, source, country, title, buyerName, publicationDate, deadlineDate, estimatedValue, currency, cpvCodes, and url.
    """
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


@mcp.tool(annotations=READ_ONLY_ANNOTATIONS)
async def verify_eu_company_vat_lei(
    vat_numbers: Annotated[
        list[str] | None,
        Field(
            description="EU VAT numbers including country prefix to validate in EC VIES (e.g. ['ESA15075062', 'NL803441529B01']). At least one of vat_numbers, lei_codes, or companies should be provided.",
        ),
    ] = None,
    lei_codes: Annotated[
        list[str] | None,
        Field(
            description="20-character ISO 17442 Legal Entity Identifiers to resolve via GLEIF (e.g. ['724500Y6DUVHQD6OXN27']).",
        ),
    ] = None,
    companies: Annotated[
        list[str] | None,
        Field(
            description="Company legal names or web domains to resolve via GLEIF LEI and optional website check (e.g. ['ASML Holding', 'bunq.com']).",
        ),
    ] = None,
    default_country: Annotated[
        str,
        Field(
            description="Optional uppercase ISO-2 country code (e.g. 'NL', 'ES', 'DE') to disambiguate company name searches.",
        ),
    ] = "",
    requester_vat_number: Annotated[
        str,
        Field(
            description="Optional requester EU VAT number passed to VIES to obtain an official consultationNumber audit identifier.",
        ),
    ] = "",
    enrich_website: Annotated[
        bool,
        Field(
            description="When true and a domain/URL is provided in companies, fetches homepage metadata, public emails, social links, and auto-checks on-page VAT numbers.",
        ),
    ] = True,
    include_funds: Annotated[
        bool,
        Field(
            description="When true, includes investment funds and ETFs in GLEIF legal-name lookups.",
        ),
    ] = False,
    max_total_charge_usd: Annotated[
        float | None,
        Field(
            gt=0.0,
            description="Optional hard spending cap in USD for this Apify Pay-Per-Event run (e.g. 0.50).",
        ),
    ] = None,
) -> list[dict[str, Any]]:
    """Validate EU VAT numbers via European Commission VIES and resolve legal entities via GLEIF LEI.

    When to use: European KYB verification, VAT invoice validation, national registry lookup (KvK, BORME, Companies House), and legal entity resolution.
    When NOT to use: Do NOT use for AML/OFAC/UN sanctions screening (use screen_global_sanctions_kyc) or DNS/DMARC/tech-stack email deliverability audits (use audit_b2b_domain_email_techstack).
    Behavior: Read-only remote API lookup via Apify Pay-Per-Event ($0.005 start + $0.004/item Free, $0.0025 Gold+); requires APIFY_TOKEN and honors max_total_charge_usd.
    Returns: Normalized list of entity verification dicts with status, vatValid, viesRequestIdentifier, lei, legalName, registrationNumber, country, and checkedAt.
    """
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


@mcp.tool(annotations=READ_ONLY_ANNOTATIONS)
async def scan_us_stock_insider_darkpool(
    tickers: Annotated[
        list[str] | None,
        Field(
            description="Uppercase US equity ticker symbols (e.g. ['AAPL', 'NVDA', 'MSFT']). Leave empty or None for a market-wide Dark Pool anomaly and Odd-Lot tender scan.",
        ),
    ] = None,
    datasets: Annotated[
        list[Literal["FINRA_DARK_POOL", "SEC_FORM_4", "SEC_ODD_LOT"]] | None,
        Field(
            description="Regulatory US equity feeds to query. Defaults to all 3 feeds.",
        ),
    ] = None,
    lookback_days: Annotated[
        int,
        Field(
            ge=1,
            le=90,
            description="Lookback window in calendar days for SEC EDGAR Form 4 and Odd-Lot filings (1-90).",
        ),
    ] = 14,
    finra_trading_days: Annotated[
        int,
        Field(
            ge=1,
            le=15,
            description="Number of recent FINRA RegSHO trading days used to compute Dark Pool short-volume averages (1-15).",
        ),
    ] = 5,
    only_open_market_form4: Annotated[
        bool,
        Field(
            description="When true, keeps only open-market Form 4 buys ('P') and sales ('S'), filtering out routine option grants/awards.",
        ),
    ] = True,
    min_total_volume_finra: Annotated[
        int,
        Field(
            ge=0,
            description="Minimum daily share volume required during market-wide FINRA scans (ignored when explicit tickers are passed).",
        ),
    ] = 500000,
    max_results: Annotated[
        int,
        Field(
            ge=1,
            le=2000,
            description="Maximum total signal records returned across selected feeds (1-2000).",
        ),
    ] = 50,
    max_total_charge_usd: Annotated[
        float | None,
        Field(
            gt=0.0,
            description="Optional hard spending cap in USD for this Apify Pay-Per-Event run (e.g. 0.50).",
        ),
    ] = None,
) -> list[dict[str, Any]]:
    """Fetch US equity alternative data from official SEC EDGAR Form 4 XML, SEC Odd-Lot tenders, and FINRA RegSHO Dark Pools.

    When to use: Inspecting insider buying/selling, daily off-exchange short-volume ratios, or active <100-share Odd-Lot tender arbitrage filings on US stocks.
    When NOT to use: Do NOT use for clinical trials or FDA drug approvals (use search_clinical_trials_openfda) or corporate sanctions screening (use screen_global_sanctions_kyc).
    Behavior: Read-only regulatory feed lookup via Apify Pay-Per-Event ($0.005 start + $0.004/item Free, $0.0025 Gold+); never places trades; honors max_total_charge_usd.
    Returns: List of signal dicts with recordType, symbol, date, signal, shortVolumeRatio, transactionCode, shares, pricePerShare, totalValueUsd, and url.
    """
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


@mcp.tool(annotations=READ_ONLY_ANNOTATIONS)
async def audit_b2b_domain_email_techstack(
    targets: Annotated[
        list[str],
        Field(
            min_length=1,
            description="Non-empty list of company domains, full URLs, or corporate email addresses (e.g. ['bunq.com', 'stripe.com', 'info@asml.com']).",
        ),
    ],
    check_tech_stack_and_meta: Annotated[
        bool,
        Field(
            description="When true, fetches homepage HTML/headers to detect 45+ technologies, security headers, social links, and public emails.",
        ),
    ] = True,
    check_dns_and_email: Annotated[
        bool,
        Field(
            description="When true, queries MX, SPF, and DMARC via DNS-over-HTTPS to identify email provider, deliverability, and emailSecurityScore (0-100).",
        ),
    ] = True,
    check_rdap_whois: Annotated[
        bool,
        Field(
            description="When true, queries rdap.org for domain creation date, expiration date, domainAgeDays, and registrar.",
        ),
    ] = True,
    max_concurrency: Annotated[
        int,
        Field(
            ge=1,
            le=20,
            description="Maximum concurrent targets audited in parallel (1-20).",
        ),
    ] = 8,
    max_total_charge_usd: Annotated[
        float | None,
        Field(
            gt=0.0,
            description="Optional hard spending cap in USD for this Apify Pay-Per-Event run (e.g. 0.25).",
        ),
    ] = None,
) -> list[dict[str, Any]]:
    """Audit B2B domains, URLs, and emails for web tech stack, DNS/MX/SPF/DMARC security, and RDAP domain age.

    When to use: Qualifying outbound B2B leads, checking email deliverability, detecting SaaS/cloud stacks (Cloudflare, Stripe, HubSpot, Next.js), or checking domain age.
    When NOT to use: Do NOT use for European VAT/LEI corporate registry verification (use verify_eu_company_vat_lei) or OFAC/EU sanctions screening (use screen_global_sanctions_kyc).
    Behavior: Read-only HTTP/DoH/RDAP inspection via Apify Pay-Per-Event ($0.005 start + $0.003/item Free, $0.0015 Gold+); sends no emails; honors max_total_charge_usd.
    Returns: List of domain/email audit dicts with techStack, emailProvider, emailDeliverability, hasValidMx, dmarcPolicy, emailSecurityScore, domainAgeDays, and publicEmails.
    """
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


@mcp.tool(annotations=READ_ONLY_ANNOTATIONS)
async def search_clinical_trials_openfda(
    datasets: Annotated[
        list[Literal["CLINICAL_TRIALS", "FDA_APPROVALS", "FDA_RECALLS"]] | None,
        Field(
            description="Official US biomedical feeds to query concurrently. Defaults to all 3 feeds.",
        ),
    ] = None,
    condition_or_disease: Annotated[
        str,
        Field(
            description="Medical condition or therapeutic area keyword (e.g. 'oncology', 'obesity', 'alzheimer'). Leave empty to omit condition filtering.",
        ),
    ] = "oncology",
    drug_or_intervention: Annotated[
        str,
        Field(
            description="Brand name, active ingredient, or molecule keyword (e.g. 'semaglutide', 'pembrolizumab').",
        ),
    ] = "",
    sponsor: Annotated[
        str,
        Field(
            description="Pharma sponsor, NDA applicant, or recalling firm name (e.g. 'Pfizer', 'Eli Lilly').",
        ),
    ] = "",
    trial_statuses: Annotated[
        list[
            Literal[
                "RECRUITING",
                "NOT_YET_RECRUITING",
                "ACTIVE_NOT_RECRUITING",
                "COMPLETED",
                "ENROLLING_BY_INVITATION",
                "SUSPENDED",
                "TERMINATED",
                "WITHDRAWN",
            ]
        ]
        | None,
        Field(
            description="ClinicalTrials.gov recruitment statuses to include. Defaults to ['RECRUITING'].",
        ),
    ] = None,
    phases: Annotated[
        list[Literal["EARLY_PHASE1", "PHASE1", "PHASE2", "PHASE3", "PHASE4", "NA"]] | None,
        Field(
            description="Optional clinical trial phases filter (e.g. ['PHASE3']). Leave None or empty for all phases.",
        ),
    ] = None,
    industry_sponsors_only: Annotated[
        bool,
        Field(
            description="When true, keeps only commercial INDUSTRY-sponsored ClinicalTrials.gov studies (excludes academic/NIH trials).",
        ),
    ] = False,
    country: Annotated[
        str,
        Field(
            description="Optional country name filter applied to trial locations and FDA recall records (e.g. 'United States', 'Germany').",
        ),
    ] = "",
    max_results_per_dataset: Annotated[
        int,
        Field(
            ge=1,
            le=500,
            description="Maximum records fetched per selected dataset before round-robin merge (1-500).",
        ),
    ] = 25,
    max_total_charge_usd: Annotated[
        float | None,
        Field(
            gt=0.0,
            description="Optional hard spending cap in USD for this Apify Pay-Per-Event run (e.g. 0.50).",
        ),
    ] = None,
) -> list[dict[str, Any]]:
    """Query live ClinicalTrials.gov v2 studies (with PI contacts), openFDA Drugs@FDA approvals, and FDA drug recalls.

    When to use: Biotech catalyst tracking, Phase 2/3 commercial trial searches, extracting study PI contact emails, or checking FDA drug approvals and recalls.
    When NOT to use: Do NOT use for US stock insider/dark pool data (use scan_us_stock_insider_darkpool) or US federal procurement grants (use search_us_federal_contracts_grants).
    Behavior: Read-only official API lookup via Apify Pay-Per-Event ($0.005 start + $0.004/item Free, $0.0025 Gold+); honors max_total_charge_usd.
    Returns: Unified 23-field dicts with dataset, recordId, title, sponsor, sponsorClass, status, phases, enrollmentCount, contactNames, contactEmails, and url.
    """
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


@mcp.tool(annotations=READ_ONLY_ANNOTATIONS)
async def search_us_federal_contracts_grants(
    datasets: Annotated[
        list[Literal["USASPENDING_CONTRACTS", "USASPENDING_GRANTS", "GRANTS_GOV_OPPORTUNITIES"]] | None,
        Field(
            description="Official US federal contracting and grant feeds to query concurrently. Defaults to all 3 feeds.",
        ),
    ] = None,
    keywords: Annotated[
        list[str] | None,
        Field(
            description="Search keywords matched against federal award descriptions and grant opportunities (e.g. ['cloud', 'cybersecurity']).",
        ),
    ] = None,
    recipient_or_company: Annotated[
        str,
        Field(
            description="Optional prime contractor or grant recipient name filter on USASpending.gov (e.g. 'Lockheed Martin').",
        ),
    ] = "",
    agency: Annotated[
        str,
        Field(
            description="Optional awarding federal agency filter (e.g. 'Department of Defense', 'NASA', 'HHS').",
        ),
    ] = "",
    state_code: Annotated[
        str,
        Field(
            description="Optional 2-letter US state code for place of performance on USASpending.gov (e.g. 'VA', 'CA', 'TX').",
        ),
    ] = "",
    naics_codes: Annotated[
        list[str] | None,
        Field(
            description="Optional NAICS industry codes applied to USASpending contracts (e.g. ['541511', '541512']).",
        ),
    ] = None,
    min_award_amount: Annotated[
        float,
        Field(
            ge=0.0,
            description="Minimum obligated/award amount in USD for USASpending records (0 for no minimum).",
        ),
    ] = 0.0,
    start_date: Annotated[
        str,
        Field(
            description="Award period start date in YYYY-MM-DD ISO format (e.g. '2026-01-01').",
        ),
    ] = "2026-01-01",
    end_date: Annotated[
        str,
        Field(
            description="Award period end date in YYYY-MM-DD ISO format (e.g. '2026-12-31').",
        ),
    ] = "2026-12-31",
    grant_statuses: Annotated[
        list[Literal["posted", "forecasted", "closed", "archived"]] | None,
        Field(
            description="Grants.gov opportunity statuses to include. Defaults to ['posted', 'forecasted'].",
        ),
    ] = None,
    max_results_per_dataset: Annotated[
        int,
        Field(
            ge=1,
            le=500,
            description="Maximum records returned per selected dataset before round-robin merge (1-500).",
        ),
    ] = 25,
    max_total_charge_usd: Annotated[
        float | None,
        Field(
            gt=0.0,
            description="Optional hard spending cap in USD for this Apify Pay-Per-Event run (e.g. 0.30).",
        ),
    ] = None,
) -> list[dict[str, Any]]:
    """Query awarded US federal contracts/grants from USASpending.gov v2 and open RFPs from Grants.gov.

    When to use: GovCon market research, tracking US federal contract awards by NAICS/agency/amount, or finding open Grants.gov funding opportunities.
    When NOT to use: Do NOT use for European or UK government tenders (use search_eu_public_tenders) or clinical trials (use search_clinical_trials_openfda).
    Behavior: Read-only remote API lookup via Apify Pay-Per-Event ($0.005 start + $0.003/item Free, $0.0015 Gold+); honors max_total_charge_usd.
    Returns: Normalized 18-field dicts with dataset, recordId, title, recipientOrApplicant, awardingAgency, awardAmountUsd, status, startDate, closeDate, stateCode, and url.
    """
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


@mcp.tool(annotations=READ_ONLY_ANNOTATIONS)
async def screen_global_sanctions_kyc(
    queries: Annotated[
        list[str],
        Field(
            min_length=1,
            description="Non-empty list of individual or corporate entity names to screen (e.g. ['Sberbank', 'Aerocaribbean Airlines', 'ASML Holding']).",
        ),
    ],
    lists: Annotated[
        list[Literal["OFAC_SDN", "OFAC_CONSOLIDATED", "EU_SANCTIONS", "UN_SANCTIONS"]] | None,
        Field(
            description="Official government/intergovernmental sanctions lists to screen against. Defaults to all 4 lists.",
        ),
    ] = None,
    entity_type: Annotated[
        Literal["ALL", "INDIVIDUAL", "ENTITY"],
        Field(
            description="Restrict sanctions matching by subject type: 'ALL', 'INDIVIDUAL', or 'ENTITY'.",
        ),
    ] = "ALL",
    min_match_score: Annotated[
        int,
        Field(
            ge=50,
            le=100,
            description="Minimum fuzzy similarity score (50-100) required to flag a potential or confirmed sanctions match.",
        ),
    ] = 82,
    max_matches_per_query: Annotated[
        int,
        Field(
            ge=1,
            le=25,
            description="Maximum candidate match objects returned inside the matches array per screened query (1-25).",
        ),
    ] = 5,
    enrich_with_gleif: Annotated[
        bool,
        Field(
            description="When true, looks up each query in the official GLEIF LEI registry for active corporate status and jurisdiction.",
        ),
    ] = True,
    max_total_charge_usd: Annotated[
        float | None,
        Field(
            gt=0.0,
            description="Optional hard spending cap in USD for this Apify Pay-Per-Event run (e.g. 0.50).",
        ),
    ] = None,
) -> list[dict[str, Any]]:
    """Screen people and companies against official US OFAC SDN/Consolidated, EU Financial Sanctions, UN Security Council XML, and GLEIF LEI.

    When to use: AML/KYC onboarding compliance pre-screening, sanctions watchlists checks, and simultaneous GLEIF LEI legal entity lookup.
    When NOT to use: Do NOT use for EU VAT tax number validation (use verify_eu_company_vat_lei) or B2B domain email/DMARC checks (use audit_b2b_domain_email_techstack).
    Behavior: Read-only government feed screening via Apify Pay-Per-Event ($0.005 start + $0.004/entity Free, $0.0025 Gold+); informational pre-screening only, not legal advice.
    Returns: Normalized 19-field screening dicts with query, screeningStatus ('MATCH_FOUND'|'POTENTIAL_MATCH'|'CLEAR'), riskLevel, highestScore, matchedLists, topMatch*, and gleifLei.
    """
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
    """Start the MCP stdio server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

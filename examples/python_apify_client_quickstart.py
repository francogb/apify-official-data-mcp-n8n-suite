"""Quickstart script to run any of the 7 francogb Official-API Apify Actors."""

from __future__ import annotations

import argparse
import os
from typing import Any

from apify_client import ApifyClient

ACTOR_JOBS: dict[str, tuple[str, dict[str, Any]]] = {
    "tenders": (
        "francogb/eu-public-tenders-aggregator",
        {
            "sources": ["TED_EU", "TENDERNED_NL", "BOAMP_FR", "UK_CONTRACTS_FINDER"],
            "countries": ["NL", "FR"],
            "keywords": ["cloud", "cybersecurity"],
            "publishedSinceDays": 14,
            "onlyActive": True,
            "maxResultsPerSource": 5,
        },
    ),
    "kyb": (
        "francogb/eu-company-vat-lei-verifier",
        {
            "vatNumbers": ["ESA15075062"],
            "companies": ["ASML Holding", "bunq.com"],
            "defaultCountry": "NL",
            "enrichWebsite": True,
        },
    ),
    "stocks": (
        "francogb/us-stock-insider-darkpool-altdata",
        {
            "tickers": ["AAPL", "NVDA"],
            "datasets": ["FINRA_DARK_POOL", "SEC_FORM_4", "SEC_ODD_LOT"],
            "lookbackDays": 14,
            "finraTradingDays": 5,
        },
    ),
    "domains": (
        "francogb/b2b-domain-techstack-dns-email-intel",
        {
            "targets": ["bunq.com", "stripe.com", "info@asml.com"],
            "checkTechStackAndMeta": True,
            "checkDnsAndEmail": True,
            "checkRdapWhois": True,
            "maxConcurrency": 8,
        },
    ),
    "pharma": (
        "francogb/clinical-trials-openfda-pharma-api",
        {
            "datasets": ["CLINICAL_TRIALS", "FDA_APPROVALS", "FDA_RECALLS"],
            "conditionOrDisease": "oncology",
            "trialStatuses": ["RECRUITING"],
            "phases": ["PHASE3"],
            "industrySponsorsOnly": True,
            "maxResultsPerDataset": 5,
        },
    ),
    "federal": (
        "francogb/us-federal-contracts-grants-api",
        {
            "datasets": ["USASPENDING_CONTRACTS", "USASPENDING_GRANTS", "GRANTS_GOV_OPPORTUNITIES"],
            "keywords": ["cloud"],
            "minAwardAmount": 100000,
            "maxResultsPerDataset": 5,
        },
    ),
    "sanctions": (
        "francogb/global-sanctions-kyc-screening-api",
        {
            "queries": ["Sberbank", "Aerocaribbean Airlines", "ASML Holding"],
            "lists": ["OFAC_SDN", "OFAC_CONSOLIDATED", "EU_SANCTIONS", "UN_SANCTIONS"],
            "entityType": "ALL",
            "minMatchScore": 82,
            "enrichWithGleif": True,
        },
    ),
}


def run_actor(client: ApifyClient, key: str) -> None:
    actor_id, run_input = ACTOR_JOBS[key]
    print(f"Running {actor_id}...")
    run = client.actor(actor_id).call(run_input=run_input)
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"  -> status={run.get('status')} | items={len(items)}")
    for item in items[:2]:
        print("  sample:", {k: item.get(k) for k in list(item.keys())[:5]})


def main() -> None:
    parser = argparse.ArgumentParser(description="Run francogb official-API Apify Actors.")
    parser.add_argument(
        "--actor",
        choices=[*ACTOR_JOBS.keys(), "all"],
        default="tenders",
        help="Which Actor preset to execute.",
    )
    args = parser.parse_args()

    token = os.environ["APIFY_TOKEN"]
    client = ApifyClient(token)

    targets = list(ACTOR_JOBS.keys()) if args.actor == "all" else [args.actor]
    for key in targets:
        run_actor(client, key)


if __name__ == "__main__":
    main()

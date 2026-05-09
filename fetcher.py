import os
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import httpx

from db import init_db, get_article, upsert_article
IDCONV_URL = "https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
NCBI_API_KEY = os.getenv("NCBI_API_KEY")


def fetch_and_store(pmid: str, db_path: str, overwrite: bool = False) -> dict:
    init_db(db_path)
    if not overwrite:
        cached = get_article(pmid, db_path)
        if cached is not None:
            print(f"[{pmid}] Using cached record (pass --overwrite to re-download).")
            return cached

    print(f"[{pmid}] Resolving PMCID via NCBI...")
    pmcid = _resolve_pmcid(pmid)
    now = datetime.now(timezone.utc).isoformat()

    if pmcid is None:
        print(f"[{pmid}] Not available on PMC — storing as unavailable.")
        upsert_article(pmid, db_path, pmc_available=0, fetched_at=now)
    else:
        print(f"[{pmid}] Found {pmcid}. Fetching full text...")
        if not NCBI_API_KEY:
            time.sleep(0.4)
        xml_str = _fetch_full_text_xml(pmcid)
        print(f"[{pmid}] Parsing article text...")
        full_text = _extract_text_from_xml(xml_str)
        title = _extract_title(xml_str)
        upsert_article(
            pmid, db_path,
            pmcid=pmcid,
            pmc_available=1,
            full_text=full_text,
            title=title,
            fetched_at=now,
        )
        print(f"[{pmid}] Stored: {title or '(no title)'}")

    return get_article(pmid, db_path)


def _resolve_pmcid(pmid: str) -> str | None:
    params = {"ids": pmid, "format": "json"}
    if NCBI_API_KEY:
        params["api_key"] = NCBI_API_KEY
    resp = httpx.get(IDCONV_URL, params=params, timeout=15)
    resp.raise_for_status()
    records = resp.json().get("records", [])
    if not records:
        return None
    record = records[0]
    return record.get("pmcid")


def _fetch_full_text_xml(pmcid: str) -> str:
    params = {"db": "pmc", "id": pmcid, "rettype": "full", "retmode": "xml"}
    if NCBI_API_KEY:
        params["api_key"] = NCBI_API_KEY
    resp = httpx.get(EFETCH_URL, params=params, timeout=30)
    resp.raise_for_status()
    return resp.text


def _extract_text_from_xml(xml_str: str) -> str:
    root = ET.fromstring(xml_str)
    chunks = []
    for elem in root.iter():
        local = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
        if local in ("body", "back"):
            text = " ".join(" ".join(elem.itertext()).split())
            if text:
                chunks.append(text)
    return "\n\n".join(chunks)


def _extract_title(xml_str: str) -> str | None:
    root = ET.fromstring(xml_str)
    for elem in root.iter():
        local = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
        if local == "article-title":
            return " ".join(elem.itertext()).strip() or None
    return None

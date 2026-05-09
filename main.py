import argparse
import sys

from config import DB_PATH
from db import init_db, get_article, list_articles
from fetcher import fetch_and_store
from extractor import extract_grants


def cmd_fetch(args):
    article = fetch_and_store(args.pmid, args.db, overwrite=args.overwrite)
    print(f"PMID:          {article['pmid']}")
    print(f"PMCID:         {article['pmcid'] or 'N/A'}")
    print(f"PMC available: {bool(article['pmc_available'])}")
    print(f"Title:         {article['title'] or 'N/A'}")
    print(f"Fetched at:    {article['fetched_at']}")


def cmd_extract(args):
    init_db(args.db)
    article = get_article(args.pmid, args.db)
    if article is None:
        print(f"PMID {args.pmid} not in database. Run 'fetch' first.", file=sys.stderr)
        sys.exit(1)
    if not article["full_text"]:
        print(f"No full text available for PMID {args.pmid}.", file=sys.stderr)
        sys.exit(1)
    grants = extract_grants(article["full_text"])
    if grants:
        for g in grants:
            print(g)
    else:
        print("No grant numbers found.")


def cmd_list(args):
    init_db(args.db)
    articles = list_articles(args.db)
    if not articles:
        print("No articles stored.")
        return
    for a in articles:
        status = "PMC" if a["pmc_available"] else "no PMC"
        title = (a["title"] or "(no title)")[:60]
        print(f"{a['pmid']:12}  {status:6}  {title}")


def cmd_fetch_and_extract(args):
    article = fetch_and_store(args.pmid, args.db, overwrite=args.overwrite)
    if not article["full_text"]:
        print(f"No full text available for PMID {args.pmid}.", file=sys.stderr)
        sys.exit(1)
    grants = extract_grants(article["full_text"])
    if grants:
        for g in grants:
            print(g)
    else:
        print("No grant numbers found.")


def main():
    parser = argparse.ArgumentParser(description="Extract grant numbers from PubMed articles.")
    parser.add_argument("--db", default=DB_PATH, help="Path to SQLite database (default: articles.db)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("fetch", help="Fetch an article from PMC and store it")
    p.add_argument("pmid", help="PubMed ID")
    p.add_argument("--overwrite", action="store_true", help="Re-download even if already cached")
    p.set_defaults(func=cmd_fetch)

    p = sub.add_parser("extract", help="Extract grant numbers from a stored article")
    p.add_argument("pmid", help="PubMed ID")
    p.set_defaults(func=cmd_extract)

    sub.add_parser("list", help="List all stored articles").set_defaults(func=cmd_list)

    p = sub.add_parser("fetch-and-extract", help="Fetch an article then extract grant numbers")
    p.add_argument("pmid", help="PubMed ID")
    p.add_argument("--overwrite", action="store_true", help="Re-download even if already cached")
    p.set_defaults(func=cmd_fetch_and_extract)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

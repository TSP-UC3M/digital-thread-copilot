"""Check that every DOI and URL of the state of the art resolves (plan step A3).

Run by hand before a release of the state of the art; it is not a required check.

DOIs are checked through the Crossref REST API (https://api.crossref.org/works/<doi>),
not through doi.org, which refuses automated requests (see lychee.toml). A DOI
that Crossref does not know (HTTP 404) is reported as a failure: check it by hand
on the publisher page, since a few registration agencies other than Crossref exist.
URLs are checked with an HTTP GET; arXiv identifiers are checked as URLs.

Inputs
  docs/references.bib            fields doi and url
  docs/01-state-of-the-art/index.md    links https://doi.org/... and other https:// links

Usage (PowerShell, from the root of the repository):
  python scripts/check_references.py
  python scripts/check_references.py --mailto name@example.org

Identifiers that refuse automated requests and were opened by a member are listed in
CHECKED_BY_HAND with the date of the check; they are reported as "manual", not as failures.

Pass criterion: 0 unexplained failure. Exit code: 0 if so, 1 otherwise.
The report is printed and also written, with its date, to references/reference-check-<date>.txt.
"""

import argparse
import datetime
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
BIB = ROOT / "docs" / "references.bib"
PAGE = ROOT / "docs" / "01-state-of-the-art" / "index.md"

DOI_IN_BIB = re.compile(r"^\s*doi\s*=\s*\{([^}]+)\}", re.MULTILINE)
URL_IN_BIB = re.compile(r"^\s*url\s*=\s*\{([^}]+)\}", re.MULTILINE)
DOI_LINK = re.compile(r"https://doi\.org/(10\.[^\s)\]>|]+)")
URL_LINK = re.compile(r"\((https?://[^\s)]+)\)")

# Hosts that refuse automated requests: listed, not checked (same list as lychee.toml).
SKIPPED_HOSTS = ("ieeexplore.ieee.org", "www.scopus.com")

# Identifiers opened by a member on the publisher page, with the date of the check.
CHECKED_BY_HAND = {
    "https://docs.oasis-open-projects.org/oslc-op/core/v3.0/os/oslc-core.html": "2026-11-29",
    "https://docs.oasis-open-projects.org/oslc-op/rm/v2.1/os/requirements-management-spec.html": "2026-11-29",
    "https://docs.oasis-open-projects.org/oslc-op/qm/v2.1/os/quality-management-spec.html": "2026-11-29",
    "https://open-services.net/files/2023/Tutorial_-_Digital_Threads_with_OSLC.pdf": "2026-11-29",
}


def collect() -> tuple[set[str], set[str]]:
    """Return the DOIs and the URLs found in the bibliography and in the page."""
    bib = BIB.read_text(encoding="utf-8")
    page = PAGE.read_text(encoding="utf-8")
    dois = {d.strip().rstrip(".") for d in DOI_IN_BIB.findall(bib)}
    dois |= {d.rstrip(".") for d in DOI_LINK.findall(page)}
    urls = {u.strip() for u in URL_IN_BIB.findall(bib)}
    urls |= {u for u in URL_LINK.findall(page) if not u.startswith("https://doi.org/")}
    return dois, urls


def fetch(url: str, user_agent: str) -> int:
    """Return the HTTP status of a GET request, or 0 on a network error."""
    request = urllib.request.Request(url, headers={"User-Agent": user_agent})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except (urllib.error.URLError, TimeoutError):
        return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mailto", default="", help="contact address sent to Crossref (polite pool)")
    args = parser.parse_args()
    agent = "digital-thread-copilot reference check"
    if args.mailto:
        agent += f" (mailto:{args.mailto})"

    today = datetime.date.today().isoformat()
    lines = [f"Reference check of {today}"]
    dois, urls = collect()
    failures = []
    for doi in sorted(dois):
        status = fetch("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"), agent)
        if status == 200:
            lines.append(f"ok     {status:>3} doi {doi}")
        elif "https://doi.org/" + doi in CHECKED_BY_HAND:
            lines.append(f"manual     doi {doi} (checked by hand on {CHECKED_BY_HAND['https://doi.org/' + doi]})")
        else:
            lines.append(f"FAIL   {status:>3} doi {doi}")
            failures.append(doi)
        time.sleep(0.2)
    for url in sorted(urls):
        if url in CHECKED_BY_HAND:
            lines.append(f"manual     url {url} (checked by hand on {CHECKED_BY_HAND[url]})")
            continue
        if urllib.parse.urlparse(url).hostname in SKIPPED_HOSTS:
            lines.append(f"skip       url {url} (refuses automated requests, check by hand)")
            continue
        status = fetch(url, agent)
        ok = 200 <= status < 400 or status == 429
        lines.append(f"{'ok    ' if ok else 'FAIL  '} {status:>3} url {url}")
        if not ok:
            failures.append(url)
    lines.append(f"\n{len(dois)} DOIs, {len(urls)} URLs, {len(failures)} unexplained failure(s)")
    report = "\n".join(lines)
    print(report)
    out = ROOT / "references" / f"reference-check-{today}.txt"
    out.write_text(report + "\n", encoding="utf-8")
    print(f"Report written to {out.relative_to(ROOT)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

# Project standards

What this project promises on quality, security and performance, and how each promise is checked. Approved by Ferdinand Lacroix on 2026-12-22. A target is never lower than the starting value; a change that makes a value worse is not merged.

Starting values: commit `e375c1b`, measured on 2026-12-22 in a Linux container with 4 cores and Python 3.12, except P1, read on GitHub.

## Quality

| ID | Standard | How it is checked | Start | Target |
| --- | --- | --- | --- | --- |
| Q1 | Every test passes, including the web chat in a real browser | `python scripts/dev.py check`, with Chromium installed (`python -m playwright install chromium`) | 1,485 of 1,485 | 100 %, no test removed or weakened |
| Q2 | The unit tests cover the code | `python scripts/dev.py unit`, last lines | 93 % | At least 93 % |
| Q3 | The menu of the site is simple | Count in `nav` of `mkdocs.yml` | 11 top entries, 4 levels | At most 7 top entries and 3 levels; the essentials in 2 clicks |
| Q4 | The site can be read by everyone and on a phone | axe-core, rules `wcag2a` and `wcag2aa`, on 10 pages in 3 views (phone 390 px, desktop, desktop dark); tables wider than the phone | 3 rules violated, 32 wide tables | 0 violation; no wide table on the home, summary and architecture pages |
| Q5 | Old links keep working | List of the `.html` files of the built site, before and after | 247 addresses | All of them |

## Security

| ID | Standard | How it is checked | Start | Target |
| --- | --- | --- | --- | --- |
| S1 | No secret in the code or its history | gitleaks, job `secrets` | 0 | 0 |
| S2 | No known vulnerability in the dependencies | pip-audit, job `dependencies`, on each pull request and every Monday | 0 | 0 |
| S3 | The chat answers only on the computer that runs it | `tests/unit/test_ui_clean_room.py` and the default of `dtc serve` | Not checked | Local address only |
| S4 | Nothing is written without a confirmation | Tests of the requirements FR-GRD-02 and FR-GRD-04 | All pass | All pass |
| S5 | GitHub actions are pinned to an exact version | Every `uses:` of `.github/workflows/` names a full commit | 0 of 25 | All |

## Performance

| ID | Standard | How it is checked | Start | Target |
| --- | --- | --- | --- | --- |
| P1 | Short wait for the checks of a pull request | Longest workflow run of each pull request, median of the last ones | 10 min 36 s | At most 8 min |
| P2 | Fast unit tests | Duration of `python scripts/dev.py unit` | 5 min 27 s | At most 2 min |
| P3 | Fast start of the chat | From `dtc serve` to the first answer of the page, median of 3 | 2.1 s | Not slower, within the usual spread |
| P4 | Light search index | `gzip -c site/search/search_index.json`, size | 427,748 bytes | Not heavier |

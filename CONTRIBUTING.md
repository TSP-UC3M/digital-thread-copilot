# Contributing

## Development setup (Windows, PowerShell)

Each member works in a virtual environment local to the repository (`.venv/`, ignored by Git).

1. Create it once, from the repository folder:

    ```powershell
    python -m venv .venv
    ```

2. Activate it at the start of each PowerShell session:

    ```powershell
    .\.venv\Scripts\Activate.ps1
    ```

    If PowerShell refuses to run the script, allow local scripts once for your user:
    `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

3. Install the pinned tools:

    ```powershell
    python -m pip install --upgrade pip
    python -m pip install -r requirements-docs.txt
    ```

4. Install the development tools and run every check with one command:

    ```powershell
    python scripts/dev.py all
    ```

    Before each push, run the local checks of rule R5: `.\scripts\check.ps1`.

5. Check the documentation before pushing:

    ```powershell
    python -m mkdocs build --strict
    python scripts/check_translations.py
    python -m mkdocs serve
    ```

    The preview is at http://127.0.0.1:8000/digital-thread-copilot/.

    The commands call `python -m mkdocs` rather than `mkdocs`, because a Windows application control policy can block `mkdocs.exe`.

Leave the environment with `deactivate`.

## Workflow

One task, one issue, one branch, one pull request.

1. Create an issue linked to a milestone (OE1 to OE5).
2. Start every working session by reading the state of the repository:

    ```powershell
    git fetch origin
    git status
    gh pr status
    ```

    If the current branch has a merged or closed pull request, clean up first:

    ```powershell
    git switch main
    git pull
    git branch -D <branch>
    git fetch --prune
    ```

3. Create a branch from an up-to-date `main`: `<type>/<short-description>`, for example `feat/graph-ingestion` or `docs/state-of-the-art`.
4. Commit with Conventional Commits messages (see below) and push the branch. Never commit on a branch whose pull request is merged: the push would recreate the branch and conflict with the squash commit on `main`.
5. Leave no uncommitted change outside the current pull request: either it gets its own commit, or it stays out of the repository until the current pull request is merged.
6. Before opening a pull request, check that none exists for the branch:

    ```powershell
    gh pr list
    ```

7. Open a pull request to `main`. Its title must also follow Conventional Commits: it becomes the header of the commit when the pull request is squash-merged (default message "Pull request title and commit details").
8. Before the merge, check that the title of the pull request describes what it actually contains, in particular after a rebase or a change of content. Correct it if needed:

    ```powershell
    gh pr edit <number> --title "<type>(<scope>): <description>"
    ```

9. Merge only when the seven required checks pass (`commitlint`, `build`, `lint`, `unit (ubuntu-latest)`, `unit (windows-latest)`, `functional`, `Verification matrix (VCRM)`, as in `.github/rulesets/protect-main.json`). Since 2026-12-16 the project has a single maintainer and no approval is required. This holds for every member, including organization admins, whom the ruleset allows to bypass these rules on pull requests.
10. A review is welcome but optional. When there is one, it states what the reviewer checked: files read, checks run or seen, what was compared (adopted at the retrospective of sprint 1, 2026-11-22; approval no longer required since 2026-12-16).

`main` is protected: no direct push, no force push. Its history is never rewritten: a wrong commit title on `main` is recorded, not amended.

## Version 2 content

Since 2026-12-16 (decision V2-TEAL), what is added to the site after `v1.0.0` is shown in teal, so that the delivered content stays recognisable:

- a new page starts with the front matter `status: v2`: the menu marks it, and its titles, its table of contents and the header bar are teal (`scripts/v2_pages_hook.py`); a section of the menu is teal only when all its pages are version 2 pages (`docs/javascripts/v2-nav.js`);
- a heading added to an older page ends with `{ .v2 }` on the same line (`## Title { .v2 }`);
- a paragraph or a list item added to an older page is followed by `{ .v2 }` alone on the next line, right after its last line (indented like the text of the item for a list item); written at the end of a text line, `{ .v2 }` is not read by `attr_list` and shows as literal text;
- text added inside a table cell is written `<span class="v2">...</span>`.

The French and Spanish versions of a page carry the same marks.

## Version 3 content

Since 2026-12-22 (decision V3-BORDEAUX), what is added to the site for version 3, after `v2.0.0`, follows the same convention in bordeaux: write `v3` instead of `v2` in the marks above (`status: v3`, `{ .v3 }`, `<span class="v3">...</span>`). A section of the menu is bordeaux only when all its pages are version 3 pages. Content already marked `v2` keeps its teal. Exception: in the Summary (`docs/summary/`), each page has the colour of the version it describes, so the page of version 1 has no mark and the page of version 2 has `status: v2`; the overview has `status: summary`, which gives it the usual colours and a pin in the menu.

## Commit messages

Format, following [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):

```
<type>(<optional scope>): <description>
```

| Type | Use |
| --- | --- |
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `test` | Tests only |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `style` | Formatting only |
| `perf` | Performance improvement |
| `build` | Build system or dependencies |
| `ci` | Continuous integration |
| `chore` | Maintenance |
| `revert` | Revert a previous commit |

Rules: English, imperative mood, lowercase first letter, no final period, header of at most 72 characters, body lines of at most 100 characters. Do not use the verb "fix" in a description whose type is not `fix`. Breaking changes use `!` after the type or a `BREAKING CHANGE:` footer.

Examples: `feat(ingest): import ReqIF requirements`, `docs(planteamiento): add Spanish translation`.

## Check a message locally (PowerShell, needs Node.js)

Install commitlint once, globally:

```powershell
npm install -g @commitlint/cli@19 @commitlint/config-conventional@19
```

Then, from the repository folder:

```powershell
"docs: add contributing guide" | commitlint
```

No output means the message is valid.

## Check the lengths before the push (PowerShell, no Node.js)

Write the message in a file and commit with `git commit -F <file>`. Before `git push`, run:

```powershell
$m = @(git log -1 --format=%B); if ($m[0].Length -gt 72) { "HEADER TOO LONG: $($m[0].Length)" }; $m | Where-Object { $_.Length -gt 100 } | ForEach-Object { "LINE TOO LONG: $($_.Length)" }
```

No output means the lengths are right. If a line is printed, correct the file and run `git commit --amend -F <file>`: the commit is not pushed yet, so rule 7 allows it. A pushed commit refused by commitlint can only be replaced by a new pull request.

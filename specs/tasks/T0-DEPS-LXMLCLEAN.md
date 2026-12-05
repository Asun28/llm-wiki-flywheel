---
id: T0-DEPS-LXMLCLEAN
title: "`requirements.txt` pins lxml_html_clean 0.4.7, closing Dependabot alerts #244 and #245, and the advisory-floor test holds the pin at or above 0.4.7"
status: todo
branch: T0-DEPS-LXMLCLEAN
worktree: D:\wt\llm-wiki-flywheel\T0-DEPS-LXMLCLEAN
allow_paths:
  - requirements.txt
  - tests/test_dep_advisory_floors.py
  - SECURITY.md
  - CHANGELOG.md
  - CHANGELOG-history.md
  - CLAUDE.md
  - specs/tasks/T0-DEPS-LXMLCLEAN.md
dod_command: ruff check tests/test_dep_advisory_floors.py && python -m pytest tests/test_dep_advisory_floors.py tests/test_cycle65_dep_pinning.py tests/test_cycle34_release_hygiene.py tests/test_cycle36_ci_hardening.py tests/test_security_cve_greps.py tests/test_v5_lint_augment_fetcher.py -q && python -m pip install --dry-run --ignore-installed --quiet -r requirements.txt
dod_exit: 0
requirements:
  - R1. `requirements.txt` shall pin `lxml_html_clean==0.4.7`, and no other line of the file shall change.
  - R2. `tests/test_dep_advisory_floors.py` shall fail when the pinned version of lxml_html_clean in `requirements.txt` is below 0.4.7, the first patched version of GHSA-5gvf-7wqf-r4cv and GHSA-vfhw-gfwp-vxfj.
  - R3. `SECURITY.md` (`Last reviewed`), `CHANGELOG.md` (Unreleased) and `CHANGELOG-history.md` shall each record this bump under this card id, naming the alerts and GHSA ids, and the `State` line of `CLAUDE.md` shall match the collected test count and test-file count.
acceptance:
  - 1. `test_dep_advisory_floors.py` has an `lxml-html-clean` entry in `ADVISORY_FLOORS` (floor 0.4.7, both GHSA ids); its parametrized floor test fails on `origin/main` (pin 0.4.5) and passes on the candidate (RED receipt). The existing checker tests keep passing. [R2] [dod arm 2]
  - 2. `git diff origin/main...HEAD -- requirements.txt` changes exactly the one line of R1. [R1] (reviewer-verified against the diff)
  - 3. `pip install --dry-run --ignore-installed -r requirements.txt` resolves the full pin set with no conflict (lxml_html_clean 0.4.7 against `lxml==6.1.1` and `justext`, which requires `lxml[html_clean]>=4.4.2`). [R1] [dod arm 3]
  - 4. The doc entries of R3 are present; `scripts/verify_docs.py` reports docs in sync on the candidate. [R3] (reviewer-verified against the diff)
depends_on: []
budget: 60
sweep: "`grep -rn` over src/ for `lxml_html_clean`, `lxml.html.clean` and `Cleaner(` finds none: lxml_html_clean is transitive, pulled by `justext` (`lxml[html_clean]`) under `trafilatura`, and the repository never constructs a `Cleaner`, so neither advisory's precondition (`safe_attrs_only=False`, `comments=False`) is reachable from project code; the bump closes the alerts and keeps `pip-audit` clean. The two alerts are the only open Dependabot alerts on the repository. Tests that read requirements.txt or SECURITY.md (`test_cycle65_dep_pinning.py`, `test_cycle34_release_hygiene.py`, `test_cycle36_ci_hardening.py`, `test_security_cve_greps.py`, `test_v5_lint_augment_fetcher.py`) are all in the DoD."
forbid: [a change to any requirements.txt line other than the one of R1, a change to pyproject.toml, a change under src/, an accepted-advisory exception or pip-audit ignore flag, an edit to an existing test function]
non_goals: [setting up code scanning (the untracked `.github/workflows/security-scanners.yml` belongs to the owner and stays untouched), a general dependency upgrade, bumping lxml]
hygiene: "Run the DoD with the main checkout's `.venv` active. The dry-run resolver arm needs network access to PyPI and installs nothing. Adding a dict entry to `ADVISORY_FLOORS` extends the parametrized test; it does not edit an existing test function."
doc_sync: SECURITY.md
---

# T0-DEPS-LXMLCLEAN

## Deliverable
One pin bump in `requirements.txt` that closes the two open Dependabot alerts on the repository's Security page, plus a floor entry in the existing advisory-floor test.

| Alert | Severity | Package | Advisory | First patched |
|---|---|---|---|---|
| #245 | medium | lxml_html_clean | GHSA-5gvf-7wqf-r4cv (`Cleaner(safe_attrs_only=False)` keeps `javascript:` in iframe srcdoc and SVG animation values) | 0.4.7 |
| #244 | medium | lxml_html_clean | GHSA-vfhw-gfwp-vxfj (`Cleaner(comments=False)` keeps a comment that closes `<noscript>`, XSS) | 0.4.7 |

## Acceptance (DoD = command + exit code + assertion; paired with the closed `acceptance:` list)
```powershell
ruff check tests/test_dep_advisory_floors.py && python -m pytest tests/test_dep_advisory_floors.py tests/test_cycle65_dep_pinning.py tests/test_cycle34_release_hygiene.py tests/test_cycle36_ci_hardening.py tests/test_security_cve_greps.py tests/test_v5_lint_augment_fetcher.py -q && python -m pip install --dry-run --ignore-installed --quiet -r requirements.txt
```
- Expected exit code: 0
- Assertion: the floor tests pass and the full pin set resolves with no conflict.

## Attempt evidence

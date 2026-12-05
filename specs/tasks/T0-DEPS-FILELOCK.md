---
id: T0-DEPS-FILELOCK
title: "`requirements.txt` pins filelock 4.3.3, closing Dependabot alerts #246-#275, and the advisory-floor test holds the pin at or above 4.3.0"
status: merged
branch: T0-DEPS-FILELOCK
worktree: D:\wt\llm-wiki-flywheel\T0-DEPS-FILELOCK
allow_paths:
  - requirements.txt
  - tests/test_dep_advisory_floors.py
  - SECURITY.md
  - CHANGELOG.md
  - CHANGELOG-history.md
  - CLAUDE.md
  - specs/tasks/T0-DEPS-FILELOCK.md
dod_command: ruff check tests/test_dep_advisory_floors.py && python -m pytest tests/test_dep_advisory_floors.py tests/test_cycle65_dep_pinning.py tests/test_cycle34_release_hygiene.py tests/test_cycle36_ci_hardening.py tests/test_security_cve_greps.py tests/test_v5_lint_augment_fetcher.py -q && python -m pip install --dry-run --ignore-installed --quiet -r requirements.txt
dod_exit: 0
requirements:
  - R1. `requirements.txt` shall pin `filelock==4.3.3`, and no other line of the file shall change.
  - R2. `tests/test_dep_advisory_floors.py` shall fail when the pinned version of filelock in `requirements.txt` is below 4.3.0, the highest first patched version among the 30 advisories of Dependabot alerts 246-275.
  - R3. `SECURITY.md` (`Last reviewed`), `CHANGELOG.md` (Unreleased) and `CHANGELOG-history.md` shall each record this bump under this card id, naming the alert range and the advisory count, and the `State` line of `CLAUDE.md` shall match the collected test count and test-file count.
acceptance:
  - 1. `test_dep_advisory_floors.py` has a `filelock` entry in `ADVISORY_FLOORS` (floor 4.3.0, all 30 GHSA ids); its parametrized floor test fails on `origin/main` (pin 4.2.1) and passes on the candidate (RED receipt). The existing checker tests keep passing. [R2] [dod arm 2]
  - 2. `git diff origin/main...HEAD -- requirements.txt` changes exactly the one line of R1. [R1] (reviewer-verified against the diff)
  - 3. `pip install --dry-run --ignore-installed -r requirements.txt` resolves the full pin set with no conflict (filelock 4.3.3 against `huggingface_hub` `filelock>=3.10.0`, and `datasets` and `torch`, which declare no bound). [R1] [dod arm 3]
  - 4. The doc entries of R3 are present; `scripts/verify_docs.py` reports docs in sync on the candidate. [R3] (reviewer-verified against the diff)
depends_on: []
budget: 60
sweep: "`grep -rn filelock src/` finds nothing: the project's own lock is `kb.utils.io.file_lock`, and filelock is transitive via `huggingface_hub`, `datasets` and `torch`. All 30 open Dependabot alerts on the repository are filelock alerts #246-#275, opened by the dependency-graph rescan of 2026-12-05 09:25 UTC after the advisories were published on 2026-12-04. Tests that read requirements.txt or SECURITY.md (`test_cycle65_dep_pinning.py`, `test_cycle34_release_hygiene.py`, `test_cycle36_ci_hardening.py`, `test_security_cve_greps.py`, `test_v5_lint_augment_fetcher.py`) are all in the DoD."
forbid: [a change to any requirements.txt line other than the one of R1, a change to pyproject.toml, a change under src/, an accepted-advisory exception or pip-audit ignore flag, an edit to an existing test function]
non_goals: [setting up code scanning (the untracked `.github/workflows/security-scanners.yml` belongs to the owner and stays untouched), a general dependency upgrade, bumping huggingface_hub, datasets or torch]
hygiene: "Run the DoD with the main checkout's `.venv` active. The dry-run resolver arm needs network access to PyPI and installs nothing. Adding a dict entry to `ADVISORY_FLOORS` extends the parametrized test; it does not edit an existing test function."
doc_sync: SECURITY.md
---

# T0-DEPS-FILELOCK

## Deliverable
One pin bump in `requirements.txt` that closes the 30 open filelock Dependabot alerts, plus a floor entry in the existing advisory-floor test.

Alerts #246-#275: 30 filelock advisories published 2026-12-04 (5 medium: #246, #248, #250, #254, #273; 25 low). 27 are fixed in 4.3.0; GHSA-386w-3w6q-9c53 (#252) is fixed in 4.2.12; GHSA-69rv-9gxw-r2jh, GHSA-gvhc-qmqx-22pq and GHSA-jcf5-mpj4-xfg8 affect 4.2.1-4.2.12 and are fixed in 4.3.0. The floor is therefore 4.3.0.

The pin is 4.3.3 rather than 4.3.0: 4.3.3 (released 2026-12-04) adds a Unix security fix with no advisory filed (`FileLock` no longer follows a symlink at the lock path when creation is denied, tox-dev/filelock#1144), and 4.3.2 and 4.3.3 fix lock-release bugs. This follows the T0-DEPS-ADVISORIES precedent (soupsieve 4.1.1, also under 48 hours old).

## Acceptance (DoD = command + exit code + assertion; paired with the closed `acceptance:` list)
```powershell
ruff check tests/test_dep_advisory_floors.py && python -m pytest tests/test_dep_advisory_floors.py tests/test_cycle65_dep_pinning.py tests/test_cycle34_release_hygiene.py tests/test_cycle36_ci_hardening.py tests/test_security_cve_greps.py tests/test_v5_lint_augment_fetcher.py -q && python -m pip install --dry-run --ignore-installed --quiet -r requirements.txt
```
- Expected exit code: 0
- Assertion: the floor tests pass and the full pin set resolves with no conflict.

## Attempt evidence

Attempt 1. RED at 44a4625: `test_requirements_pin_meets_advisory_floor[filelock]` failed on the 4.2.1 pin (`filelock==4.2.1 is below 4.3.0`); the other 6 tests passed.

| Acceptance item | Proving test or command | Result |
|---|---|---|
| 1. `ADVISORY_FLOORS` entry for filelock; floor test RED on main, green on candidate | `pytest tests/test_dep_advisory_floors.py`: RED 1 failed at 44a4625; candidate 7 passed | pass |
| 2. `requirements.txt` changes exactly one line | `git diff origin/main...HEAD -- requirements.txt`: `filelock` 4.2.1 -> 4.3.3 only | pass (reviewer-verified) |
| 3. Full pin set resolves | DoD arm 3, `pip install --dry-run --ignore-installed --quiet -r requirements.txt`: exit 0 | pass |
| 4. Doc entries and counts | CHANGELOG.md, CHANGELOG-history.md, SECURITY.md entries; CLAUDE.md 4023 tests / 231 files; `python scripts/verify_docs.py`: docs in sync | pass (reviewer-verified) |

## PR summary

### What
This change pins `filelock` at 4.3.3 in `requirements.txt`. It also adds a 4.3.0 floor for that package to the advisory-floor test.

### Why / Intent
Dependabot alerts 246 to 275 report 30 advisories against `filelock` 4.2.1. GitHub published them on 4 December 2026. Version 4.3.0 fixes all 30.

### How / Behaviour
One pin line changes. The test reads `requirements.txt` and fails when the pin is below 4.3.0.

### System impact
The package is transitive. `huggingface_hub`, `datasets` and `torch` require it. No project code imports it; the project uses its own `kb.utils.io.file_lock`.

### Security
The bump closes 30 advisories: 5 medium and 25 low. Version 4.3.3 also fixes a Unix symlink check that has no advisory. The accepted-advisory table stays empty.

### Tests and review
The new floor case failed on 4.2.1 and passes on 4.3.3. The DoD runs every test that reads `requirements.txt` or `SECURITY.md`, plus a dry-run resolve.

### Risk
Low. The change is a minor release of a lock library that only third-party packages call.

### Ownership
Card T0-DEPS-FILELOCK, goal g-20261205092722-dbecc6.

### Docs
CHANGELOG.md, CHANGELOG-history.md and SECURITY.md record the bump. CLAUDE.md shows 4023 tests.

"""Advisory floors for pins in requirements.txt (T0-DEPS-ADVISORIES).

Each entry is a package whose Dependabot alerts this card closed. The floor is the
highest first-patched version among that package's advisories, as the GitHub advisory
records state it, so a pin below the floor reopens at least one of those alerts.
"""

import re
from pathlib import Path

import pytest
from packaging.utils import canonicalize_name
from packaging.version import Version

REQUIREMENTS = Path(__file__).resolve().parents[1] / "requirements.txt"

# package -> (highest first-patched version, advisories it closes)
ADVISORY_FLOORS = {
    "soupsieve": (
        "4.0.0",
        (
            "GHSA-6655-6qjp-jx7x",  # fixed 3.0.2
            "GHSA-7g44-g9rc-x53w",  # fixed 3.0.2
            "GHSA-mmhr-3c5m-f64f",  # fixed 4.0.0
            "GHSA-4j63-6c4x-wfg4",  # fixed 2.10.0
        ),
    ),
    "dnspython": ("2.9.2", ("GHSA-vvf4-9x63-8xvv",)),
    "opentelemetry-api": ("1.45.2", ("GHSA-mf5v-w3w3-f6cg",)),
    "filelock": (
        "4.3.0",
        (
            "GHSA-22wc-j8c9-7gxg",  # fixed 4.3.0
            "GHSA-386w-3w6q-9c53",  # fixed 4.2.12
            "GHSA-57mc-wxv7-332q",  # fixed 4.3.0
            "GHSA-5qxg-3g64-7g62",  # fixed 4.3.0
            "GHSA-69rv-9gxw-r2jh",  # fixed 4.3.0
            "GHSA-6hxh-7x44-pwfg",  # fixed 4.3.0
            "GHSA-6w8w-m5rc-xhvp",  # fixed 4.3.0
            "GHSA-7mx6-8qvh-pvc4",  # fixed 4.3.0
            "GHSA-8f2v-28m2-26xx",  # fixed 4.3.0
            "GHSA-8gxc-gmm5-cjc4",  # fixed 4.3.0
            "GHSA-c7vg-7rqj-fjhq",  # fixed 4.3.0
            "GHSA-cx2x-xp53-fq3w",  # fixed 4.3.0
            "GHSA-f37p-fqrx-f498",  # fixed 4.3.0
            "GHSA-f65c-c2qh-wf3m",  # fixed 4.3.0
            "GHSA-fff3-xpx8-wvvv",  # fixed 4.3.0
            "GHSA-fmp2-7mgr-gp5h",  # fixed 4.3.0
            "GHSA-gqj6-5294-r46r",  # fixed 4.3.0
            "GHSA-gvhc-qmqx-22pq",  # fixed 4.3.0
            "GHSA-h4mc-mqxc-5vrm",  # fixed 4.3.0
            "GHSA-hjx8-83j4-9x3q",  # fixed 4.3.0
            "GHSA-j77v-qg7h-37qr",  # fixed 4.3.0
            "GHSA-jcf5-mpj4-xfg8",  # fixed 4.3.0
            "GHSA-jcqr-c9r9-vgjh",  # fixed 4.3.0
            "GHSA-jw9g-h6rh-jp8v",  # fixed 4.3.0
            "GHSA-q5j8-xrw5-8mhf",  # fixed 4.3.0
            "GHSA-qg3h-xpfc-449f",  # fixed 4.3.0
            "GHSA-qhq2-c99f-cqjv",  # fixed 4.3.0
            "GHSA-v72p-9mx4-gh3c",  # fixed 4.3.0
            "GHSA-vggp-mrgc-7g8j",  # fixed 4.3.0
            "GHSA-x3f4-g3q6-f985",  # fixed 4.3.0
        ),
    ),
    "lxml-html-clean": (
        "0.4.7",
        (
            "GHSA-5gvf-7wqf-r4cv",  # fixed 0.4.7
            "GHSA-vfhw-gfwp-vxfj",  # fixed 0.4.7
        ),
    ),
}

_PIN = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*==\s*([^\s;#]+)")


def pinned_versions(text: str) -> dict[str, Version]:
    """Map each `name==version` line of a requirements file to its version."""
    pins: dict[str, Version] = {}
    for line in text.splitlines():
        match = _PIN.match(line)
        if match:
            pins[canonicalize_name(match.group(1))] = Version(match.group(2))
    return pins


def floor_violation(text: str, name: str) -> str | None:
    """Return why `name`'s pin in `text` misses its advisory floor, or None if it meets it."""
    floor, advisories = ADVISORY_FLOORS[name]
    pinned = pinned_versions(text).get(canonicalize_name(name))
    if pinned is None:
        return f"{name}: no `{name}==<version>` pin in requirements.txt"
    if pinned < Version(floor):
        return f"{name}=={pinned} is below {floor}, which fixes {', '.join(advisories)}"
    return None


@pytest.mark.parametrize("name", sorted(ADVISORY_FLOORS))
def test_requirements_pin_meets_advisory_floor(name):
    assert floor_violation(REQUIREMENTS.read_text(encoding="utf-8"), name) is None


def test_floor_check_rejects_a_pin_below_the_floor():
    text = "soupsieve==3.0.2\ndnspython==2.9.2\nopentelemetry-api==1.45.2\n"
    assert floor_violation(text, "soupsieve") == (
        "soupsieve==3.0.2 is below 4.0.0, which fixes GHSA-6655-6qjp-jx7x, "
        "GHSA-7g44-g9rc-x53w, GHSA-mmhr-3c5m-f64f, GHSA-4j63-6c4x-wfg4"
    )


def test_floor_check_rejects_a_missing_pin():
    text = "soupsieve==4.1.1\nopentelemetry-api==1.45.2\n"
    assert floor_violation(text, "dnspython") == (
        "dnspython: no `dnspython==<version>` pin in requirements.txt"
    )

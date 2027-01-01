#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Scan every locked Rust advisory; development may track exact known risks."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "registry+https://github.com/rust-lang/crates.io-index"


def matches(package, expected):
    return all(package.get(key) == expected[key]
               for key in ("name", "version", "source", "checksum"))


def load_risks(root):
    policy = json.loads((root / "security/development-advisories.json").read_text())
    if policy["schemaVersion"] != 1:
        raise ValueError("unsupported development risk policy")
    risks = {}
    for risk in policy["risks"]:
        advisory_id = risk["id"]
        package = risk["package"]
        if (not re.fullmatch(r"RUSTSEC-\d{4}-\d{4}", advisory_id)
                or advisory_id in risks
                or risk["classification"] not in ("unmaintained", "unsound")
                or package["source"] != SOURCE
                or not re.fullmatch(r"[0-9a-f]{64}", package["checksum"])
                or not all(risk[key] for key in ("owner", "exposure", "remediation"))
                or set(risk["versions"]) != {"patched", "unaffected"}):
            raise ValueError("invalid or duplicate development risk identity")
        risks[advisory_id] = risk
    return risks


def check_chrono_inactive(root):
    # Forward graph across all targets/features; an empty inverse query is not proof.
    command = ["cargo", "tree", "--locked", "--workspace", "--all-features", "--target", "all",
               "--edges", "normal,build,dev", "--prefix", "none", "--format", "{p}",
               "--color", "never"]
    result = subprocess.run(command, cwd=root, text=True, stdout=subprocess.PIPE, check=True)
    packages = set()
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        row = re.fullmatch(r"([A-Za-z0-9_-]+) v[0-9]+\.[0-9]+\.[0-9]+[^ ]*(?: .*)?", line)
        if not row:
            raise ValueError("unrecognized cargo tree output; chrono inactivity unproven")
        packages.add(row[1])
    if "chrono" in packages:
        raise ValueError("chrono is active; lockfile-only development risk refused")
    if not {"eutheto-desktop", "serde_with"} <= packages:
        raise ValueError("incomplete desktop dependency graph; chrono inactivity unproven")


def findings_from_report(report):
    if not isinstance(report, dict) or not all(isinstance(report.get(key), dict)
                                              for key in ("settings", "database", "vulnerabilities", "warnings")):
        raise ValueError("malformed cargo audit report objects")
    settings = report["settings"]
    if (report.get("error") or not all(isinstance(settings.get(key), list)
                                    for key in ("ignore", "target_arch", "target_os", "informational_warnings"))
            or settings["ignore"] or settings["target_arch"] or settings["target_os"]
            or settings["severity"] is not None
            or sorted(settings["informational_warnings"]) != ["notice", "unmaintained", "unsound"]):
        raise ValueError("cargo audit must return an unfiltered, successful report")
    count = report["database"]["advisory-count"]
    if type(count) is not int or count <= 0:
        raise ValueError("cargo audit returned an empty or malformed advisory database")
    vulnerabilities = report["vulnerabilities"]
    if (not isinstance(vulnerabilities["list"], list)
            or type(vulnerabilities["count"]) is not int
            or type(vulnerabilities["found"]) is not bool
            or vulnerabilities["count"] != len(vulnerabilities["list"])
            or vulnerabilities["found"] != bool(vulnerabilities["list"])):
        raise ValueError("inconsistent cargo audit vulnerability report")
    warnings = report["warnings"]
    if any(kind not in {"unmaintained", "unsound", "notice", "yanked"}
           or not isinstance(rows, list) for kind, rows in warnings.items()):
        raise ValueError("malformed or unknown cargo audit warning collection")
    findings = [("vulnerability", row) for row in vulnerabilities["list"]]
    findings += [(kind, row) for kind, rows in warnings.items() for row in rows]
    if any(not isinstance(row, dict) for _, row in findings):
        raise ValueError("malformed cargo audit finding")
    return findings


def check_report(report, lock, risks, development):
    findings = findings_from_report(report)
    seen = set()
    for kind, row in findings:
        advisory = row.get("advisory") or {}
        advisory_id = advisory.get("id")
        package = row.get("package") or {}
        if not development:
            raise ValueError(f"release blocked by unresolved {kind}: {advisory_id or 'non-advisory warning'}")
        risk = risks.get(advisory_id)
        if risk is None:
            raise ValueError(f"unapproved {kind}: {advisory_id or package.get('name', 'unknown')}")
        if (advisory_id in seen or kind != risk["classification"]
                or row.get("kind") != kind or advisory.get("informational") != kind
                or advisory.get("package") != risk["package"]["name"]
                or advisory.get("cvss") != risk["cvss"]
                or advisory.get("withdrawn") is not None
                or row.get("versions") != risk["versions"]
                or not matches(package, risk["package"])):
            raise ValueError(f"{advisory_id}: classification, affected versions or exact identity changed")
        locked = [p for p in lock["package"] if p["name"] == package["name"]
                  and p["version"] == package["version"]]
        if len(locked) != 1 or not matches(locked[0], risk["package"]):
            raise ValueError(f"{advisory_id}: report does not match the locked identity")
        seen.add(advisory_id)
    return findings


def main(argv=()):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true",
                        help="log only exact tracked risks; never authorizes release")
    args = parser.parse_args(argv)
    try:
        lock = tomllib.loads((ROOT / "Cargo.lock").read_text())
        risks = load_risks(ROOT)
        # Keep the existing absence-of-reachability contract even during development.
        chrono = risks["RUSTSEC-2026-0543"]["package"]
        if any(matches(p, chrono) for p in lock["package"]):
            check_chrono_inactive(ROOT)
        result = subprocess.run(["cargo", "audit", "--json", "--deny", "warnings"],
                                cwd=ROOT, text=True, stdout=subprocess.PIPE, check=False)
        if result.returncode not in (0, 1):
            raise ValueError(f"cargo audit failed with exit {result.returncode}")
        findings = check_report(json.loads(result.stdout), lock, risks, args.development)
        if result.returncode and not findings:
            raise ValueError("cargo audit failed without advisory findings")
        for kind, row in findings:
            advisory_id = row["advisory"]["id"]
            risk = risks[advisory_id]
            package = risk["package"]
            print(f"KNOWN DEVELOPMENT RISK: {advisory_id} {package['name']} {package['version']} ({kind})")
            print(f"  Owner: {risk['owner']}; exposure: {risk['exposure']}")
            print(f"  Remediation: {risk['remediation']}")
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError) as error:
        print(f"Rust advisory gate failed: {error}", file=sys.stderr)
        return 1
    label = "development only; NOT release eligible" if args.development else "strict release"
    print(f"Rust advisory gate passed ({label}); {len(findings)} tracked findings")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

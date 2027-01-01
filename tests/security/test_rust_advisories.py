#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline policy regressions; controlled Cargo reports are not a live audit."""
from copy import deepcopy
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("advisory_gate", ROOT / "scripts/check_rust_advisories.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class AdvisoryGateTests(unittest.TestCase):
    def setUp(self):
        self.risks = gate.load_risks(ROOT)
        self.lock = {"package": [deepcopy(r["package"]) for r in self.risks.values()]}
        self.report = {"settings": {"ignore": [], "target_arch": [], "target_os": [],
                                   "severity": None,
                                   "informational_warnings": ["unmaintained", "unsound", "notice"]},
                       "database": {"advisory-count": 100},
                       "vulnerabilities": {"found": False, "count": 0, "list": []},
                       "warnings": {}}
        for advisory_id, risk in self.risks.items():
            kind = risk["classification"]
            self.report["warnings"].setdefault(kind, []).append({
                "kind": kind, "package": deepcopy(risk["package"]),
                "versions": deepcopy(risk["versions"]),
                "advisory": {"id": advisory_id, "package": risk["package"]["name"],
                             "informational": kind, "cvss": risk["cvss"], "withdrawn": None}})

    def check(self, report=None, development=True):
        return gate.check_report(self.report if report is None else report,
                                 self.lock, self.risks, development)

    def test_exact_development_findings_pass_without_a_calendar_extension(self):
        self.assertEqual(len(self.check()), 9)
        self.assertEqual(len(self.report["warnings"]["unsound"]), 1)
        self.assertEqual(self.report["warnings"]["unsound"][0]["advisory"]["id"], "RUSTSEC-2024-0429")

    def test_release_refuses_every_known_risk_including_maintenance(self):
        for kind, rows in self.report["warnings"].items():
            for row in rows:
                report = deepcopy(self.report)
                report["warnings"] = {kind: [row]}
                with self.subTest(id=row["advisory"]["id"]), self.assertRaisesRegex(ValueError, "release blocked"):
                    self.check(report, False)

    def test_clean_scan_passes_both_modes_after_actual_remediation(self):
        self.report["warnings"] = {}
        for development in (True, False):
            self.assertEqual(self.check(development=development), [])

    def test_every_exact_finding_and_lock_identity_is_bound(self):
        for kind, rows in self.report["warnings"].items():
            for index, row in enumerate(rows):
                for field in ("name", "version", "source", "checksum"):
                    report = deepcopy(self.report)
                    report["warnings"][kind][index]["package"][field] += "changed"
                    with self.subTest(id=row["advisory"]["id"], field=field), self.assertRaises(ValueError):
                        self.check(report)
        for package in self.lock["package"]:
            original = package["checksum"]
            package["checksum"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "locked identity"):
                self.check()
            package["checksum"] = original

    def test_classification_severity_ranges_and_withdrawal_changes_fail(self):
        for field, value in (("informational", "unsound"), ("cvss", "new-severity"),
                             ("package", "new-package"), ("withdrawn", "2027-01-01")):
            report = deepcopy(self.report)
            report["warnings"]["unmaintained"][0]["advisory"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.check(report)
        for change in ("kind", "versions", "duplicate", "vulnerability"):
            report = deepcopy(self.report)
            row = report["warnings"]["unmaintained"][0]
            if change == "kind":
                row["kind"] = "notice"
            elif change == "versions":
                row["versions"]["patched"] = [">=99.0.0"]
            elif change == "duplicate":
                report["warnings"]["unmaintained"].append(deepcopy(row))
            else:
                report["warnings"]["unmaintained"].remove(row)
                report["vulnerabilities"] = {"found": True, "count": 1, "list": [row]}
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check(report)

    def test_new_protected_reactivated_and_non_advisory_findings_fail(self):
        for advisory_id in ("RUSTSEC-2099-0001", "RUSTSEC-2026-0194", "RUSTSEC-2026-0195",
                            "RUSTSEC-2026-0367", "RUSTSEC-2026-0368", "RUSTSEC-2026-0369",
                            "RUSTSEC-2025-0075", "RUSTSEC-2025-0080", "RUSTSEC-2025-0081",
                            "RUSTSEC-2025-0098", "RUSTSEC-2025-0100", "RUSTSEC-2026-0717",
                            *[f"RUSTSEC-2024-{n:04d}" for n in range(411, 421)], None):
            report = deepcopy(self.report)
            report["warnings"]["notice"] = [{"advisory": {"id": advisory_id}}]
            with self.subTest(id=advisory_id), self.assertRaisesRegex(ValueError, "unapproved"):
                self.check(report)

    def test_filters_errors_empty_database_and_inconsistent_counts_fail(self):
        for key, value in (("ignore", ["RUSTSEC-2024-0429"]), ("target_arch", ["x86_64"]),
                           ("target_os", ["linux"]), ("severity", "high"),
                           ("informational_warnings", ["unmaintained"])):
            report = deepcopy(self.report)
            report["settings"][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "unfiltered"):
                self.check(report)
        for change in ("error", "empty", "count"):
            report = deepcopy(self.report)
            if change == "error":
                report["error"] = "fetch failed"
            elif change == "empty":
                report["database"]["advisory-count"] = 0
            else:
                report["vulnerabilities"]["count"] = 1
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check(report)

    def test_malformed_empty_collections_cannot_hide_findings(self):
        for value in ({}, "", None, [None], ["not a finding"]):
            for development in (True, False):
                for field in ("warnings", "vulnerabilities"):
                    report = deepcopy(self.report)
                    report["warnings"] = {}
                    if field == "warnings":
                        report["warnings"] = {"unsound": value}
                    else:
                        report["vulnerabilities"]["list"] = value
                    with self.subTest(value=value, mode=development, field=field), self.assertRaises(ValueError):
                        self.check(report, development)
        for key in ("ignore", "target_arch", "target_os"):
            report = deepcopy(self.report)
            report["settings"][key] = ""
            with self.assertRaises(ValueError):
                self.check(report)

    def test_chrono_forward_graph_still_fails_closed(self):
        anchors = "eutheto-desktop v0.1.0 (workspace)\nserde_with v3.22.0\n"
        for output in (anchors, anchors + "chrono-tz v0.1.0\n"):
            with patch.object(gate.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, output)):
                gate.check_chrono_inactive(ROOT)
        for output in ("", "serde_with v3.22.0", anchors + "unexpected", anchors + "chrono v0.4.45 (*)"):
            with self.subTest(output=output), self.assertRaises(ValueError), patch.object(
                    gate.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, output)):
                gate.check_chrono_inactive(ROOT)

    def test_target_specific_optional_build_dependency_is_active_under_all_features(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Cargo.toml").write_text(
                '[workspace]\nmembers = ["desktop", "adapter"]\nexclude = ["chrono"]\nresolver = "2"\n')
            for folder, name in (("desktop", "eutheto-desktop"), ("adapter", "serde_with"), ("chrono", "chrono")):
                crate = root / folder
                (crate / "src").mkdir(parents=True)
                (crate / "src/lib.rs").touch()
                (crate / "Cargo.toml").write_text(
                    f'[package]\nname = "{name}"\nversion = "0.1.0"\nedition = "2021"\n')
            manifest = root / "desktop/Cargo.toml"
            base = manifest.read_text() + '[dependencies]\nserde_with = { path = "../adapter" }\n'
            manifest.write_text(base)
            subprocess.run(["cargo", "generate-lockfile", "--offline"], cwd=root, check=True)
            gate.check_chrono_inactive(root)
            manifest.write_text(base + '[target.wasm32-unknown-unknown.build-dependencies]\n'
                                'renamed = { package = "chrono", path = "../chrono", optional = true }\n')
            subprocess.run(["cargo", "generate-lockfile", "--offline"], cwd=root, check=True)
            with self.assertRaisesRegex(ValueError, "chrono is active"):
                gate.check_chrono_inactive(root)

    def test_failed_graph_stops_before_audit(self):
        with patch.object(gate.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "cargo tree")) as run, \
                patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(gate.main(["--development"]), 1)
            self.assertEqual(run.call_count, 1)
            self.assertEqual(run.call_args.args[0][:2], ["cargo", "tree"])

    def test_scan_infrastructure_failure_cannot_pass_either_mode(self):
        for args in ([], ["--development"]):
            for code, output in ((2, json.dumps(self.report)), (1, ""), (0, "{}"),
                                 (1, '{"error":"fetch failed"}')):
                with self.subTest(args=args, code=code), patch.object(gate, "check_chrono_inactive"), \
                        patch.object(gate.subprocess, "run", return_value=subprocess.CompletedProcess([], code, output)), \
                        patch("sys.stderr", new_callable=io.StringIO):
                    self.assertEqual(gate.main(args), 1)

    @unittest.skipUnless(shutil.which("just"), "requires the existing pinned just executable")
    def test_real_just_entries_with_controlled_external_scan(self):
        # Exercises actual recipes and CLI, with synthetic adapters, not a live audit.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("scripts/check_rust_advisories.py", "security/development-advisories.json", "Cargo.lock", "Justfile"):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            cargo = bin_dir / "cargo"
            cargo.write_text('#!' + sys.executable + '\nimport json,sys\nfrom pathlib import Path\n'
                             'if sys.argv[1]=="tree": print("eutheto-desktop v0.1.0\\nserde_with v3.22.0")\n'
                             'elif sys.argv[1]=="audit": print(Path("report.json").read_text());sys.exit(1)\n'
                             'elif sys.argv[1]=="deny": Path("deny-called").write_text(" ".join(sys.argv));sys.exit(0)\n'
                             'else: sys.exit(2)\n')
            cargo.chmod(0o755)
            env = {**os.environ, "PATH": str(bin_dir) + os.pathsep + os.environ["PATH"]}
            for recipe, report, expected in (("rust-advisories", self.report, 0),
                                              ("rust-advisories-release", self.report, 1)):
                (root / "report.json").write_text(json.dumps(report))
                (root / "deny-called").unlink(missing_ok=True)
                result = subprocess.run(["just", recipe], cwd=root, env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, expected == 0, result.stdout + result.stderr)
                if expected == 0:
                    self.assertEqual(result.stdout.count("KNOWN DEVELOPMENT RISK:"), 9)
                    self.assertIn("NOT release eligible", result.stdout)
                    self.assertIn("check licenses bans sources", (root / "deny-called").read_text())
                else:
                    self.assertIn("release blocked", result.stderr)
                    self.assertFalse((root / "deny-called").exists())
            report = deepcopy(self.report)
            report["warnings"]["notice"] = [{"advisory": {"id": "RUSTSEC-2099-0001"}}]
            (root / "report.json").write_text(json.dumps(report))
            result = subprocess.run(["just", "rust-advisories"], cwd=root, env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unapproved", result.stderr)

    def test_ci_release_and_no_id_only_suppressions(self):
        import tomllib
        policy = tomllib.loads((ROOT / "deny.toml").read_text())
        self.assertEqual(policy["advisories"]["ignore"], [])
        justfile = (ROOT / "Justfile").read_text()
        self.assertIn("release-preflight: rust-advisories-release check", justfile)
        workflow = (ROOT / ".github/workflows/security.yml").read_text()
        self.assertIn("--command just rust-advisories 2>&1 | tee", workflow)
        self.assertIn("set -euo pipefail", workflow)
        self.assertIn("--command just rust-advisories-test", workflow)
        self.assertIn("--command just release-preflight", (ROOT / ".github/workflows/release.yml").read_text())


if __name__ == "__main__":
    unittest.main()

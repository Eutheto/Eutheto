# Development dependency risks and strict release eligibility

Checked January 1, 2027 against the linked upstream RustSec records and exact
main lockfile identities. This is an explicit development risk inventory, not a
claim that a fresh full audit passed or that these are all current findings.

The owner's January 1 instruction permits ordinary development with existing
known risks visible, while release/public packaging retains strict gates. The
old November 30 and December 17 windows are **not renewed**. All ID-only
`deny.toml` suppressions are removed. No package or lockfile changed here.

## Commands and enforcement

- `just rust-advisories`: unfiltered whole-lockfile `cargo audit --json --deny warnings`,
  exact tracked-risk validation and visible risk/owner/remediation output, then
  unchanged Cargo license, ban and source checks. This is the PR Security path.
- `just rust-advisories-release`: the same unfiltered scan, with **every** unresolved
  advisory/warning rejected, then full cargo-deny advisory/license/ban/source checks.
- `just release-preflight`: strict advisory check before general checks or assembly.
  The protected Release workflow already invokes it; signing/publication stay gated.
- `just rust-advisories-test`: offline policy and actual-recipe regression tests using
  controlled external scan adapters. These tests are not a fresh Cargo audit.

Unsigned development packages and CI test artifacts do not become release
candidates or public distribution. Do not represent development success as
security clearance, release eligibility or owner Workforce acceptance.

## Exact known development risks

`security/development-advisories.json` binds each active record to its advisory ID,
classification, CVSS value, patched/unaffected ranges and exact locked
name/version/crates.io source/checksum. It records an owner, exposure limits and
remediation. Unknown IDs and non-advisory/yanked-package warnings fail. Identity,
classification, CVSS, withdrawal or version-range changes, duplicate findings,
filtered/malformed/error reports and failed scans/proofs fail closed. A remediated
or withdrawn finding may disappear; no exception must be kept artificially alive.
New risks or expanded source/input exposure require consequential security review,
not routine maintenance authority. Updating a dependency to remove a finding may
proceed under ordinary engineering checks; it does not authorize adding a risk.

| Package | RustSec record | Classification |
| --- | --- | --- |
| bincode 1.3.3 | [RUSTSEC-2025-0141](https://rustsec.org/advisories/RUSTSEC-2025-0141.html) | unmaintained |
| paste 1.0.15 | [RUSTSEC-2024-0436](https://rustsec.org/advisories/RUSTSEC-2024-0436.html) | unmaintained |
| rustybuzz 0.20.1 | [RUSTSEC-2026-0206](https://rustsec.org/advisories/RUSTSEC-2026-0206.html) | unmaintained |
| ttf-parser 0.25.1 | [RUSTSEC-2026-0192](https://rustsec.org/advisories/RUSTSEC-2026-0192.html) | unmaintained |
| unsafe-libyaml 0.2.11 | [RUSTSEC-2024-0449](https://rustsec.org/advisories/RUSTSEC-2024-0449.html) | unmaintained |
| yaml-rust 0.4.5 | [RUSTSEC-2024-0320](https://rustsec.org/advisories/RUSTSEC-2024-0320.html) | unmaintained |
| chrono 0.4.45 | [RUSTSEC-2026-0543](https://rustsec.org/advisories/RUSTSEC-2026-0543.html) | unmaintained |
| proc-macro-error 1.0.4 | [RUSTSEC-2024-0370](https://rustsec.org/advisories/RUSTSEC-2024-0370.html) | unmaintained |
| glib 0.18.5 | [RUSTSEC-2024-0429](https://rustsec.org/advisories/RUSTSEC-2024-0429.html) | unsound |
| unic-char-range 0.9.0 | [RUSTSEC-2025-0075](https://rustsec.org/advisories/RUSTSEC-2025-0075.html) | unmaintained |
| unic-common 0.9.0 | [RUSTSEC-2025-0080](https://rustsec.org/advisories/RUSTSEC-2025-0080.html) | unmaintained |
| unic-char-property 0.9.0 | [RUSTSEC-2025-0081](https://rustsec.org/advisories/RUSTSEC-2025-0081.html) | unmaintained |
| unic-ucd-version 0.9.0 | [RUSTSEC-2025-0098](https://rustsec.org/advisories/RUSTSEC-2025-0098.html) | unmaintained |
| unic-ucd-ident 0.9.0 | [RUSTSEC-2025-0100](https://rustsec.org/advisories/RUSTSEC-2025-0100.html) | unmaintained |

All thirteen unmaintained records have no patched version listed upstream and no
CVSS score. That is maintenance risk, not proof of safety or a quantified low
severity. Replacements require compatible consumer work; no versioned drop-in
fix is established by this policy. The PDF font parser and shaper remain active.
The fixed template, closed World, reviewed embedded fonts and existing content,
Unicode, glyph and layout checks remain binding. External YAML, bibliography,
syntax definitions and arbitrary font bytes are not enabled.

Glib **RUSTSEC-2024-0429 is unsoundness**, not maintenance. Locked Glib 0.18.5 is in
the affected range; upstream lists a patch at >=0.20.0 and unaffected versions
<0.15.0, with no CVSS score. The Linux GTK/Tauri runtime uses this family. Complete
function-level non-reachability is unproven, so do not assert the vulnerable path
is unused. A compatible coordinated parent/platform remediation is needed; a
standalone incompatible Glib lock bump is not authorized. Development risk
tracking changes no runtime safeguards and grants no release exception.

Chrono 0.4.45 remains **lockfile-only**: successful forward Cargo graph inspection
must include all workspace members/features/targets and normal/build/dev edges,
with desktop/serde_with anchors and no active Chrono. Optional dependency metadata
alone is insufficient. Any active path or unavailable/incomplete proof blocks.

Ten former GTK maintenance records RUSTSEC-2024-0411 through RUSTSEC-2024-0420
are withdrawn and are excluded from the development allowance. For example,
[GTK's record](https://rustsec.org/advisories/RUSTSEC-2024-0415.html) records the
resumed maintenance. Reactivation would be a new unapproved finding. The separate
proc-macro-error and UNIC records in the table remain active; urlpattern's UNIC
calls are real dependency use, not an absence-of-reachability proof.

## Tracking and limits

The existing weekly Security schedule and every PR/main/merge-group run rescan
using the raw current database and retain development advisory logs as evidence.
Maintain the inventory when remediation lands; a known risk is not silently
converted into release approval. Review immediately on new findings, changed
advisory meaning, changed identity/ranges, expanded inputs, font/World/template
capabilities or new parser reachability. Actual runtime security, required-rule
verification, privacy, licenses, integrity and owner phase/release controls stay
unchanged.

A missing pinned tool, registry metadata or locked source archive is a separate
build/validation blocker. This policy neither downloads nor replaces such inputs.
The initial implementation was policy-tested with controlled reports; the PR
must report current live-scan/build limitations honestly.

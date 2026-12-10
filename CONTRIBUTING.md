<!-- SPDX-License-Identifier: Apache-2.0 -->

# Contributing to eutheto

Thank you for helping build `eutheto`.

## Current project state and authority

`eutheto` has completed Phase 05's bounded Workforce core vertical slice and the maintainer's manual-testing pass. The registered Workforce pack supports its initial five Required rules, headless people CSV review/apply/undo, and independently verified CLI solving and JSON/CSV export. Phase 06 desktop design-system and Workforce setup work is now authorized. Workforce desktop editors, remaining rules and result/repair screens, Seating, AI, the updater, and a shippable desktop release remain unimplemented. Contributions must not imply that deferred behavior exists.

Work is dependency-gated rather than date-gated. The [roadmap index](docs/roadmap/README.md) defines phase order and repository-wide authority; the [active Phase 06 document](docs/roadmap/06-desktop-design-system-and-workforce-setup.md) defines the current scope, acceptance evidence, non-goals, and exit gate. A later phase may inform a contract, but its production feature cannot be implemented early. When sources conflict, use the authority order in [AGENTS.md](AGENTS.md):

1. approved security and data-integrity ADRs;
2. current schemas and conformance tests;
3. the roadmap index and active phase;
4. generated documentation;
5. code comments.

Change an authoritative source and its tests together rather than documenting around a conflict.

## Before proposing a change

1. Identify the active roadmap work package and acceptance criterion served by the change.
2. Confirm that all phase prerequisites are complete. Preserve named issue IDs, compatibility requirements, gates, and non-goals.
3. Keep the change to the smallest complete behavior. Do not add speculative abstractions, dummy workers, mock authority, no-op commands, or placeholders that resemble production capability.
4. For a decision that changes an approved invariant, public contract, trust boundary, dependency direction, license policy, identity, or release/security posture, follow the ADR process in [GOVERNANCE.md](GOVERNANCE.md) before implementation.
5. Reverify mutable package, platform, and tool assumptions against primary sources and record dated evidence in `docs/roadmap/assumptions.md`; an assumption cannot replace a roadmap requirement.

Use short-lived branches and focused commits. A change is ready for review only when affected callers, tests, schemas, generated products, and documentation move together.

For the remainder of Phase06 only, the user-authorized [temporary phase integration trial](docs/contributors/git-workflow.md#temporary-phase06-integration) is the bounded operating exception: package PRs target a protected phase branch, while final-main and manual gates remain intact. Its proposed ADR records the instruction without claiming formal governance approval.

## Development commands

The Phase 00 contract makes Nix the canonical Linux environment and the language/tool provider on macOS, `Justfile` the human command authority, Cargo the Rust workspace authority, pnpm the JavaScript/TypeScript workspace authority, and `xtask` the owner of cross-platform generation, hashing, assembly, fixtures, licenses, and release manifests. Native pinned Windows tooling remains authoritative for Windows-specific behavior.

The following are the repository's canonical target entry points, not a claim that every deferred product capability exists:

```text
nix develop
nix develop --command just bootstrap
nix develop --command just install
nix develop --command just generate
nix develop --command just generate-check
nix develop --command just fmt-check
nix develop --command just lint
nix develop --command just typecheck
nix develop --command just check
nix flake check
```

Before running one, inspect the checked-in `Justfile` and `just --list`; a recipe is supported only when it exists there. Do not invent a successful invocation in an issue, pull request, or document. When a recipe exists, use it instead of an ad hoc script so local and CI behavior stay aligned. Shell entry must remain side-effect-free: entering `nix develop` or direnv must not install packages, fetch dependencies, run migrations, build solvers, or generate source files. Bootstrap, installation, generation, and native-worker work require explicit recipes.

Domain-pack generation and drift checking also require the locked JavaScript dependencies from `just install`: `xtask` invokes the workspace-pinned Prettier and checked-in desktop configuration for the combined TypeScript contract product. It verifies the exact formatter version and does not install dependencies or exempt generated TypeScript from formatting.

UI001 browser component checks are a separate, explicit surface: run `just frontend-browser-install` once to provision the lockfile-matched headless Chromium, then `just frontend-browser-test`. `just check` runs the Node-based frontend checks; the PR workflow also runs the browser scenarios. Browser focus/keyboard/axe evidence does not replace the dependency-free W3C `just e2e` native persistence check, manual assistive-technology review, or platform/installer acceptance. Exact dependency declaration repairs and their removal conditions are recorded in the [assumption ledger](docs/roadmap/assumptions.md#ui001-exact-stack-adoption-and-declaration-repairs--2026-09-09).

Report exactly what you ran and what it proved. A build does not prove product acceptance, a unit test does not prove packaging, and repository checks do not prove deferred product behavior.

## Temporary Phase 07 maintenance dispositions

Owner **Phase07maintainer** approved only the six exact informational
`unmaintained` notices below on **2026-11-26 at 06:38:18 UTC**. Review them on
**2026-12-10 UTC**. At that review the maintainer extended only these six
notices to **2027-01-01 06:00 UTC exclusive** (January 1 at midnight Central),
with **no automatic renewal**. Recheck the migration before that cutoff.
Chrono's separate lockfile-only cutoff is unchanged; its expiry still blocks the
canonical gate. The separate
Tauri/GTK review remains on hold and its November 30 guard still applies.
[Maintainer decision](https://github.com/Eutheto/Eutheto/pull/103#issuecomment-7184628514). These are maintenance-risk dispositions, not vulnerability exemptions.

| Locked package | Maintenance notice |
| --- | --- |
| bincode 1.3.3 | RUSTSEC-2025-0141 |
| paste 1.0.15 | RUSTSEC-2024-0436 |
| rustybuzz 0.20.1 | RUSTSEC-2026-0206 |
| ttf-parser 0.25.1 | RUSTSEC-2026-0192 |
| unsafe-libyaml 0.2.11 | RUSTSEC-2024-0449 |
| yaml-rust 0.4.5 | RUSTSEC-2024-0320 |

The accepted exposure is the closed PDF worker World, fixed report template and
reviewed embedded fonts. No external XML, YAML, bibliography or syntax-definition
input is admitted, including arbitrary font bytes. Font parsing and shaping remain
active; retain existing embedded-font identity, closed World, unsupported-glyph,
Unicode and layout checks. Font, parser or shaping source changes require renewed
review including malformed-font robustness evidence. This accepts future
maintenance risk, especially for the active font components; it does not prove
their safety.

Re-review immediately for **any new advisory, dependency version or source change,
World or template capability expansion, font change, or new parser reachability**.
The owner must review these triggers before accepting the change; the automated
gate checks dependency identity and advisory findings, not semantic reachability.

Run `just rust-advisories` locally and in CI. Its mandatory Python precheck binds
each exact package version, crates.io source and checksum, checks the current UTC
date, then inspects an unfiltered `cargo audit --json --deny warnings` report.
The six matching PDF `unmaintained` findings and the separately reviewed, inactive
Chrono finding receive their respective dispositions;
reclassification, missing notices, changed identities and new findings fail.
The ignore-ID set is fixed to the six PDF notices plus the 17 existing GTK
exceptions; adding an ignored advisory ID requires an explicit policy review.
`cargo deny --locked check advisories licenses bans sources` runs only after that
precheck passes. Direct `cargo deny` ignores advisory IDs alone and does not
enforce these dispositions' expiry or package scope. `just rust-advisories-test`
exercises the accepted deadline and rejection boundaries without network access.
The maintainer separately approved RUSTSEC-2026-0543 only for the crates.io
`chrono 0.4.45` lock entry with SHA-256
`1aa79e62e7697b8e29b513a68abacf485adcd1fe8284a4316c5ae868e6633327`.
It is an optional dependency of `serde_with`. Review on December 10 UTC.
The disposition expires December 17, 2026 at 00:00 UTC exclusive. The canonical
gate requires a successful locked forward Cargo tree over every workspace member,
all workspace features and all target platforms, including normal, build and
development edges. Any active Chrono package, failed graph proof, changed
identity, or changed classification requires re-review. Continue scanning the
unfiltered lockfile for new findings. Chrono is never added to the cargo-deny ignore list.

Existing GTK exceptions retain their separate 2026-11-30 gate.

Never suppress RUSTSEC-2026-0194, RUSTSEC-2026-0195, RUSTSEC-2026-0367,
RUSTSEC-2026-0368 or RUSTSEC-2026-0369. Their quick-xml/zip remediation, a fresh
official advisory database, license/source checks, regenerated notices/SBOM and
affected packaged acceptance evidence remain necessary. Passing the maintenance
precheck alone does not establish Phase 07 or release acceptance. After expiry,
remove the affected dependencies or obtain a new explicit reviewed decision;
changing the deadline is not routine dependency upkeep.

## Architecture and security boundaries

All contributions must preserve these boundaries:

- dependencies point presentation → thin Tauri adapter → application services → domain packs → planning core → backend adapters/infrastructure;
- Rust owns authoritative scenario state and application behavior; frontend state is a presentation cache;
- only the desktop API layer may invoke Tauri commands or subscribe to Tauri events;
- domain packs depend on the domain API and solver-neutral planning IR, not Tauri, persistence, credentials, providers, or solver implementations;
- solver adapters depend on planning IR and solver APIs, never official domain packs;
- AI, when its phase is entered, may only propose typed, validated application commands and is never persistence, solver, or verification authority;
- imported content, protocol frames, URLs, and provider output are bounded untrusted input;
- secrets must never enter frontend state, logs, SQLite, exports, diagnostics, Nix derivations, repository files, ordinary IPC, caches, or pull-request jobs;
- hidden global mutable state is forbidden; `unsafe` in a normal crate requires the narrow, reviewed exception defined by the roadmap.

Read [SECURITY.md](SECURITY.md) before handling a suspected vulnerability. The private reporting channel is an unresolved gate, so never put vulnerability details in a public issue, discussion, commit, or pull request.

## Generated code

Never hand-edit a generated file. Find and change its authoritative input, then use the checked-in generation recipe. Checked-in generated outputs must be deterministic, and regeneration in a clean tree must produce no diff. A generated-file header, repository generation manifest, or `xtask` implementation determines ownership; if ownership is unclear, resolve that contract before changing the output.

Changes to schemas, DTOs, protocol outputs, worker metadata, notices, SBOM inputs, fixtures, or release manifests must include their required compatibility or drift evidence. Fields and tags are never reused with changed meaning, and unknown newer versions fail safely.

## Commits, licensing, and DCO

Unless a path says otherwise, contributions are offered under Apache-2.0. Add SPDX identifiers where the file format supports them and preserve existing notices. Do not add dependencies, assets, fonts, datasets, examples, or generated material without recording their source and license and satisfying the repository license policy.

Every commit must carry a Developer Certificate of Origin sign-off. Create the sign-off from your configured Git name and email with `git commit -s`. The sign-off certifies the [Developer Certificate of Origin](DCO.md); it is not a cosmetic footer and it must identify the contributor making the certification. If another person materially authored a commit, preserve authorship and obtain that person's own sign-off rather than signing for them. Fix a missing sign-off by amending or rebasing the affected commit as appropriate. `eutheto` requires DCO sign-off and does not require a Contributor License Agreement.

## Review and merge

Reviewers evaluate roadmap fit, correctness, architecture and trust boundaries, compatibility, generated drift, tests, licensing, accessibility where relevant, and whether documentation describes only observed capability. Authors must respond to material review findings or explain why the governing contract leads elsewhere.

Approval and passing automation do not waive an active phase gate. Merge authority, required ownership review, ADR decisions, recusals, and governance changes follow [GOVERNANCE.md](GOVERNANCE.md). Security-sensitive changes require review of both request and response boundaries and evidence that logs and support artifacts remain redacted.

By participating, contributors agree to follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). The governance, private reporting, public CLI, extension, reverse-domain, and signing identities remain deliberately unresolved public-identity gates; do not infer an organization, address, or final identity from the project name or development identifiers.

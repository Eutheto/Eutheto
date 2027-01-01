# ADR 020: Separate development risk tracking from release eligibility

- Status: proposed for owner review
- Date: 2027-01-01
- Scope: Eutheto contributor workflow and dependency advisory gates

The owner explicitly requested implementation of a less restrictive routine
engineering workflow on January 1: known dependency risks should remain visible
and tracked during development while releases remain strict. This draft records
that scoped instruction; it does not claim formal governance adoption, checkpoint
acceptance or merge/release authorization.

Use the [dependency risk policy](../contributors/dependency-risk-policy.md): an
unfiltered exact-identity development gate, no ID-only advisory suppressions,
unknown/changed findings refused, and strict release preflight. Routine source
edits and compatible dependency maintenance use ordinary tests and integrity,
license and generated-artifact checks without repeated permission questions.
Consequential trust/security/architecture, protected-main merges, access,
credentials, billing and deployment/release controls remain owner decisions.

This permits development with disclosed existing risk; it does not patch the
packages or prove their safety. Public packaging may remain blocked until real
remediation. No runtime security boundary, package version or lockfile changes.

# Deferred wishlist

Recorded 2026-12-02. These are future goals, not first-release requirements or selected implementations. Continue with the known architecture and service inventory in the [replacement plan](plan.md). Revisit these items after the initial replacement is working, unless a specific dependency makes an earlier decision necessary.

Use `FRONTEND_DOMAIN` for the frontend domain in documentation, configuration examples and published status. The actual domain is a secret; do not hardcode it.

## 1. Shared host-health report

The reusable `iac-bootc` base should periodically write host health to a standard, known filesystem path using a systemd service/timer. Derived images should extend the checks while retaining the same report location and contract. `iac-oracle` should add container, systemd and application/service health checks.

Eventually expose the Oracle report through the frontend website at a status path, conceptually `https://${FRONTEND_DOMAIN}/status`. Other future hosts should follow the same reporting convention.

Decide later: report path and format, extension mechanism, timer interval, freshness/last-updated indication, failure semantics, and which fields may be published. Coordinate one aggregate writer or an equivalent mechanism so base and derived checks do not overwrite each other's results. The runtime report is mutable state; the checker and timer definitions belong in the image. This future reporting feature is distinct from the basic deployment health checks already required for release validation.

## 2. Architecture and documentation on the frontend site

Publish architectural diagrams, decisions and human-readable documentation through the frontend website. Preserve editable diagram sources and make rendered views available to readers.

A separate shared documentation repository may eventually serve this workspace and other projects. Repository ownership, publishing flow, format and access policy are undecided. Keep this workspace's `docs/` as the current organizing point; do not create another repository or publishing pipeline for this wishlist item yet. Any published material must use placeholders such as `FRONTEND_DOMAIN` instead of secret values.

## 3. Cloudflare routing and protection

Cloudflare's final routing role remains open. Explore its general protection, WAF, ASM and an outage/downtime shield, while preserving acceptable performance for the Oracle host's approximately 2 Gbit/s upstream connection, as reported by the owner.

WARP-based protection for internal sites is desirable only if internal-only services justify it. None currently require it; Grafana may be publicly reachable. Do not make WARP a prerequisite for the initial replacement.

Decide later: DNS-only versus proxied ingress, TLS termination, protection features, outage behavior and performance tradeoffs measured against direct-host delivery. No Cloudflare feature, plan or routing mode is selected by this entry. The minimum ingress configuration needed for first release still gets resolved during implementation.

## 4. Simple declarative SSO

Add a simple identity provider whose configuration can be maintained as code and whose credentials/secrets can be managed through Oracle Secrets/Vault. Persistent identity state may need a container volume; the split between secret storage and application state is undecided.

Desired integrations include Grafana, Radarr/Sonarr, other applications and possibly system accounts. Evaluate actual support for each: native application federation, proxy-based access and OS-account integration are separate capabilities. Prefer minimal operational overhead and broad compatibility. No provider or new identity-service dependency is selected yet.

## 5. iOS status widgets

Explore the Scriptable iOS app for rendering lab status on the Home Screen and/or Lock Screen. Treat availability of each widget surface as something to verify before choosing an implementation.

Use the shared health/status report as the eventual data source. Decide endpoint access, refresh behavior, stale/offline presentation and device credential handling later. This depends on the reporting/publication contract in item 1.

## Existing follow-up: volume backups

Regular Podman volume backups, including MongoDB-consistent backups and restore exercises, remain deferred as documented in the [vision](vision.md#first-release-and-recovery). Cloudflare R2 is the proposed destination, with retention, credentials and recovery objectives to be decided when that work begins.

## 6. Grafana Triage Dashboards 

Re-work the Grafana provisioned dashboards to make them more usable. Also consider iPad dimensions for displaying on a Kiosk. 
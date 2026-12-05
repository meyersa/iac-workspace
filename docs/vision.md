# Infrastructure vision

Accepted user direction, 2026-12-02; delivery revised 2026-12-04 in [decision 0008](decisions/0008-host-pull-delivery.md). This describes the replacement, not verified production state. The editable workspace diagrams cover [deployment](diagrams/deployment.drawio) and [outside the host](diagrams/outside-the-host.drawio). The Oracle runtime draft lives in `iac-oracle/docs/diagrams/runtime.drawio`.

See [Oracle workload ownership](decisions/0009-oracle-workload-ownership.md) and [Oracle runtime inputs and validation](decisions/0010-oracle-runtime-validation.md) for the role-specific requirements.

## Boundaries

| Repository | Responsibility |
| --- | --- |
| This workspace | Planning, documentation, diagrams, inventory and checkout tooling. One local Bash check; no Actions workflow or container build environment. |
| `iac-bootc` | Reusable Fedora bootc starting point for multiple hosts: universal OS configuration, access policy, protection and runtime prerequisites. No Oracle app-server-specific configuration or workloads. |
| `iac-oracle` | Oracle app-server image derived from a pinned `iac-bootc` digest; application/service Quadlets, host-role configuration and the Oracle host update/secret policy. |
| Application repositories | Application source, test/runtime image targets and published runtime digests. |
| `iac-ci` | Future home of shared image automation. Establish the new bootc workflow inside `iac-bootc` first, then extract proven behavior here. Existing application CI remains in place. |
| Terraform repository | GitHub resource ownership first; exact repository/state arrangement follows inventory. Oracle and Cloudflare ownership can follow. |

Alloy and the CrowdSec firewall bouncer are confirmed shared base components; derived host roles supply their endpoints and credentials. Retain one emergency personal login without shared-UID aliases. The existing separate deployment account belongs to the previous push implementation and needs review for removal or manual-only use. Swap policy remains open; see the [Ansible checklist](inventory/ansible-checklist.md).

Other hosts exist and can reuse `iac-bootc`. The consolidation target is one Oracle production app server, not removal of all other hosts. Determine whether a setting is universal or host-role-specific before putting it in the base; do not assume every service drawn on the Oracle host belongs in the base.

## Release behavior

1. Application, `iac-bootc` and `iac-oracle` PRs use the same pipeline contract: explicitly build/run the test image target and required scans. Eligible successful PRs may merge immediately. Bootc repositories add booted-VM checks; Oracle validates the complete deployable stack.
2. Every push to `main` builds and publishes a runtime artifact to GHCR. Verify/test/scan that actual digest before promoting it to a consumable release channel. A sibling test stage passing does not establish runtime success. Reuse artifacts only when source and build inputs match exactly.
3. Application/base releases open or update Oracle PRs with immutable digests. Oracle derives from the pinned base and embeds pinned workload references. No independently floating workload updates bypass the integrated host release.
4. Each host checks the promoted channel on a host-owned timer, resolves a candidate digest and validates its trust/eligibility. Inside its activation window it prepares compatible runtime secrets, stages/applies the exact digest, reboots as needed and checks the booted digest and service health. Actions does not push routine deployments through Ansible or SSH.
5. Hosts may post rollout feedback to GitHub with attempted/active digest, source revision and health/rollback outcome. A successful build is distinct from a successful deployment. Durable local records and retries preserve feedback across reboots/outages; the reporting API and scoped authentication remain to be selected.

Use shared workflows in `iac-ci` with repository-specific inputs/tests, extracting the proven base workflow after it works. Use a scoped GitHub App identity for cross-repository PRs and automated merges. Required checks apply to the current PR revision; pin the head selected for merge.

## Host schedules

Oracle retains **09:00–10:00 UTC daily**, fixed year-round, for host activation. This is 04:00–05:00 Detroit time in winter and 05:00–06:00 in summer. PR merges and runtime publication in every repository are independent of this window. Other hosts customize their schedules in host-role configuration; prefer systemd timers for boot/reboot integration.

Recheck actual time before host mutation, including after timer catch-up, downloads and validation. Work that misses the window waits for the next eligible interval. Define a start budget and serialize updates; finish recovery after a failed activation even if the window closes. Owner pushes to `main` follow the same validation/publication contract and do not implicitly bypass host schedules. An explicit emergency activation mechanism is still to be designed.

A mutable release channel enables discovery; the updater records and applies immutable digests. Define authenticated promotion metadata, release ordering, freshness checks, retry/backoff and failed-digest quarantine. A permanently digest-pinned bootc origin cannot discover future digests by itself; choose a verified resolver or equivalent validated tracking policy. Coordinate or disable any distribution-provided updater so only one mechanism activates releases.

## Secrets

Oracle Secrets/Vault remains the source of truth. Routine host-side retrieval and materialization replaces runner-side Ansible injection. Evaluate OCI instance identity for the Oracle host and define scoped authorization, first-boot access, registry authentication and credential rotation. Other hosts need their own explicitly chosen authentication path. No additional vault daemon or external service is selected.

Image-owned helpers validate the bundle schema and map fields to named Podman secrets and each consuming environment variable. Define missing/removal behavior, rootful/rootless ownership, recreation on rotation and separate host-service credential files. Prepare inputs needed by the new boot before activation and retain compatible previous versions when rollback requires them. Secret values stay out of images, Git, artifacts, logs and feedback reports.

Usernames and authorized public keys remain provisioning inputs. Seed the root-owned host-only bundle before first boot; controller private keys never enter it. Keep separate emergency keys. The existing restricted SSH deployment account/unit is previous implementation pending removal or explicit manual-only retention; the root-owned timer/updater is the routine target. See [the boundary](restricted-deployment.md) and [runtime configuration](runtime-configuration.md).

## First release and recovery

Include every current service in the first replacement release, using the runtime diagram as the initial list and inventory to find omissions. Replace the implementation without requiring parity with every legacy automation mechanism.

Test the whole stack before deployment: startup, application endpoints, database connections, telemetry, ingress/security integration, secrets, boot/reboot, upgrade and rollback. Use representative data and load on a booted VM matching the production architecture and resource constraints for capacity claims. Local Apple container tests assist development; they do not establish Oracle boot or full production capacity.

For this first release, the owner accepts complete data loss and extended unavailability. Data migration, backup restoration and a tight recovery-time objective are not cutover blockers. Persistent volumes should still have deliberate names and locations so they can be backed up later; acceptance of data loss is not an instruction to erase existing data during inventory.

Regular Podman volume backups, including MongoDB-consistent backups and restore exercises, are future work. The outside-host diagram proposes Cloudflare R2 as the destination. Confirm its retention and credentials when implementing that phase. Do not impose the earlier proposed Oracle-only backup destination or restore gate on the first release.

## Remaining implementation questions

- Oracle shape/architecture, capacity, boot/install path, SSH identity and console recovery.
- Which settings are truly universal across other hosts (hostname, time zone, public keys, protection and telemetry defaults need deliberate classification)?
- Whether User Gateway/API Gateway are conceptual Traefik entrypoints or separate products; DNS proxying, TLS termination and access policy on 8080/8443.
- Host OCI authentication/bootstrap, secret bundle schema, Podman ownership, rotation and host-service credentials.
- GitHub App setup, required checks/scans, eligible update classes, release promotion/trust, per-host timers, retry/recovery bookkeeping and scoped rollout feedback.
- Terraform state/backend ownership; current deployment/service evidence and complete service list.

These are investigation and implementation choices; the overall vision is established.

## Deferred wishlist

Future shared health reports, website status/documentation, Cloudflare protection, SSO and iOS widgets are tracked in the [deferred backlog](backlog.md). They do not expand first-release scope. Refer to the frontend domain as `FRONTEND_DOMAIN`; its actual value is secret.

## Implementation references

- [GitHub scheduled events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule): scheduled runs and timing limitations.
- [GitHub workflow chaining](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow): GitHub App tokens and event behavior.
- [Oracle secret content retrieval](https://docs.oracle.com/en-us/iaas/Content/secret-management/Tasks/get-secrets-contents.htm).
- [Quadlet Secret option](https://docs.podman.io/en/latest/markdown/podman-systemd.unit.5.html#secret): named secrets as files or environment variables.

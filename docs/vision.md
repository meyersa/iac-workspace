# Infrastructure vision

Accepted user direction, 2026-12-02. This describes the replacement, not verified production state. The editable diagrams are [deployment](diagrams/deployment.drawio), [runtime](diagrams/bootc.drawio), and [outside the host](diagrams/outside-the-host.drawio).

## Boundaries

| Repository | Responsibility |
| --- | --- |
| This workspace | Planning, documentation, diagrams, inventory and checkout tooling. One local Bash check; no Actions workflow or container build environment. |
| `iac-bootc` | Reusable Fedora bootc starting point for multiple hosts: universal OS configuration, access policy, protection and runtime prerequisites. No Oracle app-server-specific configuration or workloads. |
| `iac-oracle` | Oracle app-server image derived from a pinned `iac-bootc` digest; application/service Quadlets, host-role configuration and the Oracle deployment entry point. |
| Application repositories | Application source, test/runtime image targets and published runtime digests. |
| `iac-ci` | Future home of shared image automation. Establish the new bootc workflow inside `iac-bootc` first, then extract proven behavior here. Existing application CI remains in place. |
| Terraform repository | GitHub resource ownership first; exact repository/state arrangement follows inventory. Oracle and Cloudflare ownership can follow. |

Alloy and the CrowdSec firewall bouncer are confirmed shared base components; derived host roles supply their endpoints and credentials. Use one personal login plus a separate deployment account, without shared-UID login aliases. Swap policy remains open; see the [Ansible checklist](inventory/ansible-checklist.md).

Other hosts exist and can reuse `iac-bootc`. The consolidation target is one Oracle production app server, not removal of all other hosts. Determine whether a setting is universal or host-role-specific before putting it in the base; do not assume every service drawn on the Oracle host belongs in the base.

## Release behavior

1. An application PR builds the test target and runs tests and scans. Eligible patch PRs merge automatically after required checks pass; broader update classes need an explicit policy. The owner can also push directly to `main`.
2. Application `main` builds and publishes the runtime image, verifies/scans that actual runtime image, and opens or updates an `iac-oracle` PR with its immutable image digest.
3. `iac-bootc` PRs similarly build/test/scan and auto-merge when eligible. Base `main` publishes a verified base digest and opens or updates an `iac-oracle` PR. Base publication does not directly deploy hosts.
4. `iac-oracle` PRs build the test target, scan, and test the complete deployable stack, including booted-VM validation. Successful automated PRs wait for the maintenance window before merging.
5. `iac-oracle/main` triggers an Actions release workflow. It obtains the deployable runtime image, verifies/scans/tests the exact image to be deployed, then invokes Ansible in Actions to populate runtime secrets, apply the bootc digest, reboot as needed and check health. Reuse a tested artifact only when its source tree and inputs match; otherwise rebuild and retest. Test-stage success alone does not validate a distinct runtime artifact.

Use a scoped GitHub App installation token for cross-repository PRs and automated merges so the workflow chain runs without manual approval prompts caused by automation credentials. Pin the PR head being merged, serialize Oracle deployment, and leave failed or conflicting PRs unmerged. Required checks apply to the current revision, not an earlier successful commit.

## Maintenance and override

The confirmed daily window is **09:00–10:00 UTC**, fixed year-round. This is 04:00–05:00 Detroit time in winter and 05:00–06:00 in summer. Only `iac-oracle` automated merges/deployments wait; application and reusable base PRs need not wait.

A scheduled Actions workflow in the downstream repository selects eligible passing Oracle PRs during the window. Do not enable unconditional native auto-merge on those PRs outside the window. Recheck actual time before automated merge and before host mutation: Actions schedules can run late. A run that misses the deployment window leaves a recorded pending release for the next window; the scheduler must retry pending releases even when their PR already merged. Define a deployment time budget so new routine work does not start too close to closing. Finish recovery if an already-started deployment fails rather than abandoning the host at the cutoff.

An authorized owner push to Oracle `main`, including a deliberate history rewrite, is an immediate-release override of the time restriction. It still runs runtime validation before Ansible. Force-pushing is not required for this override; an ordinary push is enough. Distinguish this trusted owner action from the automation bot's scheduled merges. No mandatory manual production approval is part of the default flow.

## Secrets

Oracle Secrets/Vault is the source of truth. Oracle access credentials are supplied through GitHub Actions secrets. Ansible runs in Actions and orchestrates runtime-input refresh at each deployment. Usernames and authorized public keys also arrive at provisioning/deployment, not during image build. The deployment account may start the [root-owned systemd deployment unit](restricted-deployment.md) through narrowly scoped polkit; it has no sudo, direct privileged bootc, general root Ansible execution or personal-account administration. The personal account is emergency break-glass access with separate keys. Initial provisioning seeds a root-owned host-only bundle for the first-boot bootstrap service, avoiding a dependency on an initial SSH session. Controller private keys never enter that host bundle.

The outside-host diagram explicitly permits the simple first implementation: the Actions runner retrieves the OCI secret bundle, Ansible validates/maps its contents and uses the planned restricted host interface to create or update permitted Podman secrets over SSH, then recreates affected containers or reboots as appropriate. Quadlets reference the named Podman secrets as environment variables. Keep values out of image layers, Git, artifacts and logs; use Ansible `no_log` for sensitive operations. Test PRs with isolated test secrets, not production credentials.

A JSON bundle does not automatically become multiple environment variables: define a schema mapping bundle fields to named Podman secrets and each consuming variable. Also define missing-field behavior, replacement/removal behavior, and how host systemd services consume credentials separately from container secrets. Capture secret version and compatibility when a rollback needs older application settings.

A host-side OCI retrieval helper remains an option if it materially helps later. No separate vault-style daemon or custom provider is required for the initial design. In the runner-fetch approach, long-lived OCI access credentials need not be installed on the host. Podman secrets and application data are explicit mutable state outside the bootc image; the Ansible account does not make the entire host filesystem read-only.

## First release and recovery

Include every current service in the first replacement release, using the runtime diagram as the initial list and inventory to find omissions. Replace the implementation without requiring parity with every legacy automation mechanism.

Test the whole stack before deployment: startup, application endpoints, database connections, telemetry, ingress/security integration, secrets, boot/reboot, upgrade and rollback. Use representative data and load on a booted VM matching the production architecture and resource constraints for capacity claims. Local Apple container tests assist development; they do not establish Oracle boot or full production capacity.

For this first release, the owner accepts complete data loss and extended unavailability. Data migration, backup restoration and a tight recovery-time objective are not cutover blockers. Persistent volumes should still have deliberate names and locations so they can be backed up later; acceptance of data loss is not an instruction to erase existing data during inventory.

Regular Podman volume backups, including MongoDB-consistent backups and restore exercises, are future work. The outside-host diagram proposes Cloudflare R2 as the destination. Confirm its retention and credentials when implementing that phase. Do not impose the earlier proposed Oracle-only backup destination or restore gate on the first release.

## Remaining implementation questions

- Oracle shape/architecture, capacity, boot/install path, SSH identity and console recovery.
- Which settings are truly universal across other hosts (hostname, time zone, public keys, protection and telemetry defaults need deliberate classification)?
- Whether User Gateway/API Gateway are conceptual Traefik entrypoints or separate products; DNS proxying, TLS termination and access policy on 8080/8443.
- Secret bundle schema, required names, rootful/rootless Podman ownership, rotation and host-service credentials.
- GitHub App setup, required-check rules, scan thresholds, update classes eligible for auto-merge and exact release/retry bookkeeping.
- Terraform state/backend ownership; current deployment/service evidence and complete service list.

These are investigation and implementation choices; the overall vision is established.

## Deferred wishlist

Future shared health reports, website status/documentation, Cloudflare protection, SSO and iOS widgets are tracked in the [deferred backlog](backlog.md). They do not expand first-release scope. Refer to the frontend domain as `FRONTEND_DOMAIN`; its actual value is secret.

## Implementation references

- [GitHub scheduled events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule): scheduled runs and timing limitations.
- [GitHub workflow chaining](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow): GitHub App tokens and event behavior.
- [Oracle secret content retrieval](https://docs.oracle.com/en-us/iaas/Content/secret-management/Tasks/get-secrets-contents.htm).
- [Quadlet Secret option](https://docs.podman.io/en/latest/markdown/podman-systemd.unit.5.html#secret): named secrets as files or environment variables.

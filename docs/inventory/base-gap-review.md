# Initial base and CI gap review

Observed 2026-12-02. Scope: local source comparison, not live deployment verification. The current `iac-bootc` is a minimal foundation, not a replacement with equivalent service coverage or an implementation of the agreed shared CI flow.

## Evidence and provenance

| Source | Revision / state | Relevant paths |
| --- | --- | --- |
| `iac-ansible` | `c56c2d6d8c0f2ca22d5bddfe2278aea4952a47ec`, clean, branch `feat/geoip-keys` | `roles/configure/tasks/*.yml`, `roles/deploy/tasks/main.yml`, `roles/maintain/tasks/*.yml`, `playbooks/*.yml`, `.github/workflows/deploy-{dev,prod}.yml` |
| `iac-cd` | `a55975377ddee1f1437cc04b61aa14788092b19b`, clean, branch `fix/mongo-is-incredibly-annoying` | Application/monitoring/storage/operations Compose definitions and `.github/workflows/on-{push,merge}.yml` |
| `iac-ci` | `64875ba8b93bd3aea565a17231b63d9a07a93f51` plus uncommitted changes, branch `feat/npm-fixes` | `.github/workflows/reusable-on-push.yml`, `reusable-on-merge.yml`, `reusable-automerge.yml`; first two and caller `on-push.yml` are dirty |
| New `iac-bootc` | Unborn independent repository; inspected files untracked | `Containerfile`, `rootfs/etc/ssh/sshd_config.d/00-iac-key-only.conf`, `scripts/check-image.sh`, `.github/workflows/image.yml` |
| Archived bootc experiment | Preserved working files, no claimed deployed revision | Ignored `local/repository-backups/iac-bootc-experiment-20261203T011641Z/`, including its nested `iac-ansible/roles/deploy/tasks/` and `iac-bootc/Containerfile` |

The CI comparison below uses the current local working files, including their uncommitted edits. It does not establish what `iac-ci/main` on GitHub currently runs.

## Host and deployment coverage

| Previous behavior | Current new base | Intended disposition |
| --- | --- | --- |
| Package/container runtime provisioning | Fedora bootc, Podman/Quadlet, Python/SELinux bindings, SSH, sudo and firewalld present | Foundation exists; this does not reproduce the old package/tool list or runtime configuration |
| SSH/account policy | Password and interactive login disabled; public-key authentication required | Named administrator, aliases/groups, authorized keys, sudo policy and deployment identity still missing |
| Hostname, hosts entries, MOTD and command helpers | No corresponding project policy | Classify universal defaults versus provisioning/role-specific inputs before implementing |
| Firewall and CrowdSec bouncer | firewalld enabled; no project-specific equivalent of the previous UFW rules/bouncer integration | Define universal protection and Oracle-specific ingress rules; enabling firewalld alone does not establish rule parity |
| Alloy, probes and GeoIP/MaxMind integration | Absent | Decide universal components and Oracle-specific configuration; implement/test required monitoring behavior |
| DDClient and WARP | Absent | DDNS remains a role decision; WARP is explicitly deferred pending the routing decision |
| Swap policy | No explicit project policy | Old Ansible disables swap; decide whether that remains universal and account for Fedora swap mechanisms |
| Service deployment | No application, monitoring or database Quadlets | Required in `iac-oracle`; every first-release service remains outstanding |
| Secret retrieval and application | No OCI retrieval, bundle validation or Podman secret injection | Required in Actions/Ansible for the Oracle deployment; Bitwarden from the original source is replaced by Oracle Vault |
| OS image application and recovery | Automatic bootc updater masked; no deployment playbook | Implement controller-side Ansible stage/apply/reboot/verify and recovery path |
| Maintenance | No runtime journal retention, container/image cleanup or maintenance workflow | Translate the required behavior to the image/Actions model; no host package upgrades or ansible-pull reconciliation |
| Operation notifications | No deployment/maintenance notifications | Explicitly decide what to retain; do not silently assume the old webhook behavior exists |

The archived bootc experiment contains tasks for OCI bundle retrieval/validation, Podman secret rotation, bootc staging, reboot, digest verification, service readiness, journal cleanup and Podman pruning. Those files were preserved, not carried into the fresh image. Their presence is not proof they were deployed or tested. They can inform the replacement without restoring the old nested repository layout.

Docker Compose, Debian apt/pip bootstrapping, Bitwarden and host-side ansible-pull are mechanisms to replace, not parity requirements. WARP and backups are deferred by the accepted scope. Required service outcomes and universal host settings still need implementation; the minimal image is not yet an installable replacement for the old environment.

## CI convention comparison

| Concern | Current local `iac-ci` convention | New standalone base workflow |
| --- | --- | --- |
| Workflow ownership | Thin callers use reusable on-push/on-merge/automerge workflows | Self-contained build/scan logic; no `iac-ci` calls |
| Test stage | Builds `Dockerfile` target `test` | Builds `Containerfile` target `test`, with bootc-specific checks |
| Runtime candidate | Builds and publishes `ci-<source-tree-hash>` while running checks | Builds local runtime archives and scans each native architecture; publishes candidates only on main |
| Merge behavior | Promotes the existing source-tree candidate to commit/latest/optional version tags | Rebuilds on main, then publishes candidate commit tags |
| Required checks | CodeQL language detection, CodeQL, filesystem scan, test build, runtime scan, stable `Required` aggregation | Image build/configuration checks and runtime vulnerability scan; no equivalent aggregate/source scan |
| Multi-architecture build | Docker Buildx/QEMU, amd64 and arm64 | Native Podman runners, amd64 and arm64 |
| Caching | GitHub Actions test/runtime build caches | No explicit cross-run build cache |
| Deployment handoff | GitHub App updates YAML image references in `meyersa/iac-cd` and opens/updates a deployment PR | No downstream PR or base-digest update |
| Auto-merge | Same-repository Dependabot / `meyerstk[bot]` PRs enable squash auto-merge | No auto-merge workflow |

Both use test/runtime targets, GHCR, two architectures and a fixable HIGH/CRITICAL vulnerability gate. This is partial conceptual alignment, not alignment with the CI repository's implementation or artifact-promotion model.

Calling the existing reusable workflow unchanged would not solve it: it assumes `Dockerfile`, language detection fails when no Python/JS source files exist, and the deployment updater targets `iac-cd` YAML references rather than `iac-oracle` Quadlets/base references. Also verify direct-main behavior: the existing promotion path expects a preexisting source-tree candidate, which an unchecked direct push may not have.

## Updated implementation direction

After this review, the user chose to standardize the new workflow in `iac-bootc` first and move it to `iac-ci` later. The ownership difference is therefore intentional during this phase; candidate identity/promotion, checks, direct-main handling and the downstream PR handoff still need to be established. The [Ansible-derived checklist](ansible-checklist.md) now tracks the host/deployment work.

## Next implementation work

1. Establish the universal host-policy checklist from source and the user's other hosts. Assign Oracle-specific services/configuration to `iac-oracle`; keep deferred items out of first-release gates.
2. Establish the bootc build/test/scan and release conventions locally in `iac-bootc`, including digest outputs, tested-artifact handling, direct-main behavior, required checks and downstream updates.
3. Once that implementation is established, extract common behavior into `iac-ci` and make consumers thin callers. Preserve the existing dirty CI working files.
4. Add Oracle Quadlets, Oracle Vault/Podman secret deployment, image apply/verification, maintenance-window automation and booted full-stack tests.

No downstream source was modified during this review. Findings should guide a fresh implementation, not a wholesale port of old Ansible roles.

# Replacement plan

Date: 2026-12-02. The [accepted vision](vision.md) and [delivery decision](decisions/0003-image-delivery-and-first-release.md) define scope and policy. This is a fresh implementation: required services carry forward, while old Ansible/CI/CD mechanisms are reference material.

Additional future goals are tracked in the [deferred wishlist](backlog.md); they do not block the known implementation or initial release.

Progress: phase 0 is complete locally. Workspace validation uses `scripts/check.sh`; no workspace workflow, Containerfile or DevContainer is configured. The organizing repository has no remote. `iac-bootc` has independent local history and its intended origin, not yet published. No `iac-oracle` repository has been created by this setup. The initial reusable Fedora 45 bootc base has been created and checked locally as an arm64 development image, independently of Oracle workload inventory; see [the base-image choice](decisions/0004-fedora-bootc-base.md). Service inventory and host provisioning remain outstanding. The [base and CI gap review](inventory/base-gap-review.md) records missing host behavior and the standalone workflow's differences from `iac-ci`; the new base is not yet a complete replacement. The [deployment-input decision](decisions/0006-deployment-inputs.md) records the first base-checklist slice: explicit SSH-only default firewall, private runtime-input directories and image-era MOTD, with first-boot identity provisioning and the [unit-only deployment boundary](decisions/0007-systemd-bootstrap.md) now implemented/tested locally. Disposable real-systemd authorization checks also pass. Oracle provisioning, booted-VM/SELinux validation, credential injection and the full boot/release chain remain outstanding.

## 0. Organizing workspace

Maintain agent context in `.agents/` with root `AGENTS.md`, documentation and draw.io sources under `docs/`, ignored downstream checkouts, safe checkout tooling and one local Bash check. Preserve existing downstream files. No live infrastructure changes in this phase.

Completion: manifest/ignore rules, local checks, editable diagrams and accepted project direction are available.

## 1. Inventory the services and operating constraints

Use the [Ansible-derived checklist](inventory/ansible-checklist.md) to track retained outcomes, role ownership, deliberate replacements and implementation evidence.

Start with `iac-ansible`, `iac-ci`, `iac-cd` and `iac-github`; inspect preserved `iac-bootc` experiments separately from deployed-state evidence. Trace workflow triggers, reusable calls, host configuration and deployments. Reconcile source with read-only GitHub, Oracle, Cloudflare and UptimeRobot evidence.

Include every current service in the first release. Record image/version, CPU/memory/storage needs, ingress, dependencies, secret names, data locations and health expectations. Data loss is acceptable initially; capture storage layout for future backups without requiring migration or restoration. Identify universal settings across the user's other hosts separately from the Oracle app-server role. Establish Oracle architecture/shape, disk/boot constraints and recovery access. Host identity values arrive at deployment, with initial identity setup separated from the [restricted routine-deployment interface](restricted-deployment.md).

Completion: evidence-backed current-state diagrams, complete service register, deployment ownership and unknowns. Absence from source alone is not grounds to retire a live service.

## 2. Establish replacement ownership and automation

`iac-bootc` owns the reusable universal Fedora base. `iac-oracle` owns the derived Oracle workload image and Ansible deployment entry point. Establish the new image automation inside `iac-bootc` first and extract it to `iac-ci` later; do not make the CI migration a prerequisite for base-image work. Decide Terraform location and locked/recoverable state storage; prioritize importing existing GitHub resources without destructive replacement. Oracle and Cloudflare Terraform follow as their ownership is established.

Establish a scoped GitHub App identity for cross-repository PRs and merge-triggered workflows. Define required tests/scans, eligible auto-merge update types and trusted owner timing overrides. Automated app/base PRs can merge after checks; only Oracle PRs wait for **09:00–10:00 UTC daily**. Implement scheduled eligible-PR merges, late-run time checks and pending-release retries in downstream repositories. No production manual-approval gate is required by default.

Completion: repository/rules/state ownership, tested event chaining, explicit source/digest tracking and a reproducible initial Oracle Fedora bootc installation path. No workspace Actions workflow is needed.

## 3. Build the base and complete workload image

Start from a selected bootc-compatible Fedora release/digest. Build universal packages, runtime prerequisites, access and host-protection defaults into `iac-bootc`. Put Oracle-specific applications, monitoring/storage/operations Quadlets and configuration into `iac-oracle`, deriving from the pinned base digest. Keep SELinux enforcing and document all mutable state outside the image.

Application/base PRs build the test target and scan; eligible successful PRs auto-merge. Main builds/publishes the verified runtime digest and updates an Oracle PR. Oracle PRs test/scan the complete deployable stack. Explicitly invoke test targets: a sibling runtime stage does not establish that a test target ran. Verify the actual runtime artifact after it is built; pin workload and base references by digest.

Oracle Vault is the secret source. Use Actions secrets for OCI access and Ansible for deployment-time refresh. The initial proposed path is runner retrieval of the bundle followed by validated mapping to host Podman secrets, exposed through Quadlet environment references. Use test secrets in isolated validation. Decide bundle schema, host-service credential handling and rotation/recreation behavior.

Completion: all required service definitions, image-owned configuration, validated secret mappings and reproducible image outputs. Introduce a downstream custom build image only if actual dependencies justify it.

## 4. Validate boot and the full stack

Use local Apple containers for development on macOS and Podman on Fedora. Actions validates the candidate on a booted VM with the production architecture: first boot, Quadlet/systemd startup, SELinux, ingress, all application health checks, MongoDB, monitoring/security connections, secret injection, reboot, upgrade and rollback. Test representative load within production-like resource limits before making capacity claims.

Choose VM execution based on runner capabilities; an ephemeral Oracle test VM provisioned/cleaned up by Actions is an option if needed. Validate Oracle disk/image boot constraints and GitHub-to-host SSH access. Exercise recovery when networking does not return. Do not require backup restoration or data migration for first-release readiness.

Completion: passing evidence tied to the exact deployable runtime digest and a workable console/OS recovery path. Rebuilt runtime images are retested before deployment, including after direct owner pushes to main.

## 5. Deploy and cut over

During the fixed UTC maintenance window, scheduled automation merges eligible Oracle PRs. Oracle main triggers runtime validation and Ansible in GitHub Actions. Record current/target digests and secret version, refresh the Podman secrets, stage/apply the validated bootc digest, reboot as needed, then verify host and external health. Serialize host mutations and verify release freshness before applying.

Recheck time before automatic host changes; if tests or scheduling run late, leave a pending release for the next window. Authorized owner pushes to Oracle main override timing without bypassing validation. Do not cancel an already-mutating deployment midway to make room for a newer commit. On failure, use tested rollback/console recovery and prevent automatic reapplication of a rejected image. Complete data loss and prolonged unavailability are accepted initially; neither backups nor data migration block cutover.

Completion: every required service is present and validated, UptimeRobot checks availability independently, and all off-image state is documented.

## 6. Retire competing paths and add backups later

After verifying the replacement, retire old host deployment/update mechanisms and redundant resources. Ansible remains the deliberate image-application and secret-injection mechanism in Actions, rather than a general host configuration system. Add Oracle/Cloudflare Terraform imports when ready.

Future work: regular Podman volume backups, MongoDB-consistent snapshots/dumps as appropriate, Cloudflare R2 storage as proposed by the diagram, retention, credentials and restore tests. Define recovery objectives then. Keep current layouts compatible with adding this later.

Completion: one Oracle app-server host, reusable base usable by other hosts, one authoritative release flow and documented operational recovery. Backups are a separate follow-up milestone.

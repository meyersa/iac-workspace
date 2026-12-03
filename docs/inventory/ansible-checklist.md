# Ansible-to-image checklist

Observed 2026-12-02. Source: `iac-ansible` at `c56c2d6d8c0f2ca22d5bddfe2278aea4952a47ec`, clean working tree on `feat/geoip-keys`. This is source-declared behavior, not verification of live hosts or GitHub main. Reviewed configure/deploy/maintain entry points, all configure task files, maintenance tasks, utility notifications and supporting templates/files. Secret values and domain values are excluded.

Use this as the implementation checklist for a fresh replacement. Preserve required service outcomes, not the old repository structure or every old automation mechanism. `iac-bootc` owns universal host policy, `iac-oracle` owns Oracle role configuration/workloads, and Actions/Ansible owns infrastructure mutations. Items marked **proposal** require a policy choice before implementation. Unchecked items are unfinished even where the minimal base already provides part of the behavior.

Workflow direction: establish the image workflow locally in the `iac-bootc` repository first; extract it into `iac-ci` only after the behavior is established. Do not add an infrastructure workflow to this organizing repository.

## Universal host base

| ID | Implementation checklist and completion evidence | Old evidence (relative to `iac-ansible/`) | Current status |
| --- | --- | --- | --- |
| B01 | [ ] Retain the image-owned OS, Podman/Quadlet and controller-Ansible prerequisites. Boot a VM and verify read-only OS mounts, SELinux, runtime availability and absence of competing OS updaters. | `roles/configure/tasks/apt.yml`, `docker.yml`, `pip.yml`; replacement architecture adds bootc semantics | Partial: minimal base has required packages, composefs settings and masked update timer; no VM validation yet |
| B02 | [ ] Declare personal admin and deployment identities, stable ownership, groups and home directories. Test login, sudo, upgrade persistence and file ownership. Keep service accounts attached to their owning component. | `roles/configure/tasks/accounts.yml`, `access.yml` | Partial: first-boot root service provisions distinct identities from a host-only bundle; disposable account tests pass. Real boot/SSH/upgrade verification pending |
| B03 | [ ] Implement one personal login plus a separate deployment account; do not create shared-UID login aliases. | `roles/configure/tasks/accounts.yml` uses `non_unique: true`, shared UID/home and locked alias passwords | Partial: distinct runtime accounts and unique UIDs implemented and tested; boot/upgrade persistence pending |
| B04 | [ ] Declare authorized-key sources and rotation/removal policy. Preserve passwordless authentication through public keys, with key-only SSH configuration and tested provisioning access. Do not bake private keys into layers. | `roles/configure/tasks/access.yml` obtains owner GitHub public keys and a separate automation key | Partial: bundle validation, real key parsing and account/key provisioning implemented/tested in a disposable container. Separate role keys enforced; production rotation/bootstrap integration pending |
| B05 | [ ] Define sudo and deployment privilege boundaries for controller-side Ansible; validate the policy and test both allowed deployment operations and denied unintended access. | `access.yml` grants admin/bootstrap `NOPASSWD:ALL`; `ansible-pull.yml` restricts the old Actions account to a wrapper | Partial: deployment has no sudo; polkit permits only starting `iac-deploy.service`. Break-glass has emergency sudo. Contract tests, disposable sudo-denial checks and real systemd/polkit authorization checks pass; booted-VM/SELinux tests pending |
| B06 | [ ] Ship an explicit baseline firewall policy and verify SSH access plus blocked unexpected ingress on a booted VM. Oracle adds its intended web/API entrypoints. | `roles/configure/tasks/ufw-basic.yml` allows OpenSSH and enables default deny | Partial: explicit `iac-host` SSH-only default zone implemented and image-checked. Derived ports and effective zone/exposure require a booted VM |
| B07 | [ ] Include Alloy and the CrowdSec firewall bouncer as reusable base components. Each derived host role supplies endpoints, credentials and configuration; define startup behavior when configuration is absent. | `roles/configure/tasks/grafana-alloy.yml`, `crowdsec-bouncer.yml`, `accounts.yml` | Decided: shared base components, per-role configuration; neither implemented yet |
| B08 | [ ] Select swap policy and verify it after a reboot, including any swap mechanisms provided by the Fedora base. Translate policy rather than copying the old fstab edit. | `roles/configure/tasks/swap.yml` disables live/fstab swap and removes `/swap.img` | Open: old task states no rationale; recommendation is no universal swap ban, with a measured per-role policy |
| B09 | [ ] Define host identity inputs and consistent hostname/localhost handling, without hardcoding the Oracle hostname in the reusable base. Test a second derived host identity. | `roles/configure/tasks/hostname.yml` | Missing; provisioning/derived-role input |
| B10 | [ ] Decide which diagnostic tools are universal; install selected tools at build time and verify availability. Keep build/control dependencies off the runtime host unless needed there. | `roles/configure/tasks/apt.yml` and `pip.yml`; package review below | Partial: only minimal prerequisites explicitly selected |
| B11 | [ ] Replace the MOTD with accurate image-era operating instructions. Decide whether new helper commands add value; do not advertise removed `ap`/`dc` commands. | `roles/configure/tasks/login-message.yml`, `commands.yml`; `templates/motd.j2`, `ap.sh.j2`, `dc.sh.j2` | Partial: image-era MOTD implemented. New helpers remain undecided; removed `ap`/`dc` commands are not advertised |
| B12 | [ ] Define bounded persistent journal/container logging and test representative log growth. Keep image-build cleanup separate from runtime retention. | `roles/configure/tasks/docker.yml`: 10 MB × 3 JSON log files per container; `roles/maintain/tasks/clean-os.yml`: journal vacuum to 10 MB | Missing; exact new limits need a decision, not automatic copying |

## Oracle host role and observability

| ID | Implementation checklist and completion evidence | Old evidence | Current status |
| --- | --- | --- | --- |
| O01 | [ ] Replace Compose resources with image-owned Quadlets for every first-release service. Verify dependencies, networking, startup, image digests, ownership, persistent mounts and application endpoints. | `roles/deploy/tasks/main.yml`; service contents require the separate `iac-cd` inventory | Missing; `iac-oracle` has not been created |
| O02 | [ ] Split Alloy's generic host collection from Oracle workload probes, MongoDB exporter, credentials and telemetry destinations. Test actual delivery of host/container metrics, journal/container logs and app probes. | `roles/configure/templates/config.alloy.j2`, `files/blackbox.yml`, `tasks/grafana-alloy.yml` | Missing; template mixes generic and workload-specific concerns |
| O03 | [ ] Replace Docker discovery/metrics/log access with a verified Podman-compatible design. Preserve useful labels and GeoIP/security processing where required; do not assume a Docker socket or daemon metrics endpoint exists. | `tasks/docker.yml` exposes daemon metrics on port 9323; Alloy template uses Docker discovery/log sources, Unix/self/blackbox/MongoDB exporters, remote-write and log processing | Missing; no implementation selected |
| O04 | [ ] Configure the bouncer's API URL/key and integrate host firewall enforcement with the Oracle CrowdSec service. Verify a controlled block/unblock and continued deployment access. | `tasks/crowdsec-bouncer.yml`, `templates/crowdsec-firewall-bouncer.j2` | Missing; old template is iptables-oriented and must not be copied without validating the new firewall/runtime |
| O05 | [ ] Define public DDNS requirements and credentials, with per-role domain/hostname inputs. If needed, test public DNS update and service recovery. Keep WARP-specific DDNS out while WARP is deferred. | `tasks/ddclient.yml`, `templates/ddclient.conf.j2`, `ddclient.service.j2`: public and WARP instances, five-minute daemon interval | Decision pending; no DDNS component yet |
| O06 | [ ] Decide how GeoIP data is supplied/refreshed with runtime credentials and persistent storage; verify consumers can use it after reboot/update. | `tasks/grafana-alloy.yml` downloads/extracts MaxMind data only when the file is absent; Alloy log processing references GeoIP | Missing; separate package/image content from credentialed mutable database state |
| O07 | [ ] Define image defaults versus runtime secrets and data ownership for each component, including host systemd services. Use `FRONTEND_DOMAIN` in source/documentation and resolve secret values at deployment. | `roles/deploy/tasks/main.yml` renders templates with restricted permissions; configure templates contain credential references | Missing; environment/bundle schema and consumer mapping needed |

The old Alloy template includes log parsing, labels, filters, derived metrics and GeoIP stages as well as transport. Endpoint reachability alone is not equivalent observability. Docker's old metrics listener and logging limits are source observations, not new exposure/retention requirements.

## Actions and Ansible deployment/maintenance

| ID | Implementation checklist and completion evidence | Old evidence | Current status |
| --- | --- | --- | --- |
| D01 | [ ] Run Ansible on Actions runners with a defined SSH identity and privilege model. Establish trusted host-key handling and test reconnect after reboot. | `.github/workflows/deploy-{dev,prod}.yml`, `ansible.cfg`, `roles/configure/tasks/ansible-pull.yml` | Missing; old workflows SSH-trigger host-side ansible-pull and `ansible.cfg` disables host-key checking |
| D02 | [ ] Retrieve/validate the Oracle Vault bundle and map it to named Podman secrets. Test missing fields, initial creation, rotation/removal, ownership, container recreation and secret-safe logs. | Original source uses Bitwarden in `accounts.yml`, `access.yml`, `pip.yml` and templates; the Oracle replacement is an accepted new requirement | Missing; host-local Bitwarden token/SDK/lookup mechanism is retired |
| D03 | [ ] Apply a validated bootc runtime digest, record current/target release and secret version, reboot when necessary, and verify the active digest plus image-owned services/application health. | `roles/deploy/tasks/main.yml` previously reconciles all Compose projects and recreates changed services; image apply is its replacement | Missing; no controller-side bootc deploy playbook |
| D04 | [ ] Serialize deployments and recover from failed staging, reboot or loss of networking. Test rollback and console recovery without immediately reapplying a rejected image. | Old prod/dev workflows use `cancel-in-progress: false`; old deploy has no bootc rollback | Missing; new lifecycle requirement |
| D05 | [ ] Implement 09:00–10:00 UTC Oracle-only automated merge/deployment, late-run deferral, pending-release retries and authorized owner timing override with checks retained. | `templates/ansible-pull@.timer.j2` previously gives maintenance a host timer with randomized delay and persistent catch-up | Missing; new Actions schedule deliberately replaces the old timer model |
| D06 | [ ] Rebuild/test/deploy updated OS images instead of running host-side package upgrades. Keep the independent bootc update timer disabled. | `roles/maintain/tasks/update-os.yml` performs package and distribution upgrades | Partial: timer masked; rebuild/release chain not finished |
| D07 | [ ] Define bounded journal cleanup and safe Podman image/container cleanup, preserving active/rollback releases and application volumes. Test what cleanup retains and removes. | `roles/maintain/tasks/clean-os.yml`, `clean-docker.yml`: journal vacuum, apt cleanup and Docker prune | Missing; no scheduled maintenance implementation |
| D08 | [ ] Retain an explicit maintenance/reboot operation if still needed and report its result. Test reboot even when no image change is requested. | `playbooks/maintain.yml` supports `REBOOT=true` | Decision pending; choose the new Actions operation rather than recreating host pull playbooks |
| D09 | [ ] Decide operational notification/reporting policy and record release outcome, failure context and affected services without secrets. **Proposal:** Actions summaries/status first; do not silently retain an extra Discord dependency. | `playbooks/{configure,deploy,maintain}.yml`, `roles/utility/tasks/webhook.yml` send start/success/failure webhooks; deploy reports changed containers | Missing; notification channel/required information needs a decision |

## Package and mechanism disposition

| Old mechanism/dependency | Replacement disposition |
| --- | --- |
| Python on host | Retain interpreter and SELinux bindings needed by controller-side Ansible; already in the minimal base |
| Host Ansible, pip/Bitwarden SDK and secret lookup | Ansible/control dependencies belong on Actions; Oracle Vault replaces Bitwarden; no host ansible-pull runner |
| Debian package repositories/keyrings and apt helpers | Retire; choose Fedora packages/build dependencies for selected capabilities |
| Docker daemon, containerd/Compose/Buildx plugins, Docker group permissions | Podman/Quadlet plus explicit service/data/log-access policy; do not recreate a broad Docker access group by habit |
| Git checkout and Jinja rendering on production | Image builds own nonsecret files; deployment injects runtime secrets; no live source checkout required |
| Cron | Prefer image-owned systemd units/timers for runtime jobs and Actions for infrastructure changes; retain cron only for a demonstrated workload need |
| DNS/ping/network tools, curl/wget, htop, editor, unzip, tcpdump/netcat, certificates/GPG | Review purpose individually; choose a small universal diagnostic set rather than blindly translating the apt list |
| Node.js/npm | No demonstrated runtime need in the inspected host tasks; proposal to leave out until a workload requires them |
| Shared admin aliases/groups and `ubuntu` bootstrap user | Explicit identity decision; do not hardcode a cloud-image-specific username into the reusable base |
| Broad systemd-start polkit rule and forced ansible-pull SSH wrapper | Retire with ansible-pull; define controller-compatible deployment privileges instead |
| Compose changed-service detection/recreation | Replace with tested image release and appropriate secret/container lifecycle; retain useful change reporting if selected |

## Deferred, not accidentally forgotten

- WARP installation, MDM configuration, registration/connect, recovery timer, keepalive cron and WARP DDNS: source `tasks/warp.yml`, `files/warp-*`, `files/check-warp-status.sh`, `templates/warp.xml.j2`, `tasks/ddclient.yml`. Deferred by the routing decision; do not carry forward as a universal requirement.
- Volume/MongoDB backups and restore objectives: future milestone; original README describes backup expectations but the inspected configure/deploy/maintain task chain does not implement a regular volume backup job.
- Shared health-report file, public status endpoint, documentation site, SSO and iOS widgets: [deferred backlog](../backlog.md), not current implementation blockers.

## Decisions needed before the next base change

Confirmed: Alloy and the bouncer are shared components configured by each derived host role; use one personal login and a separate deployment account, without shared-UID aliases. Swap remains open, with the recommendation below. Usernames/public keys are confirmed deployment-bundle inputs. The [restricted interface](../restricted-deployment.md) is now a root systemd service started through polkit, without deployment sudo. The personal identity is emergency break-glass with distinct keys. First-boot identity creation is implemented; Oracle disk seeding, real access/upgrade verification and rootful/rootless workload ownership still need work. Diagnostic tool selection, journal limits, DDNS need and notification preferences can be resolved per component without blocking the checklist itself.

## Swap: recommendation, not an inherited requirement

The old `swap.yml` records what to disable but not why. Do not infer that the old setting is a Podman or bootc prerequisite. Podman documents per-container memory/swap controls, so a blanket host swap ban is not required by the container runtime model.

Reasons to disable disk swap can include avoiding severe disk thrashing or choosing prompt failure over long latency when a workload exceeds memory. The tradeoff is less room to absorb memory pressure. Zram is a separate option: it uses compressed RAM rather than disk-backed swap; it does not create unlimited memory. Fedora's zram design describes its responsiveness and memory-pressure tradeoffs.

**Recommendation pending confirmation:** do not add a universal `swapoff`/`swap.target` mask to the base. Determine existing base behavior, then select and test a bounded policy per host role using actual RAM, workload limits, latency and out-of-memory behavior. Zram is worth evaluating for the Oracle lab; disk swap and its size need a separate decision. No swap setting was changed for this review.

References: [Fedora swap-on-zram design](https://fedoraproject.org/wiki/Changes/SwapOnZRAM), [Podman memory/swap controls](https://docs.podman.io/en/stable/markdown/podman-run.1.html#memory-swap-number-unit).

## Suggested implementation order

1. Account/SSH/sudo and baseline firewall policy, with an isolated VM proving access survives reboot and upgrade.
2. Agreed universal swap/tooling/MOTD defaults and shared component placement.
3. Oracle-specific observability/security/DDNS and complete service inventory/Quadlets.
4. Controller Ansible secret injection, image application, verification/recovery and scheduled maintenance.
5. Establish and prove the image workflow in `iac-bootc`; only then extract reusable behavior to `iac-ci`.

This checklist does not authorize copying roles wholesale, changing live hosts or reviving deferred services. No downstream implementation was modified while producing it.

## Base implementation progress: first slice

The `iac-bootc` source now contains an explicit SSH-only default firewall zone, image-owned MOTD and tmpfiles definitions for private runtime-input/release directories. Image checks exercise directory creation/permissions and firewall configuration alongside the existing SSH/bootc checks. No real secret/account values are included. The subsequent [systemd bootstrap implementation](../decisions/0007-systemd-bootstrap.md) adds generated runtime identities, emergency-only sudo and the constrained service entry point; routine deployment receives no sudo. Detailed validation is recorded in [the deployment-input decision](../decisions/0006-deployment-inputs.md). Account/access boot validation and the remaining host-service components are the next base work; no checkbox requiring a booted VM is marked complete on container evidence alone.

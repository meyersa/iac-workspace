# Host update and bootstrap boundary

Date: 2026-12-02. The user selected root-owned systemd units instead of granting direct sudo access to a deployment helper or bootc. Source implementation is in `iac-bootc`; production delegation/boot behavior still needs VM validation.

## Current target: host-owned updates

[Decision 0008](decisions/0008-host-pull-delivery.md), accepted 2026-12-04, replaces routine SSH/Ansible push with a root-owned systemd timer/updater. The image owns executable code, trust rules and permitted release sources; per-host configuration selects the schedule. The updater resolves a promoted channel to a digest, validates eligibility, retrieves compatible Vault inputs locally, stages/activates within the host window and verifies booted state/health after reboot. Oracle keeps 09:00–10:00 UTC; merges/publication are independent. Persist pending/failed/active digest state and optional GitHub feedback across reboot.

Keep first-boot host-only input seeding and separate emergency keys. The existing deployment SSH identity, inbox and polkit start rule below describe the previous local implementation; review removal or deliberate manual-only retention in downstream work. Do not assume they are needed for polling. Keep apply disabled until the full host authentication, release verification, secret activation and recovery path passes VM validation.

## Previous implemented model

```mermaid
flowchart LR
  Vault[Oracle initial bundle] --> Runner[Actions: extract host-only input]
  Runner --> Seed[Provisioner: root-owned bootstrap JSON in persistent /var]
  Seed --> Bootstrap[iac-bootstrap.service: root, first boot]
  Bootstrap --> Emergency[Break-glass account: emergency admin key]
  Bootstrap --> Deploy[Deployment account: no sudo]
  Deploy --> Request[Fixed request JSON in deployment inbox]
  Deploy -->|polkit: start this unit only| Unit[iac-deploy.service]
  Request --> Unit
  Unit --> Validate[Root-owned schema, repository and signature policy]
  Validate --> Bootc[Root bootc stage/apply]
```

The break-glass identity is reserved for emergencies. It has root-capable sudo and its own keys. The routine deployment identity is separate, has no sudo, and may not administer the emergency account. The bootstrap bundle rejects reuse of the same public key for both roles.

Only public keys and host identity fields enter the host bootstrap file. The deployment private key stays with Actions/Vault; the break-glass private key stays separately with its owner. Placeholder and generated test bundles are documented in `iac-bootc/docs/bootstrap.md`; the contract is defined by `iac-bootc/examples/oracle-bundle.example.json` and tested validators.

## Bootstrap

The initial provisioner places host-only JSON at root-owned mode-0600 `/var/lib/iac/bootstrap/bundle.json`. Enabled `iac-bootstrap.service` reads it after runtime directories exist, provisions both accounts, and completes before SSH. A completion marker makes this first-install identity setup one-time. No network fetch or initial SSH session is needed by that service, but the provisioner must deliver the bundle to the installed persistent filesystem first. The Oracle disk/provisioning path is still to be implemented.

Root-only bootstrap state prevents routine deployment from renaming accounts, adding emergency keys or modifying sudoers. No extra shared-UID login names are created. The deployment account is assigned only its normal primary group plus `iac-deploy`; it is not an administrator. Its SSH group policy disables forwarding, PTY and user rc execution.

## Deployment entry point

The account can write a mode-0600 request to `/var/spool/iac-deploy/request.json` and start exactly `iac-deploy.service`. The shipped polkit rule denies all other privileged polkit actions for that control group. It does not grant general service management, stop/restart, unit installation, root shell, rootful Podman or direct root bootc. Ansible uploads data and starts the unit without general `become`.

The root service uses a fixed executable/arguments and reads a fixed inbox path. It accepts only the versioned request fields (`schema_version`, `request_id`, `operation`, `image`), enforces file ownership/mode/size/type, rejects symlinks/hardlinks/extra fields, and validates exact digest/repository identity. An image-owned host-role policy controls allowed images and activation; an explicit signature policy is required and passed to bootc for enforcement. The generic base disables deployment entirely. Bootstrap/deployment share a lock; unrelated staged images and changed reuse of an existing request ID are rejected.

An approved image can contain privileged code, so trusted publishing/signature policy is part of the boundary. A restricted systemd start permission alone would not make arbitrary image inputs safe.

## Previous interface and remaining integration

OS staging/apply is implemented behind the closed-by-default policy. OCI retrieval and initial disk seeding, signing configuration, workload-secret/host-credential materialization, host schedule enforcement, post-reboot verification and rollback orchestration are not yet wired together. Keep apply disabled until these are ready. A reboot can interrupt the systemd job; recorded intent and a new reviewed retry request are not substitutes for checking the actual booted digest.

Normal deploy requests cannot change bootstrap identities or write arbitrary service configuration. Future secret updates need a constrained per-role schema and compatible activation/rollback behavior; do not extend the request into a generic root file writer. The new routine path is image polling through a root-owned service, rather than fetching and running Ansible playbooks. Actions publishes validated artifacts; the host owns activation.

See [runtime configuration](runtime-configuration.md), [the base checklist](inventory/ansible-checklist.md) and [the bootstrap decision](decisions/0007-systemd-bootstrap.md).

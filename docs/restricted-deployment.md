# Systemd deployment and bootstrap boundary

Date: 2026-12-02. The user selected root-owned systemd units instead of granting direct sudo access to a deployment helper or bootc. Source implementation is in `iac-bootc`; production delegation/boot behavior still needs VM validation.

## Selected model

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

## Remaining release integration

OS staging/apply is implemented behind the closed-by-default policy. OCI retrieval and initial disk seeding, signing configuration, workload-secret/host-credential materialization, maintenance-window enforcement with authenticated owner-trigger handling, post-reboot verification and rollback orchestration are not yet wired together. Keep apply disabled until these are ready. A reboot can interrupt the systemd job; recorded intent and a new reviewed retry request are not substitutes for checking the actual booted digest.

Normal deploy requests cannot change bootstrap identities or write arbitrary service configuration. Future secret updates need a constrained per-role schema and compatible activation/rollback behavior; do not extend the request into a generic root file writer. This does not reinstate host-side Ansible Pull: Actions remains the orchestrator and the unit is the narrow privileged host operation.

See [runtime configuration](runtime-configuration.md), [the base checklist](inventory/ansible-checklist.md) and [the bootstrap decision](decisions/0007-systemd-bootstrap.md).

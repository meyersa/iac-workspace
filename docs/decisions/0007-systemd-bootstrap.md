# 0007: First-boot systemd bootstrap and unit-only deployment access

Date: 2026-12-02. Status: accepted user direction; implemented source and tests, production boot/provisioning verification pending. Supersedes direct sudo delegation proposals in decision 0006.

Delivery update, 2026-12-04: [decision 0008](0008-host-pull-delivery.md) supersedes push rollout, runner-side secret injection, Oracle merge timing and owner-push activation overrides below. Retained bootstrap/security and first-release constraints still apply. Implementation evidence below describes the previous interface.

Use root-owned `iac-bootstrap.service` for initial identities and root-owned `iac-deploy.service` for routine image requests. The deployment account may start the latter exact unit through polkit. It has no direct root bootc or sudo access and cannot manage other units. The owner account is emergency break-glass administration, with separate SSH keys and root-capable sudo, not the release credential.

Initial usernames/public keys come from a host-only bundle provisioned root-owned in persistent storage before first boot. The Oracle envelope separates `host` from `controller`; a private deployment SSH key belongs only in `controller` for Actions. Break-glass private keys are kept separately. The bootstrap rejects key reuse across identities and does not reapply identities on ordinary boots.

Commit a placeholder example that describes the Oracle value and a generator for ignored, disposable test bundles/keypairs. The base never includes generated key material. Version 1 covers identity bootstrap; workload credential schema/injection remains a later explicit contract.

Routine requests are fixed-schema, fixed-path, digest-pinned and bound to image-owned repository/signature policy. Generic base deployment is disabled, and apply is separately disabled. A derived host role must configure trust and release behavior before using the service. Credential injection, Oracle provisioning, booted-VM/SELinux verification, timing and full post-boot/recovery integration remain outstanding.

See [the interface](../restricted-deployment.md) and the usage documentation at `iac-bootc/docs/bootstrap.md` in the downstream source.

## Local validation

Observed 2026-12-02 in the independent `iac-bootc` working tree (uncommitted implementation, no published revision): the Apple-container test target passes 21 Python tests, image lint/configuration checks and real disposable-account bootstrap/privilege checks. The shipped polkit rule also passes a JS authorization harness. A separate running systemd container automatically executed first-boot bootstrap; `tests/check-systemd.sh` verified deployment can start the exact unit while stop/restart, SSH-unit control, privileged exec and sudo are denied. The invoked deployment unit rejected the disabled generic policy as intended. These are isolated local checks, not Oracle live-state evidence or proof of bootc upgrade/rollback or SELinux behavior. GitHub Actions execution is pending repository publication.

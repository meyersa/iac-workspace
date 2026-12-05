# 0006: Deployment inputs and restricted privilege boundary

Date: 2026-12-02. Status: accepted user choices; interface design and first base implementation slice in progress.

Delivery update, 2026-12-04: [decision 0008](0008-host-pull-delivery.md) supersedes push rollout, runner-side secret injection, Oracle merge timing and owner-push activation overrides below. Retained bootstrap/security and first-release constraints still apply. Implementation evidence below describes the previous interface.

Supply personal/deployment usernames and authorized public keys at deployment from the host-role secret bundle. Do not embed those values in the base. Secret-dependent host/service configuration also belongs in deployment/runtime state, coordinated around bootc staging and activation by Actions/Ansible.

Design a restricted deployment interface before adding sudo delegation. The routine account is not granted passwordless general root access. Initial bootstrap/identity administration remains separate so routine deployment credentials cannot elevate themselves by rewriting the personal admin account or sudoers. The [interface design](../restricted-deployment.md) is a proposal, not installed functionality; exact implementation and personal-admin policy remain pending.

The base default firewall allows SSH application ingress; derived images add their service ports. An image-owned `iac-host` zone and its selection are implemented. Explicit network-interface zone assignments and actual packet behavior must be verified in a VM.

The base also declares private runtime input/release directories with systemd tmpfiles and ships an image-era MOTD. No secret values, account names/keys or broad sudo rules are included. Shared Alloy/bouncer installation and configuration still remain to be implemented. Swap remains configurable/open; no blanket swap ban is added.

[Runtime configuration](../runtime-configuration.md) explains the split: bootc owns the OS image, Podman handles container secrets, and host systemd services need systemd credentials or restricted native configuration. `/etc` identity/configuration and `/var` credentials/data are intentional mutable state and are not automatically rewound with an OS rollback.

## Validation

The new test target passed on Apple containers (arm64): required packages, composefs/sysroot settings, key-only SSH, explicit default firewall zone and offline configuration validation, tmpfiles-created directories with root ownership/mode 0700, and service enablement. bootc lint passed 14 checks, skipped one and reported no warnings. The runtime image `local/iac-bootc:base-checklist` also built successfully (arm64 OCI index `sha256:5216b4a6c17adf690b605903f77572a4e3056d8a816c202df538056b2a6db2fa`) and passed these checks in a disposable network-disabled container. ShellCheck and workspace checks passed. These checks do not prove boot-time network policy or the unimplemented privilege interface.

# 0004: Start from Fedora bootc

Date: 2026-12-02. Status: initial implementation choice in response to the request to create the reusable base.

Use the Fedora bootc base directly for the custom image. Fedora CoreOS is also an image-based container OS, but adds stream management, Ignition provisioning, platform integration and automatic-update tooling. Our custom Containerfile, Actions release pipeline, derived host-role images and Ansible-controlled deployment fit the direct bootc foundation. CoreOS's own FAQ identifies direct Fedora bootc as an option when more customization is needed.

Initial upstream: `quay.io/fedora/fedora-bootc:45@sha256:8837717a65f1f0e9f7ed5ae930e0ac1d150b481813637a82684277061947521f`. The Fedora 45 multi-architecture manifest was verified against Quay on 2026-12-02. Track future updates through explicit base-digest changes and tests, rather than a floating latest tag.

Preserve upstream composefs (`enabled=yes`) and read-only sysroot configuration. The booted OS is image-owned/read-only; `/etc` and `/var` retain their normal persistent writable semantics. No transient writable root is enabled. Do not claim that a container smoke test proves deployed filesystem immutability: confirm mounts and attempted writes in a booted-VM test. Transient `/etc` remains a later design decision after identity, provisioning and secret storage are established.

The fresh `iac-bootc/Containerfile` adds only universal container-host and Ansible prerequisites, key-only SSH policy, and image-owned service enablement. It masks the competing bootc automatic-update timer. It contains no Oracle workloads or credentials. Named administrator/public keys and initial host provisioning remain to be defined before installation.

Previous experimental working files were moved intact to ignored `local/repository-backups/iac-bootc-experiment-20261203T011641Z/`; the independent repository's `.git` remains in place. The new candidate workflow is local and has not run on GitHub: authentication works, but the intended `meyersa/iac-bootc` repository does not yet exist. Candidate image scans and multi-architecture builds are prepared; booted-VM validation, shared `iac-ci` integration and the downstream Oracle PR chain remain implementation work.

References: [CoreOS/Fedora bootc relationship](https://github.com/coreos/fedora-coreos-docs/blob/main/modules/ROOT/pages/faq.adoc#how-does-fedora-coreos-relate-to-fedora-bootc), [bootc filesystem](https://bootc.dev/bootc/bootc-filesystem.7.html), [Fedora 45 release](https://fedoramagazine.org/announcing-fedora-linux-45/), [Quay image tags](https://quay.io/repository/fedora/fedora-bootc?tab=tags).

## Local verification

On 2026-12-02, the arm64 development image built successfully with Apple's container runtime as `local/iac-bootc:dev`, OCI index digest `sha256:48ffaf897f8ad79c6d8c922625fef3c28cde6a338698e68357cd8cef077045f0`. The test target also built successfully. Checks against the final runtime artifact passed with networking disabled: required packages, composefs/sysroot settings, Quadlet generator, effective public-key-only SSH policy and service enablement. `bootc container lint` reported 14 checks passed, one skipped and no warnings. ShellCheck, workflow YAML parsing and the organizing workspace check passed.

This is a development OCI image, not a published or boot-tested production release. The amd64 build, vulnerability scans, Actions execution, VM boot/upgrade/rollback and Oracle installation have not yet run. The candidate workflow is prepared to build/scan both architectures once its GitHub repository is bootstrapped; its shared `iac-ci` and Oracle PR-chain integration remains outstanding.

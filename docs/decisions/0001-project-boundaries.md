# 0001: Workspace and execution boundaries

Date: 2026-12-02. Status: accepted project constraints; implementation choices remain provisional.

The organizing repository tracks plans, diagrams, decisions, reusable agent context, and tools to acquire downstream source. Existing downstream checkouts remain ignored at their current paths. Preserve working files. The user subsequently authorized reinitializing `iac-bootc` as an independent repository; see [decision 0002](0002-replace-infrastructure.md).

Terraform/provisioning and production image build/validation/publication execute in GitHub Actions in the downstream implementation repositories. Under [decision 0008](0008-host-pull-delivery.md), hosts initiate routine image activation and Vault-input refresh on their own schedules; the earlier Actions-push deployment boundary is superseded. Workspace validation stays in one local Bash script, `scripts/check.sh`, without a GitHub Actions workflow. Local builds and isolated tests use Apple's container runtime on macOS and Podman on Fedora when needed. This organizing repository has no Containerfile. Add a DevContainer under `.devcontainer/` only after a concrete need is established; none is currently configured. Use `.agents/` as the sole agent context folder, with root `AGENTS.md` instructions.

The target is one Oracle production host running Fedora bootc with Podman. GitHub provides automation and artifact/image storage; UptimeRobot provides external availability monitoring. Cloudflare remains subject to inventory and simplification. Upstream image/package sources are supply-chain dependencies, distinct from hosted runtime infrastructure.

Terraform ownership starts with GitHub. Import existing resources into a deliberately chosen state backend before applying; do not replace repositories to establish ownership. Oracle and Cloudflare follow when their resources and owners are understood.

A single host intentionally has maintenance downtime and one failure domain. The later [first-release decision](0003-image-delivery-and-first-release.md) accepts data loss and extended downtime and defers backups; Cloudflare R2 is the proposed future destination. GitHub Actions artifacts are test evidence, not the default database backup system.

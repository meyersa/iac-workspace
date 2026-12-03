# Infrastructure workspace instructions

Read `README.md`, `docs/plan.md`, and `docs/decisions/0001-project-boundaries.md` before infrastructure work. This is the organizing repository; downstream directories listed in `repos.json` are ignored, independently versioned worktrees. Check their status and their own instructions before editing. Preserve existing changes. `iac-bootc` is the independent replacement repository; its preserved files and nested historical copies are reference material until explicitly chosen for the new design.

## Project constraints

- Replace the infrastructure with a fresh design. Inventory discovers required services, data and operational constraints; it does not impose adaptation of existing Ansible/CI/CD code, the old repository split, or feature parity. Use independent `iac-bootc` for universal host settings and `iac-oracle` for the Oracle app-server image, workload definitions and deployment entry point. Read `docs/vision.md` for the accepted delivery policy and scope. Reuse individual parts only when they meet the new design.

- Target one Oracle production app-server host (other hosts may reuse the base): Fedora bootc in image mode, with minimal configuration outside the image. Podman is the Fedora workload runtime.
- GitHub Actions executes infrastructure changes: Terraform, Ansible, Buildah, production image builds, and deployment. Local Apple container builds and isolated tests are allowed; no local infrastructure applies or production SSH mutations.
- On macOS use Apple's `container` CLI; on Fedora use Podman. Never substitute Docker or a local Podman VM on macOS. Container smoke tests do not prove bootability.
- Limit external dependencies to Oracle, GitHub (Actions, GHCR, artifacts), UptimeRobot, and Cloudflare where inventory shows an ongoing need. Review additional runtime dependencies rather than silently adopting services.
- Prioritize Terraform ownership of GitHub. Oracle and Cloudflare Terraform can follow after inventory and import planning. Do not apply to existing resources before ownership/state is known.
- Build defaults, units, and nonsecret configuration into images. Document exceptions for identity, secrets, storage, and bootstrap. Pin application images and promoted OS images by digest.
- Use `FRONTEND_DOMAIN` for the frontend domain; its actual value is secret. Keep the deferred goals in `docs/backlog.md` separate from first-release scope.
- Usernames and authorized public keys are deployment inputs, not image-build values. Use the root-owned bootstrap/deployment systemd units described in `docs/restricted-deployment.md`. The deployment account can start exactly `iac-deploy.service` through polkit; give it no sudo or direct privileged bootc. The personal account is emergency break-glass administration with separate keys. The base default firewall permits SSH application ingress; derived images add role-specific ports.
- The initial Oracle bundle separates host-only identity/public-key data from controller-only deployment private keys. Seed the host-only bundle before first boot; keep generated mock keys ignored and out of images. Bootstrap must not reuse the same public key for break-glass and deployment.
- Oracle Secrets/Vault is the source for deployment-time Podman secrets, populated by Ansible in GitHub Actions. All services belong in the first release; data loss and extended downtime are accepted. Volume/MongoDB backups to the proposed Cloudflare R2 destination are future work.
- Automated Oracle merges/deployments use 09:00–10:00 UTC daily. Only Oracle waits; app/base changes can merge when checks pass. Authorized owner pushes to main override timing, while runtime validation still runs. Base updates cascade through Oracle PRs rather than deploying directly.
- bootc rollback does not restore persistent application data. Validate OS recovery and loss of remote access; backup/restore is not a first-release gate.

## Evidence and documentation

Use the `inventory-infrastructure` skill in `.agents/skills/` for inventory and current architecture work. Keep skills in `.agents/skills/` only. Write human documentation under `docs/` and editable draw.io diagrams under `docs/diagrams/`. Separate observed repository evidence, verified live state, assumptions, and proposed design. Cite repository, relative path, revision, dirty state, and observation date. Never publish secret values, state files, private keys, or raw sensitive outputs.

Run `./scripts/check.sh` after workspace changes. Keep workspace validation in that single local Bash script; do not add a workspace validation workflow. This organizing repository has no container build environment. Add a DevContainer under `.devcontainer/` only after a concrete need is established. For infrastructure implementation, run checks appropriate to the affected downstream repository in GitHub Actions; isolated local checks may assist development. This initial phase authorizes workspace setup and planning, not live migrations. Do not create a deployment skill until its tested workflow exists.

# Homelab infrastructure workspace

This repository organizes a fresh replacement of the current infrastructure: one Oracle host running Fedora bootc in image mode, with Podman workloads, images built/published by GitHub Actions, and updates pulled by each host on its own schedule. It owns planning, evidence, decisions, and workspace tooling. Inventory establishes required services, data and constraints; the existing Ansible, CI and CD implementation is reference material, not a design to adapt or a feature-parity requirement. `iac-bootc` provides the reusable host base; `iac-oracle` will contain the Oracle app-server image and host update policy.

## Start here

- [Accepted vision](docs/vision.md): repository boundaries, release policy, secrets and first-release scope.
- [Host-pull delivery decision](docs/decisions/0008-host-pull-delivery.md): shared pipelines and per-host update schedules.
- [Deferred wishlist](docs/backlog.md): future status reporting, documentation publishing, Cloudflare protection, SSO and iOS widgets.
- [Migration plan](docs/plan.md): phases, completion criteria, and unresolved decisions.
- [Target architecture](docs/architecture.md): proposed boundaries and delivery flow. [Diagram sources and GitHub rendering](docs/diagrams/README.md).
- [Deployment-time configuration](docs/runtime-configuration.md) and [systemd deployment boundary](docs/restricted-deployment.md): runtime inputs, first-boot identities and privileged host update boundaries.
- [Local development](docs/local-development.md): Apple containers on macOS, Podman on Fedora.
- [Inventory method](docs/inventory/README.md) and [Ansible-derived checklist](docs/inventory/ansible-checklist.md).
- [Initial decisions](docs/decisions/0001-project-boundaries.md) and [Fedora bootc base choice](docs/decisions/0004-fedora-bootc-base.md).
- [Agent instructions](AGENTS.md).

## Workspace setup

Open [iac.code-workspace](iac.code-workspace) in VS Code for separate roots for this organizing repository and each downstream repository. The organizing root hides downstream folders and local artifacts through its folder settings, so each repository appears once. Run the checkout script below if any downstream roots are missing.

Requires Bash, Git, Python 3, and a Git credential helper configured for GitHub OAuth when accessing private repositories.

```sh
bash scripts/repos.sh                 # clone missing repos; preserve existing trees
bash scripts/repos.sh --status        # local metadata only; no network
bash scripts/repos.sh --update        # explicit clean, fast-forward updates
./scripts/check.sh                      # local offline workspace checks
```

Existing checkouts stay at the root and are ignored by Git. The manifest uses HTTPS clone URLs. `iac-bootc` was reinitialized with independent history. Its working files were preserved for review. Its published GitHub repository is included in automatic checkout management. See the [replacement decision](docs/decisions/0002-replace-infrastructure.md). Application source `app-ivt-py` maps to `meyersa/ip` and is included as inventory context. Neither a folder name nor a local branch proves what production runs.

Workspace validation runs locally through `scripts/check.sh`. This organizing repository has no GitHub Actions workflow or container build environment. Infrastructure execution belongs in the downstream implementation repositories and runs through GitHub Actions. A DevContainer can be added under `.devcontainer/` if a concrete need emerges; none is configured. GitHub repository creation and remote configuration remain to be established.

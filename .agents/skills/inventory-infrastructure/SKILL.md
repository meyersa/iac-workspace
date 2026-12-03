---
name: inventory-infrastructure
description: Inventory this homelab's downstream source and reconcile it with read-only live evidence to document current architecture, deployment ownership, and migration gaps. Use for workspace inventory and current-state diagrams, not deployment.
---

Read the root `AGENTS.md`, `repos.json`, and `docs/inventory/README.md`. Run `python3 scripts/repos.py --status` for source provenance without network access. Check downstream instructions before inspecting their contents; preserve dirty worktrees and report which observations depend on uncommitted changes.

Trace automation from workflow triggers and reusable calls to provisioning, configuration, build and deployment commands. Identify which repository and workflow owns each resource. Track workload images, hosts, ingress, ports, data, backups, runtime dependencies, secrets references, monitoring and competing update mechanisms. Inspect referenced files as needed rather than dumping whole trees or environment files.

This is a replacement project: inventory required service outcomes, persistent data and operational constraints without making adaptation or legacy feature parity a requirement. `iac-bootc` is now the independent replacement repository. Its old `iac-cd` Git metadata is archived under ignored `local/repository-backups/`; its preserved working files and nested historical copies are optional prior experiments, not the new design or proof of deployed state. Local source declares intent; corroborate deployed state using read-only provider or host evidence when available. Do not run Terraform apply, Ansible mutations, host updates, or cleanup during inventory.

Write sanitized findings and current Mermaid diagrams in `docs/inventory/`. Cite repository-relative paths, revisions, dirty state and observation date. Distinguish source-declared, live-verified, inferred and unknown facts. Keep raw outputs in ignored `local/`; never include secret values or state contents. Describe unknowns and drift explicitly. Map every migration recommendation to evidence and the target constraints in `docs/plan.md`.

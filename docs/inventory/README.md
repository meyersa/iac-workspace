# Inventory procedure and evidence register

Status: initial local-source comparison started; full service/live-state inventory remains outstanding. See the [base and CI gap review](base-gap-review.md) and [Ansible-derived implementation checklist](ansible-checklist.md). Setup inspected only directory presence, Git origins, and working-tree status on 2026-12-02. Several downstream worktrees contain local changes; these must be preserved. `app-ivt-py` points at `meyersa/ip`. After setup, the user clarified that this is a replacement project and authorized independent initialization of `iac-bootc`; its old `iac-cd` history is archived locally and its origin now points to `meyersa/iac-bootc` (not yet published). Its preserved files and nested copies are prior experiments, not verified production state.

Inventory identifies the complete service list and the location of persistent data. All services belong in the first release; preserving existing data is optional under the accepted initial data-loss tolerance. Record old mechanisms as evidence without making them requirements for the new implementation. Universal host settings belong in `iac-bootc` and Oracle-specific workloads belong in `iac-oracle`; legacy automation feature parity is not the goal. See the [vision](../vision.md).

Use `.agents/skills/inventory-infrastructure/SKILL.md`. Begin with `python3 scripts/repos.py --status`. Keep raw or sensitive observations in ignored `local/`; commit only sanitized findings.

For each finding record:

| Field | Required content |
| --- | --- |
| Observation | Concrete resource, service, workflow, or dependency |
| Evidence | Repository + path + revision; mark dirty files; or read-only provider observation |
| Date | Time of observation and provider/host context |
| Confidence | Source-declared, live-verified, inferred, or unknown |
| Ownership | Current configuration/deployment owner and intended destination |
| Follow-up | Drift, missing evidence, migration action or unresolved decision |

Produce `current-state.md` with current Mermaid diagrams and a resource/workload table only after inspection. Trace entry workflow -> reusable workflow -> Ansible/Terraform/image build -> host/service -> data and external dependency. Include ingress, ports, DNS/TLS, secret names/sources (no values), image tags/digests, backup destinations and restore evidence, monitoring and update triggers.

A repository inventory does not establish live state. Read-only provider evidence and host observations must corroborate deployment claims. State unknowns explicitly, including source/live disagreement. No production mutation or automatic sync is required to inventory local source.

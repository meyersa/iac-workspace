# 0005: Establish workflow locally and settle shared host policy

Date: 2026-12-02. Status: accepted user direction, with swap policy still open.

Establish and standardize the new image workflow in the `iac-bootc` repository first. Move common behavior to `iac-ci` after it is established. This changes sequencing, not the desired release/validation behavior, and does not authorize adding a workflow to the organizing workspace.

Include Alloy and the CrowdSec firewall bouncer as shared base components. Each derived host role provides its endpoints, credentials and role-specific configuration. Shared components must not embed Oracle-only configuration or secret values.

Use one personal login plus a separate deployment account. Retire the original shared-UID login aliases. Exact usernames, key sources, account privileges and container ownership remain implementation decisions.

The original no-swap task has no recorded rationale. Do not mark that policy accepted merely because it existed previously. The current recommendation is no universal swap ban, with role-specific memory/swap decisions after evaluating workload behavior. No swap configuration was changed.

The [Ansible-derived checklist](../inventory/ansible-checklist.md) is the working record for implementation and remaining choices.

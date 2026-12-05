# 0010. Oracle runtime inputs and local validation

Date 2026-12-04. Accepted direction. The [local container validation skill](../../.agents/skills/validate-bootc-container/SKILL.md) covers the tested checks. The full synthetic-bundle run is pending.

## Inputs and startup

- Use explicit local and production modes. Production uses Oracle Vault as the credential source and requires the inputs for every required service. Where a Vault bundle is configured, the intended fetch path is OCI CLI instance-principal authentication with access scoped to the required secret IDs. A fetch failure or missing required production input blocks activation. No fallback to dummy values in production.
- Materialize Podman secrets and host-agent configuration before their consumers start. Alloy and CrowdSec's firewall bouncer are both required on Oracle in production. Local validation can report a service as skipped when it is outside the selected suite.
- Keep Traefik's static resolver and dynamic routes consistent. Production ACME mode requires a TLS contact email. Local mode emits TLS routes without an ACME resolver and uses a local certificate. Keep deployment domains and the contact address outside version control.

## Validation

- Build and boot the actual Oracle image in a disposable local systemd container on the Fedora Podman host. Exercise the image's preparation service and Quadlet startup. An image build or successful Quadlet generation alone does not count as a runtime pass.
- Start with Traefik, IVT Python, MongoDB, Loki and Mimir. Require healthy status where a Podman health check exists. Otherwise verify that the workload stays running without exits or restarts during the observation window and report that as a running-state pass. Run any available readiness probe and separately check that an HTTPS request through Traefik reaches IVT.
- Use synthetic, per-instance bundles and disposable state. Expand coverage as applications add health checks and development modes or fixture dependencies. Report missing requirements as blocked. Test real external APIs, DNS and ACME only in an explicitly selected integration run. A secondary domain can be supplied for that run.
- For local validation, use container logs and the systemd journal to diagnose startup failures or restart loops. CI/CD and production use the role's scripted checkout for validation. The role checkout entry point still needs to be implemented from the tested checks.
- Write the local image validation skill from the tested procedure. It should report what ran, passed, was skipped, or was blocked. Keep the booted-VM release checks for SELinux, host networking, upgrade and rollback in the delivery plan.

A local systemd boot has reached the preparation service and correctly blocked startup without rendered routes. A pinned IVT process has run in nested Podman with disposable ID mappings. The fixture bundle, local TLS configuration and selected workload health checks have yet to pass together.

An attempted five-workload run in rootless nested Podman was blocked before startup. The isolated IVT follow-up pulled its image, but the named bridge failed in Pasta without a TUN device. Passing the device into the disposable container reached Netavark, which then reported an invalid namespace path. The Loki and Mimir images also lack a shell for an in-image shell health probe. Their separate readiness checks still pass.

A later disposable rootless probe ran an executable on the nested bridge. The outer container used its own network namespace, the TUN device, user-namespace SYS_ADMIN and NET_ADMIN, and `--security-opt unmask=/proc/sys` so Netavark could set the interface sysctl. The inner probe used temporary subordinate ID mappings, VFS storage and the outer container's UTS namespace. This verified bridge attachment for a local image. Direct registry DNS and the five-workload Quadlet run were not verified with this setup.

# 0009. Oracle workload ownership and dependencies

Date 2026-12-04. Accepted direction. Production implementation is incomplete.

## Shared and role-owned image settings

- Keep a flat naming scheme. `iac-bootc` is the shared Fedora bootc base. `iac-oracle` owns the Oracle image and workload configuration. Homebridge is a separate role that can also derive from the base.
- Install Grafana Alloy, the CrowdSec firewall bouncer and the OCI CLI in the shared base. Host roles supply configuration, endpoints and activation policy. The CrowdSec server is an Oracle workload.
- Package the Oracle Quadlets in the derived image and start them through systemd after runtime inputs are prepared. Group files by workload. The shared Podman networks are named `edge`, `database` and `telemetry`.
- Keep the base firewall SSH-only. Oracle adds Traefik ingress on TCP 80, 443 and 8443. Telemetry and administration listeners bound to loopback stay local.
- Keep the role-specific runtime diagram with `iac-oracle`. Keep the cross-repository delivery diagram in this workspace.

## Oracle production scope

All declared Oracle workloads and both host agents are required unless explicitly deferred for Oracle. This does not set requirements for other host roles. GeoIP replaces the standalone MaxMind API and still needs its MaxMind inputs. Cloudflared is deferred until a workload requires a tunnel. Evidence of its legacy deployment and uncertainty about tunnel consumers are in the [Oracle inventory](../inventory/oracle-quadlet-evidence.md).

Grafana dashboards and alerting, actual remote telemetry consumers, and the need for dynamic DNS remain open. Earlier diagram arrows are design history. [Decision 0008](0008-host-pull-delivery.md) governs release and activation.

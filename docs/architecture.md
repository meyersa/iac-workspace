# Target architecture

Date: 2026-12-04. This is the accepted replacement direction, not verified deployed state. See [the vision](vision.md) for policy and [the plan](plan.md) for sequencing.

The editable [deployment](diagrams/deployment.drawio) and [outside-host](diagrams/outside-the-host.drawio) diagrams are earlier drafts of complementary views. The Oracle runtime draft lives in `iac-oracle/docs/diagrams/runtime.drawio`; their SSH/Ansible delivery arrows are superseded by the flow below. See [diagram rendering and revision notes](diagrams/README.md). `iac-bootc` owns universal host settings for reuse across other hosts; `iac-oracle` owns the Oracle app-server image and workloads; `iac-ci` supplies shared workflows. The steady-state consolidation target is one Oracle app server. Other hosts and temporary test VMs are compatible with that target.

```mermaid
flowchart LR
  App[App main: validate and publish runtime digest] --> PR[Digest-update Oracle PR]
  Base[Base main: validate and publish runtime digest] --> PR
  Shared[iac-ci shared PR-test / main-publish workflows] -.-> App
  Shared -.-> Base
  Shared -.-> Test
  PR --> Test[Oracle PR: test target, scan, full-stack VM checks]
  Test --> Main[Merge when checks pass]
  Main --> Runtime[Oracle main: build and validate exact runtime digest]
  Runtime --> GHCR[GHCR: promoted release channel and immutable digest]
  Timer[Host-specific systemd timer] --> Updater[Root-owned host updater]
  GHCR -->|Host polls and resolves digest| Updater
  Updater -->|Window, trust and freshness gates| Host[Stage, activate, reboot and verify]
  Host -.-> Feedback[GitHub rollout feedback]
```

Every repository uses the same pipeline contract with appropriate tests. Oracle host activation retains 09:00–10:00 UTC; merges and publication do not wait. Other hosts select their own schedules. Direct owner pushes publish validated images without changing those schedules. Application/base updates still pass through pinned Oracle integration PRs.

```mermaid
flowchart LR
  Users[Users] --> DNS[Cloudflare DNS: proxy and TLS details TBD]
  DNS --> Web[User gateway: 80/443]
  Systems[Other systems] --> API[API gateway: 8080/8443]
  Web --> Traefik
  API --> Traefik
  subgraph OracleHost[Single Oracle app server]
    Firewall[firewalld: host access policy]
    Traefik[Traefik entrypoints] --> Workloads[Podman Quadlets: apps, monitoring and storage]
    Workloads --> Volumes[Persistent Podman volumes]
    Workloads --> Secrets[Podman secrets exposed to containers]
    Services[Host systemd: Alloy and firewall bouncer]
    Firewall -.-> Traefik
  end
  Vault[Oracle Secrets/Vault] -->|Host retrieves and validates| Inputs[Host input materializer]
  Inputs --> Secrets
  Inputs --> Services
  Uptime[UptimeRobot] --> Web
  Volumes -.->|Future consistent backups| R2[Cloudflare R2]
```

The gateway names and ports come from the user's outside-host draft; they do not yet establish separate gateway products or a final exposure policy. Decide TLS termination, DNS proxying, firewall source restrictions and telemetry/security connections before implementation. Persistent state remains deliberately writable; host-driven updates do not make credentials or application data image-owned.

## Configuration ownership

| Universal base (`iac-bootc`) | Oracle role (`iac-oracle`) | Mutable or external inputs |
| --- | --- | --- |
| Universal OS/access/protection defaults and Podman prerequisites | Applications, monitoring/storage/operations Quadlets and role configuration | Host identity/network/bootstrap, OCI resources, runtime secrets and registry auth |
| Shared host-service prerequisites where genuinely universal | Host-specific service configuration and Oracle updater/schedule/secret mapping | Podman volumes, secret store, DNS, GitHub and UptimeRobot configuration |

Prefer image-owned Quadlets under `/usr/share/containers/systemd/`; avoid mutable copies shadowing defaults. Choose persistent versus transient `/etc` after testing identity and secrets. `/var` persists across OS deployments; rollback does not restore database contents. For the first release, complete data loss and extended downtime are accepted. Cloudflare R2 volume backups are future work, not a cutover gate.

## References

- [bootc filesystem semantics](https://bootc.dev/bootc/bootc-filesystem.7.html).
- [Podman Quadlets and secret references](https://docs.podman.io/en/latest/markdown/podman-systemd.unit.5.html).
- [bootc automatic update service and companion timer](https://bootc.dev/bootc/man/bootc-fetch-apply-updates.service.5.html).

Provider relationships above are target design. Keep evidence-backed current-state diagrams separate under `docs/inventory/`.

# Target architecture

Date: 2026-12-02. This is the accepted replacement direction, not verified deployed state. See [the vision](vision.md) for policy and [the plan](plan.md) for sequencing.

The editable [deployment](diagrams/deployment.drawio), [runtime](diagrams/bootc.drawio) and [outside-host](diagrams/outside-the-host.drawio) diagrams describe complementary views. `iac-bootc` owns universal host settings for reuse across other hosts; `iac-oracle` owns the Oracle app-server image and workloads; `iac-ci` supplies shared workflows. The steady-state consolidation target is one Oracle app server. Other hosts and temporary test VMs are compatible with that target.

```mermaid
flowchart LR
  App[Application main: publish verified runtime digest] --> PR[Digest-update PR in iac-oracle]
  Base[iac-bootc main: publish verified universal base digest] --> PR
  Shared[iac-ci shared workflows] -.-> App
  Shared -.-> Base
  Shared -.-> Test
  PR --> Test[Build test target, scan, validate full stack in VM]
  Test --> Window[Scheduled merge: 09:00–10:00 UTC]
  Window --> Main[iac-oracle main]
  Owner[Authorized owner direct push: timing override] --> Main
  Main --> Runtime[Build or reuse exact matching runtime artifact and validate]
  Runtime --> Ansible[Actions: time/freshness gate and Ansible deployment]
  Runtime --> GHCR[GHCR: immutable image digest]
  GHCR --> Host[Oracle Fedora bootc host]
  Ansible -->|SSH: secrets, bootc apply, reboot and health| Host
```

Only Oracle automated merges/deployments wait for the window; app/base PRs can merge after passing checks. A delayed automatic release waits until the next window, with pending deployment recorded even if its PR already merged. Owner pushes to Oracle main override timing but still validate the runtime artifact. No production approval requirement is imposed by default.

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
  Actions[GitHub Actions and Ansible] -->|SSH| OracleHost
  Vault[Oracle Secrets/Vault] -->|Bundle retrieved by runner| Actions
  Actions -->|Populate at deployment| Secrets
  Uptime[UptimeRobot] --> Web
  Volumes -.->|Future consistent backups| R2[Cloudflare R2]
```

The gateway names and ports come from the user's outside-host draft; they do not yet establish separate gateway products or a final exposure policy. Decide TLS termination, DNS proxying, firewall source restrictions and telemetry/security connections before implementation. An SSH Ansible account does not imply the rest of the host is entirely read-only: persistent state remains deliberately writable.

## Configuration ownership

| Universal base (`iac-bootc`) | Oracle role (`iac-oracle`) | Mutable or external inputs |
| --- | --- | --- |
| Universal OS/access/protection defaults and Podman prerequisites | Applications, monitoring/storage/operations Quadlets and role configuration | Host identity/network/bootstrap, OCI resources, runtime secrets and registry auth |
| Shared host-service prerequisites where genuinely universal | Host-specific service configuration and Oracle deployment/secret mapping | Podman volumes, secret store, DNS, GitHub and UptimeRobot configuration |

Prefer image-owned Quadlets under `/usr/share/containers/systemd/`; avoid mutable copies shadowing defaults. Choose persistent versus transient `/etc` after testing identity and secrets. `/var` persists across OS deployments; rollback does not restore database contents. For the first release, complete data loss and extended downtime are accepted. Cloudflare R2 volume backups are future work, not a cutover gate.

## References

- [bootc filesystem semantics](https://bootc.dev/bootc/bootc-filesystem.7.html).
- [Podman Quadlets and secret references](https://docs.podman.io/en/latest/markdown/podman-systemd.unit.5.html).
- [GitHub scheduled events and timing limits](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

Provider relationships above are target design. Keep evidence-backed current-state diagrams separate under `docs/inventory/`.

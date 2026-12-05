# Oracle Quadlet source evidence

Observed on 2026-12-04. This records repository intent and registry observations. No production host or Oracle provider state was verified.

| Workload group | Source-declared services | Source evidence |
| --- | --- | --- |
| Edge | Traefik and Cloudflared | Clean `iac-cd` at `ec26ffe`, `compose.operations.yml`, `operations/compose.traefik.yml`, `operations/compose.cloudflared.yml` |
| Applications | CloudsCT frontend and backend, Meyers frontend, Travel, TruthRadar frontend and API, IVT Python | Clean `iac-cd` at `ec26ffe`, `compose.applications.yml`, `applications/compose.*.yml` |
| Data | MongoDB and its persistent database directory | Clean `iac-cd` at `ec26ffe`, `storage/compose.mongo.yml` |
| Monitoring and support | Grafana, Loki, Mimir, CrowdSec, MaxMind API and GeoIP API | Clean `iac-cd` at `ec26ffe`, `compose.monitoring.yml`, `monitoring/compose.*.yml` |
| Host agents | Grafana Alloy and CrowdSec firewall bouncer | Clean `iac-ansible` at `218053c`, `roles/configure/tasks/grafana-alloy.yml`, `roles/configure/tasks/crowdsec-bouncer.yml` |

The replacement uses GeoIP API for both lookup use cases. The separate MaxMind API entry records the legacy configuration.

Cloudflared is deferred until a workload needs a tunnel. The clean legacy source declares an independently connected Cloudflared container with a runtime tunnel token. GitHub Actions records a successful [production deployment run for the Cloudflared version bump](https://github.com/meyersa/iac-cd/actions/runs/46406586576) at `719faf7` on 2026-11-30. The log shows the baseline Compose task and contains no container status or tunnel connection details. No application target or live traffic was verified. Cloudflare tunnel routes and connector activity remain unknown.

The image registries served a digest-verified manifest index with Linux amd64 and arm64 entries for every source reference on 2026-12-04. These pins are implementation inputs. Neither the architecture listings nor the local generator checks establish the live production inventory or the application compatibility of those digests.

The legacy Traefik binds ports 80, 443 and 8443, with dashboard and metrics endpoints bound locally. The replacement diagram also mentions 8080 for API ingress. The scaffold uses 8080 on loopback for CrowdSec LAPI and follows the legacy public Traefik port declarations in its Quadlets. Confirm actual DNS, TLS, remote Alloy clients, and public firewall requirements before enabling host ingress. Loki and Mimir need an authenticated ingress design if remote writers remain in scope.

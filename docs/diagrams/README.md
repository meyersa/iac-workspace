# Architecture mockups

User-authored target design drafts, reviewed on 2026-12-02. The original files were moved here without content changes. Open and save them in draw.io; these are editable sources, not evidence of current production state.

- [deployment.drawio](deployment.drawio): repositories, image derivation, shared workflows, registry and host delivery.
- [bootc.drawio](bootc.drawio): proposed workload groups, ingress, monitoring, storage and host services.
- [outside-the-host.drawio](outside-the-host.drawio): DNS/gateway ingress, Actions over SSH, Oracle Secrets, Podman state, UptimeRobot and future R2 backups.

## Reading of the design

Application repositories build their own container images through GitHub Actions using shared automation in `iac-ci`. The resulting application digests are recorded in workload definitions in `iac-oracle`. That repository derives a host image from the reusable `iac-bootc` base and builds the deployable image for the Oracle host. GHCR stores the images. The user has confirmed this repository split. No `iac-oracle` repository has been created during documentation setup.

The runtime draft groups application containers, Grafana/Loki/Mimir/CrowdSec, MongoDB, Traefik and ddclient as Podman Quadlets. Alloy and the firewall bouncer run as host systemd services. Web ingress reaches Traefik, which routes to application and monitoring endpoints. The exact meanings of the other arrows still need labels.

## Confirmed direction and remaining detail

The [accepted vision](../vision.md) records the user's clarification: reusable universal base in `iac-bootc`, Oracle role in `iac-oracle`, automatic app/base releases opening digest-update PRs, Oracle-only maintenance merging/deployment at **09:00–10:00 UTC daily**, and Ansible image application on Oracle main. Authorized owner pushes override timing while keeping validation. Include all services initially; data loss and extended downtime are accepted and backups are deferred.

The outside-host diagram resolves several earlier gaps: Actions reaches the host by SSH and retrieves Oracle Secrets, Ansible fills Podman secrets, public/user traffic uses 80/443, other systems use 8080/8443, and UptimeRobot is independent. A backup service and Cloudflare R2 are drawn for future Podman volume backups. These are design declarations, not live observations.

Remaining details include gateway meaning and TLS/source restrictions, SSH/console recovery, secret bundle schema and host-service credentials, GitHub App/check/merge rules, runtime-artifact validation and retry bookkeeping, and the complete capacity-tested service inventory. Backups and data migration are not first-release blockers.

## Build sketch details

Both Containerfile sketches branch `checkout` and `runtime` from `apps`. A successful `runtime` build should not be treated as proof that `checkout` ran: CI must explicitly build/test that target or make the test a required dependency. BuildKit skips unused stages; see the [multi-stage build documentation](https://docs.docker.com/build/building/multi-stage/). Booted-system tests remain a separate release gate.

The base sketch declares `base` but later refers to `apps`; reconcile those stage names before implementation. Choose a bootc-compatible Fedora base rather than assuming a general Fedora container is bootable; see [bootc image layout](https://bootc.dev/bootc/bootc-images.html).

Some application notes in `deployment.drawio` have empty visible labels and pasted HTML in their link fields. Move that text into the shape labels if it was intended to be visible. These drafts have not been visually rendered during this review; the assessment reads their XML labels, connectors and layout coordinates.

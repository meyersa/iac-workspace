# Architecture mockups

User-authored target design drafts, reviewed on 2026-12-02. The original files were moved here without content changes. Delivery policy changed on 2026-12-04; these source drafts still show parts of the previous SSH/Ansible path. Use the updated [architecture](../architecture.md) and [decision 0008](../decisions/0008-host-pull-delivery.md) for the current delivery flow until the drafts are redrawn. Open and save them in draw.io; these are editable sources, not evidence of current production state.

- [deployment.drawio](deployment.drawio): repositories, image derivation, shared workflows, registry and host delivery.
- The Oracle runtime draft is in `iac-oracle/docs/diagrams/runtime.drawio`. It covers workload groups, ingress, monitoring, storage and host services.
- [outside-the-host.drawio](outside-the-host.drawio): DNS/gateway ingress, Actions over SSH, Oracle Secrets, Podman state, UptimeRobot and future R2 backups.

## Reading of the design

Application repositories build their own container images through GitHub Actions using shared automation in `iac-ci`. The resulting application digests are recorded in workload definitions in `iac-oracle`. That repository derives a host image from the reusable `iac-bootc` base and builds the deployable image for the Oracle host. GHCR stores the images. The user has confirmed this repository split. The Oracle repository is currently scaffolded locally.

The runtime draft groups application containers, Grafana/Loki/Mimir/CrowdSec, MongoDB, Traefik and ddclient as Podman Quadlets. Alloy and the firewall bouncer run as host systemd services. Web ingress reaches Traefik, which routes to application and monitoring endpoints. The exact meanings of the other arrows still need labels.

## Displaying diagrams on GitHub

GitHub Markdown can display exported SVG or PNG images. A link to a `.drawio` XML file opens the source rather than rendering an inline diagram. Mermaid code blocks render separately because GitHub supports that syntax.

In draw.io, open a source and choose **File > Export as > SVG** (or PNG). Select **Include a copy of my diagram** to keep the export editable. Save an adjacent `deployment.drawio.svg`, then embed it in Markdown as `<img src="deployment.drawio.svg" alt="Deployment diagram">` and retain the `.drawio` source link. Refresh the export whenever its source changes; an exported image does not update itself. For complex HTML labels, check the actual GitHub preview and use PNG if SVG text rendering is incomplete.

The example above is an export convention, not an existing file: this repository currently contains editable XML sources and Mermaid views, without exported previews. Export locally rather than adding a workspace Actions workflow. See [draw.io's GitHub Markdown instructions](https://www.drawio.com/docs/integrations/github/diagrams-in-github-markdown/).

## Confirmed direction and remaining detail

The [accepted vision](../vision.md) now uses shared PR-test/main-runtime-publish pipelines for applications and bootc repositories. All eligible PRs may merge after checks pass. Each host polls validated releases and activates on its own timer; Oracle retains **09:00–10:00 UTC daily**. App/base releases still open pinned Oracle integration PRs. Routine SSH/Ansible deployment and runner-side secret injection are superseded by host-owned update and Vault-input helpers. Host rollout feedback to GitHub remains separate from build success.

The outside-host draft's Actions-to-SSH and runner-secret arrows describe the previous design. Public/user traffic on 80/443, other-system traffic on 8080/8443, independent UptimeRobot checks and future R2 volume backups remain design declarations, not live observations. Include every service initially; data loss and extended downtime are accepted and backups are deferred.

Remaining details include redrawing/exporting these drafts, gateway meaning and TLS/source restrictions, emergency SSH/console recovery, host OCI authentication and secret schema, GitHub App/check rules, release promotion/discovery, timer/retry/reporting contracts and capacity-tested service inventory.

## Build sketch details

Both Containerfile sketches branch `checkout` and `runtime` from `apps`. A successful `runtime` build should not be treated as proof that `checkout` ran: CI must explicitly build/test that target or make the test a required dependency. BuildKit skips unused stages; see the [multi-stage build documentation](https://docs.docker.com/build/building/multi-stage/). Booted-system tests remain a separate release gate.

The base sketch declares `base` but later refers to `apps`; reconcile those stage names before implementation. Choose a bootc-compatible Fedora base rather than assuming a general Fedora container is bootable; see [bootc image layout](https://bootc.dev/bootc/bootc-images.html).

Some application notes in `deployment.drawio` have empty visible labels and pasted HTML in their link fields. Move that text into the shape labels if it was intended to be visible. These drafts have not been visually rendered during this review; the assessment reads their XML labels, connectors and layout coordinates.

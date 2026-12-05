---
name: validate-bootc-container
description: Build, run, and test the local bootc container images in this infrastructure workspace. Use to verify an Oracle or shared-base image with Podman, exercise isolated workload smoke tests, or inspect systemd startup and container health.
---

# Validate bootc containers locally

Read the repo instructions and the build and validation section in the downstream README. Use Podman on Fedora for this workflow. Use Apple's `container` CLI for macOS build checks and use the existing Fedora host for the Podman and nested systemd checks. Keep production, real credentials, public listeners, real DNS and ACME outside the default test.

## Verified checks

- Build the exact checkout and report its revision, dirty state, image ID and platform. Use the base version requested by the task. For an Oracle development build, follow the `BOOTC_BASE` example in `iac-oracle/README.md`.
- Run the appropriate repo checks. The base has `scripts/check-image.sh` inside the image test flow. Oracle has `scripts/check-quadlets.sh` on the host and `scripts/check-runtime.sh` mounted read-only in the derived image. These check the image and generated service wiring.
- From `iac-oracle`, run `./scripts/check-proxy.sh` to make a real request through Traefik to IVT without ACME, and `./scripts/check-telemetry.sh` for Loki and Mimir readiness. These start isolated containers and clean up their own test resources.
- To observe real preparation and systemd startup in the built image, use a disposable container with no external network. Allow startup to settle and inspect the service result and journal. For the current image without fixtures, a missing rendered route should block the workload target. Report that as a successful missing-input test and a blocked workload run.

```bash
(
  set -euo pipefail
  cid=$(podman run -d --systemd=always --network=none localhost/iac-oracle:dev /sbin/init)
  trap 'podman rm -f "$cid" >/dev/null' EXIT
  for ((attempt=0; attempt<20; attempt++)); do
    result=$(podman exec "$cid" systemctl show iac-oracle-prepare.service -p Result --value 2>/dev/null || true)
    if [[ -n "$result" && "$result" != success ]]; then break; fi
    sleep 1
  done
  podman exec "$cid" systemctl show oracle-workloads.target iac-oracle-prepare.service -p Id -p ActiveState -p SubState -p Result
  podman exec "$cid" journalctl -b -u iac-oracle-prepare.service -n 12 --no-pager
  podman exec "$cid" podman ps -a --format '{{.Names}} {{.Status}}'
)
```

## Interpreting the results

Follow the workspace decision `docs/decisions/0010-oracle-runtime-validation.md`. Use synthetic inputs and disposable volumes for local workloads. The full synthetic-bundle startup path still needs verification. Require healthy Podman status where a health check exists. For workloads without a health check, verify stable running state without exits or restarts during the observation window and label the result as a running-state pass. Run available readiness probes and require a separate successful request through Traefik. Inspect recent container logs and the systemd journal when diagnosing a local failure. Report failed, skipped and blocked checks. CI/CD and production use the role's scripted checkout for validation. Container checks leave VM boot, host firewall enforcement, SELinux, upgrade and rollback to the separate VM run.

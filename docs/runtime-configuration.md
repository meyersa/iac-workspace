# Image defaults and deployment-time secrets

Date: 2026-12-04. Target revised by [decision 0008](decisions/0008-host-pull-delivery.md); host-pull integration is not implemented.

Yes: secret-dependent configuration can be applied during deployment rather than image build. `bootc switch` selects/stages the OS image (and can reboot with `--apply`); it does not itself fetch Oracle secrets or template arbitrary values into image layers. A root-owned host updater coordinates these separate operations on the host schedule.

```mermaid
flowchart LR
  Build[Build once: packages, units and nonsecret templates] --> Image[Tested bootc digest]
  Vault[Oracle Vault bundle] --> Runner[Host helper: retrieve and validate]
  Image --> Stage[Host updater: preflight and stage digest]
  Runner --> Inputs[Host helper: materialize runtime inputs]
  Stage --> Inputs
  Inputs --> Reboot[Reboot into the staged image]
  Reboot --> Services[Services read runtime inputs; containers created with secrets]
  Services --> Verify[Verify active digest, access and application health]
```

## Ownership

| Image-owned | Deployment-owned |
| --- | --- |
| Packages, binaries, SSH/firewall policy, unit definitions, Quadlets, configuration templates | Host identity, usernames/public keys where selected, credentials and registry authentication |
| Fixed credential names/paths and service startup dependencies | Actual credential values, Podman secret creation/rotation and compatible service configuration |
| tmpfiles definitions for runtime directories | Persistent account/configuration state, application data and release records |

The base declares private `/var/lib/iac/` directories through tmpfiles rather than embedding values under `/var` during build. Persistent `/etc` is an intentional small mutable surface for identity/host configuration; `/var` stores persistent data and credentials. The OS remains image-owned/read-only. Transient `/etc` would require a different identity/provisioning design and is not enabled now.

## Base identities

The confirmed policy is to supply both usernames and public keys at provisioning/deployment, outside the image. The provisioner seeds a root-owned host-only bundle before first boot; `iac-bootstrap.service` creates the break-glass/deployment accounts and installs their public keys in persistent state. The routine deployment account is not granted arbitrary account or sudo administration. Their values need not appear in the image. Account policy belongs to the base; provider-specific retrieval belongs to the host-role updater. The existing separate deployment account is previous implementation pending removal or explicit manual-only use; it is not required by the routine pull path. Use one personal account plus one deployment account, without shared-UID aliases.

First-install provisioning must deliver the host-only bundle into installed persistent storage before boot. That root service supplies the initial SSH identities, so there is no need to use SSH to install its own first key. Console recovery remains required; the exact Oracle disk/provisioning integration is still pending. Runtime account changes and image rollback have separate lifecycles; account rename/removal needs an explicit migration policy.

## Containers

An image-owned host helper retrieves and validates the Oracle bundle and populates named Podman secrets in the same rootful/rootless store as their consuming containers. Quadlets contain references only, for example:

```ini
[Container]
Secret=database-password,type=env,target=DATABASE_PASSWORD
```

A JSON bundle is not automatically expanded into environment variables: map fields to named secrets and consuming variables explicitly. Rotation must recreate the consuming containers when required; restarting a process alone is not a reliable env-secret update mechanism. Test this against the selected Podman version.

## Host systemd services

Alloy and the firewall bouncer run on the host, so they do not automatically receive Podman secrets. Use a service-appropriate secret-file/configuration interface. A unit can use systemd credentials, for example:

```ini
[Service]
LoadCredential=api-token:/var/lib/iac/credentials/example-api-token
```

systemd makes the credential available in the service's private credentials directory. The application's configuration or an image-owned launcher must actually read that file; `LoadCredential` alone does not make an arbitrary application understand it. Where a service requires native secret-bearing YAML/configuration, the host helper can render a restricted runtime file outside image-owned paths instead. Do not copy credential values into image layers or put secrets in command-line arguments. Keep values out of helper output, journals and feedback reports.

## Rollout ordering and recovery

Validate all inputs and the target image before changing running services. Stage the new digest without an immediate reboot, prepare runtime credentials/configuration, then perform the planned service stop/recreation/reboot and health verification. Inputs required by the new boot must exist in persistent state before it starts. Preflight release identity and storage ownership so credentials do not land in the wrong Podman store.

Do not assume mutable credentials are transactional with a bootc deployment. A changed credential file can also affect a running service if it rereads it. Use a defined activation point and coordinated restarts; preserve compatible previous inputs or versioned credential/configuration sets when rollback needs them. OS rollback alone does not rewind `/var` credentials, database data or all host identity changes.

## Host authentication and bootstrap

Evaluate Oracle instance identity for scoped Vault access; do not assume runner credentials can be reused on hosts. Define initial authentication, private-registry access, least-privilege secret authorization, renewal and rotation. Other hosts need their own explicit credential path. Fail before activation if required inputs are unavailable or incompatible, retaining the running release and retrying on schedule.

## Current implementation boundary

The base initially provides the runtime directory definitions. The base also defines an explicit SSH-only default firewall zone and image-era MOTD. The previous [restricted deployment interface](restricted-deployment.md) uses root-owned systemd services and exact-unit polkit authorization, without deployment sudo. Identity bootstrap and OS request validation are implemented, while host-service packages/configuration, host polling/authentication, OCI retrieval, workload credential injection, release orchestration and VM validation are tracked separately in the [base checklist](inventory/ansible-checklist.md). Never treat a documented lifecycle or a container syntax test as a completed production rollout.

## References

- [bootc switch](https://bootc.dev/bootc/man/bootc-switch.8.html): digest selection, staging and apply/reboot behavior.
- [bootc filesystem](https://bootc.dev/bootc/bootc-filesystem.7.html): writable configuration/state and image lifecycle.
- [systemd credentials](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html#LoadCredential=ID%5B:PATH%5D).
- [Podman secret replacement](https://docs.podman.io/en/latest/markdown/podman-secret-create.1.html): verify rotation/recreation behavior for the deployed version.

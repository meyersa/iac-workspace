# 0003: Image boundaries, automated delivery and first-release scope

Date: 2026-12-02. Status: accepted user decisions; implementation mechanics remain to be verified. Supersedes the single-implementation-repository assumption in decision 0002 and the initial backup requirement in decision 0001.

Delivery update, 2026-12-04: [decision 0008](0008-host-pull-delivery.md) supersedes push rollout, runner-side secret injection, Oracle merge timing and owner-push activation overrides below. Retained bootstrap/security and first-release constraints still apply. Implementation evidence below describes the previous interface.

`iac-bootc` is a universal base reusable by other hosts. Oracle app-server-specific workloads and configuration live in `iac-oracle`, which derives from it. `iac-ci` provides shared automation. One Oracle app server is the consolidation target; other hosts remain valid consumers of the base.

Application and base PRs test/scan and auto-merge when eligible; main builds/publishes verified runtime images and creates digest-update PRs in `iac-oracle`. Oracle PRs test/scan the deployable stack and wait for automated merge during **09:00–10:00 UTC daily**, fixed year-round. Base main does not deploy directly. Oracle main invokes Ansible through Actions to apply the validated runtime digest. Authorized owner pushes to main may release outside the window; normal checks still run. Scheduled automation rechecks time before host mutation and retries late pending deployments next window.

Oracle Secrets/Vault supplies the bundle using access credentials stored in Actions secrets. Ansible refreshes Podman secrets for environment exposure to Quadlet containers. Direct runner retrieval and Ansible injection is an accepted initial path, as shown in the outside-host diagram; a host-side retrieval service is not a prerequisite.

Include all services in the first release and test the entire stack before applying it. Complete data loss and extended downtime are acceptable initially. Regular volume/MongoDB backups and restoration are future work; the diagram proposes Cloudflare R2. First-release readiness does not require data migration or backup/restore gates.

See [the vision](../vision.md) for the release sequence, explicit state exceptions and remaining implementation questions.

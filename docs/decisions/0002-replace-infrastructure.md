# 0002: Replace infrastructure in an independent iac-bootc repository

Date: 2026-12-02. Status: accepted; explicit user clarification.

The goal is to replace the infrastructure with a fresh Fedora bootc design. Inventory discovers required services, persistent data and operational constraints. Existing Ansible, CI and CD code is reference material. Adapting those implementations, preserving their repository split, and reproducing every legacy behavior are not project requirements.

The initial assumption was that `iac-bootc` would contain the replacement host image, workload definitions and delivery workflows. The later [image-boundary decision](0003-image-delivery-and-first-release.md) refines this: it owns the universal base, while `iac-oracle` owns Oracle workloads and the deployment entry point. Its previous origin pointed to `iac-cd`; the user authorized unlinking and reinitializing it. The local repository now has a new, unborn `main` branch and origin `git@github.com:meyersa/iac-bootc.git`. No initial commit, remote GitHub creation or push has occurred. It remains unmanaged in `repos.json` until publication so checkout automation does not try to clone an unavailable remote or update an unborn branch.

All 307 working files were preserved and verified by SHA-256 (symlink targets recorded separately). Previous Git metadata, the original HEAD, working-tree status and file hashes are in ignored `local/repository-backups/iac-bootc-20261202T232949Z/`. The archived metadata retains the prior history and index. Nested historical repositories are untouched. Preserved code has not been accepted as the replacement baseline; choose or discard it deliberately during implementation before making the first commit.

User-facing service outcomes need explicit cutover and validation. The later first-release decision accepts loss of existing application data and extended downtime. Existing durable provider resources may still be imported into Terraform where appropriate; this does not require retaining the old host or deployment architecture. Keep the current environment running until the replacement and data migration are verified.

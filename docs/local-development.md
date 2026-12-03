# Local development

This organizing repository needs Git, Bash and Python 3 for checkout management and documentation checks. It has no GitHub Actions workflow, Containerfile or development container configuration.

## Workspace checks

```sh
./scripts/check.sh
```

This single Bash script checks shell syntax, the checkout manifest and ignore rules, local documentation links, and diagram XML. Python's standard library handles JSON, Markdown link extraction and XML parsing. It does not fetch repositories or contact live infrastructure.

Keep skills in `.agents/skills/`. Root `AGENTS.md` holds shared instructions.

## Infrastructure development

Infrastructure changes execute through GitHub Actions in downstream implementation repositories. Use Apple's `container` runtime for local builds on macOS and Podman on Fedora when implementation needs isolated builds or tests. Production builds, validation and promotion remain in Actions.

No DevContainer need has been established. If one becomes necessary, put its configuration and any supporting Containerfile under `.devcontainer/`. Do not introduce a separate workspace toolbox.

A Linux container smoke test does not validate bootloader, kernel, disks, reboot, SELinux or Oracle networking. The downstream bootc release workflow must boot the candidate in a VM on the production architecture and validate the Oracle installation path.

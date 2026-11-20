# Environments

> **Status:** stub — hand-authored. Fill it in as each environment is
> designed.

The environments below run the system outside production. The production
setup is in the [Deployment View](../arc42/07-deployment-view.md).

## Development
_The environment where the system runs while it's built: where it runs,
what stands in for production services, and what data it holds. Add a C4
Deployment diagram, generated from a Structurizr DSL deployment
environment, when the environment is designed._

## Staging
_The environment that mirrors production for final checks before a
release, and how it differs from production. Omit this section if the
project has no staging environment._

## Running a deployment on a maintainer's machine
_Rules for a development deployment that runs on a person's own machine,
where it shares the machine with that person's other work. Adapt them to
the project's tools._

- Never run `docker compose down -v` against the deployment, because
  `-v` removes its named volumes.
- Keep named volumes that hold trust or identity, such as a local
  certificate authority or signing keys, apart from volumes that the
  deployment recreates.
- Give every command with its `cd` to the folder it runs from.
- On Windows, prefer `certutil` to PowerShell cmdlets for certificate
  stores, since a non-interactive shell can't show a trust dialog.
- Clean up leftover worktree folders with one script, run by the person,
  because Windows can refuse to delete a folder that a process still holds.

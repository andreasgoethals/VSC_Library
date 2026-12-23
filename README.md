# VSC Library

A field guide to KU Leuven / UHasselt Tier-2 (wICE and Mindwell) and
Tier-1 Sofia. The library includes an offline copy of the official VSC
documentation and Slurm examples for Leuven. Research projects can read
the guides without installing a package.

## Choose a guide

| Task | Where to start |
|---|---|
| Sign in to Leuven and prepare a first run | [Access](guides/HPC_AND_ACCESS.md) |
| Use the Leuven browser portal, JupyterLab or VS Code | [Open OnDemand](guides/ONDEMAND.md) |
| Choose a Leuven partition and check CPU, GPU and time limits | [Clusters](guides/CLUSTERS.md) |
| Work on Tier-1, request H200 resources or use Globus between sites | [Sofia](guides/SOFIA.md) |
| Decide where files live and which copies to keep | [Storage](guides/STORAGE.md) |
| Build an environment and test CUDA, MPI or a container | [Software](guides/SOFTWARE.md) |
| Request resources, monitor jobs and plan restarts at Leuven | [Slurm](guides/SLURM.md) |
| Select a Leuven script and supply its arguments | [Template index](<slurm templates/README.md>) |
| Estimate Leuven credits or diagnose failures | [Operations](guides/OPERATIONS.md) |
| Register or update the library in a project | [Integration](guides/INTEGRATION.md) |

**Working on both tiers?** Leuven holds the authoritative copy of all project
files. On Sofia, check out the code directly from Git. Return all results
through [Globus from Sofia to Leuven](guides/SOFIA.md#globus-between-sites).
The [project workflow](guides/STORAGE.md#leuven-and-sofia) excludes transfers
from Leuven to Sofia.

For a new grant, first check [Sofia access and expiry](guides/SOFIA.md).
Keep real paths, accounts and run instructions in the project's `docs/VSC.md`.

## Check the evidence

Read [recent library changes](CHANGELOG.md) and [pending source reviews](UPSTREAM_CHANGES.md)
before adopting a revision. [Sources](SOURCES.md) explains how to locate
the original text and distinguish site policy from library conventions.
Check [Leuven status](https://status.vscentrum.be/tier2_leuven.html) or
[Tier-1 status](https://status.vscentrum.be/tier1_compute.html) for incidents.

## Maintain the library

Run these commands in the standalone checkout. Python 3.10+, Git and Bash
are sufficient. Git for Windows includes Bash.

| Command | Effect |
|---|---|
| `python scripts/maintain.py --check-only` | Check the existing snapshot, guides, Bash syntax and regression tests offline |
| `python scripts/maintain.py` | Check the official master branch, refresh changed sources and run checks |
| `python scripts/maintain.py --check-only --strict-review` | Also fail if any source review remains open |

The [daily refresh](.github/workflows/) is scheduled for 04:17 UTC. It can
publish generated source files, the license, review report and changelog.
A source refresh leaves authored guidance, review decisions and project pins
unchanged. Check the workflow history if a scheduled run is missing.

When the report flags a guide, read the changed source at the recorded
revision, then revise the affected instructions and examples. After review,
record the decision for that guide and run the strict checks. For example,

    python scripts/review.py guides/STORAGE.md --note "Checked storage policy against the staging instructions."
    python scripts/maintain.py --check-only --strict-review

Log substantive changes in [CHANGELOG.md](CHANGELOG.md). Keep generated
files under script control. See [AGENTS.md](AGENTS.md) for publication and
checkout boundaries.

## Publish downstream updates

The standalone repository has its own history even in the Literature
workspace. Its [configuration](scripts/library.json) identifies the library,
remote and submodule path. Run the commands below **from this checkout** to
target only VSC registrations. The parent workspace commands cover multiple
libraries.

After publishing a reviewed, clean library commit, preview the existing
consumers. Check the search root and each proposed pin before using the
second command, which commits and pushes the pin updates.

    python scripts/propagate_to_downstream.py --dry-run
    python scripts/propagate_to_downstream.py --push

For an independent clone, supply an absolute consumer search directory with
`--root`. Preserve pending work and inspect any skipped registrations.
See [integration](guides/INTEGRATION.md) for updating a single project.

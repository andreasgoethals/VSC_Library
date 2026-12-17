# Sources and provenance

## Find an official instruction

[hpcleuven/VscDocumentation](https://github.com/hpcleuven/VscDocumentation)
publishes the source behind [docs.vscentrum.be](https://docs.vscentrum.be/).
The library tracks its master branch and retains its [GPL-3.0 license](LICENSE).

1. Search [the offline snapshot](<VSC Repository.txt>) for `FILE: ` followed
   by the path cited in a guide, or search for the original RST label.
2. Use [sources.json](sources.json) to identify the exact upstream commit,
   date, file hashes and snapshot hash. For a permanent citation, link to
   the source path at that commit. Line numbers in the combined file move.
3. Check [the review report](UPSTREAM_CHANGES.md) for changed, added or
   removed files that affect a guide. [Review metadata](guides/reviewed_sources.json)
   records the source patterns and hashes used for each comparison.

The snapshot preserves upstream text, including historical pages, examples,
build files and other VSC sites. Apply the rules of the target site.
Images, spreadsheets and PDFs appear in the asset inventory. Retrieve the
original file at the recorded commit to inspect it. The refresh reads source
as data and rejects missing core files and unexpected large reductions.

## Current operational sources

| Topic | Official reference |
|---|---|
| VSC starting point | [Documentation](https://docs.vscentrum.be/) |
| wICE | [Quick start](https://docs.vscentrum.be/leuven/wice_quick_start.html) |
| Mindwell | [Quick start](https://docs.vscentrum.be/leuven/mindwell_quick_start.html) |
| Leuven scheduler policy | [Site-specific Slurm](https://docs.vscentrum.be/leuven/slurm_specifics.html) |
| Hardware | [Leuven Tier-2 hardware](https://docs.vscentrum.be/leuven/tier2_hardware.html) |
| Storage | [Leuven storage](https://docs.vscentrum.be/leuven/tier2_hardware/kuleuven_storage.html) |
| File-system selection | [Parallel filesystems](https://docs.vscentrum.be/leuven/tier2_hardware/parallel_filesystems.html) |
| Browser access | [Web portal documentation](https://docs.vscentrum.be/compute/portal/index.html) |
| Leuven browser service | [KU Leuven OnDemand](https://ondemand.hpc.kuleuven.be/) |
| Tier-1 compute and retention | [Sofia at VUB](https://docs.vscentrum.be/brussel/tier1_sofia.html) · [VSC Hub](https://hub.vscentrum.be/) |
| Inter-site transfer | [VSC collections](https://docs.vscentrum.be/globus/collections.html) · [CLI](https://docs.vscentrum.be/globus/cli.html) · [Python SDK](https://docs.vscentrum.be/globus/python_sdk.html) |
| Transfer options and timing | [Globus transfer](https://docs.globus.org/cli/reference/transfer/) · [Task details](https://docs.globus.org/cli/reference/task_show/) · [Effective transfer rate](https://docs.globus.org/faq/transfer-sharing/) |
| Service incidents | [Leuven](https://status.vscentrum.be/tier2_leuven.html) · [Tier-1](https://status.vscentrum.be/tier1_compute.html) |
| Scheduler command semantics | [Slurm manuals](https://slurm.schedmd.com/documentation.html) |

Check the relevant live page for current incidents. Compute, login, portal
and transfer services can have different availability.

## Evidence and scope

The Leuven portal announcement of 1 October 2026 described its credit
dashboard, support form, module index and removal of Genius. It was an
authenticated notice supplied by a user. Current partition and storage
rules come from the public site documentation.

The [cross-site workflow](guides/STORAGE.md#leuven-and-sofia) and the
[Leuven templates](<slurm templates/README.md>) are library recommendations
drawn from research projects. VSC sets the actual access, allocation and
retention rules. The Globus path examples reflect read-only collection
checks on 17 December 2026. A successful listing establishes read access
only. Check permissions and directory spelling for each grant.

## GitHub automation references

- [Scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
- [Dependabot configuration](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference)

The GitHub actions used by the workflows are pinned to official action revisions.

# Tier-1 Sofia

Sofia is the VSC Tier-1 compute cluster hosted at VUB. It has its own
login service, scheduler and scratch storage.
[Leuven holds the complete, authoritative project](STORAGE.md#leuven-and-sofia).
On Sofia, clone or fetch the code directly from Git and check out the approved
commit with its pinned submodules. Return every result to Leuven via Globus.
Do not transfer files from Leuven to Sofia.

## Access and allocation

1. Confirm project membership in [VSC Hub](https://hub.vscentrum.be/).
   Check **Resources** for allocation and usage. Record the storage limit
   and end date. Use the grant only for its approved work.
2. Check [Tier-1 status](https://status.vscentrum.be/tier1_compute.html).
   Open [Sofia OnDemand](https://portal.sofia.vub.be/) or connect with
   `ssh YOUR_VSC_ID@login.sofia.vub.be` using VSC SSH authentication.
   MFA certificates work from any public network. A key registered on the
   VSC account page requires a Flemish university network, for example
   through the university VPN or a VSC Tier-2 cluster.
   Verify the first host fingerprint against the [Sofia guide](https://docs.vscentrum.be/brussel/tier1_sofia.html).
   A valid certificate alone cannot establish that the login service is online.
3. Use the partition and Slurm account specified in the award for batch
   jobs and portal sessions, except on `zen5_vis` as described below. The Hub resource name can differ from the
   Slurm account string. See [H200 requests](#h200-jobs).

## Storage and expiry

Sofia has its own `$HOME`. Leuven `$VSC_HOME` and `$VSC_DATA` are unavailable
as direct paths. Use the allocated project scratch directory for the working
set. Daily snapshots provide a short recovery window of seven days. Maintain
an independent backup.

Return and verify outputs **before the grant ends**. At expiry the grant loses
compute and project write access. Globus provides a 60-day window to retrieve
data. VSC deletes the project data after that window.

## Globus between sites

**Sofia project scratch → Leuven project storage.**
Use the [VSC collections directory](https://docs.vscentrum.be/globus/collections.html).
Select **VSC sofia projects** for awarded projects. The managed collections transfer data directly.
Your PC can disconnect after submission.
Globus Connect Personal is only needed when using the PC as a collection.

| Location | Path in Globus File Manager or the CLI |
|---|---|
| Source on Sofia | `/sofia/projects/GRANT/PROJECT/` using the exact grant directory spelling |
| Destination on Leuven GPFS | `/GROUP/PROJECT/` because the collection already opens at `/gpfs1/project` |

List the parents first. A grant ID printed in capitals can have a lowercase
directory. Match the listing exactly. Confirm the Sofia run directory exists
and choose a fresh destination in the authoritative Leuven project.

### PowerShell preview

With the [Globus CLI](https://docs.vscentrum.be/globus/cli.html) installed,
run `globus whoami`. If needed, use `globus login` and follow any collection
consent prompts. Browser access alone does not grant CLI consent. The
following UUIDs identify public VSC collections. Replace the four placeholder
names (`GRANT`, `GROUP`, `PROJECT` and `RUN_ID`) with verified values. This
example returns a closed run directory containing all its results.

```powershell
$leuven = '49da2af5-d757-4998-8dc1-b5cecb91893d'
$sofia = 'd9e37ac8-6279-45a6-8622-0e7811aa8ace'
globus ls "${leuven}:/"
globus ls "${sofia}:/sofia/projects/"

$source = "${sofia}:/sofia/projects/GRANT/PROJECT/runs/RUN_ID/"
$target = "${leuven}:/GROUP/PROJECT/runs/RUN_ID/"
globus transfer $source $target --recursive --sync-level checksum --verify-checksum --dry-run
```

The preview shows the requested paths. It does not test write access, enumerate
all changes or measure speed. Before removing `--dry-run`, confirm that
the source is Sofia and the destination is a fresh Leuven run directory.
Checksum sync skips matching files but **can overwrite a different file at
the same path**. Leave destination deletion disabled.

Record the task ID and inspect `globus task show TASK_ID` or File Manager
**Activity**. Wait for `SUCCEEDED` and verify the manifest. Follow the
[return procedure](STORAGE.md#leuven-and-sofia) for completed runs.

For automation, the [Python SDK](https://docs.vscentrum.be/globus/python_sdk.html)
supports directory listings, transfer submission and task status. Obtain
consent for the client and both collections. Keep credentials outside Git.

### Estimate transfer time

Use the effective rate of a completed, representative task in the same
direction. Divide the new bytes by that rate in bytes per second. For example,
100 GB at 250 MB/s takes about 6 minutes 40 seconds using decimal units.
This is an illustration. File counts, checksum scans, retries and site load
affect elapsed time. A dry run and the cluster's internal network speed cannot
predict the rate between sites. See the [Globus transfer FAQ](https://docs.globus.org/faq/transfer-sharing/).

## H200 jobs

Sofia has 98 nodes across four partitions in the reviewed inventory.

| Partition | Nodes | Use |
|---|---:|---|
| `zen5_dense` | 56 | CPU workloads |
| `zen5_himem` | 16 | High-memory CPU workloads |
| `zen4_h200` | 22 | Eight H200 GPUs per node, 176 total |
| `zen5_vis` | 4 | Visualization and light debugging on RTX 5000 Ada |

For light interactive work on `zen5_vis`, the default `vsc` account suffices.
Jobs consume no credits. The limit per user is **one GPU and 32 CPU cores**
across all concurrent jobs on that partition. Requests exceeding either
limit wait in the queue.

Use Sofia's own Slurm service. Omit Leuven cluster selectors. On
`zen4_h200`, request **exactly 24 CPU cores per GPU**. For one task per GPU,
use `--ntasks-per-gpu=1` and `--cpus-per-task=24` with the desired
`--gpus-per-node`. Two GPUs therefore require 48 cores. Set the account,
partition, node count and realistic walltime explicitly. Sofia rejects
`--mem`, `--mem-per-cpu` and `--mem-per-gpu`.

Jobs start with a clean environment. Load the Sofia toolchain in the job,
check local paths and run a small application test on the target GPU before
scaling. For application benchmarks, record the workload, Git revision, GPU
count, elapsed time, memory use and throughput at each scale. Compare the
same workload across allocations.

## Troubleshooting

- **Directory not found** — verify the collection root and case first.
- **Login errors or HTTP 502** — check service status, then retry a read.
  For persistent failures, retain the request ID, time and collection name
  for VSC support at `support@vscentrum.be`. Exclude tokens.
- **Interrupted transfer** — check the original task before retrying.
  Keep both copies until the destination passes verification.

Offline sources include `source/brussel/tier1_sofia.rst`,
`source/globus/collections.rst`, `source/globus/cli.rst` and
`source/globus/python_sdk.rst`. See also the
[transfer options](https://docs.globus.org/cli/reference/transfer/) and
[task details](https://docs.globus.org/cli/reference/task_show/).

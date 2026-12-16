# Storage, staging and transfer

## Choose storage by lifetime and I/O

| Variable / tier | Default Leuven quota | Intended role | Protection |
|---|---:|---|---|
| VSC_HOME | 3 GiB | Small configuration and personal files | Backup and snapshots |
| VSC_DATA | 75 GiB | Persistent modest-I/O files, code and compact logs | Backup and snapshots |
| VSC_SCRATCH | 500 GiB | Active compute working files | No backup; 30-day unused-file cleanup |
| VSC_SCRATCH_NODE | 200 GiB on P100/V100, 600 GiB on other listed Leuven nodes | Job-local temporary data | Removed when the job ends |
| Group project storage | By request, per cluster | Shared active data on Lustre or GPFS | No backup. The team manages retention |

The HOME/DATA defaults apply to Leuven/Hasselt accounts; other home institutes
can have different quotas. Check both space and inode usage. A directory full
of small files can exhaust an inode quota before the byte quota.

On the cluster, myquota shows usage of VSC_HOME, VSC_DATA and VSC_SCRATCH,
including file (inode) counts where a file quota is set. The Usage section of
the [VSC account page](https://account.vscentrum.be) shows the same per-storage
data. Use du sparingly: it stresses the shared file systems. Jobs may crash
unexpectedly as usage approaches a limit.

## Shared project storage

A VSC group needs a separate allocation on each cluster. wICE uses Lustre
(`VSC_PROJECT_LUSTRE1`) and still uses the older *staging* name in some paths.
Mindwell uses GPFS (`VSC_PROJECT_GPFS1`). These variables point to the storage
roots. Each group has its own directory below the appropriate root.

KU Leuven bills project storage by monthly peak use. The team keeps track of
active data and removes obsolete files. There is no automatic scratch-style
cleanup, although inactive data can affect requests for additional space.
Keep an independent copy of irreplaceable results. Neither project filesystem
provides a backup.

Group moderators have extended file-management permissions on Mindwell and on
new wICE allocations. Older wICE groups can request them from the service desk.
[Official Leuven storage policy](https://docs.vscentrum.be/leuven/tier2_hardware/kuleuven_storage.html#project-storage)

## Recover files from snapshots

For KU Leuven and UHasselt, snapshots cover `$VSC_HOME` and `$VSC_DATA`.
Look in the `.snapshot` directory of the folder where the file was stored.
Choose a snapshot from before the deletion or change, then copy the file to a
safe location. The [official HPC Data Recovery guide](https://docs.vscentrum.be/data/hpc_data_recovery.html#restoring-snapshot)
describes where to find the snapshots and how long they are kept. Use its
KU Leuven/UHasselt tab.

## Lustre and GPFS are different compute tiers

wICE uses Lustre, while Mindwell uses IBM Storage Scale / GPFS. Intensive I/O
must use the filesystem native to the compute cluster. Cross-mounted storage
enables transfers, not a license to stream training data from the other cluster.
Administrators may cancel jobs that violate this rule.

On login nodes and wICE compute nodes, VSC_SCRATCH points to Lustre.
On Mindwell compute nodes it points to GPFS. Each has a separate default 500 GiB quota.
Use VSC_SCRATCH_LUSTRE1 and VSC_SCRATCH_GPFS1 when a transfer must name both
locations explicitly. VSC_PROJECT_LUSTRE1 and VSC_PROJECT_GPFS1 identify group
storage roots when available; the actual group directory is project-specific.

**GPFS is not accessible from the wICE P100/V100 nodes.** Stage their inputs
onto Lustre before submission and check every required path from the allocation.
Do not build a GPU job that depends on reading its environment from GPFS.

## Staging without losing work

1. Keep the authoritative inputs/checkpoints on approved persistent storage.
2. Stage the required working set to the native filesystem.
3. Verify sizes and, where useful, checksums before starting compute.
4. Give concurrent jobs separate temporary/cache locations; protect any shared
   result writer with a suitable lock or one-writer ownership.
5. Save durable results and checkpoints to their agreed permanent location.
6. Inspect the successful transfer before removing any source; these examples
   intentionally do not delete user data.

Scratch cleanup follows access-time policy. A move or timestamp-preserving
transfer can leave old timestamps on newly staged files. The official advice
for initial scratch copies is cp without -a. The transfer template likewise
does not preserve timestamps. Instead, a rerun skips files that already exist
under their final name, so it never updates or overwrites a destination file;
use a fresh destination when the source has changed. Do not use periodic touching as a substitute
for moving inactive valuable data to appropriate storage.

Node-local scratch disappears after the allocation. Copying only during normal
exit is insufficient protection against a killed job or failed node; checkpoint
periodically to durable storage. Tar archives, SQLite databases and other
consolidated formats can reduce small-file load, but require a suitable
application format and concurrency contract.

## Transfers

Use login nodes only for transfers taking a few minutes. Longer Lustre/GPFS
copies belong in a transfer allocation, for example the
[transfer template](<../slurm templates/transfer.slurm>) on an interactive
partition where both filesystems are visible.

For large external transfers, select the source and destination collections
in Globus File Manager. For a folder on your own computer, create a personal
collection with Globus Connect Personal. Keep the computer awake and the app
running until the transfer finishes. You can close the browser and check
Activity later. Review collection permissions and transfer encryption before
moving sensitive data.

For Lustre–GPFS volumes exceeding 1 TB, Leuven specifically recommends transfer
jobs over Globus for performance.
SCP/SFTP or the portal work for smaller transfers; do not assume a remote
environment variable expands on the local PowerShell side.

Compare manifests before replacing a populated dataset/cache. Never run a
recursive cleanup against a computed storage root without checking its exact
resolved path and ownership.

## Desktop access to Tier-1 Data

The official Tier-1 Data client list now includes ownCloud desktop. On Windows
it can use virtual files and download content on demand. The documented macOS
and Linux client downloads the selected tree, so select a small collection
and check local disk space first. Check sync status before freeing local space
and avoid concurrent edits to the same file. Use ManGO for metadata and
permissions, and a supported bulk-transfer client for large datasets.
A ManGO persistent URL follows an object or collection across moves and
renames. Deleting the item breaks the link. This
client serves Tier-1 Data, separate from Leuven compute scratch.

Sources: source/leuven/tier2_hardware/kuleuven_storage.rst,
source/data/data_management_guidelines.rst, source/globus/collections.rst,
source/globus/using_globus_via_web.rst,
source/leuven/tier2_hardware/parallel_filesystems.rst,
source/data/hpc_data_recovery.rst, source/data/hpc_data_recovery_leuven.rst,
source/accounts/managing_disk_usage.rst, source/data/managing_storage_usage.rst,
source/data/tier1data/clients/mango_portal.rst, source/data/storage.rst, source/data/tier1data/clients.rst and
source/data/tier1data/clients/ownCloud.rst.

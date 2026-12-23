# Storage, staging and transfer

## Leuven and Sofia

**Leuven is the authoritative home for all project files.** Keep the complete
project in Leuven, including the code revision, inputs, configuration and
every run's results. Sofia provides temporary workspace for Tier-1 compute.
This is a project convention for using both tiers.

**Between these sites, use Globus only from Sofia to Leuven.** Never copy files from
Leuven to Sofia, including inputs, starting checkpoints or environments.
Do not mirror the two locations or propagate deletions.

1. **Prepare the run.** On Sofia, clone or fetch directly from the project's
   Git remote. Check out the published commit and its recorded submodule
   pins. Build the environment for Sofia. Verify that the required inputs
   are available from an approved source on Sofia and match the versions
   recorded in Leuven. If they are unavailable, pause the run.
2. **Isolate the output.** Use one folder per project, a unique run ID and
   one writer per run. Record the commit, input hashes and settings. Keep
   results, logs, checkpoints and run metadata together under the run ID.
3. **Return every result.** Use [managed Globus collections](SOFIA.md#globus-between-sites)
   to copy the complete run into a fresh directory in Leuven. Include results
   from interrupted runs. During long runs, return closed checkpoint generations
   periodically. Resume only from a complete, verified checkpoint. Never
   transfer files or databases while they are being written.
4. **Verify the Leuven copy.** Record the Globus task ID, wait for
   `SUCCEEDED` and compare relative paths, file counts, sizes and checksums
   against the run manifest. Keep conflicting versions separate. Retain the
   Sofia source until recovery from Leuven has been verified.

Complete the return before [Sofia grant expiry](SOFIA.md#storage-and-expiry).
Keep independent backups of irreplaceable files.

## Choose storage by lifetime and I/O

The following quotas and cleanup rules apply to Leuven. For Tier-1,
check [Sofia storage and expiry](SOFIA.md#storage-and-expiry).

| Variable / tier | Default Leuven quota | Intended role | Protection |
|---|---:|---|---|
| VSC_HOME | 3 GiB | Small configuration and personal files | Backup and snapshots |
| VSC_DATA | 75 GiB | Persistent modest-I/O files, code and compact logs | Backup and snapshots |
| VSC_SCRATCH | 500 GiB | Active compute working files | No backup; 30-day unused-file cleanup |
| VSC_SCRATCH_NODE | 200 GiB on P100/V100, 600 GiB on other listed Leuven nodes | Job-local temporary data | Removed when the job ends |
| Group project storage | By request, per cluster | Shared active data on Lustre or GPFS | Team-managed retention, no backup |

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

For Leuven scratch, use `cp` without `-a` for an initial local copy.
Moving a file or preserving old access times can make it eligible for
immediate cleanup. Keep durable copies of valuable data elsewhere.

Node-local scratch disappears when the allocation ends. Give concurrent
tasks separate temporary paths. Save [checkpoints](SLURM.md#checkpoints-and-walltime)
periodically to shared storage so an interrupted job can recover.

## Transfers

| Route | Method |
|---|---|
| Sofia project scratch → Leuven GPFS | Use [managed Globus collections](SOFIA.md#globus-between-sites) and the [return procedure](#leuven-and-sofia). |
| Leuven Lustre ↔ GPFS | For copies over a few minutes, use a [transfer allocation](<../slurm templates/README.md#transfer-and-interactive-helpers>) with both filesystems visible. Leuven recommends transfer jobs over Globus for volumes above 1 TB on this route. |
| Personal computer ↔ VSC | Use the portal or SCP/SFTP for small files. For large transfers, use Globus Connect Personal and keep the computer awake with the app running. |

Check permissions and encryption requirements before moving sensitive data.
In Globus File Manager, track progress in **Activity** after closing the
transfer tab. Verify the destination before retiring any source.

## Desktop access to Tier-1 Data

Tier-1 Data is a separate service from Sofia compute scratch. Its ownCloud
desktop client supports Windows, macOS and Linux. On Windows
it can use virtual files and download content on demand. The documented macOS
and Linux client downloads the selected tree, so select a small collection
and check local disk space first. Check sync status before freeing local space
and avoid concurrent edits to the same file. Use ManGO for metadata and
permissions, and a supported bulk-transfer client for large datasets.
A ManGO persistent URL follows an object or collection across moves and
renames. Deleting the item breaks the link.

Sources: source/leuven/tier2_hardware/kuleuven_storage.rst,
source/data/data_management_guidelines.rst, source/globus/collections.rst,
source/globus/using_globus_via_web.rst,
source/leuven/tier2_hardware/parallel_filesystems.rst,
source/data/hpc_data_recovery.rst, source/data/hpc_data_recovery_leuven.rst,
source/accounts/managing_disk_usage.rst, source/data/managing_storage_usage.rst,
source/data/tier1data/clients/mango_portal.rst, source/data/storage.rst, source/data/tier1data/clients.rst and
source/data/tier1data/clients/ownCloud.rst.

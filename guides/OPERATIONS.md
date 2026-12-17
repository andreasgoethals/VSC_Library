# Credits, failures and support

For Sofia, track grant resources in [VSC Hub](https://hub.vscentrum.be/)
and check [Tier-1 status](https://status.vscentrum.be/tier1_compute.html).
See [Sofia troubleshooting](SOFIA.md#troubleshooting) for transfer errors.
The credit formulas and payment accounts below apply to Leuven.

## Credits

Both wICE and Mindwell use credit accounts. Supply an authorized account
for each submission. Jobs on the dedicated `interactive` partition of either
cluster consume no credits. An interactive session on a regular partition
uses that partition's rates.

KU Leuven users can request introduction credits (a limited amount of free
credits for test and development) and project credits for research and
production runs; see the Service Catalog. Introduction credits are held in a
personal account named intro_vscxxxxx, where vscxxxxx is your own VSC
username, and selected like any other account with --account. UHasselt users
use the credit request form; others contact their VSC coordinator.

Inspect your balance and usage with the following commands. Adjust the dates.

    sam-balance
    sam-quote --help
    sam-statement --account=YOUR_ACCOUNT
    sam-list-usagerecords --account=YOUR_ACCOUNT --start=2026-10-01 --end=2026-10-31

The OnDemand dashboard also shows balances. Account permissions determine
which transactions you can see.

### Cost formula

Check the partition's `TRESBillingWeights` with
`scontrol show partitions --clusters=wice` or the Mindwell equivalent.
Billing uses allocated resources and actual running time. A request for
a whole Ice Lake node's memory can count as 72 cores even if the program
uses one thread. GPU jobs also pay for their allocated CPU cores.

    CPU charge per minute = CPU weight × effective cores
    GPU job charge per minute = CPU charge per minute + GPU weight × GPUs

The official example uses two 72-core Ice Lake nodes for 150 minutes.
It rounds the combined rate down before multiplying by elapsed minutes.

    floor(2.546296296 * (2 * 72)) * 150 = 54 900 credits

`sam-quote` estimates the cost of the same request at its time limit.

    $ sam-quote sbatch --account=YOUR_ACCOUNT --clusters=wice --nodes=2 \
                       --ntasks-per-node=72 --time=2:30:00 myjobscript.slurm
    54900


### Charge rates

Reviewed TRESBillingWeights, in credits per allocated CPU core or GPU per minute.
These are reference values from the reviewed source, not full-job quotes,
and they do not imply equal throughput or equal cost per experiment.

| Cluster | Resource | Type | Credits / minute |
|---|---|---|---:|
| wICE | Skylake | CPU core | 4.630 |
| wICE | Cascadelake | CPU core | 4.630 |
| wICE | Ice Lake | CPU core | 2.546 |
| wICE | Ice Lake (bigmem) | CPU core | 4.398 |
| wICE | Ice Lake (hugemem) | CPU core | 18.519 |
| wICE | Sapphire Rapids | CPU core | 3.472 |
| wICE | Zen4 Genoa | CPU core | 3.472 |
| wICE | P100 | GPU | 41.667 |
| wICE | V100 | GPU | 59.583 |
| wICE | A100 | GPU | 141.667 |
| wICE | H100 | GPU | 569.444 |
| Mindwell | Granite Rapids | CPU core | 2.604 |
| Mindwell | Granite Rapids (bigmem) | CPU core | 3.038 |
| Mindwell | B200 | GPU | 437.500 |

Confirm the live rates before budgeting. Compare total cost per completed
experiment, including the CPU resources attached to GPU jobs.

## Troubleshooting order

| Symptom | Check first |
|---|---|
| Cannot log in / nothing starts | [Leuven status](https://status.vscentrum.be/tier2_leuven.html) and maintenance notices |
| Submission rejects partition | Explicit cluster, actual partition and requested resource limits |
| Account / balance warning | sam-balance, account membership, requested cost and quota |
| srun/mpirun CPU request mismatch | Explicit memory plus `--cpus-per-task`; inspect `SLURM_CPUS_PER_TASK` and `SLURM_TRES_PER_TASK`, then apply the [documented workaround](SLURM.md#explicit-memory-and-cpu-requests) |
| Long pending time | squeue reason, resource size, QoS, dependency and reservation |
| Python package missing | Exact interpreter, environment hook, module stack and kernel selection |
| CUDA unavailable / unsupported kernel | Actual allocated GPU, host driver, framework build and real operation preflight |
| GPU idle | CPU data preparation, worker counts, I/O, model placement and synchronization |
| GPFS path absent on P100/V100 | Pre-stage to Lustre; those nodes cannot access GPFS |
| No space / cannot write logs | Both byte and inode quota, HOME caches, DATA/project/scratch choice |
| Scratch files disappeared | Access-time purge and whether valuable inputs had persistent copies |
| Job killed / OUT_OF_MEMORY | State, exit code, host-memory peak, VRAM peak and worker duplication |
| TIMEOUT / interrupted writer | Latest complete checkpoint and manifest; preserve partial evidence |
| SQLite / shared-output conflicts | Actual concurrent writers, filesystem locking and one-writer ownership |

## Support report

Use OnDemand's Help menu when available, or the service's published support
route. Include the cluster, job ID, time, partition, minimal resource request,
software versions, failing operation and relevant short error. State what
worked previously and whether a maintenance event overlaps the failure.
Remove access tokens, private keys, sensitive dataset contents and unrelated
personal/account information.

Sources: source/leuven/credits.rst, source/leuven/slurm_accounting.rst,
source/leuven/slurm_specifics.rst, source/leuven/wice_quick_start.rst,
source/leuven/mindwell_quick_start.rst and
source/accounts/managing_disk_usage.rst.

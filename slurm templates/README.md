# Slurm templates

These are **Leuven Tier-2 templates**. For [Sofia H200 jobs](../guides/SOFIA.md#h200-jobs)
use a project-owned script with Sofia's resource rules. The transfer template
handles locally visible filesystems. Use [Globus](../guides/SOFIA.md#globus-between-sites)
to return all Sofia results to Leuven. Do not transfer files in reverse.

## Submission contract

Mount this library at vsc-library and submit from the parent project's root.
For Python jobs, the first two script arguments are:

1. Absolute project checkout directory.
2. Absolute Python executable from the intended environment.

All remaining arguments go to Python, except checkpoint.slurm, which first
consumes an explicit maximum automatic restart count.
The application can be a script or a module selected with -m.
Override REPLACE_ME with your authorized account at submission.
Adapt the CPU, GPU and time requests to a measured workload.

    sbatch --account=YOUR_ACCOUNT "vsc-library/slurm templates/cpu.slurm" "$PWD" /absolute/path/to/python -m your_package.prepare
    sbatch --account=YOUR_ACCOUNT "vsc-library/slurm templates/gpu_debug.slurm" "$PWD" /absolute/path/to/python -m your_package.gpu_preflight

If the interpreter needs modules or activation, supply
`scripts/vsc_environment.sh` in the project. The helper temporarily relaxes
`nounset` while sourcing it. See [software setup](../guides/SOFTWARE.md)
for thread limits, temporary caches and staging model files.

The templates use partition-default memory. Read the
[Leuven CPU and memory rules](../guides/SLURM.md#explicit-memory-and-cpu-requests)
before altering a request. The initial logs use `slurm-%x-%j.out` and
`slurm-%x-%j.err` in the submission directory. Arrays use `%A_%a` in
place of `%j`. Check [submission rules](../guides/SLURM.md#describe-the-workload-explicitly)
before changing log paths.

## Available files

| File | Purpose |
|---|---|
| [cpu.slurm](cpu.slurm) | Threaded CPU work on wICE |
| [cpu_mindwell.slurm](cpu_mindwell.slurm) | CPU work on Mindwell |
| [gpu_p100.slurm](gpu_p100.slurm) | Single P100 on wICE; Lustre-only inputs/environment |
| [gpu_v100.slurm](gpu_v100.slurm) | Single V100 on wICE; Lustre-only inputs/environment |
| [gpu_a100.slurm](gpu_a100.slurm) | Single A100 on wICE |
| [gpu_h100.slurm](gpu_h100.slurm) | Single H100 on wICE |
| [gpu_b200.slurm](gpu_b200.slurm) | Single B200 on Mindwell; native GPFS I/O |
| [gpu_debug.slurm](gpu_debug.slurm) | Short full-A100 debugging allocation |
| [array.slurm](array.slurm) | Ten independent CPU tasks, at most two active together |
| [multi_gpu.slurm](multi_gpu.slurm) | Four A100s on one node via torchrun; CPU threads divided per worker; application must implement DDP |
| [checkpoint.slurm](checkpoint.slurm) | Forward USR1 to a checkpoint-aware Python application; bounded opt-in requeue; appended logs |
| [transfer.slurm](transfer.slurm) | Retry-safe directory copy without deletion or overwriting in an interactive-partition allocation |
| [interactive.sh](interactive.sh) | Request an interactive login shell allocation |
| [environment.sh](environment.sh) | Quoting, interpreter check, thread bounds, temporary caches and run identity |

Array applications read SLURM_ARRAY_TASK_ID to select work and unique output
locations. The script does not silently append an application-specific flag.
Customize the array range and concurrency limit when submitting.

The environment helper logs the VSC commit recorded by the parent and the
commit actually checked out. A mismatch warrants investigation before
attributing results to a library revision. An unavailable value means the
helper could not establish that part of the run history.

## Transfer and interactive helpers

The transfer script accepts two absolute directories visible to its wICE
interactive allocation.

    sbatch --account=YOUR_ACCOUNT "vsc-library/slurm templates/transfer.slurm" /absolute/source /absolute/destination

The script copies directory contents without preserving timestamps. It
keeps partial files in `.rsync-partial` and skips existing destination files
even if their contents differ. Retry an interrupted copy with the same
source version. Use a fresh destination for changed inputs. The script keeps relative links that
stay within the transfer tree. It skips absolute links and links pointing
outside the tree. Review linked inputs before submission and verify the copy
against the source manifest. See [scratch lifetime](../guides/STORAGE.md#staging-without-losing-work).

For an interactive shell, run the following command on a Leuven login node.
Replace `wice` with `mindwell` for Mindwell.

    bash "vsc-library/slurm templates/interactive.sh" YOUR_ACCOUNT wice

## Checkpoint contract

The application must handle USR1 by writing a complete compatible checkpoint
to durable storage, then exit with status 85. Its normal invocation must
resume that checkpoint automatically. The wrapper does not implement model
serialization, locking or checkpoint validation for the application.

    sbatch --account=YOUR_ACCOUNT "vsc-library/slurm templates/checkpoint.slurm" "$PWD" /absolute/path/to/python 0 -m your_package.train

The third argument 0 disables the wrapper's automatic requeue. A value from
1 to 10 permits at most that many automatic restarts after a confirmed
checkpoint status. The wrapper never requeues an ordinary failure or an
unconfirmed checkpoint. Because the script sets --requeue, Slurm itself may
also requeue the job, for example after a node failure. The wrapper cannot
bound those restarts, but they increase SLURM_RESTART_COUNT and so consume
the same budget. With limit 0, pass `--no-requeue` to request no system
restarts. The site's [ForceRequeueOnFail setting](https://slurm.schedmd.com/sbatch.html#OPT_no-requeue)
can override that request. When the application saves a checkpoint and the
wrapper has no restarts left, the script returns 85. This nonzero exit
does not satisfy an `afterok` dependency. Resume from the saved checkpoint
before treating the computation as complete.
Logs are opened in append mode, so each restart adds to the same job log.
Adapt the default CPU resources to a GPU allocation only when the application
and resume contract have been tested.

Project-specific modifications belong in parent scripts and docs/VSC.md;
do not edit these shared files from a submodule checkout.

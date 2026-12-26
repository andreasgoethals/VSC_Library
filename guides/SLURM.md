# Slurm submission, monitoring and resume

The commands and memory workarounds below target Leuven Tier-2.
For [Sofia H200 jobs](SOFIA.md#h200-jobs), use the grant account and
Sofia scheduler. Explicit memory requests are rejected there.

## Describe the workload explicitly

Use one task with several CPUs for an ordinary threaded Python process.
Use several tasks when the program really launches cooperating processes.
An array represents independent tasks with distinct input/configuration IDs.
GPU count is separate from the CPU task count.

At Leuven, explicitly select the cluster even though the login-node default
for queries is wICE. Use an authorized credit account, real partition,
measured memory and a realistic walltime. Start a small pilot before a large grid.

Use the [template index](<../slurm templates/README.md>) for submission
commands, arguments and log names. For a cost estimate, prefix the planned
submission with [sam-quote](OPERATIONS.md#cost-formula).

SBATCH directives are parsed before the Bash body. They do not expand ordinary
shell variables. Templates use simple relative log names in the submission
directory so Slurm can open the initial logs before any code runs.
Create custom log directories before submission; creating them later in the job
does not fix a failed initial output-file open.

Leuven does not normally inherit all submission-shell variables. The templates
pass project paths and the interpreter as positional arguments. Where an
environment variable really must be exported, follow the site's documented
minimal-environment syntax; use export=ALL only when inheriting the whole
submission environment is deliberate and checked.

## Explicit memory and CPU requests

Combining an explicit memory request with `--cpus-per-task` can leave
`SLURM_CPUS_PER_TASK` and `SLURM_TRES_PER_TASK` inconsistent when memory causes
Slurm to allocate extra cores. `srun` and `mpirun` can then fail.

The Leuven templates set `--cpus-per-task` and use the partition's default
memory. Check `DefMemPerCPU` and the [per-GPU limits](CLUSTERS.md#cpu-resources-per-allocated-gpu).
If more RAM is needed, request additional cores within those limits and
recheck the cost.

For explicit memory, use a project-owned script and remove
`--cpus-per-task` first. Check the resulting CPU allocation and thread count.
Adding a memory override to an unchanged template risks the mismatch above.

## Monitor the right cluster

    squeue --clusters=all --me
    sinfo --clusters=wice
    sinfo --clusters=mindwell
    scontrol --clusters=mindwell show job JOB_ID
    sacct --clusters=all -j JOB_ID --format=JobID,JobName,State,Elapsed,AllocCPUS,MaxRSS,ExitCode
    slurm_jobinfo JOB_ID
    slurmtop

Use an actual job identifier in place of JOB_ID. Accounting memory can appear
on job-step rows and may be sampled; it is not a continuous profiler. Compare
allocated resources with application measurements and record code/input identity.

Pending is not a failed run. Inspect the reason: priority/resources, maintenance,
reservation, account balance, QoS or dependency. Resubmitting duplicates usually
does not resolve the underlying restriction. Some QoS limits constrain all
submitted active jobs, while others constrain resources in running jobs.

Cancel only a job you intend to cancel, with its explicit cluster and ID:

    scancel --clusters=mindwell JOB_ID

Do not cancel a whole user's workload as a generic troubleshooting step.

## Arrays and dependencies

The array template sets a small concurrency limit and exposes
SLURM_ARRAY_TASK_ID to the application. Give each task a unique output
namespace. A completed file alone is not proof of a valid finished task;
check its expected schema, code/configuration identity and completion marker.

For a same-cluster pipeline, submit the next job with
--dependency=afterok:JOB_ID. Capture the numeric ID from sbatch --parsable;
multi-cluster output can also include a semicolon and cluster name.
The dependency must refer to the correct cluster's job. Cross-cluster
dependency behavior should be verified with VSC rather than assumed.
Transfers and preprocessing can be separate allocations so a GPU does not
wait while expensive CPU preparation happens.

## Checkpoints and walltime

Checkpoint the application state, RNG state and relevant data/order position
periodically, using atomic replacement and a manifest/pointer written last.
Resume only from a complete compatible checkpoint. Verify completed outputs
before repeating expensive work.

The [checkpoint wrapper](<../slurm templates/README.md#checkpoint-contract>)
forwards a signal to the application. The application must save and validate
its own state. Distinguish wrapper-requested restarts from Slurm's system
requeues when choosing the restart limit. Budget for each new allocation.
To see earlier attempts under the same ID, select the job's cluster and
include [duplicate accounting records](https://slurm.schedmd.com/sacct.html#OPT_duplicates).

    sacct -D --clusters=wice -j JOB_ID --format=JobID,Submit,Start,End,State,ExitCode

Compare submission times and exit codes. A saved checkpoint with exit 85
still needs a successful continuation.

## Efficiency and evidence

Keep batch jobs short enough for scheduling where practical, but leave enough
time for initialization and checkpoint saving. Measure allocated host memory,
CPU workers, GPU utilization and storage waits on representative inputs.
Use the [credits guide](OPERATIONS.md) to estimate cost before expanding a sweep.
Log the project commit, VSC Library pin, environment, input/configuration
fingerprints, job ID, cluster, resources, outcome and artifact locations.

Sources: source/compute/jobs/clusters_slurm.rst,
source/leuven/slurm_specifics.rst, source/leuven/wice_quick_start.rst and
source/leuven/mindwell_quick_start.rst.

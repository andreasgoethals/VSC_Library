# Clusters and resource selection

Choose hardware for the workload, then check [where its data must live](STORAGE.md#lustre-and-gpfs-are-different-compute-tiers).
The tables below list Leuven limits from the [reviewed source](../UPSTREAM_CHANGES.md).
Use [Sofia's partition table](SOFIA.md#h200-jobs) for Tier-1.

## Leuven CPU and GPU choices

| Cluster | Partition | Main role |
|---|---|---|
| wICE | batch / batch_icelake | CPU work; Ice Lake nodes have 72 cores |
| wICE | batch_sapphirerapids | CPU work; Sapphire Rapids nodes have 96 cores |
| Mindwell | batch_graniterapids | CPU work; Granite Rapids nodes have 192 cores |
| wICE | bigmem | Ice Lake nodes with 2 TiB RAM; default 28,000 MiB per core |
| wICE | hugemem | One Ice Lake node with 8 TiB RAM; default 111,900 MiB per core |
| Mindwell | bigmem | Large host-memory CPU jobs; nodes with 1.5 TiB RAM |
| wICE | gpu_p100 | P100, 16 GiB GPU memory |
| wICE | gpu_v100 | V100, 32 GiB GPU memory |
| wICE | gpu_a100 / gpu | A100, 80 GiB GPU memory |
| wICE | gpu_h100 | H100, 80 GiB GPU memory |
| Mindwell | gpu_b200 | B200, 192 GiB GPU memory |
| wICE / Mindwell | interactive | Small interactive development and visualization |

For old Genius scripts, select wICE for P100 and V100 jobs.
Regular jobs generally have a 72-hour limit. Some partitions allow up to
168 hours, including `gpu_p100_long` and `gpu_v100_long`. Confirm the exact
name and time limit with [sinfo](SLURM.md#monitor-the-right-cluster).

For short tests, `gpu_a100_debug` and `gpu_p100_debug` allow one hour.
Only one `gpu_a100_debug` job per user can be queued at a time.

The big-memory partitions are charged at higher per-core rates than regular
Ice Lake/Granite Rapids cores; see [credits](OPERATIONS.md#credits).

The interactive partitions allow up to 16 hours and eight CPU cores. wICE
offers at most one A100 MIG slice with one seventh of the device resources,
not a whole 80 GiB GPU. Mindwell's interactive GPU is an RTX 5000 Ada with
32 GiB. A small interactive allocation is not representative of a full A100
or a B200 production job.

## CPU resources per allocated GPU

| Cluster / partition | Maximum cores per GPU | Maximum host memory per GPU (MiB) |
|---|---:|---:|
| wICE gpu_p100* | 9 | 45,000 |
| wICE gpu_v100* | 4 | 84,000 |
| wICE interactive | 8 | 60,000 |
| wICE gpu_a100 / gpu | 18 | 126,000 |
| wICE gpu_h100 | 16 | 187,200 |
| Mindwell gpu_b200 | 24 | 194,400 |

These are ceilings, not recommended minimum requests. Request enough CPU
workers and RAM for the measured workload. A job may share the node with
other jobs, while retaining exclusive access to its allocated GPUs and cores.

Host RAM is distinct from VRAM. Slurm can allocate additional CPU cores to
satisfy host-memory requests, affecting both availability and credits.
Use the documented MB/MiB limits carefully: a G suffix is 1024 MiB, so a
rounded-looking request can cross a per-core threshold.

## Choosing a device

Measure peak VRAM, peak host RAM, time spent preparing inputs and actual GPU
utilization on a representative bounded task. A newer GPU does not fix a CPU
data-loading bottleneck or a job waiting on storage.

Check the [CUDA build and required kernels](SOFTWARE.md#cuda-drivers-and-application-kernels)
on the target device before scaling, especially on Blackwell B200.

Multi-GPU and multi-node runs need an explicitly distributed application.
wICE H100 nodes use Ethernet for inter-node traffic. Measure cross-node
scaling separately from single-node throughput.

See [Slurm memory requests](SLURM.md#explicit-memory-and-cpu-requests)
before increasing the CPU or memory allocation.

Sources: source/leuven/wice_quick_start.rst,
source/leuven/mindwell_quick_start.rst,
source/leuven/tier2_hardware/wice_hardware.rst,
source/leuven/tier2_hardware/mindwell_hardware.rst and
source/leuven/slurm_specifics.rst.

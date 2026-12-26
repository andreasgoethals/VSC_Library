# Software and reproducible environments

For [Leuven and Sofia](STORAGE.md#leuven-and-sofia), fetch the same published
revision and submodule pins directly from Git on each site. Pin dependencies
and rebuild the environment against each site's toolchain.
Avoid copying virtual environments or reusing absolute Leuven paths on
Sofia. Validate any staged container against the target GPU and driver.

## Modules and architecture

Load the required modules inside each job, using the site's login-shell
initialization. Avoid automatically loading application modules or activating
environments in .bashrc. The selected node architecture determines which
module tree and compiled libraries are appropriate.

Use `module avail`, `module spider` and `module help` on the target node.
Check `VSC_ARCH_LOCAL`, `VSC_ARCH_SUFFIX` and `MODULEPATH` to identify its
module tree. Mindwell's quick start distinguishes CPU and GPU software
stacks. Check availability before reusing a version from another node.

### Using EESSI at KU Leuven / UHasselt

Use EESSI in a session separate from local modules to avoid incompatible dependencies. Check that `ls /cvmfs/software.eessi.io`
lists files on the target cluster. In a fresh session or job, the Leuven instructions
use `module --force purge`, `unset MODULEPATH` and
`module use /cvmfs/software.eessi.io/init/modules/` in that order. Run
`module avail EESSI` and load an available version. The source illustrates
the procedure with `EESSI/2025.06`. Start a fresh session to return to the
local stack. [Official EESSI instructions](https://docs.vscentrum.be/compute/software/using_software/using_eessi.html)

### Debugging and profiling MPI programs

Choose tools built for the compiler and MPI stack used by the application.
For OpenMPI, check whether the target toolchain offers `tmpi` or `mpigdb`.
For OpenMPI or Intel MPI, Score-P records profiles and traces, Scalasca
analyses them and CubeGUI displays the results. Availability varies by
toolchain. [Official MPI guidance](https://github.com/hpcleuven/VscDocumentation/blob/d2038323de6e6d3a95937038c00efedd004aa99e/source/compute/software/developing_software/mpi_for_distributed_programming.rst)

### STAR-CCM+

Your group or department must provide the Siemens license. The STAR-CCM+
module bundles its dependencies, including OpenMPI. Load the application
module alone and choose a partition with InfiniBand for multi-node simulations.
See the [official batch example](https://github.com/hpcleuven/VscDocumentation/blob/d2038323de6e6d3a95937038c00efedd004aa99e/source/compute/software/software_specific_guidelines/STAR-CCM+.rst)
and check which versions are available on the target cluster.

## Python, virtual environments and conda

Record the module stack, interpreter path, Python version, dependency lock
and code revision in the run metadata. A virtual environment can shadow
conda. Check `sys.executable` inside the job. See the [template index](<../slurm templates/README.md#submission-contract>)
for interpreter arguments and the project activation hook.

For conda, VSC recommends the centrally installed Miniforge3 module.
Its base environment is shared and uses conda-forge by default. Load the
module and source its `conda.sh` in the session that needs it. On Leuven,
configure storage once, checking which scratch filesystem is selected.

    conda config --append envs_dirs "$VSC_DATA/conda_envs"
    conda config --append pkgs_dirs "$VSC_SCRATCH/conda_pkgs"

Conda packages generally cannot be combined with software modules.

For pip-based environments on top of modules, the vsc-venv module creates and
activates a per-architecture virtual environment from a requirements.txt and
an optional modules.txt, and reloads the same modules on each activation:

    module load vsc-venv
    source vsc-venv --activate --requirements requirements.txt --modules modules.txt
    source vsc-venv --deactivate

Its environments are created in a venvs subdirectory of the current directory.

Build/install on a suitable allowed setup node or allocation according to site
policy. Do not install in a populated shared environment while another job is
using it. Stage network-dependent artifacts before compute; the presence of
internet access on a login node does not establish compute-node connectivity.

## CUDA, drivers and application kernels

The NVIDIA driver belongs to the host. A CUDA toolkit/runtime and the CUDA
support built into PyTorch or another application belong to different layers.
The CUDA version shown by nvidia-smi is not a report of every Python package's
runtime or supported device kernels.

Inside a GPU allocation, record nvidia-smi output, the interpreter, framework
version and its CUDA version. Check the selected device and run the actual
operations the application needs. Merely importing torch or seeing a GPU does
not prove compatibility with a B200, custom extension or specific precision.

Do not assume a driver maintenance announcement means that environments,
extensions, fused kernels or downloaded wheels were rebuilt for you.

## Threads, caches and input preparation

Bound numerical-library threads to the allocation. The helper sets OMP, MKL,
OpenBLAS, BLIS and NumExpr thread limits from SLURM_CPUS_PER_TASK and disables
nested OpenMP parallelism. Choose data-loader workers with the same CPU budget
in mind. An array of jobs each spawning a machine-sized thread pool can
oversubscribe the allocated cores.

For a Leuven job, start with an empty private cache before loading software.
The [environment helper](../slurm%20templates/environment.sh) prefers
`VSC_SCRATCH_NODE`, then native `VSC_SCRATCH`. It stops if neither is usable.
Each invocation creates a separate directory. Native scratch caches can
outlive the job and are subject to [scratch cleanup](STORAGE.md).
For single-node `torchrun`, the multi-GPU template divides the CPU budget
among GPU workers.

- Set `CUDA_CACHE_PATH`, `TRITON_CACHE_DIR`, `TORCHINDUCTOR_CACHE_DIR` and
  `TORCH_EXTENSIONS_DIR` before the first import. The helper also routes
  XDG, Hugging Face, PyTorch, pip and Matplotlib caches. It repeats these
  exports after the project's activation hook. A hook that changes them
  must restore them before running any code inside the hook.
- For Apptainer the helper exports matching `APPTAINERENV_` variables for
  [clean environments](https://apptainer.org/docs/user/latest/environment_and_metadata.html).
  Ensure the private directory is visible at the same path inside the image.
  Bind it explicitly if needed, for example with `--bind "$XDG_CACHE_HOME:$XDG_CACHE_HOME"`.
  Check the final paths and write access **inside the actual runtime**
  before importing libraries. A wrapper can filter variables or remap paths.
- Keep caches disposable. Stage model files and inputs separately, point jobs
  at an existing verified interpreter or image, and keep the build recipe,
  dependency versions and image digest on durable storage. Rebuilding an
  environment per job defeats reuse. Custom launchers need equivalent routing.

Profile CPU parsing, tokenization, data loading and filesystem waits when a
GPU is idle. More GPUs do not accelerate those stages automatically.

## Containers and distributed software

Docker is generally not available; VSC clusters use Apptainer (formerly
Singularity), which runs SIF images without root. Prefer an existing module
when one exists; containers suit hard-to-install, legacy or externally developed
software. Essentials from the official source:

- For pulls or builds, set `APPTAINER_CACHEDIR` and `APPTAINER_TMPDIR` in
  the job to separate private scratch subdirectories. Create both first.
  These control image handling, independent of CUDA and Triton caches.
  Keep job-specific paths out of login startup files.
- Build and run on a compute node with enough RAM; store the large images
  where you have quota, for example `$VSC_DATA` at Leuven.
- apptainer pull NAME.sif docker://IMAGE:TAG converts a registry image; prefer
  verified publishers and know what an image contains.
- apptainer exec, run and shell execute a command, the runscript or a shell.
  HOME and the current directory are bound by default; add others with
  -B, for example -B $VSC_SCRATCH. Host environment variables pass in, which
  can interfere (use --cleanenv when needed).
- Images are immutable: bind a host directory or use --writable-tmpfs for
  applications that write inside the image.
- Many images can be built without root using --fakeroot
  (apptainer build --fakeroot IMAGE.sif DEFINITION.def); some builds fail
  because of fakeroot limitations and must be built elsewhere.
- NVIDIA GPUs need apptainer run --nv (or exec --nv). The container's CUDA
  build must match the host GPU and driver; the source recommends a CUDA
  version matching an available CUDA module and a container OS of a similar
  generation to the host.

Record image hashes and bind only the required paths. Containers do not bypass
Slurm allocations or storage rules, and MPI inside a container needs an MPI
library compatible with the host.

For MPI, Leuven recommends the MPI implementation’s launcher, typically `mpirun`.
The reviewed Slurm installation lacks PMI support, so an MPI program launched
through srun can hang. Follow the current site-specific guidance.
For launcher errors, see [CPU and memory requests](SLURM.md#explicit-memory-and-cpu-requests).
Single-node torchrun has a separate template; a multi-node PyTorch program
needs its own tested launch/rendezvous and network setup.

Sources: source/leuven/slurm_specifics.rst,
source/leuven/mindwell_quick_start.rst,
source/leuven/wice_advanced_guide.rst,
source/compute/software/installing_software/containers.rst,
source/compute/software/installing_software/conda_based_managers.rst and
source/compute/software/installing_software/python_package_management.rst.

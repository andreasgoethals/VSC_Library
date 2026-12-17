# KU Leuven Open OnDemand

Sign in to [KU Leuven OnDemand](https://ondemand.hpc.kuleuven.be/) with
your institutional account. For Tier-1, use the [Sofia portal and grant
instructions](SOFIA.md#access-and-allocation).

## What each feature does

| Feature | Use |
|---|---|
| Files | Browse, upload, download, view and edit files; Leuven's menu exposes HOME and DATA |
| Clusters → Login (Server) Shell Access | A terminal on a shared login node |
| Jobs / Active Jobs | Inspect queued/running jobs; available actions depend on the portal |
| Interactive Apps | Submit a Slurm allocation and start an app inside it |
| My Interactive Sessions | Return to, connect to and end app sessions |
| Credit dashboard | View accounts and balances. See [job pricing](OPERATIONS.md#credits). |
| Module Browser | Search installed modules. Check the interpreter for individual packages. |
| Help | Open a ticket with a [short support report](OPERATIONS.md#support-report). |

The Files editor has a Save button. The documented Ctrl+S behavior may save
the page locally rather than save the remote file; use the button and verify.
Browser transfers suit small files. For large transfers, use the supported
transfer tools described in [storage](STORAGE.md).

## Launch an application

1. Choose the app and the cluster/partition.
2. Select your credit account, time, CPU cores, host memory and GPU count.
   A GPU request only helps software that uses that GPU.
3. Set the working directory and any app-specific environment options.
4. Launch, wait for the queued allocation, then connect.
5. Save your work and delete/end the session when finished. Closing a browser
   tab alone is not reliable evidence that an allocation ended.

Check the [partition limits](CLUSTERS.md#leuven-cpu-and-gpu-choices).
An interactive app can run on a paid compute partition. The dedicated
`interactive` partitions have separate limits. The form's RAM per core
refers to host memory. GPU memory depends on the device.

## JupyterLab

At Leuven the default top-level notebook directory is DATA; set the working
directory to another accessible filesystem when appropriate.
The pure-module option selects a consistent toolchain/Python and supplies its
Jupyter environment. Optional module checkboxes or a pre-run scriptlet can add
software. The source also describes supported personal virtual/conda environment
options; follow the current Leuven tab because these differ across portals.

Check the running kernel's interpreter and CUDA visibility inside the notebook.
Selecting a Python in a terminal does not necessarily change an existing kernel.
Keep outputs/checkpoints on the correct project filesystem. Do not install into
an unrelated shared environment from a notebook.

## VS Code, desktop and other apps

For editing in VS Code Server, Leuven recommends a single core on wICE's
interactive partition. A terminal opened inside VS Code runs on that app's node.
Use a suitable allocation for testing, debugging or GPU execution.

Choose Server or Tunnel according to the portal and your client.

Avoid requesting a production GPU just to keep an editor open. Do not expose
private data through session-sharing links or enter extension credentials into
tracked files. A view-only noVNC link still shares what is visible.

The VS Code Tunnel documentation also describes an Ollama server checkbox,
private network namespace and model-cache settings in its **VUB** tab. Those
instructions do not establish that this option is available at KU Leuven.

## If a session fails

Check [Leuven status](https://status.vscentrum.be/tier2_leuven.html), then
inspect the session log and generated job request. For launcher failures,
compare it with the [CPU and memory guidance](SLURM.md#explicit-memory-and-cpu-requests).
For missing GPU functionality, [test the kernel in the allocation](SOFTWARE.md#cuda-drivers-and-application-kernels).

Sources: source/compute/portal/index.rst,
source/compute/portal/ondemand/files.rst,
source/compute/portal/ondemand/login-shell.rst,
source/compute/portal/ondemand/interactive-apps.rst,
source/compute/portal/ondemand/jupyterlab.rst,
source/compute/portal/ondemand/vscode-server.rst,
source/compute/portal/ondemand/vscode-tunnel.rst,
source/leuven/slurm_specifics.rst and the [portal notice](../SOURCES.md#evidence-and-scope).

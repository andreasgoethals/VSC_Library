# Leuven access and first session

For Tier-1, use [Sofia access](SOFIA.md#access-and-allocation).
For Leuven, check [service status](https://status.vscentrum.be/tier2_leuven.html)
and choose either a [browser session](ONDEMAND.md) or SSH.

## What runs where

wICE and Mindwell share a login service. Use login nodes for editing,
light setup, submitting jobs and checking results. A login shell in the
browser has the same limits.

Slurm assigns compute nodes for a fixed period. A partition groups nodes by
hardware or purpose. Choose a [partition](CLUSTERS.md) and an authorized
[credit account](OPERATIONS.md#credits) before requesting resources.
Use a [transfer allocation or Globus](STORAGE.md#transfers) for long copies.

## SSH from Windows

For Windows OpenSSH, install the Smallstep client with
`winget install Smallstep.step`. Follow the [Smallstep setup guide](https://docs.vscentrum.be/accounts/mfa_login_smallstep.html)
to configure the VSC context and start the Windows OpenSSH agent.
Then use PowerShell to request a certificate, complete the browser sign-in
and connect with your own VSC login.

    step ssh login --context VSC
    ssh YOUR_VSC_LOGIN@login.hpc.kuleuven.be

### Location access restrictions (KU Leuven / UHasselt)

| Where the SSH connection starts | Requirement |
|---|---|
| Managed KU Leuven laptop in Belgium or abroad | MFA certificate |
| Unmanaged laptop, including VPN B zone, a Belgian network or abroad | Open the [VSC firewall](https://firewall.vscentrum.be/) for new connections and obtain an MFA certificate |
| Another cluster inside the VSC network | Certificate alone |

Check the [location rules](https://docs.vscentrum.be/accounts/location_access_restrictions.html)
if the connection times out. Verify the host fingerprint on first connection.

## A first project session

1. Confirm service availability and sign in.
2. Inspect available accounts and balances with `sam-balance`.
3. Clone the research project with its submodules into the persistent small-file
   tier selected by the project. Keep large data and weights in its approved
   project-storage locations.
4. Read the project's `docs/VSC.md`. Confirm the required filesystem, interpreter,
   hardware, inputs, output locations and resume behavior.
5. Stage dependencies, datasets and weights before compute. Network access can
   vary by site and node; do not rely on runtime downloads without verifying it.
6. Start with a bounded CPU/GPU preflight, inspect the log and only then request
   the production allocation.

Do not change or rebuild a populated environment as an incidental setup step.
Do not erase partial results to make a retry appear clean.

Offline sources include `source/accounts/mfa_login_smallstep.rst`,
`source/accounts/location_access_restrictions.rst` and
`source/leuven/tier2_hardware/tier2_login_nodes.rst`.

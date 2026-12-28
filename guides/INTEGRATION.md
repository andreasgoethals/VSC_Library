# Use the library in a research project

A project records the exact VSC Library commit in a Git submodule.
Treat the mounted copy as read-only. Keep project instructions outside it
in `docs/VSC.md`, and make shared changes in the standalone checkout.

## Add the submodule

Run from the consuming project's root:

    git submodule add -b main https://github.com/andreasgoethals/VSC_Library.git vsc-library
    git submodule status -- vsc-library

Review the `.gitmodules` entry, submodule pin and project documentation
together. Commit only those intended changes.

To align an existing registration with a checked-out parent revision,
check for staged pins and local submodule edits first. Preserve any pending
work. If only a clean checkout needs alignment, run the second command.

    git status --short -- vsc-library
    git submodule update --init -- vsc-library

For a fresh clone that needs every registered library, use
`git clone --recurse-submodules PROJECT_URL`.

## What belongs in the parent's docs/VSC.md

- A link to vsc-library/README.md and the recorded library commit.
- The actual cluster, partition, account selection and resource measurements.
- Code, environment, input, cache, output and checkpoint locations, including
  the chosen Lustre/GPFS tier and group-storage protection policy.
- Exact setup, stage, preflight, submit, resume, monitor and result-transfer steps.
- Interpreter/toolchain/container identity and application-specific CUDA checks.
- Array identifiers, concurrency limits, output ownership and checkpoint contract.
- Links to project run logs and the source/configuration identity they validate.

For a project running on [both tiers](STORAGE.md#leuven-and-sofia), document
where Leuven keeps the complete, authoritative project. Record the Git remote,
commit and submodule pins used on Sofia, the approved input source and the
site-specific environment setup. Document the one-way Globus route from
Sofia to Leuven for every result, including both collection paths, the grant
end date and the manifest checks used to verify each run. Do not configure
a reverse transfer. Identify the writer and link to the manifest for each run.

Keep credentials and private keys outside the checkout and synced folders.
Use the site's sign-in method for cluster access. Never copy local keys into
job scripts, submission environments, logs or caches. Document variable names
with fake values only. Git ignore rules do not protect files already tracked.

## Update a pin

Check for local edits or a pending pin before updating. Stop if either is present.

    git status --short -- vsc-library
    git submodule update --remote -- vsc-library
    git diff --submodule=log -- vsc-library
    git -C vsc-library rev-parse HEAD
    git add -- vsc-library

Read the library changelog and review flags. Update local docs/VSC.md only
where project instructions need to change. Commit the reviewed pin in the
parent. Updating this canonical library does not itself update a consuming pin.

## Daily update proposals

To request automatic pin proposals, merge this example into the parent's
`.github/dependabot.yml`. Preserve any existing entries.

    version: 2
    updates:
      - package-ecosystem: "gitsubmodule"
        directory: "/"
        schedule:
          interval: "daily"
          time: "07:23"
          timezone: "Europe/Brussels"
        allow:
          - dependency-name: "vsc-library"
        open-pull-requests-limit: 1
        commit-message:
          prefix: "docs"

Publish that file and the submodule registration on the parent's default branch.
Dependabot proposes a pull request when the pin can advance; you review and
merge it. Daily checks are subject to GitHub's schedule behavior. They do not
guarantee a new PR every calendar day or alter running jobs.

The public VSC Library does not require a private-repository token for Dependabot.
If organization policy disables Dependabot or Actions, enable the appropriate
repository feature or keep using the manual commands above.

See [GitHub's Dependabot reference](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference).

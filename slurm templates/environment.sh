#!/bin/bash
# Sourced by the examples; the parent project owns any activation/module hook.
set -euo pipefail
PROJECT_ROOT="${1:?First argument must be the absolute project checkout path}"
PYTHON="${2:?Second argument must be an absolute environment Python executable}"
[[ "$PROJECT_ROOT" == /* && -d "$PROJECT_ROOT" ]] || {
    echo "Project root must be an existing absolute directory." >&2; return 2;
}
[[ "$PYTHON" == /* ]] || {
    echo "Use an absolute interpreter path; do not rely on inherited activation." >&2; return 2;
}
cd "$PROJECT_ROOT"
# Route caches before any activation hook imports GPU libraries.
: "${SLURM_JOB_ID:?Run inside a Slurm allocation}"
[[ "$SLURM_JOB_ID" =~ ^[0-9]+$ ]] || { echo "Invalid job ID." >&2; return 2; }
vsc_make_job_cache() {
    local candidate root protected path
    for candidate in "${VSC_SCRATCH_NODE:-}" "${VSC_SCRATCH:-}"; do
        [[ "$candidate" == /* ]] || continue
        root="$(cd -P -- "$candidate" 2>/dev/null && pwd -P)" || continue
        [[ "$root" != / && -w "$root" && -x "$root" ]] || continue
        for protected in "$HOME" "${VSC_HOME:-}" "${VSC_DATA:-}"; do
            [[ -d "$protected" ]] || continue
            path="$(cd -P -- "$protected" && pwd -P)" || return 2
            [[ "$root/" != "$path/"* ]] || continue 2
        done
        # A fresh private directory avoids shared /tmp names and stale retries.
        if mktemp -d -- "$root/vsc-library-cache-${SLURM_JOB_ID}-XXXXXXXX"; then
            return 0
        fi
    done
    echo "No usable node-local or native scratch for job caches." >&2
    return 2
}
vsc_job_cache="$(vsc_make_job_cache)" || return 2
vsc_route_caches() {
    local key
    export XDG_CACHE_HOME="$vsc_job_cache" HF_HOME="$vsc_job_cache/huggingface"
    export TORCH_HOME="$vsc_job_cache/torch" TORCH_EXTENSIONS_DIR="$vsc_job_cache/extensions"
    export TRITON_CACHE_DIR="$vsc_job_cache/triton" CUDA_CACHE_PATH="$vsc_job_cache/nvidia"
    export TORCHINDUCTOR_CACHE_DIR="$vsc_job_cache/inductor"
    export PIP_CACHE_DIR="$vsc_job_cache/pip" MPLCONFIGDIR="$vsc_job_cache/matplotlib"
    for key in XDG_CACHE_HOME HF_HOME TORCH_HOME TORCH_EXTENSIONS_DIR TRITON_CACHE_DIR \
               CUDA_CACHE_PATH TORCHINDUCTOR_CACHE_DIR PIP_CACHE_DIR MPLCONFIGDIR; do
        mkdir -p -- "${!key}" || return 2
        # Apptainer --cleanenv needs explicit overrides and a visible scratch path.
        export "APPTAINERENV_$key=${!key}"
    done
}
vsc_route_caches || return 2
if [[ -f scripts/vsc_environment.sh ]]; then
    # This optional file belongs to the parent project, outside the submodule.
    # module load and conda activate scripts can reference unset variables,
    # so nounset is relaxed only while the hook runs and then restored.
    set +u
    source scripts/vsc_environment.sh
    set -euo pipefail
    vsc_route_caches || return 2
fi
unset -f vsc_make_job_cache vsc_route_caches
[[ -x "$PYTHON" ]] || { echo "Requested Python is not executable: $PYTHON" >&2; return 2; }
threads="${SLURM_CPUS_PER_TASK:-1}"
[[ "$threads" =~ ^[1-9][0-9]*$ ]] || { echo "Invalid CPU count." >&2; return 2; }
export OMP_NUM_THREADS="$threads" MKL_NUM_THREADS="$threads"
export OPENBLAS_NUM_THREADS="$threads" BLIS_NUM_THREADS="$threads" NUMEXPR_NUM_THREADS="$threads"
export OMP_MAX_ACTIVE_LEVELS=1 PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8
echo "Job: $SLURM_JOB_ID Cluster: ${SLURM_CLUSTER_NAME:-unknown} Partition: ${SLURM_JOB_PARTITION:-unknown}"
echo "Node: $(hostname) CPUs: $threads UTC: $(date -u +%FT%TZ)"
project_commit=unavailable
vsc_pin=unavailable
vsc_checkout=unavailable
if [[ -z "$(git rev-parse --show-prefix 2>/dev/null)" ]] && git rev-parse --verify HEAD >/dev/null 2>&1; then
    project_commit="$(git rev-parse HEAD)"
    entry="$(git ls-tree HEAD -- vsc-library)"
    if [[ "$entry" == "160000 commit "* ]]; then
        read -r _ _ vsc_pin _ <<< "$entry"
    fi
fi
if prefix="$(git -C vsc-library rev-parse --show-prefix 2>/dev/null)" && [[ -z "$prefix" ]]; then
    vsc_checkout="$(git -C vsc-library rev-parse --verify HEAD 2>/dev/null || echo unavailable)"
fi
echo "Project commit: $project_commit"
echo "VSC Library pin: $vsc_pin"
echo "VSC Library checkout: $vsc_checkout"
if [[ "$vsc_pin" != unavailable && "$vsc_checkout" != unavailable && "$vsc_pin" != "$vsc_checkout" ]]; then
    echo "Warning: VSC Library checkout differs from the committed pin." >&2
fi
echo "Interpreter: $PYTHON"
echo "Temporary caches: $vsc_job_cache"
"$PYTHON" --version
# These caches are temporary. Stage weights/inputs explicitly before compute.

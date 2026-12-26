from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASH = shutil.which("bash")
if sys.platform == "win32":
    BASH = next((str(path) for path in [
        Path.home() / "AppData/Local/Programs/Git/bin/bash.exe",
        Path(r"C:\Program Files\Git\bin\bash.exe"),
    ] if path.exists()), BASH)


def shell_path(path):
    value = str(path).replace("\\", "/")
    if sys.platform == "win32" and len(value) > 2 and value[1] == ":":
        return "/" + value[0].lower() + value[2:]
    return value


@unittest.skipUnless(BASH, "Bash is needed for real shell-wrapper regression checks")
class CheckpointTemplateTests(unittest.TestCase):
    def run_wrapper(self, *, signal=False, checkpoint_status=85, normal_status=0, limit=1, restarts=0, hook=None):
        with tempfile.TemporaryDirectory(prefix="vsc template test ") as folder:
            root = Path(folder)
            (root / "scratch").mkdir()
            (root / "home").mkdir()
            if hook is not None:
                (root / "scripts").mkdir()
                (root / "scripts/vsc_environment.sh").write_text(hook, newline="\n")
            templates = root / "vsc-library/slurm templates"
            templates.mkdir(parents=True)
            shutil.copyfile(ROOT / "slurm templates/environment.sh", templates / "environment.sh")
            binary = root / "fake bin"
            binary.mkdir()
            fake_python = binary / "fake-python"
            fake_python.write_text('#!/bin/bash\nif [[ "$1" == --version ]]; then echo "test interpreter"; exit 0; fi\nexec bash "$@"\n', newline="\n")
            controller = binary / "scontrol"
            controller.write_text('#!/bin/bash\nprintf "%s\\n" "$*" > "$REQUEUE_LOG"\n', newline="\n")
            application = root / "application with spaces.sh"
            if signal:
                application.write_text(
                    '#!/bin/bash\ntrap \'echo complete > "$MARKER"; exit ' + str(checkpoint_status) + '\' USR1\n'
                    'echo ready > "$READY"\nwhile true; do sleep 0.05; done\n', newline="\n")
            else:
                application.write_text(f"#!/bin/bash\nexit {normal_status}\n", newline="\n")
            for path in (fake_python, controller, application):
                path.chmod(0o755)
            env = dict(os.environ, HOME=shell_path(root / "home"),
                       SLURM_SUBMIT_DIR=shell_path(root), SLURM_JOB_ID="12345678",
                       SLURM_CPUS_PER_TASK="2", SLURM_CLUSTER_NAME="wice",
                       SLURM_RESTART_COUNT=str(restarts), VSC_SCRATCH=shell_path(root / "scratch"),
                       VSC_SCRATCH_NODE="", REQUEUE_LOG=shell_path(root / "requeue"), MARKER=shell_path(root / "checkpoint"),
                       READY=shell_path(root / "ready"))
            harness = '''
export PATH="$1:$PATH"
script="$2"; project="$3"; interpreter="$4"; limit="$5"; application="$6"; send="$7"
bash "$script" "$project" "$interpreter" "$limit" "$application" &
batch=$!
if [[ "$send" == yes ]]; then
    for i in $(seq 1 100); do
        [[ -f "$READY" ]] && break
        sleep 0.05
    done
    if [[ ! -f "$READY" ]]; then kill "$batch"; exit 99; fi
    kill -USR1 "$batch"
fi
wait "$batch"
'''
            command = [BASH, "-c", harness, "harness", shell_path(binary),
                       shell_path(ROOT / "slurm templates/checkpoint.slurm"), shell_path(root),
                       shell_path(fake_python), str(limit), shell_path(application), "yes" if signal else "no"]
            result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=15)
            requeue = (root / "requeue").read_text() if (root / "requeue").exists() else ""
            marker = (root / "checkpoint").exists()
            return result, requeue, marker

    def test_cache_routing_survives_activation_and_refuses_persistent_roots(self):
        with tempfile.TemporaryDirectory(prefix="vsc caches ") as folder:
            root = Path(folder)
            for name in ("scripts", "home", "data", "scratch"):
                (root / name).mkdir()
            (root / "scripts/vsc_environment.sh").write_text(
                '[[ -d "$TRITON_CACHE_DIR" && "$APPTAINERENV_CUDA_CACHE_PATH" == "$CUDA_CACHE_PATH" ]] || exit 8\n'
                'export CUDA_CACHE_PATH="$HOME" APPTAINERENV_TRITON_CACHE_DIR="$HOME"\n',
                newline="\n")
            env = dict(os.environ, HOME=shell_path(root / "home"), SLURM_JOB_ID="41",
                       VSC_SCRATCH_NODE=shell_path(root / "home"), VSC_DATA=shell_path(root / "data"),
                       VSC_SCRATCH=shell_path(root / "scratch"), APPTAINERENV_CUDA_CACHE_PATH="/stale")
            script = """
source "$1" "$2" /bin/bash
for key in CUDA_CACHE_PATH TRITON_CACHE_DIR TORCHINDUCTOR_CACHE_DIR TORCH_EXTENSIONS_DIR; do
    override=APPTAINERENV_$key
    [[ -d "${!key}" && "${!key}" == "$XDG_CACHE_HOME/"* && "${!key}" == "${!override}" ]] || exit 9
done
echo "$XDG_CACHE_HOME"
"""
            def run():
                return subprocess.run([BASH, "-c", script, "harness",
                                       shell_path(ROOT / "slurm templates/environment.sh"), shell_path(root)],
                                      env=env, capture_output=True, text=True, timeout=15)

            paths = set()
            for _ in range(2):
                result = run()
                self.assertEqual(result.returncode, 0, result.stderr)
                path = result.stdout.splitlines()[-1]
                self.assertTrue(path.startswith(env["VSC_SCRATCH"] + "/vsc-library-cache-41-"))
                paths.add(path)
            self.assertEqual(len(paths), 2)
            env["VSC_SCRATCH"] = env["VSC_DATA"]
            result = run()
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("No usable", result.stderr)
            for name in ("home", "data"):
                self.assertFalse(any((root / name).glob("vsc-library-cache*")))

    def test_project_pin_and_checkout_are_independent(self):
        with tempfile.TemporaryDirectory(prefix="vsc pin ") as folder:
            root = Path(folder)
            (root / "scratch").mkdir()
            (root / "home").mkdir()
            mount = root / "vsc-library"
            mount.mkdir()

            def git(repo, *args):
                return subprocess.check_output(
                    ["git", "-C", str(repo), "-c", "user.name=Test", "-c",
                     "user.email=test@example.invalid", *args], text=True).strip()

            def run():
                return subprocess.run(
                    [BASH, "-c", 'source "$1" "$2" /bin/bash', "test",
                     shell_path(ROOT / "slurm templates/environment.sh"), shell_path(root)],
                    env=dict(os.environ, HOME=shell_path(root / "home"),
                       VSC_SCRATCH=shell_path(root / "scratch"), SLURM_JOB_ID="1",
                             VSC_SCRATCH_NODE=""), check=True, capture_output=True, text=True)

            git(root, "init", "-q")
            git(root, "commit", "--allow-empty", "-qm", "parent")
            self.assertIn("VSC Library checkout: unavailable", run().stdout)
            git(mount, "init", "-q")
            git(mount, "commit", "--allow-empty", "-qm", "first")
            pin = git(mount, "rev-parse", "HEAD")
            git(root, "update-index", "--add", "--cacheinfo", f"160000,{pin},vsc-library")
            git(root, "commit", "-qm", "record pin")
            self.assertNotIn("differs", run().stderr)
            git(mount, "commit", "--allow-empty", "-qm", "second")
            result = run()
            self.assertIn(f"VSC Library pin: {pin}", result.stdout)
            self.assertIn("VSC Library checkout: " + git(mount, "rev-parse", "HEAD"), result.stdout)
            self.assertIn("differs", result.stderr)

    def test_normal_completion_never_requeues(self):
        result, requeue, _ = self.run_wrapper()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(requeue)

    def test_real_application_failure_is_retained(self):
        result, requeue, _ = self.run_wrapper(normal_status=7)
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertFalse(requeue)

    def test_status_85_without_checkpoint_request_does_not_requeue(self):
        result, requeue, _ = self.run_wrapper(normal_status=85)
        self.assertEqual(result.returncode, 85, result.stderr)
        self.assertFalse(requeue)

    def test_confirmed_checkpoint_requeues_only_after_application_exit(self):
        result, requeue, marker = self.run_wrapper(signal=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(marker)
        self.assertIn("--clusters=wice requeue 12345678", requeue)

    def test_checkpoint_failure_is_not_requeued(self):
        result, requeue, _ = self.run_wrapper(signal=True, checkpoint_status=7)
        self.assertEqual(result.returncode, 7, result.stdout + result.stderr)
        self.assertFalse(requeue)

    def test_opt_out_does_not_requeue(self):
        result, requeue, marker = self.run_wrapper(signal=True, limit=0)
        self.assertEqual(result.returncode, 85, result.stdout + result.stderr)
        self.assertTrue(marker)
        self.assertFalse(requeue)

    def test_restart_limit_is_enforced(self):
        result, requeue, _ = self.run_wrapper(signal=True, limit=1, restarts=1)
        self.assertEqual(result.returncode, 85, result.stdout + result.stderr)
        self.assertFalse(requeue)

    def test_system_requeue_beyond_limit_runs_but_never_requeues_again(self):
        result, requeue, _ = self.run_wrapper(signal=True, limit=1, restarts=3)
        self.assertEqual(result.returncode, 85, result.stdout + result.stderr)
        self.assertIn("exceeds the limit", result.stderr)
        self.assertFalse(requeue)

    def test_consumer_hook_may_reference_unset_variables(self):
        hook = 'echo "hook saw [${VSC_LIBRARY_TEST_UNSET_VARIABLE}]"\n'
        result, requeue, _ = self.run_wrapper(hook=hook)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("hook saw []", result.stdout)
        self.assertFalse(requeue)

    def test_nounset_is_restored_after_consumer_hook(self):
        with tempfile.TemporaryDirectory(prefix="vsc hook test ") as folder:
            root = Path(folder)
            (root / "scratch").mkdir()
            (root / "home").mkdir()
            (root / "scripts").mkdir()
            (root / "scripts/vsc_environment.sh").write_text("echo hook ran\n", newline="\n")
            fake_python = root / "fake-python"
            fake_python.write_text("#!/bin/bash\necho test interpreter\n", newline="\n")
            fake_python.chmod(0o755)
            env = dict(os.environ, HOME=shell_path(root / "home"),
                       SLURM_JOB_ID="1", SLURM_CPUS_PER_TASK="1",
                       VSC_SCRATCH=shell_path(root / "scratch"))
            env.pop("VSC_SCRATCH_NODE", None)
            script = 'source "$1" "$2" "$3"; [[ $- == *u* ]] && echo nounset-on'
            result = subprocess.run([BASH, "-c", script, "harness",
                                     shell_path(ROOT / "slurm templates/environment.sh"),
                                     shell_path(root), shell_path(fake_python)],
                                    env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("hook ran", result.stdout)
            self.assertIn("nounset-on", result.stdout)


class TemplateStaticTests(unittest.TestCase):
    def test_explicit_memory_is_not_combined_with_cpus_per_task(self):
        # Leuven's 2026-10-29 warning: memory-driven extra CPU allocation can
        # make SLURM_CPUS_PER_TASK disagree with SLURM_TRES_PER_TASK.
        for path in (ROOT / "slurm templates").glob("*.slurm"):
            directives = [line for line in path.read_text(encoding="utf-8").splitlines()
                          if line.startswith("#SBATCH ")]
            cpu = any("--cpus-per-task=" in line for line in directives)
            memory = any("--mem=" in line or "--mem-per-cpu=" in line
                         or "--mem-per-gpu=" in line for line in directives)
            self.assertFalse(cpu and memory, path.name)

    def test_log_names_use_job_id_except_arrays(self):
        for path in (ROOT / "slurm templates").glob("*.slurm"):
            text = path.read_text(encoding="utf-8")
            logs = [line for line in text.splitlines()
                    if line.startswith(("#SBATCH --output=", "#SBATCH --error="))]
            self.assertEqual(len(logs), 2, path.name)
            for line in logs:
                if "#SBATCH --array=" in text:
                    self.assertIn("%A_%a", line, path.name)
                else:
                    self.assertIn("%j", line, path.name)
                    self.assertNotIn("%A", line, path.name)
                    self.assertNotIn("%a", line, path.name)

    def test_checkpoint_logs_survive_requeue(self):
        text = (ROOT / "slurm templates/checkpoint.slurm").read_text(encoding="utf-8")
        self.assertIn("#SBATCH --open-mode=append", text)
        self.assertIn("#SBATCH --requeue", text)


@unittest.skipUnless(BASH, "Bash is needed for multi-GPU thread regression checks")
class MultiGpuTemplateTests(unittest.TestCase):
    def run_multi_gpu(self, *, node_scratch=True):
        with tempfile.TemporaryDirectory(prefix="vsc multi gpu test ") as folder:
            root = Path(folder)
            (root / "scratch").mkdir()
            (root / "home").mkdir()
            templates = root / "vsc-library/slurm templates"
            templates.mkdir(parents=True)
            shutil.copyfile(ROOT / "slurm templates/environment.sh", templates / "environment.sh")
            binary = root / "fake bin"
            binary.mkdir()
            fake_python = binary / "fake-python"
            fake_python.write_text(
                '#!/bin/bash\nif [[ "$1" == --version ]]; then echo "test interpreter"; exit 0; fi\n'
                'echo "OMP=$OMP_NUM_THREADS MKL=$MKL_NUM_THREADS HF=$HF_HOME ARGS=$*"\n', newline="\n")
            smi = binary / "nvidia-smi"
            smi.write_text("#!/bin/bash\necho fake gpu\n", newline="\n")
            for path in (fake_python, smi):
                path.chmod(0o755)
            (root / "node").mkdir()
            env = dict(os.environ, HOME=shell_path(root / "home"),
                       SLURM_SUBMIT_DIR=shell_path(root), SLURM_JOB_ID="4242",
                       SLURM_CPUS_PER_TASK="32", SLURM_GPUS_ON_NODE="4",
                       VSC_SCRATCH=shell_path(root / "scratch"))
            env.pop("VSC_SCRATCH_NODE", None)
            if node_scratch:
                env["VSC_SCRATCH_NODE"] = shell_path(root / "node")
            command = [BASH, "-c", 'export PATH="$1:$PATH"; exec bash "$2" "$3" "$4" train.py',
                       "harness", shell_path(binary), shell_path(ROOT / "slurm templates/multi_gpu.slurm"),
                       shell_path(root), shell_path(fake_python)]
            result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=15)
            return result, shell_path(root)

    def test_threads_are_divided_between_torchrun_workers(self):
        result, _ = self.run_multi_gpu()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OMP=8 MKL=8", result.stdout)
        self.assertIn("--nproc-per-node=4", result.stdout)

    def test_caches_prefer_node_local_scratch(self):
        result, root = self.run_multi_gpu()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"HF={root}/node/vsc-library-cache-", result.stdout)

    def test_caches_fall_back_to_native_scratch(self):
        result, root = self.run_multi_gpu(node_scratch=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"HF={root}/scratch/vsc-library-cache-", result.stdout)


@unittest.skipUnless(BASH, "Bash is needed for transfer-path regression checks")
class TransferTemplateTests(unittest.TestCase):
    def run_transfer(self, mode):
        with tempfile.TemporaryDirectory(prefix="vsc transfer test ") as folder:
            root = Path(folder)
            source = root / "source with spaces"
            source.mkdir()
            destination = root / "destination with spaces"
            binary = root / "bin"
            binary.mkdir()
            stub = binary / "rsync"
            stub.write_text('#!/bin/bash\nprintf "%s\\0" "$@" > "$COPY_LOG"\n', newline="\n")
            stub.chmod(0o755)
            src = shell_path(source)
            dst = shell_path(destination)
            if mode == "source-root":
                src = "/"
            elif mode == "same":
                dst = src
            elif mode == "nested":
                dst = src + "/child"
            elif mode == "destination-root":
                dst = "/tmp/.."
            env = dict(os.environ, COPY_LOG=shell_path(root / "copy-log"))
            command = [BASH, "-c", 'export PATH="$1:$PATH"; exec bash "$2" "$3" "$4"',
                       "harness", shell_path(binary), shell_path(ROOT / "slurm templates/transfer.slurm"), src, dst]
            result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=10)
            if mode == "nested":
                self.assertFalse((source / "child").exists())
            args = (root / "copy-log").read_bytes().decode().split("\0")[:-1] if (root / "copy-log").exists() else []
            return result, args

    def test_root_source_is_refused(self):
        result, args = self.run_transfer("source-root")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(args)

    def test_same_source_and_destination_is_refused(self):
        result, args = self.run_transfer("same")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(args)

    def test_recursive_destination_is_refused(self):
        result, args = self.run_transfer("nested")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(args)

    def test_root_destination_after_normalization_is_refused(self):
        result, args = self.run_transfer("destination-root")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(args)

    def test_valid_quoted_copy_does_not_delete_or_preserve_old_timestamps(self):
        result, args = self.run_transfer("valid")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(args)
        self.assertNotIn("--delete", args)
        self.assertNotIn("-a", args)
        self.assertNotIn("-t", args)
        self.assertNotIn("--times", args)
        # Retries skip completed files without preserving timestamps; partial
        # files never appear under a final name; symlinks are handled explicitly.
        self.assertIn("--ignore-existing", args)
        self.assertIn("--partial-dir=.rsync-partial", args)
        self.assertNotIn("--partial", args)
        self.assertIn("--links", args)
        self.assertIn("--safe-links", args)
        self.assertNotIn("--copy-unsafe-links", args)
        self.assertIn("source with spaces/", args[-2])
        self.assertIn("destination with spaces/", args[-1])


if __name__ == "__main__":
    unittest.main()

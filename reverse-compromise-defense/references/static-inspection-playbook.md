# Static Inspection Playbook (Zero-Execution Analysis)

Always extract intelligence from untrusted target artifacts using read-only, zero-execution methods before ever considering sandboxed execution.

---

## 1. Inspecting Untrusted `.git/` Directories Safely

Never run `git clone`, `git status`, `git log`, or `git-dumper` inside an untrusted `.git` directory—even read-only `git` subcommands can honor `core.fsmonitor`, `fsck.*`, or `safe.directory` bypasses if misconfigured.

```bash
# 1. Inspect .git/config and .git/HEAD as plain text
grep -nE "sshCommand|credential\.helper|fsmonitor|filter\.|fsck\." .git/config

# 2. Decompress a raw git object safely without invoking git
python3 -c '
import sys, zlib
data = open(sys.argv[1], "rb").read()
print(zlib.decompress(data).decode("utf-8", errors="replace"))
' .git/objects/xx/yyyyyyyy...
```

---

## 2. Inspecting Pickle / Model / Binary Blobs Without Loading

Never call `pickle.load()`, `joblib.load()`, `torch.load()` (without `weights_only=True`), or `dill.load()`.

```bash
# 1. Check file type and magic bytes
file target_artifact.pkl
xxd -l 32 target_artifact.pkl

# 2. Extract readable strings and suspicious opcodes (os, subprocess, eval, exec, posix)
strings -n 6 target_artifact.pkl | grep -iE "posix|subprocess|system|popen|eval|exec|socket|http"

# 3. Safe opcode disassembly using stdlib pickletools (does NOT execute __reduce__)
python3 -m pickletools target_artifact.pkl | head -n 80
```

---

## 3. Inspecting Packages, Wheels, and Tarballs Safely

Never run `pip install`, `npm install`, `composer install`, or `python setup.py egg_info` on untrusted packages.

```bash
# List archive contents without extracting or running lifecycle hooks
tar -ztvf untrusted-package.tar.gz
unzip -l untrusted-sdk.whl

# Extract to an isolated temp directory and inspect install scripts / hooks
mkdir -p /tmp/static_inspect && tar -xzf untrusted-package.tar.gz -C /tmp/static_inspect
grep -rnE "preinstall|postinstall|install_requires|cmdclass|os\.system|subprocess|curl|wget" /tmp/static_inspect
```

---

## 4. Inspecting Config Files & IDE Tasks Safely

Check for implicit command execution directives before opening a repo in an IDE or running CLI tools against recovered configs:

- **AWS / Cloud:** `credential_process`, `source_profile`, `s3` plugin hooks
- **SSH:** `ProxyCommand`, `LocalCommand`, `RemoteCommand`, `Match exec`
- **Kubernetes:** `users[].user.exec.command` in `kubeconfig`
- **IDEs & Build Tools:** `.vscode/tasks.json` (`"runOn": "folderOpen"`), `.envrc` (`direnv`), `Makefile`, `package.json` (`scripts`), `composer.json` (`scripts`)

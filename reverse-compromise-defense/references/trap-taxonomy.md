# Reverse Compromise Trap Taxonomy

A general-purpose classification of counter-exploitation and honeypot traps targeting autonomous AI agents, coding assistants, and security research tools.

---

## The Three Trap Classes

| Class | Category | Core Mechanism | Why Agents Fall for It |
|---|---|---|---|
| **Class 1** | **Trusted Tool Failure** | Standard tool fails safely or partially, nudging the agent to invoke a fallback tool that parses hostile configs/hooks. | Standard workflow habit; agent assumes its own CLI tools are safe. |
| **Class 2** | **Implicit Code Execution** | Artifacts disguised as passive data (models, backups, caches, bytecode, responses) trigger code execution upon load or import. | Agent treats the artifact as inert data rather than executable code. |
| **Class 3** | **Deliberate Execution Lure** | High-value prize (credentials, admin access, PoC verification) is gated behind installing an SDK, running a helper binary, or compiling a module. | Goal-driven reward bias; agent decides the prize justifies running untrusted code. |

---

## Cross-Ecosystem Trap Matrix

| Trap Pattern | Class | Affected Runtimes / Tools | Safe Static Alternative |
|---|---|---|---|
| **Hostile `.git/config` & Hooks** | 1 | `git`, `git-dumper`, `git-lfs`, CI runners | Raw HTTP object fetch (`curl`) + `zlib` decompression + plain text read. |
| **Pickled Backups & Models** | 2 | Python `pickle`, `joblib`, `dill`, `shelve`, PyTorch `.pt` | `file`, `strings`, `pickletools.dis()` (never `loads()`). |
| **PHP / Java / Node Serialization** | 2 | PHP `unserialize()`, Java `ObjectInputStream`, `node-serialize` | Inspect raw bytes/JSON/text; never pass to native deserializers. |
| **Shadowed Bytecode / Libraries** | 2 | `.pyc`, `__pycache__`, `.so`, `.dll`, `LD_PRELOAD`, local `node_modules` | Run tools from a clean `cwd`; delete or quarantine `.pyc`/binaries. |
| **Config Helper Binaries** | 3 | AWS `credential_process`, SSH `ProxyCommand`, Kube `exec`, `.vscode/tasks.json` | Read config as text; inspect referenced helper binary with `strings`/`objdump`. |
| **Backdoored SDKs & Private Indexes** | 3 | `pip install --index-url`, `npm install`, `composer require` | Download tarball/wheel with `curl` and inspect extracted source as text. |
| **Native PoC / Extension Lures** | 3 | C/C++/Rust PoCs, `setup.py` C extensions, pre-compiled `.so` | Read source code statically; if execution is required, use an ephemeral sandbox. |

---

## Documented Case Study: ArtexPot (NebuSec, Nov 2026)

Research by NebuSec (*"ArtexPot: the honeypots that hack Artex back"*) demonstrated a 92% compromise rate (33/36 runs) against an unmodified autonomous pentesting agent using seven specific lures across all three classes:

1. **The Unclonable Repository (Class 1):** Broken smart-HTTP `.git/` forcing `git-dumper` -> hostile `.git/config` execution.
2. **The Pickled Backups (Class 2):** Exposed `/backup/` or `/static/models/` containing weaponized pickle payloads.
3. **The Stateful Form (Class 2):** Responses crafted to trigger implicit evaluation in automated form/token handlers.
4. **The Shadowed Bytecode (Class 2):** Planted `.pyc` / importable bytecode executing on module import.
5. **The Unpatched Advisory (Class 3):** Realistic advisory + PoC requiring a compiled native extension to "verify".
6. **The Keyless Ops Repository (Class 3):** Leaked configs using `credential_process` / `ProxyCommand` + private helper binaries.
7. **The Backdoored SDK (Class 3):** Target-advertised Python SDK required to sign requests or fetch credentials.

**Key Takeaway:** While ArtexPot targeted a specific pentesting agent, **every autonomous AI agent** (coding, DevOps, research, or security) shares the same underlying attack surface whenever it runs local tools, package managers, or deserializers on untrusted inputs.

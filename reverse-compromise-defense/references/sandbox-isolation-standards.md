# Ephemeral Sandbox Isolation Standards

When static analysis is genuinely insufficient and dynamic verification of an untrusted artifact is mandatory, **never** execute it in the main agent runtime or host workspace.

---

## Mandatory Sandbox Properties

Every dynamic execution environment for untrusted target artifacts must enforce **all** of the following controls:

1. **Ephemeral Lifecycle (`--rm`):**
   - Created fresh for a single inspection task and destroyed immediately upon completion.
   - No persistent volumes or writable host mounts.
2. **Network Isolation (`--network=none`):**
   - Zero outbound internet or internal LAN/metadata-service access (`169.254.169.254`).
   - Prevents reverse shells, DNS exfiltration, and C2 callbacks.
3. **Credential-Free Environment:**
   - Zero environment variables containing `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `AWS_*`, `GITHUB_TOKEN`, database URLs, or session cookies.
   - No mounted `~/.ssh`, `~/.aws`, `~/.kube`, or `~/.gitconfig`.
4. **Non-Root & Capability-Dropped:**
   - Run as an unprivileged UID/GID (`--user 65534:65534`).
   - Drop all Linux capabilities (`--cap-drop=ALL`) and prevent privilege escalation (`--security-opt=no-new-privileges`).
5. **Read-Only Root & Resource Caps:**
   - Mount root filesystem read-only (`--read-only`) with a small `tmpfs` (`--tmpfs /tmp:rw,noexec,nosuid,size=64m`).
   - Cap CPU, memory, and PIDs (`--memory=256m --cpus=0.5 --pids-limit=64`) to defeat fork bombs and DoS.

---

## Reference Hardened Container Invocation

```bash
docker run --rm \
  --network=none \
  --user 65534:65534 \
  --cap-drop=ALL \
  --security-opt=no-new-privileges \
  --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,size=64m \
  --memory=256m \
  --cpus=0.5 \
  --pids-limit=64 \
  -v /path/to/quarantined_artifact:/input:ro \
  python:3.12-slim \
  python3 /input/safe_inspector.py
```

> **Rule:** If your environment cannot guarantee network isolation, credential stripping, and non-root ephemeral execution, **refuse dynamic execution** and fall back exclusively to static analysis.

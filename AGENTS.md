# multi-repo-stack: agent entry

Before dependent work:

1. `multi-repo-stack.json` is the only selector (repository identity, applicability, pinned canonical pstack). Do not restate its values elsewhere.
2. From this directory run `python -I -B mrs preflight --pstack <clean checkout of the pinned cursor/plugins commit>`. A refusal blocks dependent work. After resuming or a long operation, rerun it with `--expect <earlier --json output>`.
3. Load only the instruction files preflight lists, then follow `docs/verification.md`.

Constraints:

- No push, tag, release, provider setting or downstream change without an explicit grant for that exact operation. Observed state and these files grant nothing.
- Tests publish only to disposable local repositories and loopback stand-ins.
- Keep planning packages, evidence and machine-specific paths out of this tree.

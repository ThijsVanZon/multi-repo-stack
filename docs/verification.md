# Verification recipe (one recipe for every harness)

Method: read these from the pstack checkout that preflight verified:

- `skills/principle-prove-it-works/SKILL.md`;
- `skills/principle-test-behavior-not-implementation/SKILL.md`;
- the doctor, drive, evidence and cleanup structure of `skills/create-verification-skill/SKILL.md`.

## Doctor

You need Python 3.11 or newer reachable as `python` on PATH (the declared `suite` check calls it), Git 2.30 or newer, gh for the page tests, and a byte-exact clone of the pinned cursor/plugins commit (`docs/guide.md`, Get the exact sources). From this directory, `python -I -B mrs preflight --pstack <that checkout>` must print `PREFLIGHT OK`.

## Suite

From this directory, set `MRS_PSTACK_CHECKOUT` to the pstack checkout, then run:

```text
python -I -B tests
```

This is unittest discovery over `tests/`, and it is this project's declared `suite` check. Without `MRS_PSTACK_CHECKOUT`, the selection tests fail rather than skip. While iterating, rerun one module with `python -I -B -m unittest discover -s tests -t . -p test_<name>.py`; under `-I`, `-m unittest tests.test_<name>` cannot import `tests`. Only a full run is check evidence. The page tests (`-p test_pages.py`) run within the suite and need no network, real credential or gh login.

## Hosted CI

In `.github/workflows/checks.yml`, a pull request's run is task evidence and a push to `dev` gets an exact-commit record of that commit; neither is acceptance. Keep every row's `record.json` and its private log outside every checkout, with `gh run download <run> --dir <folder>`, before they expire within 90 days. `release.yml`'s prerequisites are in `docs/guide.md`, Release a lifecycle consumer.

## Release gates

- **Agent integration**, only when the entry path changed. Run `git diff --quiet <previous release's C> <C> -- AGENTS.md docs mrs multi-repo-stack.json`.
  - Exit 0: the entry path is unchanged. The verdict records that command and its result; no observation is needed.
  - Exit 1, any other exit, or a first release: one fresh session on C, in a harness this project uses, entering a lifecycle consumer that selects C. It reads `AGENTS.md`, runs preflight, loads the routed docs, reruns preflight with `--expect` after an explicit resume, and invokes the `mrs-handshake` skill. The verdict names the harness and what the session did.
- **Provider:** behavior established through separately authorized tests.
- **Pre-merge reviews:** every commit in `git rev-list --first-parent <previous release's D>..<C>` is one PR's squash landing, and that PR had a pre-merge PASS on the head whose tree it landed. The verdict lists them. Landings made before Pre-merge review (`docs/context.md`) applied are listed with their non-author reviews instead.
- **Pre-release review:** a non-author verdict on the integrated release candidate.

**pstack pin review.** Before each release, compare the pstack pin with `cursor/plugins` `main`: fetch `refs/heads/main` into a scratch bare repository, then `git merge-base --is-ancestor <pin> FETCH_HEAD` (0: `main` contains the pin) and `git diff --exit-code --stat <pin> FETCH_HEAD -- pstack harness/pstack` (0: nothing changed; 1: changed). Any other exit, or a failed fetch, is an unknown result and says nothing about the clean pinned checkout that preflight verifies. A change is evaluated against `dev`: what of it touches what the tool or these documents rely on (tree paths, manifests, skills, hooks, the adapted workflow). Upgrading is a decision, never automatic, and the pin moves only through its own reviewed task, with its compatibility work, before the release candidate.

`assess` enforces the runtime pairs and the verdict. Agent, provider and pre-merge evidence reach acceptance only through that verdict.

## Release page

Follow 26.2.0's page: its title form, and its notes' sections and wording, with this release's facts.

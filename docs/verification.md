# Verification recipe (one recipe for every harness)

Method: read these from the pstack checkout that preflight verified:

- `skills/principle-prove-it-works/SKILL.md`;
- `skills/principle-test-behavior-not-implementation/SKILL.md`;
- the doctor, drive, evidence and cleanup structure of `skills/create-verification-skill/SKILL.md`.

## Doctor

You need:

- Python 3.11 or newer. Commands here call it `python`; use your interpreter's name (for example `python3`). The `suite` check is declared as `python`, so `collect` needs that name on PATH;
- Git on PATH;
- gh on PATH, used only as the credential source of `mrs page` (`gh auth token --hostname github.com`). The page tests fail without it;
- a clean, byte-exact checkout of the pinned cursor/plugins commit. Clone it with `git clone --config core.autocrlf=false`, then check out the pinned commit.

From this directory, `python -I -B mrs preflight --pstack <that checkout>` must print `PREFLIGHT OK`. Git older than 2.30 lacks options the tool uses (`rev-parse --end-of-options`, `push --no-force-if-includes`). Preflight prints the Git and Python it ran with; the versions exercised are those in each record's runner facts.

## Suite

From this directory, set `MRS_PSTACK_CHECKOUT` to the pstack checkout, then run:

```text
python -I -B tests
```

This is unittest discovery over `tests/`, and it is this project's declared `suite` check. Without `MRS_PSTACK_CHECKOUT`, the selection tests fail rather than skip. While iterating, rerun one module with `python -I -B -m unittest discover -s tests -t . -p test_<name>.py`; under `-I`, `-m unittest tests.test_<name>` cannot import `tests`. Only a full run is check evidence. The page tests (`-p test_pages.py`) run within the suite and need no network, real credential or gh login.

## This project's exact-commit record

`collect` judges a repository's `dev`. To collect for the commit under test:

1. Publish that commit to a task-owned disposable bare repository, using only the file transport.
2. Run `collect` from a clean checkout of that same commit, with `MRS_PSTACK_CHECKOUT` set as above.

```text
git init --bare <scratch>/integration.git
git -c protocol.allow=never -c protocol.file.allow=always push --no-follow-tags <scratch>/integration.git HEAD:refs/heads/dev
python -I -B mrs collect --repository <scratch>/integration.git --pstack <pstack checkout> --out <folder outside any checkout>/suite.json
python -I -B mrs assess --repository <scratch>/integration.git --pstack <pstack checkout> --record <folder>/suite.json
```

The record's evidence lists the tests run, failures, errors and skips. `assess` stays INCOMPLETE until both of these hold:

- every OS that `multi-repo-stack.json` names has a passing record for the same commit;
- a pre-release review verdict binds that exact commit.

Remove the scratch repository afterwards. Keep the record and its private logs.

The scratch repository's `dev` is a local mapping of the commit under test, made only to drive `collect`. The record is evidence about that exact commit. It does not show that the commit was ever the real target's `dev`, and it carries no acceptance.

## Hosted CI

`.github/workflows/checks.yml` has read-only permissions. It never pushes, tags, comments, merges, changes settings or states a verdict. It pins its actions by commit and reads the pstack pin from `multi-repo-stack.json`. Each matrix row is one native OS (Linux, Windows, macOS) on Python 3.11, the declared minimum, and runs the full suite once.

- **Pull requests** get task evidence. A `task` job runs `mrs task check` for the PR's head commit against the target's current state. Each row checks out the head commit, never GitHub's synthetic merge commit, and runs preflight and the suite. It keeps the runner facts, the preflight output and the suite summary. None of this is a record of an integrated C.
- **Pre-merge review.** `.github/workflows/review.yml` turns a collaborator's verdict comment (`docs/context.md`) into the `pre-merge review` status on the exact head it names, and writes nothing else. The `dev` ruleset requires that status, so every new head needs a new PASS.
- **Release.** `.github/workflows/release.yml` runs only when dispatched, in the `release` environment. It applies the one prepared operation or page whose SHA-256 it is given, reconciles, deletes that operation's branch once COMPLETED (a page's before sending), and writes nothing else. Its classic token reaches every repository of its account; only runs on `dev` or `main` that a release account approved can read it.
- **Pushes to `dev`** get integrated evidence. Each row runs `mrs collect` against the target itself, from a checkout of the pushed commit. If `dev` has moved on by then, collection refuses, because this checkout is no longer the observed `dev`; the later push's run covers the new commit. A record names its candidate, so a later `dev` never relabels it.
- **Retain the records.** Artifacts and logs expire after at most 90 days on a public repository. `gh run download <run> --dir <folder>` fetches every row's `record.json` and its private log; keep both outside every checkout. `assess` and `prepare release` read only the records (`--record`). A release's tag receipt then carries every record it was assessed with, including each log's size and SHA-256, but not the logs themselves. Acceptance still needs passing records from all three OSes for the same commit, and the pre-release review verdict.
- A green PR run describes the target when it ran. CI is not a lock, and it proves nothing about GitHub's atomic release behavior. Check the task again immediately before landing.

## Evidence

- The unittest output.
- `collect` records and their logs.
- `assess` reports.

Each test's docstring names the contract row it exercises. Every assertion reads refs, objects, files and processes from real Git repositories.

## Fixtures

- Every test creates disposable repositories under the system temporary directory, with spaces and non-ASCII in their paths, and removes them afterwards. Set `MRS_KEEP_FIXTURES=1` to keep them.
- Tests enable ambient `push.followTags` and on-demand submodule pushing through a test-owned global Git configuration. Your own configuration is never touched.
- Every Git process a test starts, including child processes, may use only the file transport. The test-owned configuration sets `protocol.allow=never` with `protocol.file.allow=always`, and the test environment sets `GIT_ALLOW_PROTOCOL=file`. Adversarial redirections therefore stay among disposable local repositories.
- The acceptance tests build three tiny consumers from `tests/consumers`:
  - an implementation shape that builds and runs a program;
  - a research shape that checks a synthetic result;
  - a probe shape for the collection boundaries.
- Their verdicts are SIMULATED attestations written by test code.
- Page tests (`tests/page_stand_in.py`) send every provider request to a loopback stand-in of the four GitHub endpoints. It records the wire they assert on: method, target, headers, exact body bytes and connection. A second stand-in plays another origin, and a counting dead proxy sits behind every proxy variable; neither may receive anything. gh supplies a synthetic token from an empty configuration.
- Low-level transaction tests use bare repositories marked as disposable fixtures. The production tests (`tests/test_production.py`) use unmarked bare repositories and `file://` URLs as real targets, through the public `prepare` and `operation` commands, and through direct library calls, run from a clean checkout of the source under test.

## Release gates

- **Runtime:** a passing `suite` record from native Windows, Linux and macOS for the same exact commit. The read-only workflow above is the intended route.
- **Agent integration**, only when the entry path changed. Run `git diff --quiet <previous release's C> <C> -- AGENTS.md docs mrs multi-repo-stack.json`.
  - Exit 0: the entry path is unchanged. The verdict records that command and its result; no observation is needed.
  - Exit 1, any other exit, or a first release: one fresh session on C, in a harness this project uses, entering a lifecycle consumer that selects C. It reads `AGENTS.md`, runs preflight, loads the routed docs, reruns preflight with `--expect` after an explicit resume, and invokes the `mrs-handshake` skill. The verdict names the harness and what the session did.
- **Provider:** behavior established through separately authorized tests.
- **Pre-merge reviews:** every commit in `git rev-list --first-parent <previous release's D>..<C>` is one PR's squash landing, and that PR had a pre-merge PASS on the head whose tree it landed. The verdict lists them. Landings made before Pre-merge review (`docs/context.md`) applied are listed with their non-author reviews instead.
- **Pre-release review:** a non-author verdict on the integrated release candidate.

**pstack pin review.** Before each release, compare the pstack pin with `cursor/plugins` `main`: fetch `refs/heads/main` into a scratch bare repository, then `git merge-base --is-ancestor <pin> FETCH_HEAD` (0: `main` contains the pin) and `git diff --exit-code --stat <pin> FETCH_HEAD -- pstack harness/pstack` (0: nothing changed; 1: changed). Any other exit, or a failed fetch, is an unknown result and says nothing about the clean pinned checkout that preflight verifies. A change is evaluated against `dev`: what of it touches what the tool or these documents rely on (tree paths, manifests, skills, hooks, the adapted workflow). Upgrading is a decision, never automatic, and the pin moves only through its own reviewed task, with its compatibility work, before the release candidate.

`assess` enforces the runtime pairs and the verdict. Agent, provider and pre-merge evidence reach acceptance only through that verdict.

## Release page

Title `multi-repo-stack <N>`. Notes: a one-sentence summary, then `### Included`, `### Release identity and verification` (tag, accepted commit C, annotated tag object, Git release date, D that opened the next line, then "The exact release candidate received native runtime evidence on <platforms> and a separate non-author PASS verdict. The complete accepted payload is embedded in the annotated tag receipt.") and `### Boundaries` ("Products retain their own intent, source, dependencies, tests and acceptance criteria. Shared-source upgrades are explicit consumer changes.", what this release leaves out, then the Python and Git requirement and the license). 26.2.0 is the reference.

## What a pass does not prove

- GitHub or provider behavior, including GitHub's Release behavior, and TLS to `api.github.com`.
- Operating systems other than the one that ran.
- Agent integration.
- Real acceptance. Fixture receipts and verdicts are SIMULATED.

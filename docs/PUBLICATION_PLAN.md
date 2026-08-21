# GitHub Publication Plan

## Project story

This was a Yeardreamschool class mini-competition carried out as a team project. In practice, most of the experiment design, implementation, validation, and documentation was led by one learner using LLMs as a development and reasoning assistant. The human remained responsible for scope, interpretation, and submission decisions.

The repository should therefore present both sides honestly:

1. the team-project setting and teammate handoff;
2. the individually led, LLM-assisted experiment workflow and its evidence boundaries.

LLM assistance should be described as a tool used for brainstorming, code drafting, debugging, experiment comparison, and report organization. It should not be presented as an autonomous author of the scientific conclusions.

## Staged workflow

### Phase 1 — Freeze and inventory (completed)

- Record path, size, modified time, and SHA-256 for all candidates.
- Reconcile the official-metric Champion, diagnostic Champion, leaderboard-reference candidate, and team handoff hash.
- The inventory is recorded. The four large environment/cache entries are OneDrive-managed reparse points, so deletion was not performed.

### Phase 2 — Build the public snapshot

Copy only reviewed code, small reports, metric definitions, sanitized notebooks, and instructions into this staging tree. Keep raw data and large artifacts outside it.

### Phase 3 — Public-boundary QA

- Scan for absolute Windows paths, unique IDs, credentials, tokens, and raw data.
- Confirm that no CSV submission, model binary, `.npy`, `.npz`, cache, environment, or `.git` directory entered the snapshot.
- Check notebook parsing and documented commands.
- Review all files manually before the first commit.

### Phase 4 — Clean Git repository (completed locally)

Initialize a new repository from the reviewed staging tree. The current workspace Git directory has no useful commits or remote and contains unreachable historical objects, so it should not be reused without an explicit recovery decision.

The public staging tree was initialized locally on branch `codex/github-public-prep` and first committed as `b0a5ea6` after staged diff and syntax checks. The generated-file ignore hardening was recorded in follow-up commit `47ff9c8`.

### Phase 5 — User review and GitHub publication (completed)

The user reviewed the public file boundary and confirmed publication. The remote `https://github.com/xoxo787/nids-competition.git` was connected and the reviewed snapshot was pushed to the public `main` branch. The local branch `codex/github-public-prep` tracks `origin/main`.

## Proposed public tree

```text
nids-competition/
├── README.md
├── .gitignore
├── requirements.txt
├── src/ or scripts/
├── notebooks/
├── reports/
│   ├── data-audit.md
│   ├── experiment-summary.md
│   ├── metric-contract.md
│   └── final-candidate-comparison.md
├── experiments/
│   └── YYYY-MM-DD/summary.md
├── data/README.md
└── submissions/README.md
```

## Public writing rules

- Use “local OOF/validation result” and “user-provided Public LB result” as separate labels.
- State the validation split, sample/full-data scale, feature policy, and metric for every score.
- Explain Timestamp-aware performance as a leaderboard-reference track, not future-time generalization evidence.
- Mark the team handoff as historical until its current file hash is reconciled.
- Never upload the competition data or a full submission file.

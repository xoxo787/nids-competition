# Yeardreamschool Mini Competition — Network Intrusion Classification

Yeardreamschool 수업 중 진행한 네트워크 침입 유형 분류 미니경진대회 팀프로젝트의 공개 정리 초안입니다.

팀프로젝트로 진행했지만, 실험 설계·코드 작성·검증·결과 정리는 주로 개인이 LLM을 보조 도구로 활용해 주도했습니다. LLM은 아이디어 제안, 코드 초안, 오류 분석, 실험 결과 요약을 도왔고, 데이터 사용·실험 범위·모델 선택·제출 여부는 사람이 결정했습니다.

## Project context

- Objective: classify each network flow into `Benign`, `Brute Force`, `DDOS`, `DoS`, or `Infilteration`.
- Train data: 4,638,804 rows and 43 columns.
- Test data: 1,159,701 rows and 43 columns.
- Primary competition metric: Benign-excluded attack-class weighted F1.
- Diagnostic metrics: 5-class Macro F1, per-class F1/Recall, Balanced Accuracy, and confusion matrices.
- Main modeling direction: Timestamp-excluded flow features, with Timestamp-aware models kept as a separate leaderboard-reference track.

## Important interpretation

This repository is intended to document a learning and competition project, not to claim production-grade future-time intrusion detection. The source data has strong date-to-label concentration, so Timestamp-aware leaderboard performance and flow-only generalization must be interpreted separately.

The current local records contain several candidates. The official-metric best flow-only record is documented separately from diagnostic and Timestamp-aware candidates; no single file should be called “the final model” until the hash and evaluation contract are reconciled.

The 2026-08-18 36-feature fusion run is preserved as a candidate: its diagnostic Macro F1 was slightly higher, but its official Weighted F1 was lower than the existing champion record.

## Repository boundary

The public repository will contain code, small reports, evaluation definitions, and reproducibility instructions. It will not contain raw competition data, full submission CSVs, model binaries, OOF arrays, local environments, caches, or private machine paths.

See:

- [`docs/CLEANUP_INVENTORY.md`](docs/CLEANUP_INVENTORY.md)
- [`docs/PUBLICATION_PLAN.md`](docs/PUBLICATION_PLAN.md)
- [`reports/competition-context.md`](reports/competition-context.md)
- [`reports/experiment-index.md`](reports/experiment-index.md)
- [`reports/decision-log.md`](reports/decision-log.md)
- [`reports/llm-assisted-workflow.md`](reports/llm-assisted-workflow.md)
- [`experiments/2026-08-18/final-36feature-candidate/report.md`](experiments/2026-08-18/final-36feature-candidate/report.md)
- [`data/README.md`](data/README.md)
- [`scripts/README.md`](scripts/README.md)
- [`submissions/README.md`](submissions/README.md)

This directory is the local Git staging checkout on branch `codex/github-public-prep`. The reviewed snapshot is published at [xoxo787/nids-competition](https://github.com/xoxo787/nids-competition) on the `main` branch.

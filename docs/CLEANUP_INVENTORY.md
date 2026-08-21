# Cleanup Inventory — 2026-08-21

이 문서는 삭제 전 용량과 보존 경계를 기록한 초안이다. 작성 시점에는 파일을 삭제하거나 이동하지 않았다.

## Current storage snapshot

| Path | Approx. size in current workspace | Planned treatment |
|---|---:|---|
| `.automl_venvs/` | 5,533,058,098 bytes | 외부 보관 필요 여부 확인 후 환경 폴더 삭제 후보 |
| `.uv-cache/` | 3,845,184,318 bytes | 캐시이므로 검증 후 삭제 후보 |
| `.git/` | 2,759,007,620 bytes | dangling raw/model objects 확인 후 별도 백업, 공개용 Git은 새로 초기화 |
| `.venv/` | 1,822,090,328 bytes | requirements 재현성 확인 후 삭제 후보 |
| `experiments/` | 2,469,432,934 bytes | Markdown/작은 JSON 보존, 원시 데이터·모델·예측 배열은 보관/삭제 분리 |
| `data/` | 1,317,442,581 bytes | 원본 데이터 외부 백업 후 GitHub 비공개 |
| `antigravity_nids_project/` | 1,124,392,743 bytes | 코드·문서·작은 지표 보존, `outputs/` 대형 파일 정리 |
| `tmp/` | 148,425,830 bytes | 내용 확인 후 삭제 후보 |
| `antigravity_experiment_handoff.zip` | 417,905,410 bytes | 압축물 내용과 별도 백업 확인 후 삭제 후보 |
| `팀원/` | 19,992,251 bytes | handoff 보고서는 보존, 원본 submission/notebook은 공개 대상에서 제외 |
| `경진대회용 데이터/` | 8,523,401 bytes | 논문 원본은 라이선스 확인 후 보관 또는 링크로 대체 |

## Preserve for the public repository

- Project README and contribution/context explanation.
- Evaluation contract and metric implementation.
- Reproducible scripts and a sanitized final notebook.
- Small Markdown/JSON experiment summaries.
- Data placement instructions without the data itself.
- Submission metadata and hashes without full submission files.

## Keep only in a local archive

- `data/train.csv`, `data/test.csv`, and existing submission files.
- Full submission CSVs under `experiments/` and `antigravity_nids_project/outputs/`.
- OOF arrays such as `.npy`, `.npz`, large probability files, and model binaries.
- Original logs, environment folders, and the handoff ZIP.
- Team-member raw notebooks or artifacts that contain private paths or raw identifiers.

## Delete candidates after verification

- `.automl_venvs/`, `.uv-cache/`, `.venv/`, `__pycache__/`, `tmp/`.
- Empty training metadata folders and disposable `catboost_info/` output.
- Duplicate intermediate submission files after the selected hashes are documented.

## Do not delete yet

- The current reports, metrics, scripts, and context documents.
- Both the `0.742717` Triple Arbiter record and the `0.742525` 36-Feature record until the official-metric decision is documented.
- The team handoff report until its recorded E018 submission hash is reconciled with the current files.
- The existing `.git/` directory until a clean public snapshot and a recovery decision are complete.

## Hash reconciliation already observed

- `antigravity_nids_project/submission.csv`: 36-Feature candidate, SHA-256 prefix `8ECB5A...`.
- Root `submission.csv`: different candidate, SHA-256 prefix `A1FA7E...`.
- The team handoff report records an E018 hash beginning `25EBBA...`, which does not match the current root submission.

The next cleanup phase must generate a complete path/hash manifest before any deletion or move operation.

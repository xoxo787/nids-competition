# 네트워크 침입 유형 분류 미니경진대회

Yeardreamschool 수업에서 진행한 **네트워크 flow 기반 다중 분류 프로젝트**의 공개 기록입니다. 각 네트워크 통신 flow의 수치·범주형 특성을 이용해 정상 통신인지, 어떤 공격 유형인지 예측하는 문제를 다뤘습니다.

이 프로젝트에서 먼저 봐야 할 것은 LLM이 아니라 **제가 어떤 질문을 만들고, 실행 결과를 어떻게 해석해 다음 실험을 골랐는가**입니다. 저는 문제 정의·평가 기준·검증 방법·실험 우선순위·결과 해석·공개 범위를 결정했고, LLM은 그 과정을 보조했습니다.

이 저장소의 목적은 “최종 모델 파일을 배포”하는 것이 아니라, **사람의 사고 흐름과 그 판단을 뒷받침하는 실험 증거**를 함께 설명하는 것입니다.

## 30초 요약

| 항목 | 내용 |
|---|---|
| 문제 | 네트워크 flow 1건을 5개 클래스 중 하나로 분류 |
| 클래스 | `Benign`, `Brute Force`, `DDOS`, `DoS`, `Infilteration` |
| 학습 데이터 | 4,638,804행 × 43컬럼 |
| 테스트 데이터 | 1,159,701행 × 43컬럼 |
| 주요 입력 | flow 지속 시간, packet/byte 양, 전송률, inter-arrival time, packet length, TCP flag 등 |
| 제외한 식별자 | `unique_id`는 ID이므로 학습 feature에서 제외 |
| 주 평가 지표 | `Benign`을 제외한 공격 클래스 Weighted F1 |
| 프로젝트 성격 | 학습·경진대회 프로젝트의 재현 가능한 기록 |

## 사람이 문제를 풀어 간 사고 흐름

이 프로젝트는 다음 순서로 방향이 바뀌었습니다. 각 단계의 핵심은 모델 이름이 아니라 **질문 → 관찰 → 사람의 판단 → 다음 행동**입니다.

| 단계 | 내가 던진 질문 | 관찰한 사실 | 내가 내린 판단 |
|---|---|---|---|
| 1. 데이터 구조 | 한 행은 무엇이며 무엇을 예측하는가? | flow feature, `Label`, `unique_id`가 섞여 있음 | ID는 제외하고 target과 feature의 역할을 먼저 고정 |
| 2. 데이터 품질 | 모델 비교 전에 데이터가 안전한가? | `inf`/결측과 날짜별 Label 집중이 존재 | 전처리 QA를 먼저 하고 Timestamp 영향은 별도 추적 |
| 3. 기준선 | 빠른 모델 점수가 실제 비교 근거인가? | 전체 재학습에서 검증 때와 다른 모델이 선택됨 | 실행 로그와 실제 사용 모델을 확인하기 전 결론 보류 |
| 4. 평가 계약 | Macro F1이 공식 성능을 뜻하는가? | 공식 지표는 `Benign` 제외 Weighted F1 | Macro F1은 진단용, 후보 순위는 공식 지표 우선 |
| 5. 일반화 | random split 점수가 충분한가? | group/temporal 점수가 random과 다르게 움직임 | Timestamp-aware와 Flow-only를 분리하고 stress 검증 추가 |
| 6. 오류 분석 | 평균 점수보다 어떤 공격이 어려운가? | `Infilteration`, `DoS`, `DDOS` 오류 구조가 다름 | class weight·feature·specialist 실험을 오류별로 분리 |
| 7. 최종 해석 | 새 후보를 champion이라고 부를 수 있는가? | 36-feature 후보의 Macro F1은 높지만 공식 F1은 낮음 | 후보로 보존하고 기존 champion과 구분 |

전체 맥락은 [`사람의 의사결정 흐름`](reports/human-decision-story.md)에서 관찰·해석·다음 행동의 순서로 자세히 볼 수 있습니다.

문제의 데이터 흐름은 다음과 같습니다.

```text
train.csv (flow features + Label)
        │
        ├─ 전처리·feature 선택·검증 split
        │
        └─ ensemble / specialist 모델 ──> 예측 클래스

test.csv (Label 없음) ───────────────────> 제출용 Label
```

원본 CSV와 전체 제출 파일은 저장소에 포함하지 않습니다. 따라서 이 저장소를 내려받아도 데이터 없이 즉시 전체 학습이 실행되지는 않습니다.

## 결과를 어떻게 읽어야 하나

대회 지표는 정상(`Benign`)을 제외한 공격 클래스의 Weighted F1입니다. 정상 데이터가 많은 상황에서 accuracy나 5-class Macro F1만 보면 공격 분류 성능을 잘못 해석할 수 있기 때문에, 이 저장소에서는 공식 지표와 진단 지표를 분리합니다.

아래 비교값은 4,638,804행 전체 학습 데이터에 대한 **5-fold OOF local validation** 결과입니다. 실제 leaderboard 점수와는 별도의 증거입니다.

| 후보 | 5-fold OOF 공식 attack Weighted F1 | 5-fold OOF 진단 Macro F1 | 해석 |
|---|---:|---:|---|
| Master Triple Arbiter 3.0 | **0.742717** | 0.715361 | 현재 공식 1차 지표 기준 우위 기록 |
| 36-feature Fusion & Specialist | 0.742525 | **0.715393** | Macro F1은 소폭 높지만 공식 지표가 낮은 후보 |

따라서 36-feature 결과는 “새 공식 champion”이라고 부르지 않고 **진단 지표가 개선된 후보**로 보존합니다. 세부 클래스별 결과와 feature·모델 구성은 [`36-feature 후보 보고서`](experiments/2026-08-18/final-36feature-candidate/report.md)에서 확인할 수 있습니다.

## 이 프로젝트에서 중요하게 본 문제

### Timestamp를 포함하면 점수가 높아지는 이유를 분리

날짜별로 Label 분포가 집중되어 있어 `Timestamp`를 모델에 넣으면 날짜 패턴을 학습할 수 있습니다. 그래서 결과를 다음 두 종류로 나눠 기록했습니다.

- **Timestamp-aware**: 대회 leaderboard와 비교하기 위한 참고 트랙
- **Flow-only**: Timestamp와 파생 시간 변수를 제외한 일반화 기준선

Timestamp-aware 점수를 미래 시점의 실제 침입 탐지 성능으로 해석하지 않습니다. random split, flow-group split, temporal stress 결과도 함께 확인해야 합니다.

### 희소 공격 클래스의 오류 구조

`Infilteration`, `DoS`, `DDOS`는 서로 다른 방식으로 오분류되었습니다. class weight, feature ablation, threshold, specialist routing, ensemble 후보를 비교했지만, 모든 변경을 하나의 “성공”으로 합치지 않고 실험 회차별로 기록했습니다.

## 저장소를 보는 순서

처음 보는 사람은 아래 순서로 읽으면 됩니다.

1. [`reports/human-decision-story.md`](reports/human-decision-story.md) — 내가 질문을 만들고 방향을 바꾼 전체 흐름
2. [`reports/competition-context.md`](reports/competition-context.md) — 대회 문제와 데이터 해석
3. [`reports/experiment-index.md`](reports/experiment-index.md) — 시간순 실험 요약과 현재 결론
4. [`experiments/2026-08-18/final-36feature-candidate/report.md`](experiments/2026-08-18/final-36feature-candidate/report.md) — 가장 최근 공개 후보의 수치와 한계
5. [`scripts/validate_evaluation_contract.py`](scripts/validate_evaluation_contract.py) — 공식 지표가 어떻게 계산되는지 확인
6. [`data/README.md`](data/README.md) — 로컬 데이터 배치 규칙

공개 범위와 파일 선별 기준은 [`docs/PUBLICATION_PLAN.md`](docs/PUBLICATION_PLAN.md), LLM을 어떤 방식으로 보조 도구로 사용했는지는 [`reports/llm-assisted-workflow.md`](reports/llm-assisted-workflow.md)에 기록했습니다.

## 최소 검증 실행

원본 데이터를 내려받지 않아도 평가 계약의 핵심 불변조건은 확인할 수 있습니다.

```powershell
git clone https://github.com/xoxo787/nids-competition.git
Set-Location .\nids-competition

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy pandas scikit-learn
.\.venv\Scripts\python.exe .\scripts\validate_evaluation_contract.py
```

전체 36-feature pipeline을 실행하려면 별도의 데이터 준비, 수백만 행을 처리할 메모리, LightGBM·XGBoost·CatBoost 환경과 GPU 설정이 필요합니다. 공개 저장소의 `run_final_champion_master_36feat.py`는 자동 실행용 제품 코드가 아니라 당시 실행 흐름을 보존한 참고 코드입니다.

## 데이터와 공개 경계

다음 항목은 용량·식별 가능성·재배포 조건 때문에 공개하지 않았습니다.

- 원본 `train.csv`, `test.csv`
- 전체 submission CSV와 예측 배열
- 모델 binary와 OOF 산출물
- 로컬 가상환경, cache, 실행 로그
- 개인 PC 경로와 기타 machine-specific metadata

데이터가 필요한 경우 [`data/README.md`](data/README.md)의 파일명·schema·QA 항목을 먼저 확인하세요. 원본 데이터의 출처 계열에 대한 가설은 [`reports/source-hypothesis.md`](reports/source-hypothesis.md)에 “확정되지 않은 가설”로만 기록되어 있습니다.

## 해석상의 한계

- 로컬 OOF/validation 점수는 실제 leaderboard 점수와 동일하지 않습니다.
- random split 점수만으로 미래 시점 일반화를 주장할 수 없습니다.
- 공개된 결과는 여러 후보 중 일부이며, 제출 파일 자체는 공개하지 않습니다.

## 사람과 LLM의 역할

이 프로젝트의 주체는 저입니다. 저는 문제를 정의하고, 데이터·지표·검증 split·실험 우선순위·결과 해석·공개 범위를 결정했습니다. LLM은 아이디어 후보 제안, 코드 초안, 오류 원인 정리, 반복 로그 요약과 문서화를 보조했습니다.

따라서 “LLM이 무엇을 만들었는가”보다 “제가 어떤 관찰을 근거로 어떤 선택을 했는가”를 중심으로 읽어 주세요. 자세한 역할 구분은 [`내 의사결정 흐름`](reports/human-decision-story.md)의 마지막 표에 기록했습니다.

## 공개 저장소 상태

검토된 공개 스냅샷은 [`xoxo787/nids-competition`](https://github.com/xoxo787/nids-competition)의 `main` 브랜치에 게시되어 있습니다. 로컬 공개 staging checkout은 `codex/github-public-prep` 브랜치에서 원격 `main`을 추적합니다.

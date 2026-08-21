# 실험 인덱스

아래 수치는 동일한 조건의 실험을 비교하기 위한 내부 기록이다. random split, group/temporal 검증, 외부 leaderboard 결과를 서로 같은 종류의 증거로 취급하지 않았다.

| 시기 | 실험 흐름 | 관찰 결과 | 해석 |
|---|---|---|---|
| 2026-08-13 | Python 환경·데이터 품질·AutoML 기준선 | Timestamp-aware 기준선은 높았지만, Timestamp 제외 기준선에서는 `Infilteration`이 병목 | 시간 정보 의존 여부를 분리해야 함 |
| 2026-08-13 | Flow-only AutoML 비교 | MLJAR random Macro F1 0.6703, temporal Macro F1 0.1933 | random 점수만으로 모델을 선택하면 위험 |
| 2026-08-13 | class weight·중복 feature·feature selection | weight 10 random Macro F1 0.7117, group 검증 0.6897 | 희소 공격 클래스 보정은 효과가 있으나 group 일반화 격차가 남음 |
| 2026-08-13 | 전체 재학습·제출 후보 | AutoML 전체 실행에서 검증 때와 다른 DecisionTree가 선택됨; weight 20 외부 점수 0.6118197918 | 실제 선택 모델과 검증 모델의 불일치가 점수 저하 원인 후보 |
| 2026-08-14 | 고정 LightGBM/XGBoost·temporal causal | flow-only와 timestamp-aware 결과 차이가 확인됨; causal feature는 기준선보다 낮음 | 복잡한 시간 집계가 자동으로 일반화를 보장하지 않음 |
| 2026-08-14 | 확률 앙상블·threshold·stress 검증 | 일부 후보가 내부 QA를 통과했으나 외부 제출 여부와는 분리 기록 | 로컬 PASS는 외부 점수 확정이 아님 |
| 2026-08-15~16 | specialist routing·DoS/DDOS 분리·Infilteration 보정 | OOF 공식 Weighted F1이 0.741801~0.741945 구간까지 개선된 후보가 생성됨 | 클래스별 오류 구조를 모델에 반영 |
| 2026-08-18 | 36-feature fusion 후보 | 기존 champion 0.742717, 36-feature 후보 0.742525; Macro F1은 0.715361에서 0.715393으로 소폭 개선 | 공식 1차 지표 기준으로는 기존 champion을 유지하고 36-feature는 후보로 보존 |

## 현재 결론

공식 1차 지표와 진단 지표가 서로 다른 방향으로 움직일 수 있으므로, 36-feature 결과를 자동으로 champion으로 승격하지 않는다. 최종 비교표와 원본 산출물은 로컬 프로젝트에 남기고, 공개 저장소에는 이 판단 기준을 함께 기록한다.

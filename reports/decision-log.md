# 의사결정 로그 요약

## 사람이 최종 결정한 원칙

1. 공식 1차 지표는 `Benign` 제외 attack-weighted F1로 고정하고 Macro F1은 진단 지표로 사용한다.
2. Timestamp-aware 결과와 flow-only 결과를 분리해 기록한다.
3. random split 결과만으로 모델을 선택하지 않고 flow-group·temporal stress 결과를 함께 확인한다.
4. `Infilteration`과 `DoS`/`DDOS`의 오류 구조를 class weight, feature engineering, specialist routing으로 각각 검증한다.
5. 로컬 제출 파일의 행 수·컬럼·ID 순서·허용 라벨 QA와 외부 leaderboard 결과를 별도 증거로 관리한다.
6. 공개 저장소에는 원본 데이터와 대형 산출물을 올리지 않고, 검토된 문서와 소형 검증 코드만 게시한다.

## LLM 보조 방식

LLM은 실험 후보 제안, 코드 초안, 디버깅 질문 정리, 로그 요약을 보조했다. 데이터 삭제, 실험 채택, 점수 해석, 제출 여부는 자동 결정하지 않았고 사람이 확인한 뒤 다음 단계로 진행했다.

## 결과 해석 시 주의점

- 로컬 OOF 점수는 외부 점수와 동일하지 않다.
- AutoML 검증 단계의 모델과 전체 재학습에서 실제 선택된 모델이 달라질 수 있다.
- 36-feature 후보는 Macro F1이 소폭 높았지만 공식 Weighted F1은 기존 champion보다 낮으므로 “공식 champion”으로 기록하지 않는다.

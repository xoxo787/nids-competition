# 프로젝트 맥락

## 프로젝트 배경

- Yeardreamschool 수업에서 진행한 네트워크 침입 여부 분류 미니경진대회
- 팀 프로젝트였지만, 실험 설계·코드 작성·검증·기록은 주로 개인이 진행
- LLM은 Antigravity/Codex를 중심으로 아이디어 정리, 코드 초안, 오류 원인 분석, 결과 비교와 문서화를 보조
- 최종적으로 어떤 데이터를 사용할지, 어떤 실험을 채택할지, 결과를 어떻게 해석할지는 사람이 결정

## 데이터와 평가

- Train: 4,638,804행 × 43개 컬럼
- Test: 1,159,701행 × 43개 컬럼
- Label: `Benign`, `Brute Force`, `DDOS`, `DoS`, `Infilteration`
- 공식 1차 비교 지표: `Benign`을 제외한 attack-weighted F1
- 진단 지표: Macro F1과 클래스별 Precision/Recall/F1

검증은 random split 하나에 의존하지 않고 flow-group, temporal/date stress 결과를 함께 기록했다. Timestamp를 포함한 결과는 leaderboard 참고용으로, Timestamp를 제외한 flow-only 결과는 일반화 관점의 기준선으로 분리했다.

## 공개 범위

원본 CSV, 예측 CSV, 모델 체크포인트, OOF 배열, 가상환경과 AutoML 캐시는 공개 저장소에 포함하지 않는다. 이 저장소에는 검토한 문서와 재현에 도움이 되는 소형 검증 코드만 둔다.

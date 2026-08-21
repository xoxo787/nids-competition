# 데이터 감사 요약

## 확인된 구조

- 학습·테스트 파일의 스키마와 행 수를 확인했다.
- `unique_id`의 결측·중복 여부와 제출용 ID 순서를 별도로 확인했다.
- `Flow Byts/s`, `Flow Pkts/s` 계열에서 `inf`/`NaN` 정제가 필요했다.
- Timestamp를 제외한 feature hash 기준으로 train/test에 반복 flow 패턴이 상당수 존재했다.

## 일반화 위험

날짜별 Label 집중도가 높아 random split 점수가 실제 일반화 성능을 낙관적으로 보일 수 있었다. 특히 Timestamp를 모델 입력에 포함하면 날짜 패턴을 이용한 성능과 네트워크 flow 특성에 의한 성능을 구분하기 어려워진다.

따라서 실험 결과를 다음처럼 분리했다.

1. Timestamp-aware: 대회 점수와의 비교를 위한 참고 결과
2. Flow-only: Timestamp와 파생 시간 변수를 제외한 일반화 기준선
3. Group/temporal stress: 반복 flow와 시간 분할에 대한 취약성 점검

## 공개 저장소에서 제외한 것

원본 `train.csv`/`test.csv`, 전체 예측 파일, 모델 파일, OOF 배열은 용량과 식별 가능성 때문에 제외한다. 원본 감사의 상세 산출물은 로컬 작업공간에 보존하고, 이 문서는 공개용 요약이다.

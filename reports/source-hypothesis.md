# 데이터 출처 가설 및 검증 근거

## 결론

현재 데이터는 **CSE-CIC-IDS2018 계열의 CICFlowMeter-V3 Flow 데이터에서 일부 공격 시나리오/Label을 추려 재구성한 데이터일 가능성이 높다**고 판단합니다. 다만 현재 파일만으로 원본 변환 과정까지 확정할 수는 없으므로, 이는 강한 가설이지 확정적인 provenance 판정은 아닙니다.

## 근거

1. Timestamp 범위가 `2018-02-14`부터 `2018-03-02`까지입니다.
2. 날짜별 Label 집중도가 공식 CSE-CIC-IDS2018 공격 일정과 강하게 맞습니다.
   - 2018-02-14: Brute Force
   - 2018-02-15~02-16: DoS
   - 2018-02-21: DDOS
   - 2018-02-28~03-01: Infilteration
   - 2018-03-02: Benign만 존재
3. Feature 이름이 Flow Duration, packet/byte count, IAT, packet length, TCP flag, active/idle 통계 등 CICFlowMeter 계열 구조와 일치합니다.
4. 현재 Label은 `Benign`, `DoS`, `Infilteration`, `Brute Force`, `DDOS` 5개뿐입니다. 공식 원본 설명에는 더 많은 공격 시나리오가 포함되므로, 현재 데이터는 원본의 일부 날짜/Label만 추출했거나 대회용 Label로 재분류한 subset일 가능성이 있습니다.

## 공식 참고자료

- [UNB/CIC CSE-CIC-IDS2018 공식 설명](https://www.unb.ca/cic/datasets/ids-2018.html)
- [CICFlowMeter Feature 설명](https://github.com/ahlashkari/CICFlowMeter/blob/master/ReadMe.txt)

## 분석상 의미

- Timestamp는 단순한 시간 변수가 아니라 공격 시나리오 날짜를 대리할 수 있습니다.
- Timestamp를 포함한 모델은 이번 데이터의 고정된 날짜 분포에서는 높은 점수를 얻을 수 있지만, 다른 날짜/환경으로 이동하면 성능이 크게 변할 수 있습니다.
- 따라서 실험 로그에는 반드시 `Timestamp 포함 여부`와 `random stratified split`인지 `date/time split`인지 함께 기록합니다.

# NIDS 논문 검토 및 현재 데이터 적용안

검토일: 2026-08-13

## 결론

현재 데이터에 가장 직접적으로 참고할 논문은 **Leevy et al.의 CSE-CIC-IDS2018 Feature Selection 연구**입니다. 이 논문은 Timestamp를 제외하고 Destination Port의 효과를 따로 검증하며, LightGBM·CatBoost·Random Forest·XGBoost 등 여러 모델을 같은 Feature subset에서 비교합니다.

다만 논문들의 높은 Accuracy/F1을 그대로 적용해서는 안 됩니다. 현재 데이터는 원본 CSE-CIC-IDS2018 전체가 아니라 43개 raw column과 5개 Label로 재구성된 대회용 subset이며, 날짜별 Label 집중도가 매우 강합니다. 따라서 논문 방법은 **날짜 holdout과 Macro F1을 추가한 재현 실험**으로 바꿔 적용해야 합니다.

## 논문별 핵심 요약

| 논문 | 주요 방법 | 논문상 결과 | 현재 대회에 대한 판단 |
|---|---|---|---|
| Feature Analysis for Machine Learning-based IoT Intrusion Detection | Chi-square, Information Gain, Pearson correlation으로 Feature를 순위화하고 1~15개 누적 subset을 DFF/RF로 비교. Min-Max scaling 사용 | CSE-CIC-IDS2018에서 적은 Feature로 전체 Feature에 가까운 성능을 달성한다고 보고 | Feature 개수별 ablation과 시각화에 유용. 하지만 Accuracy 중심이고 Timestamp/Port 제거 조건이 현재와 다름 |
| Detecting cybersecurity attacks across different network features and learners | CSE-CIC-IDS2018 전용. Timestamp/Protocol 제거, 7개 ranker의 ensemble feature selection, Destination Port 포함/제외, 10회×5-fold stratified CV | LightGBM이 전반적으로 강했고, all features F1 0.96134, Feature group 1 LightGBM F1 0.95880 | 가장 직접적인 참고. 다만 논문 기술상 ranking을 CV 전에 수행한 것으로 보여 Feature selection leakage 여부를 확인해야 함 |
| Optimizing Intrusion Detection... CSE-CIC-IDS2018 | GWO, Bat Algorithm, PIO로 wrapper-style subset search. 80→10/6/7개 Feature로 축소. J48 등 분류기 평가 | 약 98.8~99.0% Accuracy/F1 수준을 보고 | 아이디어는 흥미롭지만 binary attack-vs-benign 중심, Accuracy 의존, 현재 5-class 희소 `Infilteration`에는 우선순위가 낮음 |

## 현재 데이터와 논문 조건의 차이

| 항목 | 현재 데이터 | 논문과의 차이 |
|---|---|---|
| 원본 규모 | train 4,638,804행 | 원본 CSE-CIC-IDS2018 전체와 다른 대회용 subset |
| Raw column | 43개 | 논문 원본은 약 77~83개 Feature를 사용 |
| Label | Benign, DoS, DDOS, Brute Force, Infilteration | 원본에는 Bot/Web 등 더 많은 Label/공격 유형이 존재 |
| `Dst Port` | A~G 7개 익명 category | Leevy 논문은 고유 Destination Port가 53,760개였다고 기술 |
| Timestamp | 공격 Label과 날짜가 강하게 집중 | 논문들은 Timestamp를 제거해 시간 대리효과를 피함 |
| 결측/무한대 | `Flow Byts/s`, `Flow Pkts/s`에 소수의 NaN/Infinity | 논문들은 해당 행을 삭제하는 방식을 사용 |
| 평가 | 기존 random stratified sample에서 Macro F1 중심 | 논문 대부분 Accuracy/AUC/F1, 날짜 기반 일반화 검증은 부족 |

## 논문에서 바로 가져올 수 있는 방법

### 1. Timestamp 제외 실험

Leevy와 Alzubi는 Timestamp를 제거합니다. 현재 데이터에서는 이 방법이 특히 중요합니다. 현재 감사에서 공격이 특정 날짜와 시간대에 몰려 있어 Timestamp 포함 모델은 날짜를 Label의 대리변수로 사용할 수 있기 때문입니다.

따라서 모든 Feature selection 실험은 다음 두 조건을 분리해야 합니다.

- `flow-only`: Timestamp 및 파생 Timestamp component 제외
- `timestamp-aware`: Timestamp component 포함

두 조건은 성능 순위가 아니라 **날짜 대리효과의 크기**를 비교하는 진단 실험으로 해석합니다.

### 2. Destination Port 유지 여부

Leevy 논문은 Destination Port를 포함하면 LightGBM/CatBoost 성능과 안정성이 유의하게 달라진다고 보고합니다. 현재 데이터의 `Dst Port`는 원래 값이 아니라 A~G category로 익명화되어 있으므로, 다음 세 가지를 따로 비교하는 것이 좋습니다.

1. `Dst_Port_code` 숫자 코드
2. CatBoost categorical 처리
3. `Dst Port` 제거

숫자 코드 A=0, B=1 식의 순서가 실제 의미를 갖는다고 가정하면 안 됩니다. CatBoost categorical 조건이 가장 자연스럽지만, LightGBM에서는 category code와 one-hot/target encoding을 별도 비교해야 합니다.

### 3. 상관관계 기반 Feature 중복 제거

현재 Feature EDA에서 다음과 같은 거의 완전한 상관쌍이 확인됐습니다.

- `TotLen Fwd Pkts` ↔ `Subflow Fwd Byts`: Spearman ρ=1.0
- `Tot Fwd Pkts` ↔ `Subflow Fwd Pkts`: Spearman ρ=1.0
- `Tot Bwd Pkts` ↔ `Subflow Bwd Pkts`: Spearman ρ=1.0
- `TotLen Bwd Pkts` ↔ `Subflow Bwd Byts`: Spearman ρ=1.0
- `Pkt Len Std` ↔ `Pkt Len Var`: Spearman ρ≈0.9999

이는 논문들이 주장한 Feature selection의 실험 대상으로 적절합니다. 단, 트리 모델은 상관 Feature가 있어도 학습 자체는 가능하므로 자동 제거하지 말고 다음처럼 성능·학습시간을 함께 비교합니다.

- 전체 47개 Feature
- 상관쌍에서 하나씩 제거한 reduced set
- 논문식 ranking top-k set

### 4. Ranker ensemble

Leevy 방식은 다음 7개 순위를 합칩니다.

- Chi-square
- Information Gain / Mutual Information
- Gain Ratio
- Random Forest importance
- CatBoost importance
- XGBoost importance
- LightGBM importance

논문은 여러 ranker 중 4개 이상에서 등장한 Feature를 Feature group 1로 만들고, 5/7, 6/7, 7/7 조건도 비교합니다. 현재 데이터에는 다음 수정이 필요합니다.

- Feature ranking은 반드시 train fold에서만 계산
- 평가 목표를 Accuracy가 아니라 Macro F1로 설정
- `Infilteration` class F1과 recall을 별도 기록
- random split과 date holdout을 모두 기록

## 정규화/로그변환에 대한 논문 시사점

- Sarhan 논문은 DFF와 RF에 Min-Max normalization을 사용합니다.
- Leevy 논문은 주로 tree 계열 모델을 비교하며, 현재 LightGBM/CatBoost 조건에서는 scaling이 필수는 아닙니다.
- Alzubi 논문은 일부 연속값을 discretization하는 방향을 사용합니다.

현재 실험에서는 다음 원칙이 적절합니다.

| 모델 | 로그변환 | Scaling |
|---|---|---|
| LightGBM/CatBoost | 선택사항 | 보통 불필요 |
| RandomForest/ExtraTrees | 선택사항 | 불필요 |
| Logistic/SVM/KNN | 오른쪽 꼬리 Feature에 `log1p` 권장 | Standard/RobustScaler 권장 |
| DFF/MLP | `log1p` 또는 Yeo-Johnson 권장 | MinMax/StandardScaler 권장 |

현재 `Flow Byts/s`, `Flow Pkts/s`의 Infinity/NaN을 먼저 처리해야 하며, `Flow IAT Min`의 음수값은 일반 `log1p` 대상이 아닙니다. signed-log 또는 Yeo-Johnson을 사용해야 합니다.

## 논문 결과를 해석할 때 주의할 점

### Leevy 논문

- 10회×5-fold stratified CV로 반복 측정한 점은 장점입니다.
- 그러나 날짜가 Label을 대리하는 CSE-CIC-IDS2018에서 random stratified CV만 사용하면 시간 기반 일반화보다 점수가 높을 수 있습니다.
- Feature ranking을 CV 전에 수행했다면 validation fold 정보가 Feature selection에 들어가는 leakage가 생길 수 있으므로, 우리 구현에서는 ranking을 fold 내부에 넣습니다.
- 논문은 원본의 다수 Label/Feature를 사용했고 현재 대회용 5-class subset과 직접적으로 동일하지 않습니다.

### Sarhan 논문

- CSE-CIC-IDS2018에서 Feature 개수별 성능 곡선을 제시한 점은 유용합니다.
- 그러나 Pearson correlation을 categorical Label과 직접 연결하는 방식은 multiclass Label encoding의 순서에 영향을 받을 수 있습니다. 현재는 mutual information, permutation importance, one-vs-rest 기준을 함께 확인해야 합니다.
- 논문도 일부 데이터셋에서 비정상적으로 높은 predictive power를 가진 Feature를 제거해야 한다고 경고합니다. 현재 Timestamp가 그 역할을 할 가능성이 큽니다.

### Alzubi 논문

- GWO/BA/PIO를 이용한 Feature subset search는 계산 비용과 재현성 부담이 큽니다.
- 논문 초반에는 binary classification이라고 명시하면서 결과 설명에는 다양한 attack을 함께 언급해, 현재 5-class 문제에 그대로 적용하기 어렵습니다.
- Accuracy 약 99%만으로는 `Infilteration`과 같은 희소 클래스 성능을 판단할 수 없습니다.
- 일부 수식·표·서술에서 precision/F1 값의 일관성을 추가 확인할 필요가 있어, 방법 아이디어 위주로 참고하는 것이 안전합니다.

## 현재 대회용 권장 실험 순서

1. `flow-only` 전체 Feature LightGBM/CatBoost baseline + date holdout
2. `timestamp-aware` 동일 모델·동일 split 비교
3. 상관쌍 제거 ablation
4. `Dst Port` code vs categorical vs 제거 비교
5. Mutual Information/LightGBM importance/Permutation importance 기반 top-k 비교
6. Leevy식 7-ranker ensemble subset을 train fold 내부에서 계산
7. 마지막에만 GWO/BA/PIO wrapper search 검토

각 실험은 Macro F1, Weighted F1, Balanced Accuracy, 클래스별 Precision/Recall/F1, Confusion Matrix, 학습시간, Feature 수를 모두 기록합니다.

## 참고한 논문

- Mohanad Sarhan, Siamak Layeghy, Marius Portmann, “Feature Analysis for Machine Learning-based IoT Intrusion Detection”
- Joffrey L. Leevy, John Hancock, Richard Zuech, Taghi M. Khoshgoftaar, “Detecting cybersecurity attacks across different network features and learners”
- Qusay M. Alzubi, Sharif Naser Makhadmeh, Yousef Sanjalawe, “Optimizing Intrusion Detection: Advanced Feature Selection and Machine Learning Techniques Using the CSE-CIC-IDS2018 Dataset”

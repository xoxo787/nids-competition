# FINAL 36-FEATURE CANDIDATE REPORT (Fusion & Multi-Specialist)

- **실행 일시**: 2026-08-18 16:27:32
- **학습 데이터**: Train **4,638,804행 전수 (100%)** 5-Fold Stratified CV
- **피처 수**: **36개 Evolved, Error-Mined & Directional Features** (Timestamp 100% 배제)
- **아키텍처**:
  - Main 5-Class Tri-Ensemble (LightGBM + GPU XGBoost + CatBoost)
  - Specialist 1 (DoS vs DDOS Specialist: LGBM + GPU XGBoost)
  - Specialist 2 (Infilteration vs Benign Specialist: LGBM + GPU XGBoost)
  - Dynamic Conflict Arbiter & Nelder-Mead Optimization

---

## 1. 5-Fold OOF 벤치마크 성과

| 구분 | 5-Fold OOF 공식 Weighted F1 | 진단 Macro F1 | 상태 |
|---|:---:|:---:|:---|
| **이전 Champion (AG-MASTER-001)** | `0.742717` | `0.715361` | 보존 |
| **36-Feature Candidate** | **`0.742525`** | **`0.715393`** | **공식 1차 지표 기준 기존 champion 유지** |

---

## 2. 클래스별 세부 성능

| 클래스명 | F1-Score | Recall (재현율) | Precision (정밀도) | 지지도 (Support) |
|---|---|---|---|---|
| **Benign** | `0.9731` | `96.51%` | `98.13%` | 3,191,824 |
| **Brute Force** | `0.8875` | `92.84%` | `85.01%` | 305,045 |
| **DDOS** | `0.8052` | `87.34%` | `74.70%` | 550,194 |
| **DoS** | `0.6605` | `59.30%` | `74.54%` | 518,077 |
| **Infilteration** | `0.2506` | `31.43%` | `20.84%` | 73,664 |

---

## 3. 제출 후보 파일 정보

- **로컬 산출물**: `antigravity_nids_project/submission.csv` (원본 작업공간에 보존; 공개 저장소에는 미포함)
- **전체 행수**: 1,159,701건 (결측치 0건, 스키마 100% 정상)
- **SHA-256 해시**: `8ecb5a2db831e475f626344e547406116318843f92bf1d5917f40fa076cd6e3e`
- **예측 분포**:
{
  "Benign": 3139071,
  "DDOS": 643337,
  "DoS": 412132,
  "Brute Force": 333158,
  "Infilteration": 111106
}

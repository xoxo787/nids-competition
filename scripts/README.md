# Scripts

공개용으로 선별한 검증·재현 참고 코드다. raw data와 모델 파일은 저장소에 포함하지 않으므로 전체 학습 스크립트는 별도 환경과 데이터 준비가 필요하다.

- `common.py`: 공통 경로·평가 보조 함수
- `validate_evaluation_contract.py`: 평가 계약과 지표 확인
- `verify_submissions.py`: 제출 파일 행 수·컬럼·ID 순서·라벨 QA
- `print_summary.py`: 실험 요약 출력
- `run_final_champion_master_36feat.py`: 36-feature 후보의 원본 실행 흐름 참고용; GPU·대용량 데이터가 필요하므로 공개 저장소에서 자동 실행하지 않음

실행 전에는 데이터 위치, Python 패키지 버전, 메모리/GPU 요구사항을 사용자가 직접 확인해야 한다.

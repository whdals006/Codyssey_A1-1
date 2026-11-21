# 쇼핑몰에서 누가 자주 오고 많이 사는지 분석해서 단골 찾기

## [1단계] 프로젝트 환경 세팅하기

### 디렉토리 구조

```
A1-1/
├── data/
│   ├── raw/
│   │   └── .gitkeep
│   └── processed/
│       └── .gitkeep
│
├── notebooks/
│   └── .gitkeep
│
├── reports/
│   └── figures/
│       └── .gitkeep
│
└── src/
    ├── __init__.py
    └── pipeline.py
```

* 디렉토리 역할

| 디렉토리/파일 | 역할 |
| :--- | :--- |
| `data/raw` | Kaggle 원본 데이터 저장 |
| `data/processed` | 전처리된 데이터 저장 |
| `notebooks` | 분석 노트북 저장 |
| `reports/figures` |	분석 그래프 저장 |
| `src` |	데이터 분석 파이프라인 코드 저장 |


### 가상환경

```bash
# 가상환경 설치하기
python -m venv .venv

# 가상환경 활성화하기
source .venv/bin/activate
```

### 라이브러리 설치

* requirements.txt

```
# Python 3.12.3

# 데이터 처리 및 수치 연산
numpy>=1.26,<3.0
pandas>=2.2,<4.0

# 데이터 시각화
matplotlib>=3.8,<4.0
seaborn>=0.13,<1.0

# Jupyter Notebook 실행 환경
jupyterlab>=4.2,<5.0
ipykernel>=6.29,<8.0

# matplotlib 한글 깨짐 방지
koreanize-matplotlib
```

* 설치

pip 먼저 업데이트 하기

```bash
python -m pip install --upgrade pip
```

라이브러리 설치하기

```bash
pip install -r requirements.txt
```

* 라이브러리 역할

| 라이브러리 | 역할 |
| :--- | :--- |
| ipykernel | jupyter에서 code셀을 실행하게 해주는 라이브러리 |
| numpy | 수치 계산 (배열, 행렬 연산) |
| pandas | 데이터 조작 및 분석 (표 형태 데이터 처리) |
| matplotlib | 데이터 시각화 (기본 그래프) |
| seaborn | Matplotlib 기반의 더 화려한 통계 시각화 |
| koreanize-matplotlib | Matplotlib에서 한글이 깨지는 현상을 해결하기 위한 서드파티 라이브러리 |

### .gitignore

```
# Python 캐시
__pycache__/
*.py[cod]
*$py.class

# Python 가상환경
.venv/
venv/
env/

# Jupyter Notebook 임시 파일
.ipynb_checkpoints/

# 원본 데이터
data/raw/*
!data/raw/.gitkeep

# 전처리 데이터
data/processed/*
!data/processed/.gitkeep

# 운영체제 및 에디터 파일
.DS_Store
Thumbs.db
.vscode/

# 환경변수 파일
.env
```

### Git 저장소 초기화

```bash
git init
```

## [2단계] 데이터셋 준비 및 기본 탐색

### 목표

Kaggle에서 데이터를 다운받아서, Pandas를 이용해 데이터의 구조 분석

1. Kaggle 데이터셋 다운로드
2. CSV 파일을 프로젝트에 배치
3. 데이터 로드 및 기본 정보 확인
4. head(), info(), describe() 실행
5. 결측치, 취소 거래, 거래 기간 확인
6. 분석 결과 해석 및 Notebook 저장

### Kaggle 데이터셋 다운

데이터셋 다운 받아서 data/raw 디렉토리로 이동.

* 데이터 크기 확인

```python
import pandas as pd

# 데이터 파일 불러오기
df = pd.read_csv(
    "data/raw/online_retail_II.csv",
    encoding="utf-8-sig",
    low_memory=False
)

# 데이터 크기 확인
print(df.shape)

# 결과
# (행 개수, 컬럼 개수)
# (1067371, 8)
```

### Jupyter Notebook 생성

실제 분석 내용을 기록할 Notebook 파일.

| 셀 | 종류 | 내용 |
| :--- | :--- | :--- |
| 셀01 | Markdown | 프로젝트 소개 |
| 셀02 | Code | 라이브러리 불러오기 |
| 셀03 | Code | 데이터 로드 |
| 셀04 | Code | 데이터 기본 탐색 |
| 셀05 | Code | 결측치 및 데이터 특성 확인 |
| 셀06 | Markdown | 데이터 분석 결과 해석 |
| 셀07 |  |  |
| 셀08 |  |  |
| 셀09 |  |  |
| 셀10 |  |  |
| 셀11 |  |  |
| 셀12 |  |  |
| 셀13 |  |  |
| 셀14 |  |  |
| 셀15 |  |  |
| 셀16 |  |  |
| 셀17 |  |  |

## [3단계] 데이터 분석 파이프라인 구현

### 목표

DataAnalyzer 클래스를 실제 Python 파일에 구현하고 기능을 검증

1. pipeline.py에 DataAnalyzer 클래스 작성
2. \__init__.py 패키지 설정
3. CSV 데이터 로드 기능 검증
4. 결측치 현황 분석 및 그룹별 대치
5. IQR 이상치 탐지 기능 검증

### 핵심 메서드

| 메서드 | 역할 |
| :--- | :--- |
| `__init__()` | 객체 초기화 |
| `_normalize_columns()` | 컬럼명 통일 |
| `_convert_column_types()` | 데이터 타입 변환 |
| `_require_data()` | 데이터 로드 여부 확인 |
| `load_data()` | CSV 로드 |
| `get_missing_summary()` | 결측치 현황 확인 |
| `handle_missing_values()` | 결측치 처리 |
| `detect_outliers()` | IQR 이상치 탐지 |
| `add_text_features()` | 텍스트 피처 생성 |
| `add_synthetic_image_features()` | 가상 이미지 피처 생성 |
| `create_features()` | 피처 엔지니어링 통합 |
| `summary_statistics()` | 기술통계량 계산 |
| `calculate_rfm()` | RFM 계산 |
| `save_processed_data()` | 처리 데이터 저장 |
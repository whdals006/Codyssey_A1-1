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


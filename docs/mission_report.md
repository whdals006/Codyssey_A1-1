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

### Jupyter Notebook 작성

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

### 기능 테스트

* 데이터 로드 기능 테스트

```python
from src import DataAnalyzer

# DataAnalyzer 객체 생성
analyzer = DataAnalyzer(
    data_path="data/raw/online_retail_II.csv",
    random_state=42
)

# CSV 데이터 로드
df = analyzer.load_data(encoding="utf-8-sig")

# 데이터 확인
print("데이터 로드 성공!")
print("데이터 크기:", df.shape)

# 컬럼명 확인
print("컬럼 목록:")
print(df.columns.tolist())

# 데이터 타입 확인
print("\n데이터 타입:")
print(df.dtypes)
```

```python
# 결과

데이터 로드 성공!
데이터 크기: (1067371, 8)
컬럼 목록: ['Invoice', 'StockCode', 'Description', 'Quantity', 'InvoiceDate', 'Price', 'CustomerID', 'Country']
데이터 타입:
Invoice                string
StockCode              string
Description            string
Quantity                int64
InvoiceDate    datetime64[us]
Price                 float64
CustomerID              Int64
Country                string
dtype: object
```

* 결측치 현황 테스트

```python
# 결측치 현황 조회
missing_summary = analyzer.get_missing_summary()

print("결측치 현황")
print(missing_summary)
```

```python
# 결과

결측치 현황
             MissingCount  MissingRatio(%)
CustomerID         243007        22.766873
Description          4382         0.410541
```

* 결측치 처리 테스트

```python
# 처리 전 결측치 확인
missing_before = analyzer.get_missing_summary()

print("결측치 처리 전")
print(missing_before)

# 그룹별 통계를 이용한 결측치 처리
analyzer.handle_missing_values(
    strategy="group_median",
    group_col="StockCode",
    columns=["Description", "Price"]
)

# 처리 후 결측치 확인
missing_after = analyzer.get_missing_summary()

print("\n결측치 처리 후")
print(missing_after)
```

```python
# 결과

결측치 처리 전
             MissingCount  MissingRatio(%)
CustomerID         243007        22.766873
Description          4382         0.410541

결측치 처리 후
            MissingCount  MissingRatio(%)
CustomerID        243007        22.766873
```

* IQR 이상치 탐지 기능 테스트

```python
# 테스트용 DataAnalyzer 객체 생성
test_analyzer = DataAnalyzer(
    data_path="data/raw/online_retail_II.csv",
    random_state=42
)

# 기존 분석 객체의 데이터를 복사
test_analyzer.df = analyzer.df.copy()

# Price 컬럼의 이상치 탐지
price_outliers = test_analyzer.detect_outliers(
    column="Price",
    threshold=1.5,
    action="flag"
)

print("IQR 이상치 탐지 결과")

print("이상치 개수:", len(price_outliers))

print(
    "이상치 경계값:",
    test_analyzer.outlier_bounds["Price"]
)

print("\n이상치 데이터 예시")
print(price_outliers[["StockCode", "Price"]].head())
```

```python
# 결과

IQR 이상치 탐지 결과
이상치 개수: 68105
이상치 경계값: (-3.1000000000000005, 8.5)

이상치 데이터 예시
    StockCode   Price
35      21360    9.95
38      35400    8.95
89       POST   18.00
126      POST  141.00
131     22180    9.95
```

* 이상치 탐지의 핵심 원리

```
IQR = Q3 - Q1
Lower = Q1 - 1.5 X IQR
Upper = Q3 + 1.5 X IQR
```

하한보다 작거나 상한보다 큰 값을 **이상치**라고 판단한다.


## [4단계] 멀티모달 피처 엔지니어링

### 목표

숫자, 텍스트, 이미지 배열이라는 서로 다른 유형의 데이터를 수치형 피처로 변환.

1. 거래 금액 계산
2. 상품명에서 단어 수와 문자열 길이 추출
3. NumPy를 활용한 가상 이미지 배열 생성
4. 이미지별 평균과 표준편차 계산
5. 벡터 연산 및 재현성 검증

### Jupyter Notebook 작성

| 셀 | 종류 | 내용 |
| :--- | :--- | :--- |
| 셀07 | Code | DataAnalyzer 불러오기 |
| 셀08 | Code | 결측치 처리 메서드 호출 |
| 셀09 | Code | 정상 판매 거래만 추출 |
| 셀10 | Code | 거래 금액, 텍스트, 가상 이미지 피처 생성 |
| 셀11 | Code | 피처 생성 결과 검증: ① 가상 이미지 배열 확인 |
| 셀12 | Code | 피처 생성 결과 검증: ② 이미지 통계량 확인 |
| 셀13 | Code | 피처 생성 결과 검증: ③ 동일 상품의 이미지 피처 일관성 확인 |
| 셀14 | Code | 피처 생성 결과 검증: ④ 필수 피처 검증 |

### 거래 금액 피처 생성

거래 금액 계산 방법

> LineAmount = Quantity X Price

이 기능은 `create_features()` 메서드에 구현되어 있다.

### 텍스트 피처 엔지니어링

상품명에서 두 가지 파생 변수를 생성

| 피처 | 설명 | 예시 |
| :--- | :--- | :--- |
| WordCount | 상품명의 단어 개수 | RED WOOLLY HOTTIE → 3 |
| TextLength | 상품명의 문자열 길이 | RED WOOLLY HOTTIE → 17 |

이 기능은 `add_text_features()` 메서드로 처리한다.

### Numpy 가상 이미지 배열 생성

실제 상품 이미지가 없기 때문에 NumPy를 활용해 재현 가능한 가상 이미지 배열을 만든다.

이미지 하나의 크기는 다음과 같다.

$$
16 \times 16 = 256 \text{ pixels}
$$

각 픽셀은 0부터 255까지의 정수 값을 가지도록 한다.

```
<가상 이미지 배열 구조>

높이 : 16
너비 : 16
자료형 : uint8
```

* 이미지 평균 계산

이미지 하나의 평균은 256개 픽셀 값의 평균이다.

$$
Mean = \frac{1}{N}\sum_{i=1}^{N}x_i
$$

* 이미지 표준편차 계산

표준편차는 픽셀 값이 평균으로부터 얼마나 떨어져 있는지를 나타낸다.

$$
Std = \sqrt{\frac{1}{N}\sum_{i=1}^{N}(x_i-Mean)^2}
$$

여기서 Numpy의 벡터 연산을 사용한다.

```python
image_means = synthetic_images.mean(axis=(1, 2))
image_stds = synthetic_images.std(axis=(1, 2))
```

```
이미지 배열의 축 이해하기

(상품 수, 높이, 너비)

axis=0 : 상푼 간 방향
axis=1 : 이미지의 높이 방향
axis=2 : 이미지의 너비 방향

따라서 axis=(1,2)는 상품 이미지 하나의 모든 픽셀을 대상으로 계산하라는 뜻
```


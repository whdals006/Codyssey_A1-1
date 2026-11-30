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
| `__init__()` | DataAnalyzer 객체 초기화 |
| `_normalize_columns()` | 데이터셋마다 다를 수 있는 컬럼명을 통일 |
| `_convert_column_types()` | 데이터 타입을 분석하기 적합한 형태로 변환 |
| `_require_data()` | 데이터가 정상적으로 로드됬는지 확인 |
| `load_data()` | CSV 파일을 로드 |
| `get_missing_summary()` | column별 결측치 개수와 비율 확인 |
| `first_mode` | series에서 최빈값 중 첫 번째 값을 반환 |
| `handle_missing_values()` | 결측치 처리 |
| `detect_outliers()` | IQR 방식을 사용하여 이상치 탐지 |
| `add_text_features()` | 텍스트 피처 생성 |
| `add_synthetic_image_features()` | Numpy를 사용하여 재현 가능한 가상 이미지 배열 생성 |
| `create_features()` | 거래금액, 텍스트, 가상 이미지 피처를 한 번에 생성 |
| `summary_statistics()` | 수치형 컬럼의 주요 기술통계량을 계산 |
| `_quantile_scores()` | 값을 분위수 기준으로 점수화한다 |
| `calculate_rfm()` | 고객별 RFM 지표를 계산하고 고객을 세분화한다 |
| `save_processed_data()` | 전처리된 데이터를 CSV 파일로 저장 |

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


## [5단계] 탐색적 데이터 분석(EDA)

### 목표

이번 단계에서는 실제 거래 데이터를 통계적으로 분석하고, 6종 시각화를 완성.

1. 주요 수치형 변수의 기술통계량 계산
2. 변수 간 상관계수 계산 및 해석
3. IQR 기반 거래금액 이상치 탐지
4. 필수 6종 시각화 작성
5. 주요 분석 결과에 대한 수치 기반 해석 작성

이번 단계에서 사용할 핵심 데이터

| 컬럼 | 분석 목적 |
| :--- | :--- |
| `Quantity` | 구매 수량 분석 |
| `Price`	| 상품 단가 분석 |
| `LineAmount` | 거래 금액 분석 |
| `WordCount`	| 상품명 단어 수 분석 |
| `TextLength` | 상품명 길이 분석 |

`ImageMean`, `ImageStd`는 가상 이미지 피처이므로 이번 통계 분석에서도 제외

### Jupyter Notebook 작성

| 셀 | 종류 | 내용 |
| :--- | :--- | :--- |
| 셀15 | Code | EDA 결과 그래프를 저장할 디렉터리를 설정 |
| 셀16 | Markdown | 기술통계량 계산 설명 |
| 셀17 | Code | 기술통계량 계산 |
| 셀18 | Markdown | 기술통계 분석 결과 해석 |
| 셀19 | Code | 상관관계 행렬 계산 |
| 셀20 | Code | 주요 변수 쌍의 상관계수 확인 |
| 셀21 | Markdown | 이상치 탐지 설명 |
| 셀22 | Code | 이상치 탐지 |
| 셀23 | Code | 히스토그램 – 거래 금액 분포 |
| 셀24 | Code | 박스플롯 – 이상치 처리 전후 비교 |
| 셀25 | Code | 막대그래프 – 국가별 거래 수 |
| 셀26 | Code | 히트맵 – 상관관계 |
| 셀27 | Code | 산점도 – 구매 수량과 가격 |
| 셀28 | Code | 라인차트 – 월별 매출 추이 |
| 셀29 | Code | 필수 EDA 그래프 파일이 정상적으로 저장되었는지 확인 |
| 셀30 | Markdown | 분석 결과 해석 작성 |

### 분석 환경 확인

* 필요한 변수

    - analyzer: DataAnalyzer 객체
    - PROJECT_ROOT: 프로젝트 최상위 경로
    - pd, np, plt, sns: 분석 라이브러리

### 주요 수치형 변수의 기술통계량 계산

pipeline.py에서 작성했던 `summary_statistics()` 메서드를 활용

① 기술통계량 계산
② 기술통계 분석 결과 해석

### 변수 간 상관관계 분석

상관관계 분석에는 피어슨 상관계수(Pearson Correlation)를 사용한다.

상관계수는 -1부터 1까지의 값을 가진다.

$$
-1 \leq r \leq 1
$$

| 상관계수 | 의미 |
| :--- | :--- |
| 1에 가까움 | 강한 양의 상관관계 |
| 0에 가까움 | 선형 상관관계가 약함 |
| -1에 가까움 | 강한 음의 상관관계 |

① 상관관계 행렬 계산
② 주요 변수 쌍의 상관계수 확인

### IQR을 활용한 거래 금액 이상치 탐지

`LineAmount`를 대상으로 탐지.

① 이상치 탐지

여기서 `action="flag"`를 사용하는 이유는 고액 거래도 실제 구매일 수 있기 때문이다.

예를 들어 100개의 상품을 구매한 거래가 있다고 해서 반드시 잘못된 데이터인 것은 아니다.

### 필수 6종 시각화

시각화 구성

| 그래프 종류 | 내용 |
| :--- | :--- |
| 히스토그램 | 거래 금액 |
| 박스플롯 | 이상치 처리 전후 |
| 막대그래프 | 국가별 거래 수 |
| 히트맵 | 상관관계 |
| 산점도 | 수량과 가격 |
| 라인차트 | 월별 매출 |

1. 히스토그램 - 거래 금액 분포

    - 이 그래프에서는 거래 금액이 어느 구간에 가장 많이 분포하는지 확인할 수 있다.

2. 박스플롯 – 이상치 처리 전후 비교

    여기서는 Before와 After를 비교하고 있다.

    - Before: 이상치 탐지 전 데이터
    - After: IQR 기준 이상치를 제외한 데이터

    참고로 showfliers=False는 박스플롯에 개별 이상치 점을 표시하지 않는 설정

3. 막대그래프 – 국가별 거래 수

    이 그래프를 통해 어느 국가에서 거래가 많이 발생하는지 확인할 수 있다.

4. 히트맵 – 상관관계

    색상이 진하게 표시되는 변수 쌍일수록 상관관계의 절댓값이 크다.

5. 산점도 – 구매 수량과 가격

    각 점은 거래 하나를 의미.

6. 라인차트 – 월별 매출 추이

    여기서 `MS`는 `Month Start`의 약자로, 매월 첫날을 기준으로 거래를 묶는다는 의미.

    이 그래프에서는 계절성이나 월별 매출 변동을 파악할 수 있다.

    단, 현재 데이터에는 할인이나 프로모션 정보가 없으므로 매출 변화의 원인을 확정할 수는 없다.

### 시각화 결과 파일 확인

### 분석 결과 해석 작성


## [6단계] RFM 분석 및 고객 세분화

### 목표

이번 단계에서는 고객별 구매 행동을 분석해서 쇼핑몰의 단골 고객과 이탈 위험 고객을 찾아낸다.

1. 고객별 Recency, Frequency, Monetary 계산
2. 각 지표를 4분위 점수로 변환
3. 고객을 4개 이상 세그먼트로 분류
4. 세그먼트별 고객 수와 매출 기여도 분석
5. 고객 세그먼트 막대그래프 작성
6. 분석 결과 저장 및 검증

`pipeline.py`에 이미 작성한 `calculate_rfm()` 메서드를 그대로 사용.

### RFM 분석 기준 이해하기

RFM은 고객의 구매 행동을 세 가지 기준으로 평가하는 분석 기법.

| 지표 | 의미 | 계산 방법 | 좋은 고객의 특징 |
| :--- | :--- | :--- | :--- |
| `Recency` | 최근 구매일 | 기준일 - 마지막 구매일 | 값이 작음 |
| `Frequency` | 구매 빈도 | 고유 주문 번호 개수 | 값이 큼 |
| `Monetary` | 구매 금액 | 총 구매 금액 | 값이 큼 |

### Jupyter Notebook 작성 

| 셀 | 종류 | 내용 |
| :--- | :--- | :--- |
| 셀31 | Markdown | RFM 분석 및 고객 세분화 |
| 셀32 | Code | RFM 분석에 필요한 데이터와 컬럼을 확인 |
| 셀33 | Code | 고객별 FRM 지표와 점수 계산 |
| 셀34 | Code | RFM 점수 분포 확인 |
| 셀35 | Code | 세그먼트별 고객 수 확인 |
| 셀36 | Code | 세그먼트별 통계 계산 |
| 셀37 | Code | 세그먼트별 고객 수 막대그래프 |
| 셀38 | Code | RFM 결과 저장 |
| 셀39 | Code | RFM 분석 최종 검증 |

### FRM 분석용 데이터 확인

### 고객별 RFM 계산

| 컬럼 |설명 |
| :--- | :--- |
| CustomerID | 고객 번호 |
| LastPurchase | 고객의 마지막 구매일 |
| Recency | 마지막 구매 이후 경과 일수 |
| Frequency | 고유 주문 횟수 |
| Monetary | 총 구매 금액 |
| R_Score | Recency 점수 |
| F_Score | Frequency 점수 |
| M_Score | Monetary 점수 |
| RFM_Score | 세 점수를 결합한 문자열 |
| Segment | 고객 세그먼트 |

### FRM 점수 분포 확인

여기서는 각 점수에 고객이 얼마나 분포되어 있는지 확인할 수 있다.

점수는 1~4점으로 구성.

- `R_Score`: 최근 구매 고객일수록 높은 점수
- `F_Score`: 주문 횟수가 많을수록 높은 점수
- `M_Score`: 구매금액이 높을수록 높은 점수

### 고객 세그먼트 분류

RFM 점수를 기반으로 고객을 분류한다.

현재 `pipeline.py`에 구현되어 있는 분류 조건은 다음과 같다.

| 세그먼트 | 분류 조건 | 특징 |
| :--- | :--- | :--- |
| `VIP` | R, F, M 모두 높은 점수 | 최근 구매, 높은 빈도와 금액 |
| `Loyal` | R, F 높은 점수 | 최근 구매, 반복 구매 |
| `New` | R 높고 F 낮은 점수 | 최근 구매, 낮은 구매 빈도 |
| `At Risk` | R 낮고 F 높은 점수 | 과거 구매 빈도가 높지만 최근 구매가 오래됨 |
| `Churned` | R, F 모두 낮은 점수 | 최근 구매가 오래되고 구매 빈도도 낮음 |
| `Potential` | 위 조건에 해당하지 않는 고객 | 나머지 고객 |

여기서 `New`는 실제 가입 시점이나 최초 구매일을 확인한 고객이 아니라, RFM 기준상 최근 구매했고 구매 빈도가 낮은 고객을 의미한다.

`Churned` 역시 실제 이탈이 확인된 고객이 아니라 이탈 위험을 추정한 그룹이다.

### 세그먼트별 구매 특성 분석

* 세그먼트별 특징 비교

| 분석 | 항목 |	확인할 내용 |
| :--- | :--- | :--- |
| `CustomerCount` | 고객이 가장 많은 그룹은 어디인가? |
| `AverageRecency` | 최근 구매가 가장 활발한 그룹은 어디인가? |
| `AverageFrequency` | 반복 구매가 가장 많은 그룹은 어디인가? |
| `AverageMonetary` |	고객 한 명당 구매 금액이 가장 큰 그룹은 어디인가? |
| `RevenueSharePct` |	전체 매출 기여도가 가장 큰 그룹은 어디인가? |

### RFM 고객 세그먼트 시각화

고객 그룹별 인원수를 막대그래프로 표현.

### RFM 결과 저장

```
data/
└── processed/
    ├── rfm_customer_segments.csv
    └── rfm_segment_summary.csv
```

### RFM 분석 최종 검증


## [7단계] README 및 비즈니스 인사이트 작성

### 목표

1. 분석 결과를 정리해 README.md 작성
2. 실제 수치에 근거한 비즈니스 인사이트 3가지 이상 작성
3. 분석 결과 파일 저장
4. 프로젝트 실행 방법 및 데이터 출처 정리
5. GitHub에서 읽기 쉬운 문서 구성

### Jupyter Notebook 작성 

| 셀 | 종류 | 내용 |
| :--- | :--- | :--- |
| 셀40 | Markdown | RFM 분석 결과 및 비즈니스 인사이트 |
| 셀41 | Code | 비즈니스 인사이트 작성에 필요한 핵심 수치 계산 |
| 셀42 | Code | 최종 분석 결과를 CSV 파일로 저장 |

### 분석 결과를 Notebook에 정리

### 최종 분석 결과 파일 저장

```
data/
└── processed/
    ├── online_retail_processed.csv
    ├── rfm_customer_segments.csv
    ├── rfm_segment_summary.csv
    └── monthly_sales.csv
```

### README.md 작성


## [8단계] 최종 검증 및 GitHub 제출

### Jupyter Notebook 작성 

| 셀 | 종류 | 내용 |
| :--- | :--- | :--- |
| 셀43 | Markdown | 프로젝트의 최종 분석 결과와 파일 생성 상태를 검증 |

### 최종 분석 결과 검증

| 검증 항목 | 결과 |
| :--- | :--- |
| 정상 판매 거래 | 1,041,670건 |
| RFM 고객 수 |	5,878명 |
| RFM 세그먼트 | 5개 |
| 가상 이미지 |	4,916개 |
| 그래프 파일 |	7개 |
| 분석 결과 CSV | 4개 |


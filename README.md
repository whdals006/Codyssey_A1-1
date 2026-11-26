# 쇼핑몰 고객 구매 패턴 분석 및 단골 고객 세분화

## 1. 프로젝트 소개

본 프로젝트는 Kaggle의 Online Retail II 데이터셋을 활용하여
온라인 쇼핑몰의 거래 데이터를 분석하고 고객의 구매 패턴을 파악하는 프로젝트이다.

NumPy와 Pandas를 활용하여 데이터 전처리, 피처 엔지니어링,
이상치 탐지, 통계 분석 및 데이터 시각화를 수행하였다.

또한 RFM(Recency, Frequency, Monetary) 분석을 적용하여
고객을 세분화하고 각 고객 그룹에 적합한 비즈니스 전략을 제안하였다.

### 주요 목표

- NumPy 벡터 연산을 활용한 이미지 배열 처리
- Pandas를 활용한 데이터 탐색 및 전처리
- 그룹별 통계를 활용한 결측치 대치
- IQR 기반 이상치 탐지
- 텍스트 및 가상 이미지 피처 엔지니어링
- 기술통계 및 상관관계 분석
- 6종 데이터 시각화
- RFM 기반 고객 세분화
- 데이터 기반 비즈니스 인사이트 도출

## 2. 개발 환경

| 항목 | 내용 |
|---|---|
| OS | Windows 10 / WSL Ubuntu |
| Python | 3.12.3 |
| NumPy | 2.5.4 |
| Pandas | 3.1.1 |
| Matplotlib | 3.11.2 |
| Seaborn |0.13.2 |
| JupyterLab | 4.6.6 |

## 3. 데이터셋

### 데이터 출처

- Kaggle: Online Retail II
- URL: https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci
- 원본 출처: UCI Machine Learning Repository
- DOI: https://doi.org/10.24432/C5CG6D
- 라이선스: CC BY 4.0

### 데이터 기본 정보

| 항목 | 내용 |
|---|---:|
| 전체 거래 데이터 | 1,067,371건 |
| 컬럼 수 | 8개 |
| 데이터 기간 | 2009-12-01 ~ 2011-12-09 |
| 고유 상품 수(가상 이미지 생성 기준) | 4,916개 |

### 컬럼 설명

| 컬럼 | 설명 | 데이터 유형 |
|---|---|---|
| Invoice | 거래 번호 | 범주형 |
| StockCode | 상품 코드 | 범주형 |
| Description | 상품명 | 텍스트 |
| Quantity | 구매 수량 | 수치형 |
| InvoiceDate | 거래 날짜 | 날짜형 |
| Price | 상품 단가 | 수치형 |
| CustomerID | 고객 번호 | 식별자 |
| Country | 국가 | 범주형 |

### 전처리 결과

- 원본 CustomerID 결측치: 243,007건(22.77%)
- Description 결측치: 4,382건
- Description: StockCode별 최빈값으로 대치
- Price: StockCode별 중앙값으로 대치
- CustomerID: 임의 대치하지 않고 유지
- 취소 거래, 음수 수량 및 비정상 거래 제외
- 정상 판매 거래: 1,041,670건

고객 ID가 없는 거래는 상품 분석에는 활용하지만,
고객별 RFM 분석에서는 제외하였다.

## 4. 프로젝트 구조

```text
A1-1/
│
├── data/
│   ├── raw/
│   │   └── online_retail_II.csv
│   │
│   └── processed/
│       ├── online_retail_processed.csv
│       ├── rfm_customer_segments.csv
│       ├── rfm_segment_summary.csv
│       └── monthly_sales.csv
│
├── notebooks/
│   └── analysis_report.ipynb
│
├── reports/
│   └── figures/
│       ├── line_amount_histogram.png
│       ├── outlier_boxplot_before_after.png
│       ├── country_transaction_bar.png
│       ├── correlation_heatmap.png
│       ├── quantity_price_scatter.png
│       ├── monthly_sales_trend.png
│       └── rfm_segment_counts.png
│
├── src/
│   ├── __init__.py
│   └── pipeline.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## 5. 분석 파이프라인

데이터 분석 로직을 DataAnalyzer 클래스로 모듈화하였다.

| 메서드 | 역할 |
|---|---|
| load_data() | CSV 데이터 로드 및 자료형 정리 |
| get_missing_summary() | 결측치 현황 확인 |
| handle_missing_values() | 결측치 처리 |
| detect_outliers() | IQR 기반 이상치 탐지 |
| add_text_features() | 상품명 텍스트 피처 생성 |
| add_synthetic_image_features() | 가상 이미지 피처 생성 |
| create_features() | 거래금액 및 멀티모달 피처 생성 |
| summary_statistics() | 기술통계량 계산 |
| calculate_rfm() | 고객별 RFM 계산 및 세분화 |
| save_processed_data() | 전처리 데이터 저장 |

객체 지향 구조를 활용하여 데이터 처리 로직을 재사용할 수 있도록 설계하였다.

## 6. 멀티모달 피처 엔지니어링

### 6-1. 거래 금액

구매 수량과 상품 단가를 곱하여 거래별 총 금액을 계산하였다.

LineAmount = Quantity × Price

### 6-2. 텍스트 피처

상품명 Description에서 다음 변수를 생성하였다.

- WordCount: 상품명의 단어 수
- TextLength: 상품명의 문자열 길이

### 6-3. 가상 이미지 피처

원본 데이터에는 실제 상품 이미지가 포함되어 있지 않다.

따라서 NumPy를 사용하여 재현 가능한 가상 이미지 배열을 생성하였다.

| 항목 | 내용 |
|---|---|
| 이미지 크기 | 16 × 16 |
| 자료형 | uint8 |
| 픽셀 범위 | 0~255 |
| 평균 피처 | ImageMean |
| 표준편차 피처 | ImageStd |

NumPy의 벡터 연산을 활용하여 반복문 없이 이미지별 평균과 표준편차를 계산하였다.

가상 이미지 피처는 배열 처리와 피처 엔지니어링을 학습하기 위한 용도이다.

실제 상품의 시각적 특성을 나타내지 않으므로 상품 분석, 상관관계 분석 및 비즈니스 인사이트 도출에는 사용하지 않았다.

## 7. 탐색적 데이터 분석(EDA)

### 7-1. 기술통계 분석

정상 판매 데이터를 대상으로 주요 수치형 변수의 기술통계량을 계산하였다.

| 변수 | 평균 | 중앙값 |
|---|---:|---:|
| LineAmount | £20.13 | £9.96 |

거래금액의 평균이 중앙값보다 높게 나타났다.

이는 일부 상대적으로 큰 거래금액이 평균에 영향을 주고 있음을 시사한다.

따라서 거래금액을 분석할 때 평균뿐 아니라 중앙값과 사분위수도 함께 고려할 필요가 있다.

### 7-2. 상관관계 분석

주요 변수 간 피어슨 상관계수를 계산하였다.

- Quantity와 Price: -0.0038

두 변수 사이에는 매우 약한 음의 상관관계가 나타났다.

현재 데이터에서는 구매 수량과 상품 단가 사이에 뚜렷한 선형 관계가 관찰되지 않았다.

상관관계는 인과관계를 의미하지 않는다는 점에 주의하였다.

### 7-3. IQR 이상치 탐지

거래 금액(LineAmount)을 대상으로 IQR 이상치 탐지를 수행하였다.

| 항목 | 결과 |
|---|---:|
| 이상치 탐지 건수 | 85,726건 |
| 이상치 비율 | 8.23% |
| 탐지 방식 | IQR |
| 임계값 | 1.5 |

이상치가 반드시 잘못된 데이터는 아니므로 실제 분석 데이터에서는 삭제하지 않고 별도로 표시하였다.

![이상치 처리 전후 비교](reports/figures/outlier_boxplot_before_after.png)

### 7-4. 데이터 시각화

#### 거래 금액 분포

![거래 금액 히스토그램](reports/figures/line_amount_histogram.png)

거래금액의 분포를 확인하기 위해 히스토그램을 작성하였다.

가독성을 위해 시각화에서는 상위 1%의 극단적인 거래금액을 제외하였다.
원본 분석 데이터는 변경하지 않았다.

#### 국가별 거래 수

![국가별 거래 수](reports/figures/country_transaction_bar.png)

상위 10개 국가의 거래 건수를 비교하였다.

#### 변수 간 상관관계

![상관관계 히트맵](reports/figures/correlation_heatmap.png)

주요 수치형 변수 사이의 선형 관계를 확인하였다.

#### 구매 수량과 상품 가격

![구매 수량과 가격의 관계](reports/figures/quantity_price_scatter.png)

구매 수량과 단가의 관계를 산점도로 표현하였다.

#### 월별 매출 추이

![월별 매출 추이](reports/figures/monthly_sales_trend.png)

월별 매출의 변화를 확인하였다.

2010년과 2011년 모두 11월에 매출이 크게 상승하는 패턴이 관찰되었다.

단, 2011년 12월 데이터는 12월 9일까지이므로 완전한 월별 매출과 직접 비교하기 어렵다.

## 8. RFM 고객 세분화

RFM 분석 기준일은 2011년 12월 9일이며,
총 5,878명의 고객을 분석하였다.

### RFM 지표

| 지표 | 설명 |
|---|---|
| Recency | 마지막 구매 이후 경과 일수 |
| Frequency | 고객별 고유 주문 횟수 |
| Monetary | 고객별 총 구매 금액 |

각 지표는 4분위 기준으로 1~4점으로 점수화하였다.

Recency는 값이 작을수록 높은 점수를 부여하고,
Frequency와 Monetary는 값이 클수록 높은 점수를 부여하였다.

### 세그먼트별 분석 결과

| 세그먼트 | 고객 수 | 고객 비율 | 평균 Recency | 평균 Frequency | 평균 Monetary | 매출 기여도 |
|---|---:|---:|---:|---:|---:|---:|
| VIP | 1,807 | 30.74% | 28.6일 | 14.14회 | £7,439.96 | 75.77% |
| Loyal | 244 | 4.15% | 33.0일 | 4.10회 | £625.37 | 0.86% |
| New | 888 | 15.11% | 39.9일 | 1.78회 | £863.19 | 4.32% |
| At Risk | 888 | 15.11% | 275.0일 | 6.53회 | £2,524.28 | 12.63% |
| Churned | 2,051 | 34.89% | 410.2일 | 1.49회 | £555.23 | 6.42% |

![RFM 고객 세그먼트](reports/figures/rfm_segment_counts.png)

### 세그먼트별 특징

- VIP: 최근 구매했고 구매 빈도와 금액이 높은 고객
- Loyal: 최근 구매하고 반복 구매하는 고객
- New: 최근 구매했지만 구매 빈도가 상대적으로 낮은 고객
- At Risk: 구매 빈도는 높지만 최근 구매가 오래된 고객
- Churned: 마지막 구매가 오래되었고 구매 빈도도 낮은 고객

New는 실제 최초 구매 여부를 확인한 고객이 아니라 RFM 점수에 따른 분류이다.

Churned 역시 실제 이탈이 확인된 고객이 아니라 이탈 위험이 높은 고객을 의미한다.

## 9. 비즈니스 인사이트

### 인사이트 1. VIP 고객 유지 전략

**(근거)**

VIP 고객은 1,807명으로 전체 고객의 30.74%를 차지하지만,
전체 매출의 75.77%를 차지한다.

VIP 고객의 평균 구매 빈도는 14.14회이며,
평균 구매 금액은 £7,439.96이다.

**(실행)**

VIP 고객 대상 → 전용 멤버십, 신상품 우선 구매,
개인별 구매 패턴에 맞춘 혜택 제공 → 핵심 고객 유지 및
주요 매출 기여 고객의 이탈 방지.

**(검증)**

멤버십 제공 전후의 재구매율과 고객별 구매 금액을 비교하고,
혜택 비용과 추가 매출을 함께 분석하여 실제 수익성을 검증해야 한다.

### 인사이트 2. 이탈 위험 고객 재활성화 전략

**(근거)**

At Risk 고객은 888명, Churned 고객은 2,051명이다.

두 그룹을 합하면 2,939명으로 전체 고객의 50.00%를 차지한다.

이들의 매출 기여도는 합계 19.05%이다.

At Risk 고객의 평균 Recency는 275.0일이며,
Churned 고객의 평균 Recency는 410.2일이다.

**(실행)**

At Risk 고객 대상 → 재구매 알림과 맞춤형 할인 쿠폰 제공.

Churned 고객 대상 → 재방문 캠페인과 저비용 재활성화 혜택 제공.

이를 통해 구매가 감소한 고객의 재구매를 유도하고
잠재적인 매출 손실을 줄인다.

**(검증)**

마케팅 발송 및 열람 기록, 쿠폰 사용 내역, 고객 이탈 사유 설문을
추가로 확보하고 캠페인 전후 재구매율과 수익성을 비교해야 한다.

### 인사이트 3. 신규 고객 재구매 유도 전략

**(근거)**

New 고객은 888명으로 전체 고객의 15.11%를 차지한다.

평균 구매 빈도는 1.78회이며,
평균 구매 금액은 £863.19이다.

전체 매출에서 차지하는 비율은 4.32%이다.

**(실행)**

New 고객 대상 → 첫 구매 이후 관련 상품 추천,
후속 구매 할인 쿠폰 및 맞춤형 상품 안내 제공 →
두 번째 구매로의 전환과 반복 구매 유도.

**(검증)**

고객별 최초 구매일과 유입 채널, 추천 상품 노출 및 쿠폰 사용 데이터를
추가로 확보하여 실제 재구매 전환율을 검증해야 한다.

## 10. 실행 방법

### 1. GitHub 저장소 복제

```bash
git clone https://github.com/<username>/<repository>.git
cd <repository>
```

### 2. 가상환경 생성

```bash
python3 -m venv .venv
```

### 3. 가상환경 활성화

```bash
source .venv/bin/activate
```

### 4. 라이브러리 설치

```bash
pip install -r requirements.txt
```

### 5. 데이터셋 다운로드

Kaggle에서 Online Retail II 데이터셋을 다운로드한다.

다운로드한 파일을 다음 위치에 저장한다.

```text
data/raw/online_retail_II.csv
```

원본 데이터는 용량 및 관리상의 이유로 GitHub에 업로드하지 않는다.

### 6. JupyterLab 실행

```bash
jupyter lab
```

또는 VS Code에서 다음 파일을 열어 실행한다.

```text
notebooks/analysis_report.ipynb
```

Notebook의 셀을 위에서부터 순서대로 실행한다.

## 11. 분석 결과 파일

분석이 완료되면 다음 결과 파일들이 생성된다.

### 전처리 데이터

- online_retail_processed.csv

### RFM 분석 결과

- rfm_customer_segments.csv
- rfm_segment_summary.csv

### 매출 분석 결과

- monthly_sales.csv

### 시각화 결과

- line_amount_histogram.png
- outlier_boxplot_before_after.png
- country_transaction_bar.png
- correlation_heatmap.png
- quantity_price_scatter.png
- monthly_sales_trend.png
- rfm_segment_counts.png

## 12. 분석의 한계

- 거래 데이터만으로 고객의 실제 이탈 원인을 파악할 수 없다.
- 마케팅 및 할인 캠페인 정보가 없어 프로모션 효과를 직접 측정할 수 없다.
- 가상 이미지 배열은 실제 상품 이미지를 반영하지 않는다.
- RFM 세그먼트는 설정한 분위수와 분류 기준에 영향을 받는다.
- Monetary는 거래금액의 합계이므로 배송 관련 별도 상품 코드 등의 거래도 포함될 수 있다.
- 거래 데이터만으로 고객의 장기적인 생애 가치(LTV)를 정확하게 계산하기 어렵다.
- 2011년 12월 데이터는 12월 9일까지이므로 월별 추세 비교에 주의해야 한다.

## 13. 라이선스 및 데이터 출처

본 프로젝트는 UCI Machine Learning Repository의
Online Retail II 데이터셋을 사용한다.

- Dataset: https://archive.ics.uci.edu/dataset/502/online+retail+ii
- DOI: https://doi.org/10.24432/C5CG6D
- License: CC BY 4.0

데이터 출처 및 라이선스 조건을 준수한다.

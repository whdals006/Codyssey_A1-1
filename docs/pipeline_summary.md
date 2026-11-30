# pipeline.py

## 클래스 정의 및 초기화

### `__init__()` 

- DataAnalyzer 객체를 초기화

## 데이터 전처리

### `_normalize_columns()`

- data set 마다 다를 수 있는 column 이름을 통일시킨다.

### `_convert_column_types()`

- column의 data type을 분석하기 적합한 형태로 변환한다.

    | column명 | data type | 기타 작업 |
    | :--- | :--- | :--- |
    | `Invoice` | string | 좌우공백 제거 |
    | `StockCode` | string | 좌우공백 제거 |
    | `Description` | string | 좌우공백 제거 |
    | `Country` |string | 좌우공백 제거 |
    | `Quantity` | (데이터에 따라) <br> float64 or <br> int64 | 변환할 수 없는 값은 결측치(Nan)로 변환 <br> float type 이면 그대로 유지 |
    | `Price` | (데이터에 따라) <br> float64 or <br> int64| 변환할 수 없는 값은 결측치(Nan)로 변환 |
    | `CustomerID` | int64 | 반올림 후, 결측치를 허용하는 정수형으로 변환 |
    | `InvoiceDate` | datetime64 | 변환할 수 없는 값은 결측치(Nan)로 변환 |

    ※ `CustomerID`를 **int64**로 고정하는 이유는 ID는 계산하는 값이 아니라 식별자 역할이기 때문이다.

### `_require_data()`

- 데이터가 정상적으로 load 되었는지 확인.

- load가 안되어있으면 오류 생성.

### `load_data`

- csv 데이터를 load하고,

- `_normalize_columns()` 함수와 `_convert_column_types()` 함수를 실행하고,

- `self.df` 에 저장하고, 

- `copy()` 메서드로 `self.df`의 복사본을 반환.

## 결측치 확인

### `get_missing_summary()`

- column 마다 결측치의 개수와 비율을 확인

### `_first_mode()`

- Series 에서 가장 자주 나타나는 값(최빈값) 중에서 첫번째 인덱스의 값을 반환한다.

    - Pandas 에서 **Series** : 1차원 배열 구조
    - Pandas 에서 **DataFrame** : 2차원 배열 구조

- 최빈값이 없으면 Nan을 반환

### `handle_missing_values()`

- 결측치(Nan) 처리

- 결측치 대치(inputation) 전략

    | strategy | 의미 |
    | :--- | :--- |
    | `group_mean` | 그룹별 평균(비수치형은 최빈값)으로 먼저 채우고, <br> 남은 결측치는 전체 평균(또는 최빈값)으로 대치 |
    | `group_median` | 그룹별 중앙값(비수치형은 최빈값)으로 먼저 채우고, <br> 남은 결측치는 전체 중앙값(또는 최빈값)으로 대치 |
    | `mean` | column 전체 평균(비수치형은 최빈값)으로 결측치 대치 |
    | `median` | column 전체 중앙값(비수치형은 최빈값)으로 결측치 대치 |
    | `mode` | 최빈값(`_first_mode`)으로 결측치 대치 |
    | `drop_rows` | 대치하지 않고 지정 컬럼에 결측치가 있는 행 삭제 |

- CustomerID 는 고유 식별자이므로 임의 대치하지 않는다.

- 코드 요약

    ```text
    handle_missing_values()
    │
    ├─ 1. 데이터 준비
    │  └─ self._require_data()로 데이터가 있는지 확인하고 df에 담음
    │
    ├─ 2. 전략 검사
    │  ├─ 사용할 수 있는 전략 목록 만들기
    │  └─ 입력한 strategy가 목록에 없으면 에러 발생
    │
    ├─ 3. 처리할 컬럼 정하기
    │  ├─ columns가 None이면
    │  │  └─ 기본으로 Description, Price 중 실제 존재하는 컬럼만 선택
    │  ├─ CustomerID가 포함되어 있으면
    │  │  └─ 고객 식별값이라 임의 대치하지 않고 에러 발생
    │  └─ 존재하지 않는 컬럼이 있으면
    │     └─ KeyError 발생
    │
    ├─ 4. 행 삭제 전략이면 바로 처리
    │  └─ strategy == "drop_rows"
    │     ├─ 지정 컬럼에 결측치가 있는 행 삭제
    │     └─ 결과 반환 후 함수 종료
    │
    ├─ 5. 그룹 전략 사용 가능 여부 확인
    │  └─ group_mean, group_median인데 group_col이 없으면 에러 발생
    │
    ├─ 6. 컬럼별 반복 처리
    │  └─ for column in columns
    │     │
    │     ├─ 6-1. 현재 컬럼 꺼내기
    │     │  └─ series = self.df[column]
    │     │
    │     ├─ 6-2. 결측치가 없으면
    │     │  └─ 다음 컬럼으로 넘어감
    │     │
    │     ├─ 6-3. 컬럼 타입 확인
    │     │  └─ 숫자형인지 아닌지 확인
    │     │
    │     ├─ 6-4. 전체 대표값 정하기
    │     │  ├─ 문자형이거나 mode 전략이면
    │     │  │  └─ 전체 최빈값 사용
    │     │  ├─ 평균 전략이면
    │     │  │  └─ 전체 평균 사용
    │     │  └─ 그 외에는
    │     │     └─ 전체 중앙값 사용
    │     │
    │     ├─ 6-5. 그룹 전략이면
    │     │  ├─ group_col 기준으로 그룹화
    │     │  ├─ 그룹별 최빈값/평균/중앙값 계산
    │     │  ├─ 먼저 그룹별 값으로 결측치 채움
    │     │  └─ 그래도 남은 결측치는 전체 대표값으로 채움
    │     │
    │     └─ 6-6. 그룹 전략이 아니면
    │        └─ 전체 대표값으로 결측치 채움
    │
    └─ 7. 최종 결과 반환
    └─ 결측치 처리된 self.df.copy() 반환
    ```

## 이상치 탐지

### `detect_outliers()`

- action은 이상치를 발견한 뒤 어떻게 처리할지 정한는 옵션이다.

    | action | 의미 | 특징 |
    | :--- | :--- | :--- |
    | `flag` | 이상치를 삭제하거나 바꾸지 않고, "이 값은 이상치입니다" 라고표시만 하는 방식 | 원본 데이터를 보존할 수 있어서 분석 전 확인용으로 사용 |
    | `clip` | 이상치 값을 허용 범위의 끝값으로 눌러 맞추는 방식 <br> 너무 큰 값은 상한값으로, 너무 작은 값은 하한값으로 변경 | 데이터 행 개수는 유지되지만, 원래 값은 일부 수정된다 |
    | `remove` | 이상치가 있는 row를 데이터에서 삭제하는 방식 | 데이터 개수가 줄어들고 중요한 거래가 삭제될 수 있다 |

- 결측치를 제외한 값에서, 아래 값들을 계산한다.

    - `q1` = valid_values.quantile(0.25)
    - `q3` = valid_values.quantile(0.75)
    - `iqr` = q3 - q1
    - `lower_bound` = q1 - threshold * iqr
    - `upper_bound` = q3 + threshold * iqr

- action에 따라,

    - 새로운 boolean column을 붙이거나(`flag`)
    - 경계값 안으로 값을 수정하거나 (`clip`)
    - 해당 row를 제거하거나 (`remove`)

## Feature Engineering

### `add_text_features()`

- `Description` column의 데이터를 사용해서 새로운 feature를 생성한다.
- new column
    - `WordCount`: 상품명의 단어 수
    - `TextLength`: 상품명의 문자열 길이

### `add_synthetic_image_features()`

- Numpy를 사용하여 재현가능한 가상 이미지 배열 생성
    - 상품 개수만큼 랜덤한 2차원의 흑백 이미지가 생성된다.

- 픽셀 값에 따른 색깔
    - 0     → 검정
    - 255   → 흰색
    - 중간값 → 회색

- 이미지 배열의 마지막 두 축으로 평균과 표준편차 계산

- new column
    - `ImageMean`: 이미지 픽셀 값의 평균 (이미지의 밝기)
    - `ImageStd`: 이미지 픽셀 값의 표준편차 (이미지의 대비)

### `create_features()`

- 새로운 feature를 한 번에 생성.
    - `LineAmout`: Quantity * Price
    - `WordCount`: Description 의 단어 수
    - `TexLength`: Description 의 문자열 길이
    - `ImageMean`: 가상 이미지 평균
    - `ImageStd`: 가상 이미지 표준편차

## 기술통계량(Descriptive Statistics) 분석

**기술통계량**: 수집한 데이터 전체를 한눈에 파악할 수 있도록 요약·설명해 주는 대표 수치들

### `summary_statistics()`

- Numberic Column의 주요 기술통계량을 계산한다. 

- (가상 이미지와 CustomerID는 제외)

- `Count`, `Mean`, `Median`, `Std`, `Q1`, `Q3` 를 한눈에 보는 DataFrame.

### `_quantile_scores()`

- 값을 분위수 기준으로 점수화한다.

- Recency, Frequency, Monetary 값을 1~5점 같은 점수로 변환.

- Recency는 낮을수록 높은 점수
    - (Recency는 구매일로부터 몇일 지났는지를 수치화하기 때문)
    - 파라미터: higher_is_better=False

- Frequency, Monetary는 높을수록 높은 점수
    - 파라미터: higher_is_better=True

### `calculate_rfm()`

- ① 유효한 주문 데이터만 남긴 뒤,

- ② 고객(`CustomerID`)별로 RFM을 집계하고,
    - **Recency**: (기준일 - 마지막 구매일)
    - **Frequency**: `Invoice` 개수
    - **Monetary**: `Lineamount` 합계

- ③ `_quantile_scores()` 함수로 분위수 점수로 바꾼 다음,
    - **R_Score**: Recency가 작을수록 높은 점수
    - **F_Score**: Frequency가 높을수록 높은 점수
    - **M_Score**: Monetary가 높을수록 높은 점수

- ④ Segment 분류 기준선
    - `high_cutoff` = int(np.ceil(4 * 0.75)) → 4 (상위권 기준: >= 4)
    - `low_cutoff` = max(1, int(np.floor(4 * 0.5))) → 2 (하위권 기준: <= 2)

- ⑤ Segment(VIP, Loyal, ...)로 분류

    | segment | 기준 |
    | :--- | :--- |
    | `VIP` | R_Score >= high_cutoff <br> F_Score >= high_cutoff <br> M_Score >= high_cutoff |
    | `Loyal` | R_Score >= high_cutoff <br> F_Score >= high_cutoff |
    | `New` | R_Score >= high_cutoff <br> F_Score <= low_cutoff |
    | `At Risk` | R_Score <= low_cutoff <br> F_Score >= high_cutoff |
    | `Churned` | R_Score <= low_cutoff <br> F_Score <= low_cutoff |
    | `Potential` | 위 5개 조건 어디에도 해당하지 않는 고객 |

### `save_processed_data()`

- 전처리된 데이터를 CSV 파일로 저장한다.


"""
pipeline.py

Online Retail II 데이터 분석 파이프라인

DataAnalyzer 클래스가 데이터 로드, 결측치 처리, 이상치 탐지,
피처 엔지니어링, 통계 분석, RFM 분석을 담당한다.

가상 이미지 데이터는 NumPy로 생성하며,
실제 상품 특성이나 비즈니스 분석에는 사용하지 않는다.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype


class DataAnalyzer:
    """
    이커머스 거래 데이터 분석을 수행하는 클래스.

    Attributes:
        data_path (Path): 원본 CSV 데이터 경로
        random_state (int): 가상 이미지 생성에 사용하는 난수 시드
        df (pd.DataFrame | None): 분석 대상 데이터
        rfm (pd.DataFrame | None): 고객별 RFM 분석 결과
        synthetic_image_arrays (np.ndarray | None):
            상품 코드별로 생성한 가상 이미지 배열
        synthetic_image_product_codes (pd.Index | None):
            가상 이미지와 연결된 상품 코드
        outlier_bounds (dict): 컬럼별 IQR 이상치 경계값
    """

    def __init__(self, data_path, random_state=42):
        """
        DataAnalyzer 객체를 초기화한다.

        Args:
            data_path (str | Path): 원본 CSV 파일 경로
            random_state (int): 가상 이미지 생성용 난수 시드
        """
        self.data_path = Path(data_path)
        self.random_state = random_state

        self.df = None
        self.rfm = None

        self.synthetic_image_arrays = None
        self.synthetic_image_product_codes = None

        self.outlier_bounds = {}

    @staticmethod
    def _normalize_columns(data):
        """
        데이터셋마다 다를 수 있는 컬럼명을 통일한다.

        예:
            InvoiceNo -> Invoice
            UnitPrice -> Price
            Customer ID -> CustomerID

        Args:
            data (pd.DataFrame): 원본 데이터

        Returns:
            pd.DataFrame: 컬럼명이 통일된 데이터
        """
        aliases = {
            "invoice": "Invoice",
            "invoiceno": "Invoice",
            "stockcode": "StockCode",
            "description": "Description",
            "quantity": "Quantity",
            "invoicedate": "InvoiceDate",
            "price": "Price",
            "unitprice": "Price",
            "customerid": "CustomerID",
            "country": "Country",
        }

        rename_map = {}

        for column in data.columns:
            normalized = (
                str(column)
                .strip()
                .replace(" ", "")
                .replace("_", "")
                .lower()
            )

            if normalized in aliases:
                rename_map[column] = aliases[normalized]

        normalized_data = data.rename(columns=rename_map).copy()

        if normalized_data.columns.duplicated().any():
            duplicated = normalized_data.columns[
                normalized_data.columns.duplicated()
            ].tolist()

            raise ValueError(
                f"컬럼명 정규화 후 중복 컬럼이 발견되었습니다: {duplicated}"
            )

        return normalized_data

    def _convert_column_types(self):
        """
        주요 컬럼의 데이터 타입을 분석하기 적합한 형태로 변환한다.

        숫자 형태의 고객 ID는 nullable 정수형(Int64)으로 변환한다.
        """
        required = self._require_data()

        if "Invoice" in required.columns:
            required["Invoice"] = (
                required["Invoice"].astype("string").str.strip()
            )

        if "StockCode" in required.columns:
            required["StockCode"] = (
                required["StockCode"].astype("string").str.strip()
            )

        if "Description" in required.columns:
            required["Description"] = (
                required["Description"].astype("string")
            )

        if "Country" in required.columns:
            required["Country"] = (
                required["Country"].astype("string")
            )

        if "Quantity" in required.columns:
            required["Quantity"] = pd.to_numeric(
                required["Quantity"], errors="coerce"
            )

        if "Price" in required.columns:
            required["Price"] = pd.to_numeric(
                required["Price"], errors="coerce"
            )

        if "CustomerID" in required.columns:
            customer_ids = pd.to_numeric(
                required["CustomerID"], errors="coerce"
            )

            required["CustomerID"] = (
                customer_ids.round().astype("Int64")
            )

        if "InvoiceDate" in required.columns:
            required["InvoiceDate"] = pd.to_datetime(
                required["InvoiceDate"], errors="coerce"
            )

    def _require_data(self):
        """
        데이터가 정상적으로 로드되었는지 확인한다.

        Returns:
            pd.DataFrame: 현재 분석 데이터

        Raises:
            RuntimeError: 데이터가 로드되지 않은 경우
        """
        if self.df is None:
            raise RuntimeError(
                "데이터가 없습니다. 먼저 load_data()를 실행하세요."
            )

        return self.df

    def load_data(self, encoding="utf-8"):
        """
        CSV 파일을 로드하고 컬럼명과 데이터 타입을 정리한다.

        UTF-8 디코딩에 실패하면 CP1252 인코딩으로 재시도한다.

        Args:
            encoding (str): CSV 파일 인코딩

        Returns:
            pd.DataFrame: 로드된 데이터 복사본

        Raises:
            FileNotFoundError: 데이터 파일이 존재하지 않는 경우
        """
        if not self.data_path.is_file():
            raise FileNotFoundError(
                f"데이터 파일을 찾을 수 없습니다: {self.data_path}"
            )

        try:
            raw_data = pd.read_csv(
                self.data_path,
                encoding=encoding,
                low_memory=False
            )

        except UnicodeDecodeError:
            raw_data = pd.read_csv(
                self.data_path,
                encoding="cp1252",
                low_memory=False
            )

        self.df = self._normalize_columns(raw_data)

        self._convert_column_types()

        return self.df.copy()

    def get_missing_summary(self):
        """
        컬럼별 결측치 개수와 비율을 확인한다.

        Returns:
            pd.DataFrame: 결측치 개수와 비율
        """
        df = self._require_data()

        missing_count = df.isnull().sum()

        summary = pd.DataFrame({
            "MissingCount": missing_count,
            "MissingRatio(%)": (
                missing_count / len(df) * 100
            )
        })

        return (
            summary[summary["MissingCount"] > 0]
            .sort_values("MissingCount", ascending=False)
        )

    @staticmethod
    def _first_mode(series):
        """
        시리즈에서 최빈값 중 첫 번째 값을 반환한다.

        최빈값이 없다면 NaN을 반환한다.
        """
        modes = series.mode(dropna=True)

        if modes.empty:
            return np.nan

        return modes.iloc[0]

    def handle_missing_values(
        self,
        strategy="group_median",
        group_col="StockCode",
        columns=None
    ):
        """
        결측치를 처리한다.

        그룹별 평균, 중앙값, 최빈값을 활용할 수 있다.
        그룹 통계로 채울 수 없는 값은 전체 데이터 통계로 대치한다.

        고객 ID는 실제 고객을 식별하는 값이므로 임의로 대치하지 않는다.

        Args:
            strategy (str):
                group_mean, group_median, mean, median,
                mode, drop_rows 중 하나
            group_col (str): 그룹 기준 컬럼
            columns (list | None): 처리할 컬럼 목록

        Returns:
            pd.DataFrame: 결측치 처리 후 데이터 복사본
        """
        df = self._require_data()

        valid_strategies = {
            "group_mean",
            "group_median",
            "mean",
            "median",
            "mode",
            "drop_rows",
        }

        if strategy not in valid_strategies:
            raise ValueError(
                f"지원하지 않는 결측치 처리 전략입니다: {strategy}"
            )

        if columns is None:
            columns = [
                column
                for column in ("Description", "Price")
                if column in df.columns
            ]

        if "CustomerID" in columns:
            raise ValueError(
                "CustomerID는 임의로 대치하지 않습니다. "
                "고객 식별이 불가능한 거래는 RFM 분석에서 제외합니다."
            )

        missing_columns = [
            column for column in columns if column not in df.columns
        ]

        if missing_columns:
            raise KeyError(
                f"존재하지 않는 컬럼입니다: {missing_columns}"
            )

        if strategy == "drop_rows":
            self.df = df.dropna(subset=columns).copy()
            return self.df.copy()

        if strategy.startswith("group_") and group_col not in df.columns:
            raise KeyError(
                f"그룹 기준 컬럼이 존재하지 않습니다: {group_col}"
            )

        for column in columns:
            series = self.df[column]

            if not series.isnull().any():
                continue

            is_numeric = is_numeric_dtype(series)

            # 컬럼의 데이터 유형에 따라 사용할 통계량을 결정한다.
            if strategy == "mode" or not is_numeric:
                global_value = self._first_mode(series)
                group_stat = "mode"

            else:
                if strategy.endswith("mean"):
                    global_value = series.mean()
                    group_stat = "mean"
                else:
                    global_value = series.median()
                    group_stat = "median"

            if strategy.startswith("group_"):
                grouped = self.df.groupby(
                    group_col,
                    dropna=False
                )[column]

                if group_stat == "mode":
                    group_values = grouped.transform(
                        self._first_mode
                    )
                else:
                    group_values = grouped.transform(group_stat)

                # 먼저 그룹별 통계로 대치하고,
                # 남은 결측치는 전체 통계로 대치한다.
                self.df[column] = (
                    series
                    .fillna(group_values)
                    .fillna(global_value)
                )

            else:
                self.df[column] = series.fillna(global_value)

        return self.df.copy()

    def detect_outliers(
        self,
        column,
        threshold=1.5,
        action="flag"
    ):
        """
        IQR 방식을 사용하여 이상치를 탐지한다.

        Q1 = 1사분위수
        Q3 = 3사분위수
        IQR = Q3 - Q1

        하한 = Q1 - threshold * IQR
        상한 = Q3 + threshold * IQR

        Args:
            column (str): 이상치를 탐지할 수치형 컬럼
            threshold (float): IQR 배수. 기본값 1.5
            action (str):
                flag: 이상치 여부 컬럼 추가
                clip: 이상치 값을 IQR 경계로 조정
                remove: 이상치 행 제거

        Returns:
            pd.DataFrame: 처리 전에 탐지된 이상치 행
        """
        df = self._require_data()

        if column not in df.columns:
            raise KeyError(f"컬럼이 존재하지 않습니다: {column}")

        if threshold <= 0:
            raise ValueError("threshold는 0보다 커야 합니다.")

        if action not in {"flag", "clip", "remove"}:
            raise ValueError(
                "action은 flag, clip, remove 중 하나여야 합니다."
            )

        values = df[column]

        if not is_numeric_dtype(values):
            raise TypeError(
                f"{column} 컬럼은 숫자형이어야 합니다."
            )

        valid_values = values.dropna()

        if valid_values.empty:
            raise ValueError(
                f"{column} 컬럼에 분석 가능한 값이 없습니다."
            )

        q1 = valid_values.quantile(0.25)
        q3 = valid_values.quantile(0.75)

        iqr = q3 - q1

        lower_bound = q1 - threshold * iqr
        upper_bound = q3 + threshold * iqr

        self.outlier_bounds[column] = (
            float(lower_bound),
            float(upper_bound)
        )

        outlier_mask = (
            (values < lower_bound)
            | (values > upper_bound)
        )

        outlier_rows = df.loc[outlier_mask].copy()

        if action == "flag":
            flag_column = f"{column}_is_outlier"
            self.df[flag_column] = outlier_mask

        elif action == "clip":
            self.df[column] = values.clip(
                lower=lower_bound,
                upper=upper_bound
            )

        elif action == "remove":
            self.df = df.loc[~outlier_mask].copy()

        return outlier_rows

    def add_text_features(self, text_col="Description"):
        """
        상품명 텍스트에서 파생 변수를 생성한다.

        생성 컬럼:
            WordCount: 상품명의 단어 수
            TextLength: 상품명의 문자열 길이

        Args:
            text_col (str): 텍스트가 저장된 컬럼명

        Returns:
            pd.DataFrame: 피처가 추가된 데이터
        """
        df = self._require_data()

        if text_col not in df.columns:
            raise KeyError(
                f"텍스트 컬럼이 존재하지 않습니다: {text_col}"
            )

        text = df[text_col].fillna("").astype("string")

        self.df["WordCount"] = (
            text.str.split()
            .str.len()
            .fillna(0)
            .astype("int32")
        )

        self.df["TextLength"] = (
            text.str.len()
            .fillna(0)
            .astype("int32")
        )

        return self.df.copy()

    def add_synthetic_image_features(
        self,
        product_col="StockCode",
        image_shape=(16, 16)
    ):
        """
        NumPy를 사용하여 재현 가능한 가상 이미지 배열을 생성한다.

        동일한 상품 코드에는 동일한 가상 이미지가 연결된다.
        배열의 평균과 표준편차를 반복문 없이 계산한다.

        주의:
            이 피처들은 실제 상품 이미지가 아니다.
            실제 상품 특성 분석이나 비즈니스 인사이트에
            사용해서는 안 된다.

        Args:
            product_col (str): 상품 식별 컬럼
            image_shape (tuple): 가상 이미지의 높이와 너비

        Returns:
            pd.DataFrame: ImageMean, ImageStd 컬럼이 추가된 데이터
        """
        df = self._require_data()

        if product_col not in df.columns:
            raise KeyError(
                f"상품 코드 컬럼이 존재하지 않습니다: {product_col}"
            )

        if (
            len(image_shape) != 2
            or any(
                not isinstance(size, int) or size <= 0
                for size in image_shape
            )
        ):
            raise ValueError(
                "image_shape은 양의 정수 2개로 구성되어야 합니다."
            )

        # 문자열 형태로 통일하고 누락된 상품 코드를 처리한다.
        product_values = (
            df[product_col]
            .astype("string")
            .fillna("__MISSING_PRODUCT__")
        )

        # 각 고유 상품 코드에 정수 인덱스를 부여한다.
        product_codes, unique_products = pd.factorize(
            product_values,
            sort=True
        )

        # 상품 코드마다 하나의 가상 이미지 배열 생성
        rng = np.random.default_rng(self.random_state)

        synthetic_images = rng.integers(
            low=0,
            high=256,
            size=(
                len(unique_products),
                image_shape[0],
                image_shape[1]
            ),
            dtype=np.uint8
        )

        # 배열의 마지막 두 축을 기준으로 평균과 표준편차 계산
        image_means = synthetic_images.mean(axis=(1, 2))
        image_stds = synthetic_images.std(axis=(1, 2))

        # 상품 코드 인덱스를 이용하여 원본 행에 피처 연결
        self.df["ImageMean"] = image_means[product_codes]
        self.df["ImageStd"] = image_stds[product_codes]

        self.synthetic_image_arrays = synthetic_images
        self.synthetic_image_product_codes = pd.Index(
            unique_products
        )

        return self.df.copy()

    def create_features(
        self,
        quantity_col="Quantity",
        price_col="Price",
        text_col="Description",
        product_col="StockCode",
        image_shape=(16, 16)
    ):
        """
        거래금액, 텍스트, 가상 이미지 피처를 한 번에 생성한다.

        생성 컬럼:
            LineAmount: Quantity * Price
            WordCount: 상품명 단어 수
            TextLength: 상품명 문자열 길이
            ImageMean: 가상 이미지 평균
            ImageStd: 가상 이미지 표준편차

        Args:
            quantity_col (str): 구매 수량 컬럼
            price_col (str): 단가 컬럼
            text_col (str): 상품명 컬럼
            product_col (str): 상품 코드 컬럼
            image_shape (tuple): 가상 이미지 크기

        Returns:
            pd.DataFrame: 피처 엔지니어링 결과
        """
        df = self._require_data()

        required_columns = [
            quantity_col,
            price_col,
            text_col,
            product_col
        ]

        missing = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing:
            raise KeyError(
                f"피처 생성에 필요한 컬럼이 없습니다: {missing}"
            )

        quantity = pd.to_numeric(
            df[quantity_col], errors="coerce"
        )

        price = pd.to_numeric(
            df[price_col], errors="coerce"
        )

        # 거래별 총 금액 계산
        self.df["LineAmount"] = quantity * price

        # 텍스트 피처 생성
        self.add_text_features(text_col)

        # 가상 이미지 피처 생성
        self.add_synthetic_image_features(
            product_col=product_col,
            image_shape=image_shape
        )

        return self.df.copy()

    def summary_statistics(
        self,
        columns=None,
        exclude_columns=("ImageMean", "ImageStd", "CustomerID")
    ):
        """
        수치형 컬럼의 주요 기술통계량을 계산한다.

        기본적으로 가상 이미지 피처와 고객 식별자는 제외한다.

        Args:
            columns (list | None): 통계를 계산할 컬럼 목록
            exclude_columns (tuple): 기본 분석에서 제외할 컬럼

        Returns:
            pd.DataFrame: 평균, 중앙값, 표준편차, 사분위수
        """
        df = self._require_data()

        if columns is None:
            columns = [
                column
                for column in df.select_dtypes(
                    include="number"
                ).columns
                if column not in exclude_columns
            ]

        missing = [
            column for column in columns if column not in df.columns
        ]

        if missing:
            raise KeyError(
                f"존재하지 않는 컬럼입니다: {missing}"
            )

        numeric_data = df[columns].select_dtypes(
            include="number"
        )

        if numeric_data.empty:
            raise ValueError(
                "통계를 계산할 수 있는 수치형 컬럼이 없습니다."
            )

        statistics = pd.DataFrame({
            "Count": numeric_data.count(),
            "Mean": numeric_data.mean(),
            "Median": numeric_data.median(),
            "Std": numeric_data.std(),
            "Q1": numeric_data.quantile(0.25),
            "Q3": numeric_data.quantile(0.75),
        })

        return statistics

    @staticmethod
    def _quantile_scores(values, bins, higher_is_better):
        """
        값을 분위수 기준으로 점수화한다.

        동일한 값이 많은 경우에도 일정한 수의 구간을
        만들 수 있도록 rank(method='first')를 사용한다.

        Args:
            values (pd.Series): 점수화할 값
            bins (int): 점수 구간 수
            higher_is_better (bool): 값이 클수록 높은 점수인지 여부

        Returns:
            pd.Series: 정수형 분위수 점수
        """
        if len(values) < 2:
            return pd.Series(
                1,
                index=values.index,
                dtype="int64"
            )

        ranks = values.rank(method="first")

        bucket = pd.qcut(
            ranks,
            q=bins,
            labels=False
        )

        if higher_is_better:
            scores = bucket + 1
        else:
            scores = bins - bucket

        return scores.astype("int64")

    def calculate_rfm(
        self,
        customer_col="CustomerID",
        date_col="InvoiceDate",
        amount_col="LineAmount",
        invoice_col="Invoice",
        score_bins=4,
        reference_date=None
    ):
        """
        고객별 RFM 지표를 계산하고 고객을 세분화한다.

        Recency:
            마지막 구매일로부터 기준일까지 경과한 날짜

        Frequency:
            고객별 고유 주문 번호의 개수

        Monetary:
            고객별 총 구매 금액

        취소 거래, 양수 금액이 아닌 거래, 고객 ID가 없는 거래는
        RFM 분석 대상에서 제외한다.

        Args:
            customer_col (str): 고객 ID 컬럼
            date_col (str): 거래 날짜 컬럼
            amount_col (str): 거래 금액 컬럼
            invoice_col (str): 주문 번호 컬럼
            score_bins (int): RFM 점수 구간 수
            reference_date (str | pd.Timestamp | None):
                분석 기준일. None이면 유효 거래의 최종 거래일 사용

        Returns:
            pd.DataFrame: 고객별 RFM 점수 및 세그먼트
        """
        df = self._require_data()

        if score_bins < 2:
            raise ValueError(
                "score_bins는 2 이상이어야 합니다."
            )

        required_columns = [
            customer_col,
            date_col,
            amount_col
        ]

        missing = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing:
            raise KeyError(
                f"RFM 계산에 필요한 컬럼이 없습니다: {missing}"
            )

        # 필요한 컬럼만 복사하여 메모리 사용량을 줄인다.
        selected_columns = list(required_columns)

        if invoice_col and invoice_col in df.columns:
            selected_columns.append(invoice_col)

        for column in ("Quantity", "Price"):
            if column in df.columns:
                selected_columns.append(column)

        work = df[list(dict.fromkeys(selected_columns))].copy()

        work[date_col] = pd.to_datetime(
            work[date_col], errors="coerce"
        )

        work[amount_col] = pd.to_numeric(
            work[amount_col], errors="coerce"
        )

        # 고객 ID, 날짜, 금액이 유효한 거래만 선택
        valid_mask = (
            work[customer_col].notna()
            & work[date_col].notna()
            & work[amount_col].notna()
            & work[amount_col].gt(0)
        )

        # 취소 주문 제외
        if invoice_col and invoice_col in work.columns:
            is_cancelled = (
                work[invoice_col]
                .astype("string")
                .str.upper()
                .str.startswith("C", na=False)
            )

            valid_mask &= ~is_cancelled

        # 음수 수량이나 비정상 단가 거래 제외
        if "Quantity" in work.columns:
            valid_mask &= work["Quantity"].gt(0)

        if "Price" in work.columns:
            valid_mask &= work["Price"].gt(0)

        work = work.loc[valid_mask].copy()

        if work.empty:
            raise ValueError(
                "RFM 계산에 사용할 수 있는 유효 거래가 없습니다."
            )

        # Frequency에 사용할 주문 번호가 없다면 거래 행 수로 계산
        if invoice_col and invoice_col in work.columns:
            frequency = work.groupby(
                customer_col
            )[invoice_col].nunique()
        else:
            frequency = work.groupby(customer_col).size()

        # 고객별 마지막 구매일과 총 구매 금액
        rfm = work.groupby(customer_col).agg(
            LastPurchase=(date_col, "max"),
            Monetary=(amount_col, "sum")
        )

        rfm["Frequency"] = frequency

        rfm = rfm.reset_index()

        # 분석 기준일 결정
        if reference_date is None:
            analysis_date = work[date_col].max().normalize()
        else:
            analysis_date = pd.Timestamp(reference_date).normalize()

            if analysis_date < work[date_col].max().normalize():
                raise ValueError(
                    "reference_date는 최종 거래일보다 이전일 수 없습니다."
                )

        # Recency 계산
        rfm["Recency"] = (
            analysis_date - rfm["LastPurchase"].dt.normalize()
        ).dt.days

        # 실제 고객 수를 고려해 점수 구간 수 조정
        actual_bins = min(score_bins, len(rfm))

        rfm["R_Score"] = self._quantile_scores(
            rfm["Recency"],
            actual_bins,
            higher_is_better=False
        )

        rfm["F_Score"] = self._quantile_scores(
            rfm["Frequency"],
            actual_bins,
            higher_is_better=True
        )

        rfm["M_Score"] = self._quantile_scores(
            rfm["Monetary"],
            actual_bins,
            higher_is_better=True
        )

        # RFM 종합 점수
        rfm["RFM_Score"] = (
            rfm["R_Score"].astype(str)
            + rfm["F_Score"].astype(str)
            + rfm["M_Score"].astype(str)
        )

        high_cutoff = int(np.ceil(actual_bins * 0.75))
        low_cutoff = max(1, int(np.floor(actual_bins * 0.5)))

        # 고객 세그먼트 분류
        conditions = [
            (
                (rfm["R_Score"] >= high_cutoff)
                & (rfm["F_Score"] >= high_cutoff)
                & (rfm["M_Score"] >= high_cutoff)
            ),
            (
                (rfm["R_Score"] >= high_cutoff)
                & (rfm["F_Score"] >= high_cutoff)
            ),
            (
                (rfm["R_Score"] >= high_cutoff)
                & (rfm["F_Score"] <= low_cutoff)
            ),
            (
                (rfm["R_Score"] <= low_cutoff)
                & (rfm["F_Score"] >= high_cutoff)
            ),
            (
                (rfm["R_Score"] <= low_cutoff)
                & (rfm["F_Score"] <= low_cutoff)
            )
        ]

        choices = [
            "VIP",
            "Loyal",
            "New",
            "At Risk",
            "Churned"
        ]

        rfm["Segment"] = np.select(
            conditions,
            choices,
            default="Potential"
        )

        self.rfm = rfm.copy()

        return rfm.copy()

    def save_processed_data(self, output_path):
        """
        전처리된 데이터를 CSV 파일로 저장한다.

        Args:
            output_path (str | Path): 저장할 CSV 파일 경로
        """
        df = self._require_data()

        output_path = Path(output_path)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        df.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig"
        )

        print(f"전처리 데이터 저장 완료: {output_path}")

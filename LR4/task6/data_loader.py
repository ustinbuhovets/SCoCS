"""
Lab 4 - Task 6: Dataset generator (Credit Card Fraud)
Description: Creates a synthetic dataset mimicking Kaggle's creditcardfraud.csv
             when the real file is not available.
Version: 1.0
Developer: Student, Variant 8
Date: 2026-05-07

Real dataset: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud
Columns: Time, V1..V28 (PCA features), Amount, Class (0=legit, 1=fraud)
"""

import numpy as np
import pandas as pd


def generate_credit_card_dataset(n_rows: int = 1000, seed: int = 42) -> pd.DataFrame:
    """Generate a synthetic Credit Card Fraud dataset.

    Structure mirrors the real Kaggle dataset:
        Time    : seconds elapsed since first transaction
        V1-V28  : PCA-transformed features (floats)
        Amount  : transaction amount in USD
        Class   : 0 = legitimate, 1 = fraudulent (~2% fraud rate)

    Args:
        n_rows: Number of rows to generate.
        seed  : Random seed for reproducibility.

    Returns:
        pd.DataFrame with columns [Time, V1..V28, Amount, Class].
    """
    rng = np.random.default_rng(seed)

    # Time: monotonically increasing seconds (0 .. ~172000)
    time_col = np.sort(rng.uniform(0, 172_800, n_rows)).astype(int)

    # V1-V28: standard-normal PCA features
    v_cols = {f"V{i}": rng.standard_normal(n_rows) for i in range(1, 29)}

    # Amount: right-skewed (most transactions small, some large)
    amount = rng.exponential(scale=88, size=n_rows).round(2)
    amount = np.clip(amount, 0.01, 25_000)

    # Class: ~2 % fraud
    class_col = (rng.uniform(size=n_rows) < 0.02).astype(int)

    # Fraud transactions: inflate amount slightly
    amount[class_col == 1] = rng.uniform(1, 500, class_col.sum()).round(2)

    df = pd.DataFrame({"Time": time_col, **v_cols,
                        "Amount": amount, "Class": class_col})
    return df


def load_or_generate(csv_path: str, n_rows: int = 1000) -> pd.DataFrame:
    """Load dataset from CSV if it exists, otherwise generate synthetic data.

    Args:
        csv_path: Path to creditcard.csv (real or previously saved).
        n_rows  : Rows to generate if file is absent.

    Returns:
        pd.DataFrame.
    """
    import os
    if os.path.exists(csv_path):
        print(f"[DATA] Loading from '{csv_path}' …")
        df = pd.read_csv(csv_path)
        print(f"[DATA] Loaded {len(df):,} rows × {len(df.columns)} cols")
    else:
        print(f"[DATA] '{csv_path}' not found — generating synthetic data …")
        df = generate_credit_card_dataset(n_rows)
        df.to_csv(csv_path, index=False)
        print(f"[DATA] Generated & saved {len(df):,} rows to '{csv_path}'")
    return df
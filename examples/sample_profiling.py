
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://user:pass@host:5432/dbname")

def profile_table(table_name):
    df = pd.read_sql(f"SELECT * FROM {table_name} LIMIT 10000", engine)
    profile = pd.DataFrame({
        "column": df.columns,
        "dtype": df.dtypes.astype(str),
        "nulls": df.isnull().sum(),
        "unique": df.nunique(),
        "example_value": df.iloc[0] if len(df) > 0 else None
    })
    return profile

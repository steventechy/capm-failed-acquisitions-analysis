# -*- coding: utf-8 -*-
import pandas as pd

# Read the Excel file
df = pd.read_excel('Successful_MA_Abnormal_Returns_Final.xlsx')

print("Excel File Structure Check")
print("=" * 50)
print(f"Total rows: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print()

print("Column Headers:")
print("-" * 30)
for i, col in enumerate(df.columns):
    print(f"{i+1:2d}. {col}")

print()
print("First few rows of data:")
print("-" * 30)
print(df.head(3).to_string())

print()
print("Column types:")
print("-" * 30)
print(df.dtypes) 
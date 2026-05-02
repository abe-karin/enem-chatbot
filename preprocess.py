import pandas as pd

# Use read_csv para arquivos .csv
df = pd.read_csv("data/enem.csv", sep=";") 

# Converte para parquet
df.to_parquet("data/enem.parquet", index=False)
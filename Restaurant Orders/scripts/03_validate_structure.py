
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"

df = pd.read_csv(RAW_DIR / "order_details.csv")

# 1. Validar identificador dos detalhes do pedido
print("\n=== IDENTIFICADOR DOS REGISTROS ===")
print(f"IDs ausentes: {df['order_details_id'].isna().sum()}")
print(f"IDs duplicados: {df['order_details_id'].duplicated().sum()}")

# 2. Validar datas
df["order_date_parsed"] = pd.to_datetime(
    df["order_date"],
    format="%m/%d/%y",
    errors="coerce"
)

print("\n=== VALIDAÇÃO DE DATAS ===")
print(f"Datas inválidas: {df['order_date_parsed'].isna().sum()}")

# 3. Validar horários
df["order_time_parsed"] = pd.to_datetime(
    df["order_time"],
    format="%I:%M:%S %p",
    errors="coerce"
)

print("\n=== VALIDAÇÃO DE HORÁRIOS ===")
print(f"Horários inválidos: {df['order_time_parsed'].isna().sum()}")

# 4. Verificar consistência de data e hora por pedido
consistency = df.groupby("order_id").agg(
    datas_distintas=("order_date", "nunique"),
    horarios_distintos=("order_time", "nunique")
)

inconsistent_orders = consistency[
    (consistency["datas_distintas"] > 1) |
    (consistency["horarios_distintos"] > 1)
]

print("\n=== CONSISTÊNCIA DOS PEDIDOS ===")
print(f"Pedidos com datas ou horários divergentes: {len(inconsistent_orders)}")

# 5. Verificar possíveis repetições de produtos dentro do mesmo pedido
repeated_items = df[
    df["item_id"].notna()
].duplicated(subset=["order_id", "item_id"]).sum()

print("\n=== PRODUTOS REPETIDOS NO MESMO PEDIDO ===")
print(f"Ocorrências: {repeated_items}")

print("\n=== RESUMO ===")
print(f"Total de registros: {len(df)}")
print(f"Pedidos distintos: {df['order_id'].nunique()}")
print(f"Produtos não identificados: {df['item_id'].isna().sum()}")

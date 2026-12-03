
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"

orders = pd.read_csv(RAW_DIR / "order_details.csv")
menu = pd.read_csv(RAW_DIR / "menu_items.csv")

# 1. Investigar registros sem identificação de produto
missing_items = orders[orders["item_id"].isna()]

print("\n=== REGISTROS COM ITEM_ID AUSENTE ===")
print(f"Quantidade: {len(missing_items)}")
print(missing_items.head(15).to_string(index=False))

# 2. Verificar identificadores de produtos
valid_menu_ids = set(menu["menu_item_id"])

orders_with_item = orders[orders["item_id"].notna()].copy()
orders_with_item["item_id"] = orders_with_item["item_id"].astype(int)

invalid_ids = orders_with_item[
    ~orders_with_item["item_id"].isin(valid_menu_ids)
]

print("\n=== ITEM_IDS NÃO ENCONTRADOS NO MENU ===")
print(f"Quantidade: {len(invalid_ids)}")
print(invalid_ids.head(15).to_string(index=False))

# 3. Investigar formatos de data e hora
print("\n=== FORMATOS DE DATA ===")
print(orders["order_date"].value_counts().head(10))

print("\n=== FORMATOS DE HORA ===")
print(orders["order_time"].value_counts().head(10))

# 4. Verificar intervalos temporais
dates = pd.to_datetime(
    orders["order_date"],
    errors="coerce"
)

print("\n=== VALIDAÇÃO DE DATAS ===")
print(f"Datas inválidas: {dates.isna().sum()}")
print(f"Data inicial: {dates.min()}")
print(f"Data final: {dates.max()}")


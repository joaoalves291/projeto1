
from pathlib import Path
import pandas as pd

# Definir diretórios
PROJECT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

# Carregar arquivos exportados
orders = pd.read_csv(PROCESSED_DIR / "order_details_clean.csv")
menu = pd.read_csv(PROCESSED_DIR / "menu_items_clean.csv")
enriched = pd.read_csv(PROCESSED_DIR / "orders_enriched.csv")

print("=== DIMENSÕES DOS ARQUIVOS ===")
print(f"Pedidos: {orders.shape[0]} linhas e {orders.shape[1]} colunas")
print(f"Catálogo: {menu.shape[0]} linhas e {menu.shape[1]} colunas")
print(f"Consolidado: {enriched.shape[0]} linhas e {enriched.shape[1]} colunas")

# Validar valores ausentes
print("\n=== VALORES AUSENTES ===")
print(f"item_id ausentes: {orders['item_id'].isna().sum()}")

# Validar identificadores
print("\n=== INTEGRIDADE DOS IDENTIFICADORES ===")
print(f"order_details_id duplicados: {orders['order_details_id'].duplicated().sum()}")
print(f"menu_item_id duplicados: {menu['menu_item_id'].duplicated().sum()}")

# Validar status dos produtos
print("\n=== STATUS DOS PRODUTOS ===")
print(enriched["product_status"].value_counts(dropna=False))

# Validar preservação dos registros
print("\n=== PRESERVAÇÃO DOS REGISTROS ===")
print(f"Pedidos tratados: {len(orders)}")
print(f"Pedidos consolidados: {len(enriched)}")

assert len(orders) == 12234
assert len(enriched) == 12234
assert orders["item_id"].isna().sum() == 137
assert orders["order_details_id"].duplicated().sum() == 0
assert menu["menu_item_id"].duplicated().sum() == 0

print("\nTodas as validações foram concluídas.")

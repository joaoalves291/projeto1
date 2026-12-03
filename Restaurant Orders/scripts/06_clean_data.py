
from pathlib import Path
import pandas as pd

# Definição dos diretórios
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

# Criar pasta de saída, caso não exista
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Carregar os arquivos originais
orders = pd.read_csv(RAW_DIR / "order_details.csv")
menu = pd.read_csv(RAW_DIR / "menu_items.csv")

print("Arquivos carregados com sucesso.")
print(f"Pedidos: {len(orders)} registros")
print(f"Produtos: {len(menu)} registros")

# Padronizar datas
orders["order_date"] = pd.to_datetime(
    orders["order_date"],
    format="%m/%d/%y",
    errors="coerce"
)

# Padronizar horários
orders["order_time"] = pd.to_datetime(
    orders["order_time"],
    format="%I:%M:%S %p",
    errors="coerce"
).dt.strftime("%H:%M:%S")

# Converter identificadores para inteiro com suporte a ausentes
orders["item_id"] = pd.to_numeric(
    orders["item_id"],
    errors="coerce"
).astype("Int64")

# Identificar produtos não informados
orders["product_status"] = orders["item_id"].isna().map({
    True: "missing_item_id",
    False: "identified"
})

# Verificar resultados
print("\n=== VALIDAÇÃO DA TRANSFORMAÇÃO ===")
print(f"Datas inválidas: {orders['order_date'].isna().sum()}")
print(f"Horários inválidos: {orders['order_time'].isna().sum()}")
print(f"Produtos não identificados: {orders['item_id'].isna().sum()}")

print("\n=== TIPOS DE DADOS ===")
print(orders.dtypes)

# Verificar integridade da chave do catálogo
menu["menu_item_id"] = menu["menu_item_id"].astype("Int64")

duplicate_menu_ids = menu["menu_item_id"].duplicated().sum()

print("\n=== VALIDAÇÃO DO CATÁLOGO ===")
print(f"IDs de produtos duplicados: {duplicate_menu_ids}")

if duplicate_menu_ids > 0:
    raise ValueError("Existem IDs duplicados no catálogo.")

# Relacionar pedidos e catálogo
enriched = orders.merge(
    menu,
    how="left",
    left_on="item_id",
    right_on="menu_item_id",
    validate="many_to_one",
    indicator=True
)

# Classificar a situação de cada produto
enriched["product_status"] = enriched["_merge"].map({
    "both": "matched",
    "left_only": "missing_item_id"
})

# Diferenciar IDs ausentes de IDs não encontrados no catálogo
enriched.loc[
    enriched["item_id"].notna() & enriched["menu_item_id"].isna(),
    "product_status"
] = "item_not_found_in_menu"

# Remover coluna técnica de controle do merge
enriched = enriched.drop(columns=["_merge"])

# Validar preservação dos registros
print("\n=== VALIDAÇÃO DO RELACIONAMENTO ===")
print(f"Registros originais: {len(orders)}")
print(f"Registros consolidados: {len(enriched)}")
print(f"Produtos identificados: {(enriched['product_status'] == 'matched').sum()}")
print(f"IDs ausentes: {(enriched['product_status'] == 'missing_item_id').sum()}")
print(f"Produtos não encontrados: {(enriched['product_status'] == 'item_not_found_in_menu').sum()}")

assert len(enriched) == len(orders), "O relacionamento alterou a quantidade de registros!"

# Exportar as tabelas tratadas

# 1. Catálogo de produtos
menu.to_csv(
    PROCESSED_DIR / "menu_items_clean.csv",
    index=False
)

# 2. Registros de pedidos tratados
orders.to_csv(
    PROCESSED_DIR / "order_details_clean.csv",
    index=False,
    date_format="%Y-%m-%d"
)

# 3. Tabela consolidada para análise
enriched.to_csv(
    PROCESSED_DIR / "orders_enriched.csv",
    index=False,
    date_format="%Y-%m-%d"
)

print("\n=== EXPORTAÇÃO CONCLUÍDA ===")
print("Arquivos salvos em:", PROCESSED_DIR)
print("1. menu_items_clean.csv")
print("2. order_details_clean.csv")
print("3. orders_enriched.csv")

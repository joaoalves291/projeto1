
from pathlib import Path
import pandas as pd

# Definir diretórios
PROJECT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
REPORT_DIR = PROJECT_DIR / "reports"

# Carregar dados tratados
orders = pd.read_csv(
    PROCESSED_DIR / "order_details_clean.csv"
)

menu = pd.read_csv(
    PROCESSED_DIR / "menu_items_clean.csv"
)

enriched = pd.read_csv(
    PROCESSED_DIR / "orders_enriched.csv"
)

# Verificar arquivos e dimensões
print("=== VERIFICAÇÃO DOS DADOS ===")

print(f"Pedidos: {orders.shape}")
print(f"Produtos: {menu.shape}")
print(f"Base consolidada: {enriched.shape}")

print("\n=== STATUS DOS PRODUTOS ===")
print(
    enriched["product_status"]
    .value_counts(dropna=False)
)

print("\n=== PERÍODO ANALISADO ===")
print(f"Início: {enriched['order_date'].min()}")
print(f"Fim: {enriched['order_date'].max()}")

print("\nVerificação concluída.")


# Converter tipos de dados
enriched["order_date"] = pd.to_datetime(
    enriched["order_date"],
    format="%Y-%m-%d"
)

enriched["price"] = pd.to_numeric(
    enriched["price"],
    errors="coerce"
)

# Criar coluna mensal
enriched["month"] = (
    enriched["order_date"]
    .dt.to_period("M")
    .astype(str)
)

# Separar registros identificados
identified = enriched[
    enriched["product_status"] == "matched"
].copy()

# Indicadores mensais
monthly_kpis = (
    enriched.groupby("month")
    .agg(
        total_orders=("order_id", "nunique"),
        total_records=("order_details_id", "count")
    )
    .reset_index()
)

# Receita estimada apenas dos produtos identificados
monthly_revenue = (
    identified.groupby("month")
    .agg(
        estimated_revenue=("price", "sum"),
        identified_records=("order_details_id", "count")
    )
    .reset_index()
)

# Combinar indicadores
monthly_kpis = monthly_kpis.merge(
    monthly_revenue,
    on="month",
    how="left"
)

# Calcular ticket médio estimado
monthly_kpis["estimated_average_ticket"] = (
    monthly_kpis["estimated_revenue"]
    / monthly_kpis["total_orders"]
)

print("\n=== INDICADORES MENSAIS CONSOLIDADOS ===")
print(monthly_kpis.to_string(index=False))

# Exportar
monthly_kpis.to_csv(
    REPORT_DIR / "monthly_kpis.csv",
    index=False
)

# === VALIDAÇÃO DOS INDICADORES ===

print("\n=== VALIDAÇÃO DOS INDICADORES ===")

# 1. Verificar quantidade de pedidos
assert monthly_kpis["total_orders"].sum() == 5370

# 2. Verificar quantidade de registros
assert monthly_kpis["total_records"].sum() == 12234

# 3. Verificar registros identificados
assert monthly_kpis["identified_records"].sum() == 12097

# 4. Verificar receita total
assert round(monthly_kpis["estimated_revenue"].sum(), 2) == 159217.90

# 5. Verificar ausência de valores negativos
assert (monthly_kpis["estimated_revenue"] >= 0).all()

# 6. Verificar ausência de pedidos sem identificação mensal
assert monthly_kpis["total_orders"].notna().all()

print("Todas as validações foram aprovadas.")

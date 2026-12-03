
from pathlib import Path
import pandas as pd

# Definir diretórios
PROJECT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Carregar base consolidada
df = pd.read_csv(PROCESSED_DIR / "orders_enriched.csv")

print("=== BASE CARREGADA ===")
print(f"Registros: {len(df)}")
print(f"Colunas: {len(df.columns)}")

print("\n=== ESTRUTURA DA BASE ===")
print(df.dtypes)

print("\n=== AMOSTRA DOS DADOS ===")
print(df.head())

# Garantir que price seja numérico
df["price"] = pd.to_numeric(df["price"], errors="coerce")

# Separar registros com produtos identificados
valid_products = df[
    df["product_status"] == "matched"
].copy()

# Receita por produto
revenue_by_product = (
    valid_products
    .groupby(["item_name", "category"], as_index=False)
    .agg(
        registros=("order_details_id", "count"),
        receita=("price", "sum")
    )
    .sort_values("receita", ascending=False)
)

# Receita por categoria
revenue_by_category = (
    valid_products
    .groupby("category", as_index=False)
    .agg(
        registros=("order_details_id", "count"),
        receita=("price", "sum")
    )
    .sort_values("receita", ascending=False)
)

print("\n=== RECEITA POR PRODUTO ===")
print(revenue_by_product.to_string(index=False))

print("\n=== RECEITA POR CATEGORIA ===")
print(revenue_by_category.to_string(index=False))

# Salvar resultados
revenue_by_product.to_csv(
    REPORT_DIR / "revenue_by_product.csv",
    index=False
)

revenue_by_category.to_csv(
    REPORT_DIR / "revenue_by_category.csv",
    index=False
)

# Converter a coluna de data
df["order_date"] = pd.to_datetime(
    df["order_date"],
    format="%Y-%m-%d"
)

# Identificar o dia da semana
df["weekday"] = df["order_date"].dt.day_name()

# Contar pedidos distintos por dia da semana
orders_by_weekday = (
    df.groupby("weekday")["order_id"]
    .nunique()
    .reindex([
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ])
    .reset_index(name="total_orders")
)

print("\n=== PEDIDOS POR DIA DA SEMANA ===")
print(orders_by_weekday.to_string(index=False))

# Exportar resultado
orders_by_weekday.to_csv(
    REPORT_DIR / "orders_by_weekday.csv",
    index=False
)

# Extrair a hora dos registros
df["hour"] = pd.to_datetime(
    df["order_time"],
    format="%H:%M:%S"
).dt.hour

# Contar pedidos distintos por hora
orders_by_hour = (
    df.groupby("hour")["order_id"]
    .nunique()
    .reset_index(name="total_orders")
    .sort_values("hour")
)

print("\n=== PEDIDOS POR HORÁRIO ===")
print(orders_by_hour.to_string(index=False))

# Identificar horário de maior movimento
peak_hour = orders_by_hour.loc[
    orders_by_hour["total_orders"].idxmax()
]

print("\n=== HORÁRIO DE PICO ===")
print(f"Hora: {int(peak_hour['hour'])}:00")
print(f"Pedidos: {peak_hour['total_orders']}")

# Exportar resultado
orders_by_hour.to_csv(
    REPORT_DIR / "orders_by_hour.csv",
    index=False
)

# Criar coluna de mês
df["month"] = df["order_date"].dt.to_period("M").astype(str)

# Agrupar pedidos e receita por mês
monthly_analysis = (
    df.groupby("month")
    .agg(
        total_orders=("order_id", "nunique"),
        revenue=("price", "sum"),
        identified_records=("price", "count")
    )
    .reset_index()
)

# Calcular variação percentual mensal
monthly_analysis["revenue_variation_pct"] = (
    monthly_analysis["revenue"].pct_change() * 100
)

print("\n=== ANÁLISE MENSAL ===")
print(monthly_analysis.to_string(index=False))

# Exportar resultado
monthly_analysis.to_csv(
    REPORT_DIR / "monthly_analysis.csv",
    index=False
)

# Análise de valor médio por pedido
valid_orders = df[df["product_status"] == "matched"].copy()

order_analysis = (
    valid_orders.groupby("order_id")
    .agg(
        order_value=("price", "sum"),
        items=("order_details_id", "count")
    )
    .reset_index()
)

average_ticket = order_analysis["order_value"].mean()
average_items = order_analysis["items"].mean()
median_ticket = order_analysis["order_value"].median()

print("\n=== ANÁLISE DE TICKET MÉDIO ===")
print(f"Ticket médio estimado: US$ {average_ticket:.2f}")
print(f"Ticket mediano: US$ {median_ticket:.2f}")
print(f"Média de itens identificados por pedido: {average_items:.2f}")

# Distribuição dos pedidos por quantidade de itens
items_distribution = (
    order_analysis.groupby("items")["order_id"]
    .count()
    .reset_index(name="total_orders")
    .sort_values("items")
)

print("\n=== DISTRIBUIÇÃO DE ITENS POR PEDIDO ===")
print(items_distribution.to_string(index=False))

items_distribution.to_csv(
    REPORT_DIR / "items_distribution.csv",
    index=False
)

from itertools import combinations
from collections import Counter

# Manter somente produtos identificados
basket_df = df[df["product_status"] == "matched"].copy()

# Agrupar produtos por pedido
products_by_order = (
    basket_df.groupby("order_id")["item_name"]
    .apply(lambda products: sorted(set(products)))
)

# Contabilizar combinações de dois produtos
pair_counter = Counter()

for products in products_by_order:
    if len(products) >= 2:
        pairs = combinations(products, 2)
        pair_counter.update(pairs)

# Criar tabela com as combinações mais frequentes
top_pairs = pd.DataFrame(
    [
        {
            "product_1": pair[0],
            "product_2": pair[1],
            "orders_together": count
        }
        for pair, count in pair_counter.most_common(15)
    ]
)

print("\n=== PRODUTOS MAIS COMPRADOS JUNTOS ===")
print(top_pairs.to_string(index=False))

top_pairs.to_csv(
    REPORT_DIR / "top_product_pairs.csv",
    index=False
)

# Total de pedidos com pelo menos um produto identificado
total_orders = len(products_by_order)

# Frequência individual de cada produto
product_counter = Counter()

for products in products_by_order:
    product_counter.update(products)

# Calcular support, confidence e lift
association_results = []

for (product_a, product_b), pair_count in pair_counter.items():

    support = pair_count / total_orders

    confidence_a_b = pair_count / product_counter[product_a]

    confidence_b_a = pair_count / product_counter[product_b]

    support_a = product_counter[product_a] / total_orders
    support_b = product_counter[product_b] / total_orders

    lift = support / (support_a * support_b)

    association_results.append({
        "product_a": product_a,
        "product_b": product_b,
        "support": support,
        "confidence_a_to_b": confidence_a_b,
        "confidence_b_to_a": confidence_b_a,
        "lift": lift,
        "orders_together": pair_count
    })

association_df = pd.DataFrame(association_results)

# Ordenar pelas associações mais fortes
association_df = association_df.sort_values(
    "lift", ascending=False
)

print("\n=== ASSOCIAÇÕES MAIS FORTES ===")
print(association_df.head(15).to_string(index=False))

association_df.to_csv(
    REPORT_DIR / "product_associations.csv",
    index=False
)

# Filtrar associações com pelo menos 30 ocorrências
reliable_associations = association_df[
    association_df["orders_together"] >= 30
].copy()

# Ordenar pelas associações mais fortes
reliable_associations = reliable_associations.sort_values(
    "lift", ascending=False
)

print("\n=== ASSOCIAÇÕES COM FREQUÊNCIA MÍNIMA ===")
print(
    reliable_associations.head(15).to_string(index=False)
)

# Exportar resultado filtrado
reliable_associations.to_csv(
    REPORT_DIR / "reliable_product_associations.csv",
    index=False
)

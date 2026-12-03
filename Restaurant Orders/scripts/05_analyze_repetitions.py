
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"

df = pd.read_csv(RAW_DIR / "order_details.csv")

valid = df[df["item_id"].notna()].copy()

# Contar quantas vezes cada produto aparece em cada pedido
counts = (
    valid.groupby(["order_id", "item_id"])
    .size()
    .reset_index(name="quantity")
)

repeated = counts[counts["quantity"] > 1]

print("\n=== DISTRIBUIÇÃO DAS REPETIÇÕES ===")
print(repeated["quantity"].value_counts().sort_index())

print("\n=== RESUMO ===")
print(f"Combinações pedido-produto repetidas: {len(repeated)}")
print(f"Maior quantidade do mesmo produto em um pedido: {counts['quantity'].max()}")

print("\n=== EXEMPLOS ===")
print(repeated.head(20).to_string(index=False))

# Verificar quantas linhas representam essas combinações
print("\n=== LINHAS ENVOLVIDAS ===")
print(f"Linhas nas combinações repetidas: {repeated['quantity'].sum()}")


from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"

df = pd.read_csv(RAW_DIR / "order_details.csv")

# Separar registros com produto identificado
valid = df[df["item_id"].notna()].copy()

# Localizar produtos repetidos dentro do mesmo pedido
repeated = valid[
    valid.duplicated(
        subset=["order_id", "item_id"],
        keep=False
    )
].sort_values(["order_id", "item_id"])

print("\n=== REGISTROS COM PRODUTOS REPETIDOS ===")
print(f"Total de linhas envolvidas: {len(repeated)}")

print("\nAmostra dos registros:")
print(repeated.head(30).to_string(index=False))

# Quantidade de pedidos envolvidos
print("\n=== PEDIDOS ENVOLVIDOS ===")
print(
    f"Pedidos com produtos repetidos: "
    f"{repeated['order_id'].nunique()}"
)

# Verificar se os IDs dos detalhes são diferentes
print("\n=== IDENTIFICADORES DOS REGISTROS ===")
print(
    f"IDs de detalhes duplicados: "
    f"{repeated['order_details_id'].duplicated().sum()}"
)

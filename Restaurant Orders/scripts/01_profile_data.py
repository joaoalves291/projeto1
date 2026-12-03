
from pathlib import Path
import pandas as pd

# Localização do projeto
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def profile_csv(file_path):
    """Analisa a estrutura e a qualidade inicial de um arquivo CSV."""

    df = pd.read_csv(file_path)

    print(f"\n{'=' * 50}")
    print(f"ARQUIVO: {file_path.name}")
    print(f"{'=' * 50}")

    print(f"\nDimensões: {df.shape[0]} linhas e {df.shape[1]} colunas")

    print("\nTipos de dados:")
    print(df.dtypes)

    print("\nValores ausentes:")
    print(df.isna().sum())

    print("\nDuplicatas completas:")
    print(df.duplicated().sum())

    print("\nAmostra dos registros:")
    print(df.head())

    return {
        "arquivo": file_path.name,
        "linhas": len(df),
        "colunas": len(df.columns),
        "duplicatas": int(df.duplicated().sum()),
        "valores_ausentes": int(df.isna().sum().sum())
    }


def main():
    csv_files = sorted(RAW_DIR.glob("*.csv"))

    if not csv_files:
        print("Nenhum arquivo CSV encontrado em data/raw.")
        return

    results = []

    for file_path in csv_files:
        results.append(profile_csv(file_path))

    report = pd.DataFrame(results)

    output_path = REPORT_DIR / "profile_summary.csv"
    report.to_csv(output_path, index=False)

    print(f"\nRelatório salvo em: {output_path}")


if __name__ == "__main__":
    main()

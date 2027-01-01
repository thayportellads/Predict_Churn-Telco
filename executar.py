"""Execute com python executar.py a partir da pasta do projeto."""
from pathlib import Path

from src.dados import carregar, por_contrato
from src.modelos import comparar


def main():
    dados = carregar()
    destino = Path(__file__).resolve().parent / "reports"
    destino.mkdir(exist_ok=True)
    for nome, tabela in [
        ("contratos", por_contrato(dados).reset_index()),
        ("modelos", comparar(dados)),
    ]:
        tabela.to_csv(destino / f"{nome}.csv", index=False, float_format="%.6f")
        print(tabela.to_string(index=False))


if __name__ == "__main__":
    main()

"""Leitura da planilha e seleção das informações disponíveis antes do churn."""
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

ARQUIVO = Path(__file__).resolve().parents[1] / "Telco_customer_churn.xlsx.zip"
NUMERICAS = ["Tenure Months", "Monthly Charges", "Total Charges"]
CATEGORICAS = [
    "Partner", "Dependents", "Phone Service", "Multiple Lines", "Internet Service",
    "Online Security", "Online Backup", "Device Protection", "Tech Support",
    "Streaming TV", "Streaming Movies", "Contract", "Paperless Billing", "Payment Method",
]
ALVO = "Churn Value"


def carregar(arquivo=ARQUIVO):
    with ZipFile(arquivo) as pacote:
        with pacote.open("Telco_customer_churn.xlsx") as planilha:
            dados = pd.read_excel(planilha, engine="openpyxl")
    if not dados["CustomerID"].is_unique:
        raise ValueError("Há clientes repetidos. Revise a divisão de treino e teste.")
    if set(dados[ALVO].unique()) != {0, 1}:
        raise ValueError("Churn Value deve conter apenas 0 e 1, sem valores ausentes.")
    for coluna in NUMERICAS:
        dados[coluna] = pd.to_numeric(dados[coluna].astype("string").str.strip().replace("", pd.NA))
    return dados


def por_contrato(dados):
    return dados.groupby("Contract")[ALVO].agg(
        clientes="size", cancelamentos="sum", taxa="mean"
    ).sort_values("taxa", ascending=False)


def separar(dados):
    # Lista explícita para impedir que rótulos, motivos e scores entrem no treino.
    return dados[NUMERICAS + CATEGORICAS], dados[ALVO]

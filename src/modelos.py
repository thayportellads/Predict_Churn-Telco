"""Comparação dos modelos com ajuste restrito ao conjunto de treino."""
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

from .dados import CATEGORICAS, NUMERICAS, separar

SEMENTE = 42


def comparar(dados):
    x, y = separar(dados)
    treino, teste, alvo, real = train_test_split(
        x, y, test_size=0.2, stratify=y, random_state=SEMENTE
    )
    preparo = ColumnTransformer([
        ("numeros", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERICAS),
        ("categorias", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
    ])
    modelos = [
        ("Regressão logística", LogisticRegression(max_iter=1000),
         {"logisticregression__C": [0.1, 1.0]}),
        ("Random Forest", RandomForestClassifier(n_estimators=100, random_state=SEMENTE),
         {"randomforestclassifier__max_depth": [6, 12]}),
        ("XGBoost", XGBClassifier(n_estimators=100, learning_rate=0.1, n_jobs=1,
                                  random_state=SEMENTE, tree_method="hist"),
         {"xgbclassifier__max_depth": [3, 5]}),
    ]
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMENTE)
    resultados = []
    for nome, modelo, grade in modelos:
        busca = GridSearchCV(make_pipeline(preparo, modelo), grade, cv=cv,
                             scoring="roc_auc", error_score="raise")
        busca.fit(treino, alvo)
        risco = busca.predict_proba(teste)[:, 1]
        previsto = risco >= 0.5
        vn, fp, fn, vp = confusion_matrix(real, previsto, labels=[0, 1]).ravel()
        resultados.append({
            "modelo": nome, "auc_validacao": busca.best_score_,
            "auc_teste": roc_auc_score(real, risco),
            "precisao": precision_score(real, previsto, zero_division=0),
            "recall": recall_score(real, previsto),
            "VP": vp, "FP": fp, "FN": fn, "VN": vn,
            "parametro": str(busca.best_params_),
        })
    return pd.DataFrame(resultados).sort_values("auc_validacao", ascending=False)

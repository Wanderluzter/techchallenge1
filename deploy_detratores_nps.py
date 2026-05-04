"""Deploy - Identificação de Detratores NPS

Pipeline de treinamento, registro e scoring batch do modelo
Random Forest (class_weight=balanced) para detecção de detratores.

Uso:
    python deploy_detratores_nps.py --mode train
    python deploy_detratores_nps.py --mode score --input novos_clientes.csv
"""

import argparse
import logging
from pathlib import Path

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, recall_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------
MODEL_NAME = "detratores_nps_rf"
EXPERIMENT_NAME = "/Users/leonardo.botelho@detran.sp.gov.br/detratores_nps"
DATA_PATH = "dataset.csv"
TEST_SIZE = 0.2
RANDOM_STATE = 42
ID_COLS = ["customer_id", "order_id"]
TARGET_COL = "nps_score"
NPS_RULES = {
    "Detractor": lambda s: s <= 6,
    "Passive": lambda s: (s >= 7) & (s <= 8),
    "Promoter": lambda s: s >= 9,
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------
def load_and_prepare(path: str) -> tuple[pd.DataFrame, np.ndarray, LabelEncoder]:
    """Carrega CSV, aplica encoding e retorna (X, y_encoded, encoder)."""
    df = pd.read_csv(path)
    log.info(f"Dataset carregado: {df.shape[0]} linhas, {df.shape[1]} colunas")

    # Classificação NPS
    conditions = [df[TARGET_COL] <= 6, df[TARGET_COL].between(7, 8), df[TARGET_COL] >= 9]
    df["nps_class"] = np.select(conditions, ["Detractor", "Passive", "Promoter"])

    # Preparação de features
    df = df.drop(columns=ID_COLS, errors="ignore")
    df = pd.get_dummies(df, columns=["customer_region"], dtype=int)

    X = df.drop(columns=[TARGET_COL, "nps_class"])
    y = df["nps_class"]

    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    return X, y_encoded, le


def build_model() -> RandomForestClassifier:
    """Instancia o modelo com os hiperparâmetros validados."""
    return RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )


# ---------------------------------------------------------------------------
# Pipeline de treinamento
# ---------------------------------------------------------------------------
def train() -> None:
    """Treina o modelo, loga métricas no MLflow e registra no Model Registry."""
    mlflow.set_experiment(EXPERIMENT_NAME)

    X, y, le = load_and_prepare(DATA_PATH)
    class_names = le.classes_
    det_idx = list(class_names).index("Detractor")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    model = build_model()

    with mlflow.start_run(run_name="rf_balanced") as run:
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        # Métricas
        det_recall = recall_score(y_test, y_pred, average=None)[det_idx]
        det_f1 = classification_report(y_test, y_pred, output_dict=True, target_names=class_names)
        n_det = (y_test == det_idx).sum()
        missed = int(n_det * (1 - det_recall))

        mlflow.log_params({
            "model_type": "RandomForest",
            "class_weight": "balanced",
            "n_estimators": 100,
            "test_size": TEST_SIZE,
        })
        mlflow.log_metrics({
            "det_recall": round(det_recall, 4),
            "det_f1": round(det_f1["Detractor"]["f1-score"], 4),
            "det_precision": round(det_f1["Detractor"]["precision"], 4),
            "accuracy": round(det_f1["accuracy"], 4),
            "detractors_missed": missed,
        })

        # Artefatos
        signature = mlflow.models.infer_signature(X_train, y_pred)
        mlflow.sklearn.log_model(
            model,
            artifact_path="model",
            signature=signature,
            input_example=X_train.head(3),
            registered_model_name=MODEL_NAME,
        )

        log.info(f"Run ID: {run.info.run_id}")
        log.info(f"Det. Recall: {det_recall:.1%} (perde {missed}/{n_det})")
        log.info(f"Modelo registrado como '{MODEL_NAME}'")

    print("\n" + classification_report(y_test, y_pred, target_names=class_names))


# ---------------------------------------------------------------------------
# Pipeline de scoring batch
# ---------------------------------------------------------------------------
def score(input_path: str, output_path: str | None = None) -> pd.DataFrame:
    """Carrega modelo do Registry e gera predições para novos dados."""
    log.info(f"Carregando modelo '{MODEL_NAME}' do Registry...")
    model_uri = f"models:/{MODEL_NAME}/latest"
    model = mlflow.sklearn.load_model(model_uri)

    df_raw = pd.read_csv(input_path)
    ids = df_raw[ID_COLS].copy() if all(c in df_raw.columns for c in ID_COLS) else None

    # Preparação (mesma do treino)
    df = df_raw.drop(columns=ID_COLS + [TARGET_COL, "nps_class"], errors="ignore")
    df = pd.get_dummies(df, columns=["customer_region"], dtype=int)

    # Predição + probabilidades
    predictions = model.predict(df)
    probas = model.predict_proba(df)

    le = LabelEncoder()
    le.classes_ = np.array(["Detractor", "Passive", "Promoter"])
    labels = le.inverse_transform(predictions)

    # Resultado
    result = pd.DataFrame({
        "pred_class": labels,
        "prob_detractor": probas[:, le.transform(["Detractor"])[0]].round(4),
        "is_detractor": (labels == "Detractor").astype(int),
    })

    if ids is not None:
        result = pd.concat([ids, result], axis=1)

    # Salvar
    if output_path is None:
        output_path = str(Path(input_path).stem) + "_scored.csv"
    result.to_csv(output_path, index=False)

    n_det = result["is_detractor"].sum()
    log.info(f"Scoring concluído: {len(result)} clientes, {n_det} detratores identificados")
    log.info(f"Resultado salvo em: {output_path}")
    return result


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Deploy Detratores NPS")
    parser.add_argument("--mode", choices=["train", "score"], required=True)
    parser.add_argument("--input", default=DATA_PATH, help="CSV para scoring")
    parser.add_argument("--output", default=None, help="CSV de saída")
    args = parser.parse_args()

    if args.mode == "train":
        train()
    elif args.mode == "score":
        score(args.input, args.output)

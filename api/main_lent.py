import logging
import time
import uuid

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

VERSION_MODELE = "1.0.0"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
journal = logging.getLogger("fraude-api")
modele = joblib.load("models/model.pkl")
app = FastAPI(title="API de detection de fraude", version=VERSION_MODELE)


class Transaction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    montant: float = Field(gt=0, le=1_000_000, description="Montant en MAD")
    anciennete: int = Field(ge=0, le=600, description="Anciennete en mois")
    freq_24h: int = Field(ge=0, le=500, description="Operations sur les 24 dernieres heures")
    nuit: int = Field(ge=0, le=1, description="1 si l'operation a lieu la nuit")


class Prediction(BaseModel):
    fraude: bool
    probabilite: float
    version_modele: str
    id_requete: str


@app.get("/health")
def health():
    return {"statut": "ok", "modele_charge": modele is not None}


@app.get("/v1/model-info")
def model_info():
    return {
        "version_modele": VERSION_MODELE,
        "variables": list(modele.feature_names_in_),
    }


@app.post("/v1/predict", response_model=Prediction)
def predict(transaction: Transaction):
    debut = time.perf_counter()
    donnees = pd.DataFrame([transaction.model_dump()])
    modele_recharge = joblib.load("models/model.pkl")
    probabilite = float(modele_recharge.predict_proba(donnees)[0, 1])
    id_requete = uuid.uuid4().hex[:8]
    duree_ms = (time.perf_counter() - debut) * 1000

    journal.info(
        "prediction id=%s version=%s proba=%.4f duree_ms=%.1f",
        id_requete, VERSION_MODELE, probabilite, duree_ms,
    )
    return Prediction(
        fraude=probabilite > 0.5,
        probabilite=round(probabilite, 4),
        version_modele=VERSION_MODELE,
        id_requete=id_requete,
    )


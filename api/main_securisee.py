import os
from collections import deque
from secrets import compare_digest
from threading import Lock
from time import monotonic

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader

from .main import VERSION_MODELE, Prediction, health, model_info, predict

CLE_API = os.environ["API_KEY"].encode("utf-8")
LIMITE = int(os.getenv("LIMITE_PAR_MINUTE", "60"))

app = FastAPI(title="API de detection de fraude", version=VERSION_MODELE)
schema_cle = APIKeyHeader(name="X-API-Key", auto_error=False)
appels = deque()
verrou = Lock()


def verifier_cle(cle: str | None = Security(schema_cle)) -> None:
    if cle is None or not compare_digest(cle.encode("utf-8"), CLE_API):
        raise HTTPException(
            status_code=401,
            detail="Cle d'API absente ou invalide",
            headers={"WWW-Authenticate": "APIKey"},
        )


def limiter_debit(_: None = Depends(verifier_cle)) -> None:
    with verrou:
        maintenant = monotonic()
        while appels and maintenant - appels[0] >= 60:
            appels.popleft()
        if len(appels) >= LIMITE:
            raise HTTPException(status_code=429, detail="Trop de requetes")
        appels.append(maintenant)


protection = [Depends(limiter_debit)]
app.add_api_route("/health", health, methods=["GET"])
app.add_api_route("/v1/model-info", model_info, methods=["GET"], dependencies=protection)
app.add_api_route(
    "/v1/predict", predict, methods=["POST"],
    response_model=Prediction, dependencies=protection,
)

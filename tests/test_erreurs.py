from collections import deque
from importlib import import_module

from fastapi.testclient import TestClient


def test_erreur_interne_generique(monkeypatch):
    cle = "cle-fictive-pytest"
    monkeypatch.setenv("API_KEY", cle)
    api = import_module("api.main_securisee")
    coeur = import_module("api.main")

    monkeypatch.setattr(api, "CLE_API", cle.encode("utf-8"))
    monkeypatch.setattr(api, "appels", deque())

    def prediction_en_panne(_):
        raise RuntimeError("MARQUEUR_INTERNE_DU_TEST")

    monkeypatch.setattr(coeur.modele, "predict_proba", prediction_en_panne)
    transaction = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}

    with TestClient(api.app, raise_server_exceptions=False) as client:
        reponse = client.post(
            "/v1/predict", json=transaction, headers={"X-API-Key": cle}
        )

    assert reponse.status_code == 500
    assert reponse.text == "Internal Server Error"

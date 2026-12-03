from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)
BENALI = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}


def test_health():
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json()["modele_charge"] is True


def test_prediction_benali():
    reponse = client.post("/v1/predict", json=BENALI)
    assert reponse.status_code == 200
    assert reponse.json()["probabilite"] == 0.8899
    assert reponse.json()["version_modele"] == "1.0.0"


def test_montant_negatif():
    reponse = client.post("/v1/predict", json=dict(BENALI, montant=-5))
    assert reponse.status_code == 422


def test_champ_manquant():
    corps = {champ: valeur for champ, valeur in BENALI.items() if champ != "nuit"}
    reponse = client.post("/v1/predict", json=corps)
    assert reponse.status_code == 422


def test_champ_inconnu():
    reponse = client.post("/v1/predict", json=dict(BENALI, pays="MA"))
    assert reponse.status_code == 422

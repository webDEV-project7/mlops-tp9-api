from collections import deque
from importlib import import_module

import pytest
from fastapi import HTTPException


def test_quota_et_renouvellement(monkeypatch):
    monkeypatch.setenv("API_KEY", "cle-fictive-pytest")
    api = import_module("api.main_securisee")

    monkeypatch.setattr(api, "LIMITE", 2)
    monkeypatch.setattr(api, "appels", deque())
    horloge = [100.0]
    monkeypatch.setattr(api, "monotonic", lambda: horloge[0])

    api.limiter_debit(None)
    api.limiter_debit(None)

    with pytest.raises(HTTPException) as erreur:
        api.limiter_debit(None)
    assert erreur.value.status_code == 429

    horloge[0] += 60
    api.limiter_debit(None)
    assert len(api.appels) == 1

from concurrent.futures import ThreadPoolExecutor
from statistics import median, quantiles
from time import perf_counter
import sys

import requests

port, nombre, clients = map(int, sys.argv[1:])
url = f"http://127.0.0.1:{port}/v1/predict"
transaction = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}


def mesurer(_):
    debut = perf_counter()
    reponse = requests.post(url, json=transaction, timeout=30)
    reponse.raise_for_status()
    return (perf_counter() - debut) * 1000


debut = perf_counter()
with ThreadPoolExecutor(max_workers=clients) as groupe:
    latences = list(groupe.map(mesurer, range(nombre)))

debit = nombre / (perf_counter() - debut)
p95 = quantiles(latences, n=100, method="inclusive")[94]
print(f"{nombre} requetes, {clients} client(s) : {debit:.1f} req/s")
print(f"Mediane : {median(latences):.1f} ms | p95 : {p95:.1f} ms")

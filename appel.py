import sys

import requests


def valeur(texte):
    for conversion in (int, float):
        try:
            return conversion(texte)
        except ValueError:
            pass
    return texte


methode = sys.argv[1].upper()
url = sys.argv[2]
arguments = sys.argv[3:]
entetes = {}

if "--cle" in arguments:
    position = arguments.index("--cle")
    entetes["X-API-Key"] = arguments[position + 1]
    arguments = arguments[:position] + arguments[position + 2:]

corps = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}
for argument in arguments:
    champ, texte = argument.split("=", 1)
    corps[champ] = valeur(texte)

reponse = requests.request(
    methode,
    url,
    headers=entetes,
    json=corps if methode == "POST" else None,
    timeout=10,
    verify="certs/client.pem",
)
print(reponse.status_code, reponse.reason)
print(reponse.text[:400])

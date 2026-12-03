# TP09 – Bilan de l’API REST de détection de fraude

Le modèle du TP02 est une forêt aléatoire de 300 arbres, de profondeur maximale 12. Pour la transaction de Mme Benali, l’API versionnée renvoie une probabilité de **0,8899** et une décision `fraude: true` au seuil de **0,5**. Les **cinq tests fonctionnels** du TP ont réussi.

## Mesures de performance

| Configuration | Charge | Débit (req/s) | Médiane (ms) | p95 (ms) |
|---|---|---:|---:|---:|
| Modèle chargé au démarrage | 200 requêtes, 1 client | 25,2 | 39,0 | 56,7 |
| Modèle rechargé à chaque appel | 200 requêtes, 1 client | 7,6 | 115,5 | 201,8 |
| Un processus Uvicorn | 400 requêtes, 20 clients | À relever | 668,6 | 902,7 |
| Deux processus Uvicorn | 400 requêtes, 20 clients | 52,1 | 377,9 | 567,9 |

Le rechargement ajoute **76,5 ms** à la médiane, soit une multiplication par **2,96**. Le chargement au démarrage permet un débit **3,32 fois** supérieur dans le même essai. Avec deux processus, la médiane baisse de **43,5 %** et le p95 de **37,1 %** sur l’essai à 20 clients.

## Contrôles de sécurité

La colonne « Brouillon » décrit le comportement présenté dans l’énoncé. La colonne « API sécurisée » reprend les résultats relevés pendant le TP et précise les vérifications encore à documenter.

| Pratique | Brouillon décrit dans l’énoncé | API sécurisée |
|---|---|---|
| HTTPS | Le transport HTTP expose les en-têtes à la lecture sur le réseau. | **TLS 1.3** négocié avec `TLS_AES_256_GCM_SHA384`. Le certificat a été validé pour `localhost`. |
| Clé d’API | La clé d’exemple est faible et inscrite dans le code. | **401** sans clé, **401** avec une clé incorrecte, **200** avec la clé valide. Probabilité **0,8899**. |
| Secrets | La configuration décrite inscrit une clé dans l’image. | Le contrôle Docker a confirmé l’absence de `API_KEY`, de `.env` et de `certs` dans l’image construite. |
| Validation | Les données sont traitées sans schéma d’entrée. | **Six réponses 422** pour un montant négatif, un indicateur de nuit hors bornes, un montant trop élevé, un champ inconnu, un montant textuel et un champ obligatoire absent. |
| Limite de débit | Le brouillon fonctionne sans quota. | Test local avec quota de deux appels : le troisième déclenche **429**. Après 60 secondes simulées, un appel est de nouveau accepté. |
| Erreurs discrètes | Le mode de débogage peut renvoyer une trace détaillée au client. | Une panne simulée dans le middleware configuré renvoie **500** avec le texte générique `Internal Server Error`. |
| Privilèges du conteneur | Le service décrit tourne avec l’utilisateur root. | L’image construite a passé le contrôle **non-root**. Relever la sortie de `whoami` et du contrôle d’écriture sur `models/` pour la capture. |
| Journal | Le journal du brouillon inclut la clé et les champs de la transaction. | Les lignes de prédiction enregistrent l’identifiant, la version, la probabilité et la durée. Relever une ligne du conteneur et la rapprocher de l’identifiant de la réponse JSON. |

## Réponses aux questions

### 1. Flask 500 et FastAPI 422

Pour `montant=abc`, le **422** de FastAPI est le plus utile au développeur du client. La réponse JSON localise l’erreur à `body.montant` et précise que la valeur doit être numérique. Le **500** de Flask signale que l’application a rencontré une erreur pendant le traitement.

### 2. Codes 404, 405 et 422

| Code | Signification | Cas observé |
|---|---|---|
| 404 | Route introuvable | `POST /predict` sur l’API versionnée |
| 405 | Méthode non autorisée pour la route | `GET /v1/predict` |
| 422 | Entrée rejetée par le schéma | `POST /v1/predict` avec `montant=-5` ou un champ supplémentaire |

### 3. Chargement unique

Les médianes sont **39,0 ms** avec un chargement au démarrage et **115,5 ms** avec un rechargement à chaque appel. Leur rapport vaut **2,96**. Les tests fonctionnels vérifient le contenu des réponses et les codes HTTP. Un test de performance avec un seuil sur la médiane ou le p95, dans des conditions de charge fixes, permet de détecter cette régression.

### 4. Plusieurs processus

Le débit à deux processus est de **52,1 req/s**. Le débit à un processus reste à relever. Le facteur de gain du débit se calcule par **52,1 ÷ débit à un processus**. Le compteur du quota est conservé en mémoire dans chaque processus. Avec deux workers, chacun applique son propre quota de 60 requêtes par minute. Un quota commun nécessite un compteur partagé ou un limiteur placé en amont.

### 5. HTTPS et clé d’API

En HTTP, un en-tête contenant une clé est transmis en clair, quelle que soit la longueur de la clé. On combine **HTTPS**, qui protège les données pendant le transport, et une **clé d’API forte**, qui authentifie l’appel.

### 6. Contrôle des tentatives d’authentification

Appliquer une limite aux requêtes non authentifiées avant la vérification de la clé, par exemple dans une passerelle d’API. Les échecs `401` doivent compter dans ce quota. Conserver aussi le quota des requêtes authentifiées et suivre les échecs répétés dans le journal.

### 7. Rôle de `.env`

`.gitignore` écarte le fichier du suivi Git. `.dockerignore` l’écarte du contexte de construction Docker. En production, un gestionnaire de secrets fournit la clé au service à l’exécution.

### 8. Valeur de nuit hors domaine

Une valeur telle que `nuit=7` viole la définition de la variable. Un calcul qui accepte cette valeur peut produire une probabilité plausible et conduire à une mauvaise décision. Un **422** permet de corriger l’entrée avant la prédiction.

### 9. Code et déploiement

| Pratique | Où elle est mise en œuvre |
|---|---|
| HTTPS | Serveur et déploiement TLS |
| Clé d’API | Vérification dans le code, provisionnement de la clé au déploiement |
| Secrets | Lecture de la configuration par l’API et injection au démarrage |
| Validation | Schéma Pydantic dans le code |
| Limite de débit | Code pour le quota local, passerelle ou compteur partagé pour un quota commun |
| Erreurs discrètes | Gestion des exceptions et configuration du mode de débogage |
| Exécution sans privilèges | Configuration de l’utilisateur du conteneur |
| Journal | Sélection des champs dans le code, collecte et accès au journal au déploiement |

[Énoncé du TP09 Windows](https://chatgpt.com/library?file_id=libfile_5c507154a4a48191bfa64c4a8672b1cd&account_id=personal)

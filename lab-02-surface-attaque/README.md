# Lab 02 — Détection de dérive de la surface d'attaque

## Objectif

Vérifier automatiquement que les ports exposés par une machine correspondent à une référence validée (baseline), et alerter si un service est exposé par erreur.

## Fonctionnement

1. `nmap` scanne la cible (sortie XML).
2. Le script compare les ports ouverts aux ports autorisés de `baseline.json`.
3. Il écrit un rapport JSON et renvoie un code de sortie exploitable en CI.

| Code | Signification |
| --- | --- |
| 0 | Conforme à la baseline |
| 1 | Dérive : port(s) ouvert(s) non prévu(s) |
| 2 | Erreur (nmap absent, baseline invalide, entrée refusée) |

## Utilisation

    sudo apt install -y nmap
    ./surface_check.py --baseline baseline.json --ports 1-10000 -o rapport.json

Exemple de `baseline.json` :

    { "cible": "127.0.0.1", "ports_autorises": [8080, 6379] }

## Vérification

Avec nginx (8080) et redis (6379) en conteneur, le script renvoie 0. Après ajout d'un PostgreSQL non prévu (5432) :

    !! 5432/tcp  postgresql
    ALERTE : port(s) non prévu(s) dans la baseline : [5432]

Code de sortie : 1.

## Choix de sécurité

- Arguments passés à `nmap` sous forme de liste, sans `shell=True` : pas d'injection de commande.
- Plage de ports validée par expression régulière et bornes 1–65535.
- Baseline versionnée dans Git : ouvrir un port impose une PR, donc une trace et une validation.

# Lab 07 — Image Docker durcie

## Objectif

Transformer l'image naïve d'une API Spring Boot en une image légère, non-root et vérifiable.
Code et Dockerfiles : [`api-livraisons/`](../api-livraisons).

## Résultat

| | Naïve (`Dockerfile.naif`) | Finale (`Dockerfile`) |
| --- | --- | --- |
| Taille décompressée | 609 Mo | **94 Mo** (−85 %) |
| Taille téléchargée | 313 Mo | **64 Mo** (−80 %) |
| Utilisateur | root | **10001** |
| Compilateur, Maven, code source | Présents | **Absents** |
| Contrôle de santé | Non | **Oui** |

## Choix de sécurité

| Choix | Pourquoi |
| --- | --- |
| Build multi-stage | Les outils de compilation ne sont pas livrés |
| Java réduit avec `jlink` | Moins de code embarqué, surface d'attaque réduite |
| `USER 10001`, fichiers appartenant à root | L'API ne peut pas modifier son propre code |
| Images de base figées par digest | Build reproductible, pas de changement surprise |
| `.dockerignore` | Ni secrets ni historique Git envoyés au build |

## Utilisation

    cd api-livraisons
    docker build -t api-livraisons:1.0 .
    docker run -d --rm --name api -p 127.0.0.1:8080:8080 api-livraisons:1.0
    curl localhost:8080/api/livraisons

## Vérification

    docker exec api id                  # uid=10001
    docker exec api touch /app/test     # Permission denied
    docker ps --filter name=api         # (healthy)

## Limite connue

Une image figée ne reçoit pas les correctifs seule : il faut mettre à jour les digests et reconstruire.

# Lab 03 — Plan d'adressage d'un VPC vérifié par le code

## Objectif

Concevoir le découpage réseau d'un VPC AWS selon l'architecture standard à trois niveaux, puis vérifier automatiquement ses règles (*policy as code*) avant toute ligne de Terraform.

## Le plan

VPC `10.0.0.0/16`, 2 zones de disponibilité, 3 niveaux. Le troisième octet indique le niveau : 0–9 public, 10–19 app, 20–29 data.

| Nom | Zone | CIDR | IP utilisables (AWS) | Rôle |
| --- | --- | --- | --- | --- |
| public-a | a | 10.0.0.0/24 | 251 | Load balancer, NAT Gateway |
| public-b | b | 10.0.1.0/24 | 251 | Load balancer, NAT Gateway |
| app-a | a | 10.0.10.0/24 | 251 | API Spring Boot |
| app-b | b | 10.0.11.0/24 | 251 | API Spring Boot |
| data-a | a | 10.0.20.0/24 | 251 | PostgreSQL, Redis |
| data-b | b | 10.0.21.0/24 | 251 | PostgreSQL, Redis |

AWS réserve 5 adresses par sous-réseau : 256 − 5 = 251 utilisables par `/24`. Les plages libres (2–9, 12–19, 22–29) laissent de la place pour une 3e zone.

| Niveau | Route vers Internet | Accès autorisé |
| --- | --- | --- |
| Public | `0.0.0.0/0` → Internet Gateway | Internet → load balancer (443) |
| App | `0.0.0.0/0` → NAT Gateway (sortie seulement) | Load balancer → API |
| Data | Aucune | API → base (5432, 6379) |

Défense en profondeur : depuis Internet, la base de données n'est jamais joignable directement.

## Fichiers

- `subnets.json` : le plan, au format machine, réutilisé en phase 3 par Terraform.
- `check_plan.py` : vérifie les règles du plan.

## Vérification

    ./check_plan.py subnets.json

| Règle vérifiée | Exemple d'échec |
| --- | --- |
| Chaque sous-réseau est inclus dans le VPC | `10.1.21.0/24` hors de `10.0.0.0/16` |
| Aucun chevauchement entre sous-réseaux | `10.0.10.0/24` et `10.0.10.128/25` |
| Chaque niveau existe dans chaque zone | Pas de sous-réseau public en zone b |

| Code | Signification |
| --- | --- |
| 0 | Plan valide |
| 1 | Plan invalide (règle non respectée) |
| 2 | Fichier illisible ou mal formé (CIDR invalide, champ manquant) |

## Notions clés

- Notation CIDR : un `/n` contient 2^(32 − n) adresses.
- Un sous-réseau est public ou privé selon sa **table de routage**, pas selon son adresse.
- Dans un VPC, les sous-réseaux communiquent entre eux par défaut : l'isolement entre niveaux repose sur les **Security Groups**.

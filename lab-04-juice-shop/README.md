# Lab 04 — OWASP Juice Shop

## Objectif

Explorer une application web volontairement vulnérable (OWASP Juice Shop) pour comprendre,
de l'intérieur, les failles que les scanners SAST et DAST détecteront en phase 2, et savoir
expliquer leur correction côté développeur.

## Mise en place sécurisée

| Réflexe | Commande | Pourquoi |
| --- | --- | --- |
| Image figée par digest | `...@sha256:<digest>` | On sait exactement quelle version tourne (supply chain, A03) |
| Port lié à localhost | `-p 127.0.0.1:3000:3000` | L'app vulnérable n'est joignable que depuis le PC (A02) |

    docker run -d --name juice-shop -p 127.0.0.1:3000:3000 bkimminich/juice-shop@sha256:<digest>

## Défis étudiés et corrections

| Défi | Catégorie OWASP 2025 | Cause | Correction côté développeur |
| --- | --- | --- | --- |
| Accès à une page non liée au menu | A01 Broken Access Control | Contrôle d'accès décidé côté client | Vérifier l'autorisation côté serveur, refus par défaut (Spring Security) |
| Contournement du formulaire de connexion | A05 Injection (SQL) | Requête SQL construite par concaténation | Requêtes paramétrées (Spring Data JPA, `:param`) |
| Code interprété via le champ de recherche | A05 Injection (XSS) | HTML réinjecté brut, protection du framework contournée | Encodage des sorties ; ne jamais contourner l'échappement du framework ; CSP |

Constat transverse : dans chaque cas, une donnée utilisateur a été traitée comme du code.
La défense commune est de séparer strictement code et données, et de décider la sécurité côté serveur.

## Notions clés

- Security through obscurity is not security : cacher un lien ne protège pas une page.
- Un message d'erreur trop détaillé est déjà une faille (A10) : renvoyer un message générique.
- Les frameworks modernes protègent par défaut ; la plupart des XSS viennent d'un contournement explicite.

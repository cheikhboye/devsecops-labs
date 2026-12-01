# Lab 01 — Git sécurisé : commits signés et branche protégée

## Objectif

Configurer un dépôt Git comme dans une équipe professionnelle :
- chaque commit est **signé** et vérifiable ;
- personne, moi compris, ne peut modifier `main` sans passer par une pull request.

## Environnement

Windows 11 + WSL2 (Ubuntu 24.04), Git, OpenSSH, GitHub (compte `cheikhboye`).

## Ce que j'ai mis en place

### 1. Clé SSH Ed25519

    ssh-keygen -t ed25519 -C "wsl-acer-devsecops"

Une seule clé, déclarée deux fois sur GitHub : **Authentication key** (push/pull) et **Signing key** (vérification des commits).

Pourquoi Ed25519 plutôt que RSA : clé courte (256 bits, soit environ 128 bits de sécurité, comparable à RSA 3072), signatures rapides et déterministes, donc indépendantes de la qualité du générateur aléatoire.

À la première connexion, j'ai comparé l'empreinte du serveur GitHub à celle publiée dans la documentation officielle avant de l'accepter : c'est la protection contre une attaque de l'homme du milieu.

### 2. Signature des commits avec SSH

    git config --global gpg.format ssh
    git config --global user.signingkey ~/.ssh/id_ed25519.pub
    git config --global commit.gpgsign true
    git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers

### 3. Protection de `main` (ruleset `protect-main`)

| Règle | Effet |
| --- | --- |
| Pull request obligatoire (0 approbation) | Aucun push direct sur `main` |
| Commits signés obligatoires | Seuls les commits « Verified » passent |
| Force push bloqué | L'historique ne peut pas être réécrit |
| Suppression interdite | `main` ne peut pas être supprimée |
| Historique linéaire + Squash uniquement | Un commit propre par fonctionnalité |

## Tests réalisés

| Test | Attendu | Obtenu |
| --- | --- | --- |
| Push direct sur `main` | Refusé | `GH013: Repository rule violations` ✅ |
| Commit signé avec une clé non déclarée en Signing key | Refusé | `Commits must have verified signatures` ✅ |
| Commit signé via une PR | Accepté | Badge **Verified** ✅ |

![Push refusé]<img width="1953" height="766" alt="Capture d&#39;écran 2026-12-01 000805" src="https://github.com/user-attachments/assets/563d5a8c-9a62-4cc9-affc-58711c2e5c5b" />

![Signature vérifiée en local]<img width="1888" height="392" alt="Capture d&#39;écran 2026-12-01 000950" src="https://github.com/user-attachments/assets/ed980790-4868-43d5-b9cc-6b65da063450" />

![Commit Verified sur GitHub]<img width="2005" height="1422" alt="Capture d&#39;écran 2026-12-01 001526" src="https://github.com/user-attachments/assets/640a709b-2123-4906-8b29-2e4720c38916" />


## Problèmes rencontrés et solutions

- **`Repository not found`** : le dépôt n'existait pas sur GitHub. Git ne crée pas le dépôt distant.
- **`No signature` sur le premier commit** : il avait été créé avant l'activation de la signature. Corrigé avec `git commit --amend -S` et `git push --force-with-lease`, avant d'activer la protection.
- **Commit rejeté malgré une signature locale valide** : la clé n'était déclarée qu'en « Authentication key ». L'ajouter en « Signing key » a résolu le problème.

## Ce que j'ai appris

- **Authentification ≠ signature** : prouver qui se connecte et prouver qui a écrit le code sont deux usages distincts.
- Les commits signés apportent **intégrité** et **non-répudiation** (domaine cryptographie de Security+).
- Une règle de protection s'applique aussi à l'administrateur : c'est la **séparation des tâches** appliquée au code.
- `--force-with-lease` plutôt que `--force` : il n'écrase pas un travail distant inattendu.

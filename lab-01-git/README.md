# Lab 01 — Git sécurisé : commits signés et branche protégée

## Objectif

Configurer un dépôt comme dans une équipe professionnelle : chaque commit est signé et vérifiable, et `main` ne se modifie que par pull request.

## Environnement

Windows 11 + WSL2 (Ubuntu 24.04), Git, OpenSSH, GitHub.

## Étapes

### 1. Clé SSH Ed25519

    ssh-keygen -t ed25519 -C "wsl-acer-devsecops"

Clé déclarée sur GitHub en **Authentication key** et en **Signing key**.

### 2. Identité et signature des commits

    git config --global user.email "<id>+<user>@users.noreply.github.com"
    git config --global gpg.format ssh
    git config --global user.signingkey ~/.ssh/id_ed25519.pub
    git config --global commit.gpgsign true
    git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers

L'adresse noreply de GitHub évite d'exposer un e-mail personnel dans l'historique public.

### 3. Protection de `main` (ruleset)

| Règle | Effet |
| --- | --- |
| Pull request obligatoire | Aucun push direct sur `main` |
| Commits signés obligatoires | Seuls les commits « Verified » passent |
| Force push bloqué, suppression interdite | Historique non réécrivable |
| Historique linéaire, Squash uniquement | Un commit propre par fonctionnalité |

## Vérification

    git log --show-signature -1     # Good "git" signature
    git push origin main            # refusé : GH013, PR obligatoire

Sur GitHub, chaque commit fusionné affiche le badge **Verified**.

## Notions clés

- **Authentification ≠ signature** : prouver qui se connecte et prouver qui a écrit le code.
- Signature des commits = **intégrité** et **non-répudiation**.
- Protection de branche = **séparation des tâches** appliquée au code, administrateur compris.

#!/usr/bin/env python3
"""Vérifie un plan d'adressage VPC : structure, inclusion, chevauchements, couverture.

Codes de sortie : 0 = plan valide, 1 = plan invalide, 2 = fichier illisible ou mal formé.
"""

import ipaddress
import json
import sys
from itertools import combinations


def charger_plan(chemin):
    """Lit le JSON, vérifie la structure et convertit chaque CIDR en objet réseau."""
    with open(chemin, encoding="utf-8") as f:
        plan = json.load(f)
    verifier_champs(plan, {"vpc_cidr", "zones", "tiers", "subnets"}, "le plan")
    plan["vpc"] = ipaddress.ip_network(plan["vpc_cidr"])
    for s in plan["subnets"]:
        verifier_champs(s, {"name", "az", "tier", "cidr"}, s.get("name", "un sous-réseau"))
        s["net"] = ipaddress.ip_network(s["cidr"])  # ValueError si le CIDR est mal formé
    return plan


def verifier_champs(objet, attendus, nom):
    manquants = attendus - objet.keys()
    if manquants:
        raise KeyError(f"champ(s) manquant(s) dans {nom} : {sorted(manquants)}")


def trouver_erreurs(plan):
    """Renvoie la liste de toutes les règles d'architecture non respectées."""
    subnets = plan["subnets"]
    erreurs = [f"{s['name']} ({s['cidr']}) sort du VPC {plan['vpc']}"
               for s in subnets if not s["net"].subnet_of(plan["vpc"])]
    erreurs += [f"{a['name']} ({a['cidr']}) chevauche {b['name']} ({b['cidr']})"
                for a, b in combinations(subnets, 2) if a["net"].overlaps(b["net"])]
    presents = {(s["tier"], s["az"]) for s in subnets}
    erreurs += [f"sous-réseau manquant pour ({tier}, {zone})"
                for tier in plan["tiers"] for zone in plan["zones"]
                if (tier, zone) not in presents]
    return erreurs


def main():
    chemin = sys.argv[1] if len(sys.argv) > 1 else "subnets.json"
    try:
        plan = charger_plan(chemin)
    except (OSError, ValueError, KeyError, TypeError) as erreur:
        print(f"ERREUR fichier ({type(erreur).__name__}) : {erreur}", file=sys.stderr)
        return 2

    for s in plan["subnets"]:
        print(f"  {s['name']:<10} {s['cidr']:<15} {s['net'].num_addresses - 5:>4} IP utilisables (AWS)")

    erreurs = trouver_erreurs(plan)
    if erreurs:
        print("\nPLAN INVALIDE :", *erreurs, sep="\n  - ")
        return 1
    print("\nPlan valide.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

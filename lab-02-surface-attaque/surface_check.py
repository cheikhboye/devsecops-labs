#!/usr/bin/env python3
"""Détection de dérive de la surface d'attaque.

Lance nmap sur une cible, compare les ports ouverts à une baseline
et renvoie un code de sortie exploitable par un pipeline CI :
  0 = conforme, 1 = port(s) inattendu(s), 2 = erreur d'exécution.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import ipaddress
from datetime import datetime, timezone

CODE_OK, CODE_DERIVE, CODE_ERREUR = 0, 1, 2
PLAGE_VALIDE = re.compile(r"^\d{1,5}(-\d{1,5})?$")


def lire_arguments():
    parser = argparse.ArgumentParser(description="Compare les ports ouverts d'une cible à une baseline.")
    parser.add_argument("--baseline", required=True, help="Fichier JSON des ports autorisés")
    parser.add_argument("--ports", default="1-1024", help="Plage de ports, ex. 1-10000 (défaut : 1-1024)")
    parser.add_argument("-o", "--output", default="rapport.json", help="Fichier du rapport JSON")
    return parser.parse_args()


def valider_plage(plage):
    """Refuse toute valeur qui n'est pas une plage de ports (protège l'appel à nmap)."""
    if not PLAGE_VALIDE.match(plage):
        raise ValueError(f"plage de ports invalide : {plage!r}")
    bornes = [int(p) for p in plage.split("-")]
    if not all(1 <= b <= 65535 for b in bornes) or bornes != sorted(bornes):
        raise ValueError(f"plage hors limites ou inversée : {plage!r}")


def charger_baseline(chemin):
    with open(chemin, encoding="utf-8") as f:
        baseline = json.load(f)
    if "cible" not in baseline or "ports_autorises" not in baseline:
        raise ValueError("la baseline doit contenir 'cible' et 'ports_autorises'")
    # La cible doit être une adresse IP : une valeur comme "--script=..." serait
    # sinon lue par nmap comme une option (injection d'arguments, CWE-88).
    cible = str(ipaddress.ip_address(baseline["cible"]))
    ports = baseline["ports_autorises"]
    if not all(isinstance(p, int) and 1 <= p <= 65535 for p in ports):
        raise ValueError("ports_autorises doit contenir des entiers entre 1 et 65535")
    return cible, set(ports)


def lancer_nmap(cible, plage):
    """Exécute nmap et renvoie sa sortie XML.

    Les arguments sont passés en liste, sans shell=True : aucune
    valeur ne peut être interprétée comme une commande (pas d'injection).
    """
    if shutil.which("nmap") is None:
        raise RuntimeError("nmap introuvable : sudo apt install -y nmap")
    commande = ["nmap", "-Pn", "-oX", "-", "-p", plage, cible]
    resultat = subprocess.run(commande, capture_output=True, text=True, timeout=600)
    if resultat.returncode != 0:
        raise RuntimeError(f"nmap a échoué : {resultat.stderr.strip()}")
    return resultat.stdout


def extraire_ports_ouverts(xml_nmap):
    """Renvoie {port: service} pour chaque port à l'état 'open'."""
    racine = ET.fromstring(xml_nmap)
    ouverts = {}
    for port in racine.iter("port"):
        etat = port.find("state")
        if etat is not None and etat.get("state") == "open":
            service = port.find("service")
            nom = service.get("name", "inconnu") if service is not None else "inconnu"
            ouverts[int(port.get("portid"))] = nom
    return ouverts


def main():
    args = lire_arguments()
    try:
        valider_plage(args.ports)
        cible, autorises = charger_baseline(args.baseline)
        debut = datetime.now(timezone.utc)
        ouverts = extraire_ports_ouverts(lancer_nmap(cible, args.ports))
    except (OSError, ValueError, RuntimeError, ET.ParseError, subprocess.TimeoutExpired) as erreur:
        print(f"ERREUR : {erreur}", file=sys.stderr)
        return CODE_ERREUR

    inattendus = sorted(set(ouverts) - autorises)
    absents = sorted(autorises - set(ouverts))
    rapport = {
        "cible": cible,
        "date": debut.isoformat(timespec="seconds"),
        "plage": args.ports,
        "ports_ouverts": [{"port": p, "service": s} for p, s in sorted(ouverts.items())],
        "ports_inattendus": inattendus,
        "ports_autorises_absents": absents,
        "statut": "derive" if inattendus else "conforme",
    }
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=2, ensure_ascii=False)

    print(f"Cible : {cible} | ports {args.ports} | {len(ouverts)} ouvert(s)")
    for p, s in sorted(ouverts.items()):
        marque = "OK " if p in autorises else "!! "
        print(f"  {marque}{p}/tcp  {s}")
    if absents:
        print(f"Info : ports autorisés mais fermés : {absents}")
    if inattendus:
        print(f"ALERTE : port(s) non prévu(s) dans la baseline : {inattendus}")
        return CODE_DERIVE
    print("Conforme à la baseline.")
    return CODE_OK


if __name__ == "__main__":
    sys.exit(main())

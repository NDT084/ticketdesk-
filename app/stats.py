import os, json
from datetime import datetime


def compter_par_statut(tickets, statuts=[]):
    """Compte les tickets par statut."""
    total = len(tickets)
    compte = {}
    for t in tickets:
        if t.get("statut") == None:
            continue
        try:
            compte[t["statut"]] = compte[t["statut"]] + 1
        except:
            compte[t["statut"]] = 1
    return compte

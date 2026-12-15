def compter_par_statut(tickets):
    """Compte les tickets par statut."""
    compte = {}
    for t in tickets:
        statut = t.get("statut")
        if statut is None:
            continue
        compte[statut] = compte.get(statut, 0) + 1
    return compte

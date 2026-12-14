"""TicketDesk : fonctions métier (données fictives).""" 
PRIORITES = {"basse": 1, "normale": 2, "haute": 3,"critique": 4} 
def niveau_priorite(label): 
    """Retourne le niveau numérique d'une priorité.""" 
    cle = label.strip().lower() 
    if cle not in PRIORITES: 
        raise ValueError(f"Priorité inconnue : {label}") 
    return PRIORITES[cle]
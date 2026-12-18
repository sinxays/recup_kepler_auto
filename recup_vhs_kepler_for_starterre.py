from definitions_api_kepler import get_token, recup_vhs_for_starterre,truncate_table_vehicule_kepler

import json


environnement = 'prod'


# liste des CVOS
parc_array = ["CVO BOURGES", "CVO CLERMONT FERRAND","CVO ORLEANS sud", "CVO TROYES", "CVO ARRIVAGE", "CVO MASSY", "CVO DREUX","CVO CHARTRES","BCA","EN ATTENTE"]
# parc_array = ["LES GRANDES OCCASIONS BOURGES", "LES GRANDES OCCASIONS CLERMONT-FERRAND",
#               "LES GRANDES OCCASIONS ORLEANS", "LES GRANDES OCCASIONS TROYES", "LES GRANDES OCCASIONS MASSY", 
#               "LES GRANDES OCCASIONS DREUX","LES GRANDES OCCASIONS CHARTRES","LES GRANDES OCCASIONS RAMBOUILLET"]
parc_array = ["EN ATTENTE"]

nb_vhs_total = 0
all_vehicles_parc = []

nbr_vh_cree_starterre = 0

# truncate_table_vehicule_kepler()

for parc in parc_array:

    result = recup_vhs_for_starterre(parc)
    
    nb_vhs_result = result[0]
    result_json = result[1]

    all_vehicles_parc.extend(result_json)
    nb_vhs_total += nb_vhs_result
    print(f"Nombre total de véhicules trouvés pour {parc} ==> {nb_vhs_result}")

    print("======================================================")

with open(f"stock_vhs.json", "w", encoding="utf-8") as fichier:json.dump(all_vehicles_parc, fichier, indent=4, ensure_ascii=False)


print(f"\n\n TOTAL DE VHS TOUT CONFONDU ==> {nb_vhs_total}")

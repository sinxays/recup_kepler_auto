import json

from definitions_api_kepler import (
    get_token,
    recup_vhs_for_starterre,
    truncate_table_vehicule_kepler,
)

environnement = 'prod'


# liste des CVOS
parc_array = ["CVO BOURGES", "CVO CLERMONT FERRAND", "CVO ORLEANS sud", "CVO TROYES",
              "CVO ARRIVAGE", "CVO MASSY", "CVO DREUX", "CVO CHARTRES", "EN ATTENTE"]

# parc_array = ["CVO MASSY", "CVO DREUX", "CVO CHARTRES", "EN ATTENTE"]

nb_vhs_total = 0
all_vehicles_parc = []

nbr_vh_cree_starterre = 0
nb_total_vhs_put_to_base = 0

# truncate_table_vehicule_kepler()

token = get_token()

for parc in parc_array:

    result = recup_vhs_for_starterre(parc,token)

    if result:

        nb_vhs_result = result[0]
        result_json = result[1]
        nb_total_vhs_parc = result[2]
        nb_total_vhs_put_to_base += result[3]

        all_vehicles_parc.extend(result_json)
        nb_vhs_total += nb_vhs_result
        print(
            f"Nombre total de véhicules trouvés pour {parc} ==> {nb_total_vhs_parc}")
        print("======================================================")

    else:
        print(
            f"Pas de véhicule trouvé pour le parc {parc}")
        print("======================================================")


# with open(f"stock_vhs.json", "w", encoding="utf-8") as fichier:json.dump(all_vehicles_parc, fichier, indent=4, ensure_ascii=False)


print(f"\n\n TOTAL DE VHS TOUT CONFONDU ==> {nb_vhs_total}")
print(f" TOTAL DE VHS INTEGRE EN BASE ==> {nb_total_vhs_put_to_base}")

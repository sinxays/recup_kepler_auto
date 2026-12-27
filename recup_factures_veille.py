from definitions_api_kepler import recup_factures_kepler, get_immat_vin_vh_from_reference, save_in_bdc_ventes, format_facture_for_excel
from datetime import date, timedelta,datetime
from openpyxl import Workbook

environnement = 'prod'

nb_factures_total = 0

new_workbook = Workbook()
sheet = new_workbook.active

entetes = [
    "Date facture",
    "Immatriculation",
    "Kilométrage",
    "N° facture",
    "Prix HT",
    "Nom acheteur",
    "Adresse client",
    "CP client",
    "Ville client",
    "Pays client",
    "Email client",
    "Téléphone fixe",
    "Téléphone supplémentaire",
    "Téléphone mobile",
    "Nom vendeur",
    "Parc",
    "Destination",
    "Source"
]

sheet.append(entetes)

day_to_retrieve = 1

date_today = date.today().strftime("%Y-%m-%d")
date_veille = (date.today() - timedelta(days=day_to_retrieve)).strftime("%Y-%m-%d")
date_veille_format_file = (date.today() - timedelta(days=day_to_retrieve)).strftime("%Y_%m_%d")
date_veille_format_FR = (date.today() - timedelta(days=day_to_retrieve)).strftime("%d/%m/%Y")

print(date_veille)

num_facture_specific = ''

factures = recup_factures_kepler(date_veille, num_facture_specific)
# print(result[0])
# result_final = result[0]
# print(type(result_final))

for facture in factures:

    print(f"numéro de facture {facture.get('number')}")
    type_facture = facture.get('number')[0:2]

    #on ne prend que les factures de type VO (vente véhicule)
    if type_facture == 'VO':

        # on ne prend une ligne seulement si c'est un vehicule selling
        items = facture.get('items', [])
        print(items)
        if (items[0].get('type') == 'vehicle_selling'):
            
            facture_formatted = format_facture_for_excel(
                facture, date_veille_format_FR)

            sheet.append([facture_formatted['date_facture'],
                        facture_formatted['immatriculation'],
                        facture_formatted['kilometrage'],
                        facture_formatted['numero_facture'],
                        facture_formatted['prix_ht'],
                        facture_formatted['nom_acheteur'],
                        facture_formatted['adresse_client'],
                        facture_formatted['cp_adresse_client'],
                        facture_formatted['ville_client'],
                        facture_formatted['pays_client'],
                        facture_formatted['email_client'],
                        facture_formatted['tel_fixe_client'],
                        "",
                        facture_formatted['tel_mobile_client'],
                        facture_formatted['nom_vendeur'],
                        facture_formatted['parc'],
                        facture_formatted['destination'],
                        facture_formatted['source']])

            print(f"facture {facture_formatted['numero_facture']} ajoutée")
            # save_in_factures_ventes(bdc_number, bdc['uuid'], date_today, date_veille)
            nb_factures_total += 1

print(f"nombre de factures totales sur la date du {date_veille_format_FR} ==> {nb_factures_total}")

new_workbook.save(f'recup_factures_kepler_{date_veille_format_file}.xlsx')

from definitions_api_kepler import recup_bdc_kepler, get_immat_vin_vh_from_reference,save_in_bdc_ventes,get_immat_vin_vh_kepler_from_reference,get_token
from datetime import date, timedelta
from openpyxl import Workbook

environnement = 'prod'

nb_bdc_total = 0

new_workbook = Workbook()
sheet = new_workbook.active

entetes = [
    "Num_bdc",
    "Immatriculation",
    "Nom_Acheteur",
    "Prix HT",
    "Prix TTC",
    "Vendeur",
    "Dernier_num_facture",
    "Date_BDC",
    "Destination_Sortie",
    "VIN"
]

sheet.append(entetes)


day_to_retrieve = 1

date_today = date.today().strftime("%Y-%m-%d")
date_veille = (date.today() - timedelta(days=day_to_retrieve)).strftime("%Y-%m-%d")
date_veille_format_file = (date.today() - timedelta(days=day_to_retrieve)).strftime("%Y_%m_%d")
date_veille_format_FR = (date.today() - timedelta(days=day_to_retrieve)).strftime("%d/%m/%Y")

print(date_veille)

num_bdc_specific = ''

token = get_token() 
result = recup_bdc_kepler(date_veille,token,num_bdc_specific)
# print(result[0])
# result_final = result[0]
# print(type(result_final))

for bdc in result:
    
    bdc_number = bdc['number']
    
    # 1.on prend que les bdc validé, facturé ou facturé édité.
    if bdc['state'] == 'Validé' or bdc['state'] == 'Facturé' or bdc['state'] == 'Facturé édité':

        # 2. Si c'est marchand ou particulier on prend le nom/prenom ou le corporateName
        nom_client_final = (bdc['customer'].get('firstname', '') + ' ' + bdc['customer'].get('lastname', '')).strip()
        # si ya rien alors on va chercher le corporateName
        if not nom_client_final:
            nom_client_final = bdc['customer'].get('corporateName', '')
                
        # 3. Avoir le nom du vendeur
        nom_vendeur_tmp = bdc['seller'].split("<")
        nom_vendeur_final = nom_vendeur_tmp[0].strip()
               
        # il faut compter le nombre de vehicle_selling si vente marchand par exemple
        for item in bdc['items']:
            
            # print(bdc.get("number", ""))
            
            if item['type'] == 'vehicle_selling':
                
                print(item['reference'])
                
                immat_vin = get_immat_vin_vh_from_reference(item['reference'])
                # si le véhicule n'est pas dans la base il faudra aller le chercher via l'API
                if not immat_vin:
                    immat_vin = get_immat_vin_vh_kepler_from_reference(item['reference'])
                    
                    if not immat_vin:
                        immat_vin = get_immat_vin_vh_kepler_from_reference(item['reference'],"sorti")
                    
                
                immatriculation = immat_vin['immatriculation'].replace("-", "").strip()
                vin = immat_vin['vin'].strip()

                sheet.append([bdc_number,
                              immatriculation,
                              nom_client_final,
                              item['sellPriceWithoutTaxWithoutDiscount'],
                              item['sellPriceWithTax'],
                              nom_vendeur_final,
                              '',
                              date_veille_format_FR,
                              bdc['destination'],
                              vin])
                
        save_in_bdc_ventes(bdc_number,bdc['uuid'],date_veille)        
        nb_bdc_total += 1


print(f"nombre de bdc total sur la date du {date_veille} ==> {nb_bdc_total}")

# format_bdc_for_import_excel(result)

# new_workbook.save(f'recup_bdc_kepler_{date_veille_format_file}.xlsx')
new_workbook.save(f'bdc_crees_modifies.xlsx')


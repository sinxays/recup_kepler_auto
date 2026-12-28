import mysql.connector
import requests
from openpyxl import Workbook
import json


# URLS DE L'API
url_api = "https://app.keplervo.com/api/"
url_token = url_api+"v3.0/auth-token/"
url_factures = url_api+"v3.2/invoice/"
url_bdc = url_api+"v3.3/order-form/"
url_vehicules = url_api+"v3.8/vehicles/"


def conn_database(database):
    conn = mysql.connector.connect(
        host="10.25.0.5",      # WAMP tourne en local
        user="python",           # Nom d'utilisateur par défaut
        password="Python2026!",       # Par défaut sous WAMP, il n'y a pas de mot de passe
        database=database  # Nom de la base de données
    )
    return conn


conn_login_sites = conn_database('login_sites')
conn_portail_massoutre = conn_database('portail_massoutre')


def get_token():

    requete = """SELECT apikey
        FROM api
        WHERE cible = 'kepler'
        """

    cursor = conn_login_sites.cursor()
    cursor.execute(requete)

    apikey = cursor.fetchone()

    payload = {"apiKey": apikey}

    response = requests.post(url_token,
                             data=payload,
                             #  verify=False,  # équivalent SSL_VERIFY*
                             timeout=10,)

    data = response.json()

    return data.get("value")


def get_bdc_kepler_from_num_bdc(num_bdc, values_excel):

    token = get_token()
    # print(f"le token ==> {token}")

    headers = {
        "X-Auth-Token": token,
    }

    params = {
        "number": num_bdc,
        "count": 100,
        "page": 1,
    }

    response = requests.get(url_bdc, headers=headers,
                            params=params, timeout=30)

    # print(response.status_code)
    # print(response.json())

    results = response.json()

    bdc_result = results.get('datas', None)
    # print(bdc_result)
    # print("_______________________________________")
    # print(type(bdc_result))

    if bdc_result:

        count_vh = 1

        datas_bdc = []

        items = bdc_result[0]['items']
        # print(items)

        for item in items:

            if (item.get('type') == 'vehicle_selling'):

                reference = item.get('reference')

                # on va chercher les infos véhicules
                vh_details = get_details_vh_from_reference(reference)

                bdc_formatted = format_bdc_for_excel(
                    vh_details, values_excel)

                print(
                    f"{count_vh} - immatriculation pour le BDC {bdc_formatted['num_bdc']} ==> {bdc_formatted['immatriculation']}")
                print(
                    f"{count_vh} - VIN pour le BDC {bdc_formatted['num_bdc']} ==> {bdc_formatted['vin']}")

                count_vh += 1

                datas_bdc.append(bdc_formatted)

        count_vh_final = count_vh - 1

        print(
            f"BDC {bdc_formatted['num_bdc']} ajoutée avec {count_vh_final} véhicules dedans")

        print("____________________________________")

        return datas_bdc

        # pprint(datas_facture)

        # new_workbook = Workbook()
        # sheet = new_workbook.active

        # entetes = [
        #     "Date facture",
        #     "Immatriculation",
        #     "Kilométrage",
        #     "N° facture",
        #     "Prix HT",
        #     "Nom acheteur",
        #     "Adresse client",
        #     "CP client",
        #     "Ville client",
        #     "Pays client",
        #     "Email client",
        #     "Téléphone fixe",
        #     "Téléphone supplémentaire",
        #     "Téléphone mobile",
        #     "Nom vendeur",
        #     "Parc",
        #     "Destination",
        #     "Source"
        # ]

        # sheet.append(entetes)

        # for data_bdc in datas_bdc:

        #     sheet.append([data_bdc['num_bdc'],
        #                   data_bdc['immatriculation'],
        #                   data_bdc['nom_acheteur'],
        #                   data_bdc['prix_vente_ht'],
        #                   data_bdc['prix_vente_ttc'],
        #                   data_bdc['vendeur'],
        #                   data_bdc['last_num_facture'],
        #                   data_bdc['date_bdc'],
        #                   data_bdc['destination'],
        #                   data_bdc['vin']])

        # new_workbook.save(f'bdc_du_jour_test.xlsx')


def get_details_vh_from_reference(reference):
    # print(reference)
    token = get_token()
    print(f"le token ==> {token}")

    headers = {
        "X-Auth-Token": token,
    }

    params = {
        "reference": reference,
        "state": 'vehicle.state.sold,vehicle.state.sold_ar,vehicle.state.pending,vehicle.state.out,vehicle.state.out_ar,vehicle.state.canceled,vehicle.state.on_arrival,vehicle.state.parc',
        "isNotAvailableForSelling": False
    }

    response = requests.get(url_vehicules, headers=headers,
                            params=params, timeout=30)

    print(response.status_code)

    result_vh = response.json()

    if response.status_code == 200:

        datas = {}

        # print("-------")

        # print(result_vh)

        # print(result_vh[0]['licenseNumber'])
        # print(result_vh[0]['distanceTraveled'])

        datas['immatriculation'] = result_vh[0]['licenseNumber']
        datas['km_vh'] = result_vh[0]['distanceTraveled']
        datas['vin'] = result_vh[0]['vin']

        # print("-------")

        return datas

    else:
        print("pas de véhicule trouvé pour cette reference")


def recup_factures_kepler(date_facture, specific_number_facture=''):

    return_array = []
    page = 1

    while True:

        token = get_token()
        # print(f"le token ==> {token}")

        headers = {
            "X-Auth-Token": token,
        }

        if specific_number_facture:
            params = {
                "number": specific_number_facture,
                "page": page
            }

        else:
            params = {
                "state": "invoice.state.edit",
                "invoiceDateFrom": date_facture,
                "invoiceDateTo": date_facture,
                "count": 100,
                "page": page,
            }

        response = requests.get(url_factures, headers=headers,
                                params=params, timeout=30)

        # print(response.status_code)
        # print(response.json())

        results = response.json()

        if results:

            factures_results = results.get('datas', None)
            # print(bdc_result)
            # print("_______________________________________")
            # print(type(bdc_result))

            if factures_results:
                return_array.extend(factures_results)

            if specific_number_facture == '':
                break
            else:
                page += 1

        else:
            break

    return return_array


def get_CVO_by_nom_vendeur(vendeur):

    nom_vendeur = get_nom_acheteur(vendeur)

    requete = f"""SELECT cvo.nom_cvo FROM `cvo`
                LEFT JOIN collaborateurs_payplan as cp ON cp.id_site = cvo.ID
                WHERE cp.nom = '{nom_vendeur}'
            """

    cursor = conn_portail_massoutre.cursor()
    cursor.execute(requete)
    parc = cursor.fetchone()

    if parc:
        return parc[0]
    else:
        return ""


def get_nom_acheteur(nom_complet):
    element = nom_complet.split(" ")
    nom = element[1]
    return nom


def format_bdc_for_excel(vh_details, values_excel):

    datas = {}

    # numéro de bon de commande
    datas['num_bdc'] = values_excel['num_bdc']

    datas['immatriculation'] = vh_details['immatriculation']
    datas['nom_acheteur'] = values_excel['nom_acheteur']
    datas['prix_vente_ht'] = values_excel['prix_vente_ht']
    datas['prix_vente_ttc'] = values_excel['prix_vente_ttc']
    datas['vendeur'] = values_excel['vendeur']
    datas['last_num_facture'] = ''
    datas['date_bdc'] = values_excel['date_bdc']
    datas['destination'] = values_excel['destination']
    datas['vin'] = vh_details['vin']

    return datas


def format_facture_for_excel(facture, date_facture):

    datas = {}

    datas['date_facture'] = date_facture

    item_vh = facture['items'][0]
    reference = item_vh['reference']
    print(reference)

    # get details vhs via la reference
    # details_vhs = get_details_vh_from_reference(reference)
    details_vhs = get_immat_vin_vh_from_reference(reference)
    # si le véhicule n'est pas dans la base il faudra aller le chercher via l'API
    if not details_vhs:
        details_vhs = get_immat_vin_vh_kepler_from_reference(reference)
        
        if not details_vhs:
            details_vhs = get_immat_vin_vh_kepler_from_reference(reference,"sorti")

    # immatriculation
    datas['immatriculation'] = str.replace(
        details_vhs['immatriculation'], "-", "")

    # kilometrage
    datas['kilometrage'] = details_vhs['km']

    # numero facture
    datas['numero_facture'] = facture.get('number', None)

    # prix de vente vehicule ht
    datas['prix_ht'] = item_vh['sellPriceWithoutTaxWithoutDiscount']

    # nom acheteur
    if (facture.get('owner', {}).get("firstname")) is not None:
        datas['nom_acheteur'] = facture.get('owner', {}).get(
            "firstname", "") + " " + facture.get('owner', {}).get("lastname", "")
    else:
        datas['nom_acheteur'] = facture.get(
            'owner', {}).get("corporateNameContact", "")

    # adresse client
    if (facture.get('customer', {}).get("addressAddress")) is not None:
        datas['adresse_client'] = facture.get(
            'customer', {}).get("addressAddress", "")
    else:
        datas['adresse_client'] = ""

    # CP client
    if (facture.get('customer', {}).get("addressPostalCode")) is not None:
        datas['cp_adresse_client'] = facture.get(
            'customer', {}).get("addressPostalCode", "")
    else:
        datas['cp_adresse_client'] = ""

    # Ville/pays client
    if (facture.get('customer', {}).get("addressCity")) is not None:
        datas['ville_client'] = facture.get(
            'customer', {}).get("addressCity", "")
        datas['pays_client'] = facture.get(
            'customer', {}).get("addressCountry", "")
    else:
        datas['ville_client'] = ""
        datas['pays_client'] = ""

    # email client
    if (facture.get('customer', {}).get("email")) is not None:
        datas['email_client'] = facture.get('customer', {}).get("email", "")
    else:
        datas['email_client'] = ""

    # tel client
    if (facture.get('customer', {}).get("phoneNumber")) is not None:
        datas['tel_fixe_client'] = facture.get(
            'customer', {}).get("phoneNumber", "")
    else:
        datas['tel_fixe_client'] = ""

    # tel mobile client
    if (facture.get('customer', {}).get("cellPhoneNumber")) is not None:
        datas['tel_mobile_client'] = facture.get(
            'customer', {}).get("cellPhoneNumber", "")
    else:
        datas['tel_mobile_client'] = ""

    # vendeur
    nom_vendeur_tmp = facture.get("seller", "")
    element = nom_vendeur_tmp.split("<")
    nom_vendeur_tmp_2 = element[0]
    nom_vendeur = nom_vendeur_tmp_2.strip()
    datas['nom_vendeur'] = nom_vendeur
    print(datas['numero_facture'])

    # parc
    datas['parc'] = get_CVO_by_nom_vendeur(nom_vendeur)

    # destination sortie
    if facture.get('destination', "") is not None:
        datas['destination'] = facture.get('destination', "")
    else:
        datas['destination'] = ""

    # source
    if (facture.get('customer', {}).get("knownFrom")) is not None:
        datas['source'] = facture.get(
            'customer', {}).get("knownFrom", "")
    else:
        datas['source'] = ""

    return datas


def recup_vhs_for_starterre(parc):

    page = 1
    all_vehicles_parc = []
    return_array = []
    nb_vhs_put_to_base = 0
    pages_total = 0
    
    while True:

        token = get_token()
        # print(f"le token ==> {token}")

        # state_params = 'vehicle.state.sold,vehicle.state.sold_ar'
        state_params = 'vehicle.state.on_arrival,vehicle.state.parc'

        headers = {
            "X-Auth-Token": token,
        }

        params = {

            "state": state_params,
            "isNotAvailableForSelling": False,
            "fleet": parc,
            "count": 100,
            "page": page,
        }

        response = requests.get(url_vehicules, headers=headers,
                                params=params, timeout=30)

        # print(response.status_code)
        # print(response.json())

        vehicules = response.json()
        # print(vehicules)
        with open(f"vehicules_{parc}_{page}.txt", "w", encoding="utf-8") as fichier:json.dump(vehicules, fichier, indent=4, ensure_ascii=False)

        # exit()

        if vehicules:

            all_vehicles_parc.extend(vehicules)
            pages_total = vehicules[0]['nbPageList']
            print(f"variable pages_total ==> {pages_total}")
            print(f"page ==> {page}")
            nb_vhs = 0

            for vehicule in vehicules:
                print(f"{vehicule['licenseNumber']} || {vehicule['vin']}")
                nb_vhs_put_to_base = stockage_vh_in_base(vehicule)
                if nb_vhs_put_to_base:
                    nb_vhs_put_to_base += 1
                nb_vhs += 1

            print(
                f"total de véhicules trouvés parc {parc} pour la page {page} ==> {nb_vhs}")
            page += 1
            
            return_array = [nb_vhs, all_vehicles_parc,
                                vehicules[0]['totalResult'], nb_vhs_put_to_base]
            print(f"variable page ==> {page} || variable page_total ==> {pages_total}")

            # sortir de la boucle si page doit dépasser page total
            if page > pages_total:
                break

        else:
            print(f"pas de résultats sur cette page {page} du parc : {parc}")
            break

    return return_array


def stockage_vh_in_base(vehicule):

    mycursor = conn_portail_massoutre.cursor()

    # print(f"véhicule de référence ==> {vehicule['reference']}")

    # on check d'abord si la reference n'existe pas déja
    mycursor.execute(
        f"SELECT * FROM vehicules_kepler where reference_kepler = '{vehicule['reference']}'")
    myresult = mycursor.fetchone()

    # si il n'existe pas de véhicule déja en base à cette référence
    if not myresult:

        print("insertion du véhicule en base...")

        requete = """INSERT INTO vehicules_kepler (reference_kepler,immatriculation,vin,km) VALUES (%s,%s,%s,%s)"""
        values = (vehicule['reference'],vehicule['licenseNumber'], vehicule['vin'], vehicule.get('distanceTraveled'))

        mycursor.execute(requete, values)
        conn_portail_massoutre.commit()
        print(
            f"véhicule : {vehicule['reference']} | {vehicule['licenseNumber']} | {vehicule['vin']}  , bien intégré en base !")
        print("======================================")
        return True
    else:
        print(f"véhicule : {vehicule['reference']} existe déja en base !")
        print("======================================")
        return False


def truncate_table_vehicule_kepler():

    try:
        with conn_portail_massoutre.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE vehicules_kepler")

        conn_portail_massoutre.commit()
        print("Table vehicules_kepler vidée avec succès !")

    finally:
        conn_portail_massoutre.close()


def recup_bdc_kepler(date, num_bdc=''):

    return_array = []
    page = 1

    while True:

        token = get_token()
        print(f"le token ==> {token}")

        headers = {
            "X-Auth-Token": token,
        }

        # state_array = ['administrative_selling.state.invoiced_edit','administrative_selling.state.valid', 'administrative_selling.state.invoiced']

        if num_bdc:
            params = {
                "number": num_bdc,
                "page": page,
            }
        else:
            params = {
                # "state[0]": state_array[0],
                # "state[1]": state_array[1],
                # "state[2]": state_array[2],
                "orderFormDateFrom": date,
                "orderFormDateTo": date,
                "count": 100,
                "page": page,
            }

        response = requests.get(url_bdc, headers=headers,
                                params=params, timeout=30)

        print(response.url)

        # print(response.status_code)
        # print(response.json())

        results = response.json()
        with open(f"recup_bdc_{page}.txt", "w", encoding="utf-8") as fichier:json.dump(results, fichier, indent=4, ensure_ascii=False)
        

        if results:

            bdc_result = results.get('datas', None)
            # print(bdc_result)
            # print("_______________________________________")
            # print(type(bdc_result))

            if bdc_result:
                return_array.extend(bdc_result)

            if num_bdc:
                break
            else:
                page += 1                

        else:
            break

    return return_array


def get_immat_vin_vh_from_reference(reference_kepler):

    return_array = {}

    mycursor = conn_portail_massoutre.cursor()

    # on check d'abord si la reference n'existe pas déja
    mycursor.execute(
        f"SELECT * FROM vehicules_kepler where reference_kepler = '{reference_kepler}'")
    result = mycursor.fetchone()
    if result:
        return_array['reference'] = result[2]
        return_array['immatriculation'] = result[3]
        return_array['vin'] = result[4]
        return_array['km'] = result[5]

        print(return_array)

        # retour d'un dict
        return return_array

    else:
        return None


def save_in_bdc_ventes(bdc_number, uuid, date_bdc):

    cursor = conn_portail_massoutre.cursor()

    sql = "INSERT IGNORE INTO bdc_ventes (numero_bdc, uuid,date_bdc) VALUES (%s,%s,%s)"

    val = (bdc_number, uuid, date_bdc)
    cursor.execute(sql, val)
    conn_portail_massoutre.commit()

    if cursor.rowcount == 1:
        print(f"BDC : {bdc_number} | {uuid} inséré !")
    else:
        print(f"BDC : {bdc_number} existe déjà, insertion ignorée.")


def get_immat_vin_vh_kepler_from_reference(reference, sorti=''):

    return_array = {}

    token = get_token()
    print(f"le token ==> {token}")

    headers = {
        "X-Auth-Token": token,
    }

    params = {
        "reference": reference,
        "state" : "vehicle.state.sold,vehicle.state.sold_ar,vehicle.state.pending,vehicle.state.out,vehicle.state.out_ar,vehicle.state.canceled,vehicle.state.on_arrival,vehicle.state.parc"
    }

    if sorti != '':
        params = {
            "reference": reference,
            "isNotAvailableForSelling": True,
            "state": "vehicle.state.sold,vehicle.state.sold_ar,vehicle.state.pending,vehicle.state.out,vehicle.state.out_ar,vehicle.state.canceled,vehicle.state.on_arrival,vehicle.state.parc"
        }

    response = requests.get(url_vehicules, headers=headers,
                            params=params, timeout=30)

    print(response.url)

    # print(response.status_code)
    print(response)

    results = response.json()

    if results:

        # print(results)
        # print(f"\n\n  Immatriculation : {results[0]['licenseNumber']} || VIN : {results[0]['vin']}")

        return_array['immatriculation'] = results[0]['licenseNumber']
        return_array['vin'] = results[0]['vin']
        return_array['km'] = results[0]['distanceTraveled']

        return return_array
    
    else:
        return None

<!DOCTYPE html>
<html>

<head>
    <title>Recup API KEPLER FACTURE</title>
    <meta charset="utf-8" />
</head>

<body>
    <h2>Récupération du token</h2>


    <?php



    header('Content-type: text/html; charset=UTF-8');

    /******************************************  CODE MAIN ******************************************/

    include("xlsxwriter.class.php");

    include 'fonctions.php';

    // recup valeur token seulement
    $url = "https://app.keplervo.com/api/v3.0/auth-token/";
    $valeur_token = goCurlToken($url);

    sautdeligne();

    ?>



    <span style="color:red">
        <?php echo $valeur_token; ?>
    </span>

    <?php

    echo "<h2>Récupération des données factures</h2>";


    // recup données
    $request_facture = "v3.2/invoice/";
    $request_vehicule = "v3.7/vehicles/";

    $url = "https://app.keplervo.com/api/";

    $req_url = $url . "" . $request_facture;
    $req_url_vehicule = $url . "" . $request_vehicule;


    $datas_find = true;
    $array_datas = array();
    $array_datas_natacha = array();
    $nb_factures = 0;
    $nb_lignes = 0;
    $i = 0;
    $j = 1;

    $array_datas[$i] = ["Date de la facture", "Immatriculation", "Kilométrage", "N° de la facture", "Prix de vente HT", "Acheteur", "Adresse du client", "Code postal du client", "Ville du client", "Pays du client", "Email du client", "Telephone du client", "Telephone du client2", "Telephone portable du client", "Vendeur", "Parc", "Destination", "Source du client"];
    $array_datas_natacha[$i] = [
        "Type",
        "Etat",
        "Prix HT",
        "Prix de vente TTC",
        "BDC lié",
        "Raison Sociale",
        "TVA intracom",
        "Email client",
        "Tel fixe client",
        "Tel mobile client",
        "Source",
        "Prénom client",
        "Nom client",
        "Email client",
        "Tel client",
        "Tel mobile client",
        " Source",
        "Adresse",
        "Adresse Bis",
        "CP",
        "Ville",
        "Pays",
        "Reference kepler",
        "Prix de vente HT",
        "Remise HT",
        "Mode règlement",
        "Reçu le",
        "Echeance",
        "Montant"
    ];


    while ($datas_find == true) {

        $numero_facture = ''; // VO123456 par exemple
        $date_facture = ''; // au format AAAA-mm-dd

        //recupere la requete !!!!
        // $obj = GoCurl_Facture($valeur_token, $req_url, $j);
        $obj = GoCurl_Facture($valeur_token, $req_url, $j, $num_facture, $date_facture);
        $obj_final = $obj->datas;

        if (!empty($obj_final)) {
            $datas_find = true;

            $i++;

            /*****************    BOUCLE du tableau de données récupérés *****************/
            foreach ($obj_final as $keydatas => $keyvalue) {
                //on boucle par rapport au nombre de bon de commande dans le tableau datas[]
    
                // enregistrer la facture dans la base > table : portail_massoutre > facturesventes si c'est une facture VOxxxxx , si c'est une FAPxxx ne pas save
                // if (strpos($keyvalue->number, "FAP") === false) {
                //     save_facture_to_portail_massoutre($keyvalue);
                // }
    
                //get date facture
                $date_facture_tmp = substr($keyvalue->invoiceDate, 0, 10);
                $date_facture_tmp2 = str_replace("-", "/", $date_facture_tmp);
                $date_facture = date('d/m/Y', strtotime($date_facture_tmp2));


                //get numéro de facture
                $num_facture = $keyvalue->number;

                // get prix de vente HT
                // edit : on ne prends pas le prix de la facture totale mais le prix de la vente du VH seulement sans les différentes prestations.
                // $prixHT = $keyvalue->sellPriceWithoutTax;
    
                //get nom acheteur
                if (isset($keyvalue->owner->firstname)) {
                    $nom_acheteur = $keyvalue->owner->firstname . " " . $keyvalue->owner->lastname;
                } else {
                    if (isset($keyvalue->owner->corporateNameContact) && !empty($keyvalue->owner->corporateNameContact)) {
                        $nom_acheteur = $keyvalue->owner->corporateNameContact;
                    } else {
                        $nom_acheteur = "";
                    }
                }

                //adresse du client
                if (isset($keyvalue->customer->addressAddress) && !empty($keyvalue->customer->addressAddress)) {
                    $adresse_client = $keyvalue->customer->addressAddress;
                } else {
                    $adresse_client = "";
                }

                // Code postal du client
                if (isset($keyvalue->customer->addressPostalCode) && !empty($keyvalue->customer->addressPostalCode)) {
                    $cp_client = $keyvalue->customer->addressPostalCode;
                } else {
                    $cp_client = '';
                }

                // ville du client
                if (isset($keyvalue->customer->addressCity) && !empty($keyvalue->customer->addressCity)) {
                    $ville_client = $keyvalue->customer->addressCity;
                } else {
                    $ville_client = "";
                }

                // pays du client
                if (isset($keyvalue->customer->addressCity) && !empty($keyvalue->customer->addressCity)) {
                    $pays_client = $keyvalue->customer->addressCountry;
                } else {
                    $pays_client = "";
                }

                // email du client
                if (isset($keyvalue->customer->email) && !empty($keyvalue->customer->email)) {
                    $email_client = $keyvalue->customer->email;
                } else {
                    $email_client = '';
                }

                //tel fixe du client
                if (isset($keyvalue->customer->phoneNumber) && !empty($keyvalue->customer->phoneNumber)) {
                    $telfixe_client = $keyvalue->customer->phoneNumber;
                } else {
                    $telfixe_client = '';
                }

                //tel mobile du client
                if (isset($keyvalue->customer->cellPhoneNumber) && !empty($keyvalue->customer->cellPhoneNumber)) {
                    $telmobile_client = $keyvalue->customer->cellPhoneNumber;
                } else {
                    $telmobile_client = '';
                }

                //get nom vendeur
                $nom_vendeur = $keyvalue->seller;
                $nom_vendeur = explode("<", $nom_vendeur);
                $nom_vendeur = $nom_vendeur[0];
                $nom_vendeur = trim($nom_vendeur);




                //get destination sortie
                if (isset($keyvalue->destination) && !empty($keyvalue->destination)) {
                    $destination_sortie = $keyvalue->destination;
                } else {
                    $destination_sortie = '';
                }


                // source du client
                if (isset($keyvalue->customer->knownFrom) && !empty($keyvalue->customer->knownFrom)) {
                    $source_client = $keyvalue->customer->knownFrom;
                } else {
                    $source_client = '';
                }

                #################### GET VARIABLES FOR EXCEL NATACHA #########################
                $type = $keyvalue->type;
                $etat = $keyvalue->state;
                $prix_ht = $keyvalue->sellPriceWithoutTax;
                $prix_ttc = $keyvalue->sellPriceWithTax;
                $bdc_lie = $keyvalue->orderForm->number;
                $adresse_bis = isset($keyvalue->customer->addressAddressNex) ? $keyvalue->customer->addressAddressNex : "";


                switch ($destination_sortie) {
                    case 'VENTE MARCHAND':
                        $raison_sociale = isset($keyvalue->customer->corporateNameContact) ? $keyvalue->customer->corporateNameContact : "";
                        $tvaIntracom = $keyvalue->customer->tvaIntracom;

                        break;
                    case 'VENTE PARTICULIER':
                        $prenom_client = isset($keyvalue->customer->firstname) ? $keyvalue->customer->firstname : "";
                        $nom_client = isset($keyvalue->customer->lastname) ? $keyvalue->customer->lastname : "";

                        break;

                    default:
                        # code...
                        break;
                }



                if (isset($keyvalue->payments)) {
                    $mode_reglement = "";
                    $date_received_payment = "";
                    $echeance = "";
                    $montant = "";
                    foreach ($keyvalue->payments as $key_item_payment => $payment_item) {
                        $mode_reglement .= $payment_item->mode . " | ";
                        $date_received_payment .= $payment_item->receiveDate . " | ";
                        $echeance .= $payment_item->termdate . " | ";
                        $montant .= $payment_item->amount . " | ";
                    }
                }


                if (isset($keyvalue->items)) {
                    foreach ($keyvalue->items as $key_item => $value_item) {
                        if ($value_item->type == 'vehicle_selling') {

                            $reference_item = $value_item->reference;

                            $prixHT = $value_item->sellPriceWithoutTaxWithoutDiscount;
                            $prix_discount = $value_item->priceDiscount;

                            //  recup infos du véhicule
                            $obj_result = getvehiculeInfo($reference_item, $valeur_token, $req_url_vehicule, false);
                            if (empty($obj_result)) {
                                $obj_result = getvehiculeInfo($reference_item, $valeur_token, $req_url_vehicule, true);
                            }
                            $obj_vehicule = $obj_result;

                            //get IMMATRICULATION
                            if (empty($obj_vehicule->licenseNumber)) {
                                $immatriculation = 'N/C';
                            } else {
                                $immatriculation_tmp = $obj_vehicule->licenseNumber;
                                $immatriculation = str_replace("-", "", $immatriculation_tmp);
                            }

                            // get kilométrage
                            $kilometrage = $obj_vehicule->distanceTraveled;

                            /** EXCEPTIONS **/
                            switch ($nom_vendeur) {
                                case "GUILLAUME HONNERT":
                                case "HUMBERTO ALVES":
                                    $parc = "CVO SIEGE";
                                    break;

                                case "Jean-Philippe Thomas":
                                    $parc = "CVO THOMAS";
                                    break;

                                case "PIERRE MEHDI AQQADE":
                                    $parc = "CVO AQQADE";
                                    break;

                                // sinon on prend le cvo du vendeur
                                default:
                                    $parc = strtoupper(get_CVO_by_vendeur($nom_vendeur));
                                    break;
                            }

                            $array_datas[$i]['date_facture'] = $date_facture;
                            $array_datas[$i]['immatriculation'] = $immatriculation;
                            $array_datas[$i]['kilometrage'] = $kilometrage;
                            $array_datas[$i]['numerofacture'] = $num_facture;
                            $array_datas[$i]['prixHT'] = $prixHT;
                            $array_datas[$i]['acheteur'] = $nom_acheteur;
                            $array_datas[$i]['adresseclient'] = $adresse_client;
                            $array_datas[$i]['CPclient'] = $cp_client;
                            $array_datas[$i]['villeclient'] = $ville_client;
                            $array_datas[$i]['paysclient'] = $pays_client;
                            $array_datas[$i]['emailclient'] = $email_client;
                            $array_datas[$i]['telfixeclient'] = $telfixe_client;
                            $array_datas[$i]['telfixeclient2'] = "";
                            $array_datas[$i]['telportableclient'] = $telmobile_client;
                            $array_datas[$i]['vendeur'] = $nom_vendeur;
                            $array_datas[$i]['parc'] = $parc;
                            $array_datas[$i]['destination'] = $destination_sortie;
                            $array_datas[$i]['source'] = $source_client;



                            #pour fichier Natacha
                            $array_datas_natacha[$i]['type'] = $type;
                            $array_datas_natacha[$i]['etat'] = $etat;
                            $array_datas_natacha[$i]['prix_ht'] = $prix_ht;
                            $array_datas_natacha[$i]['prix_TTC'] = $sellPriceWithTax;
                            $array_datas_natacha[$i]['bdc_correspondant'] = $bdc_lie;
                            $array_datas_natacha[$i]['raison_sociale'] = $raison_sociale;
                            $array_datas_natacha[$i]['tva_intracom'] = $tvaIntracom;
                            $array_datas_natacha[$i]['email_client_pro'] = $email_client;
                            $array_datas_natacha[$i]['tel_fixe_pro'] = $telfixe_client;
                            $array_datas_natacha[$i]['tel_mobile_pro'] = $telmobile_client;
                            $array_datas_natacha[$i]['source_client_pro'] = $source_client;
                            $array_datas_natacha[$i]['prenom_client_particulier'] = $prenom_client;
                            $array_datas_natacha[$i]['nom_client_particulier'] = $nom_client;
                            $array_datas_natacha[$i]['email_client_particulier'] = $email_client;
                            $array_datas_natacha[$i]['tel_fixe_particulier'] = $telfixe_client;
                            $array_datas_natacha[$i]['tel_mobile_particulier'] = $telmobile_client;
                            $array_datas_natacha[$i]['source_client_particulier'] = $source_client;
                            $array_datas_natacha[$i]['addresse_client'] = $adresse_client;
                            $array_datas_natacha[$i]['addresse_bis_client'] = $adresse_bis;
                            $array_datas_natacha[$i]['code_postal_client'] = $cp_client;
                            $array_datas_natacha[$i]['ville_client'] = $ville_client;
                            $array_datas_natacha[$i]['pays_client'] = $pays_client;
                            $array_datas_natacha[$i]['reference_kepler'] = $reference_item;
                            $array_datas_natacha[$i]['prixHT'] = $prixHT;
                            $array_datas_natacha[$i]['prix_remise'] = $prix_discount;
                            $array_datas_natacha[$i]['modes_reglement'] = $mode_reglement;
                            $array_datas_natacha[$i]['date_received_regelement'] = $date_received_payment;
                            $array_datas_natacha[$i]['echeances_reglement'] = $echeance;
                            $array_datas_natacha[$i]['amount'] = $montant;



                            $nb_lignes++;
                            $i++;
                        }
                    }
                }

                $nb_factures++;
            }
        } else {
            $datas_find = false;
        }
        $j++;
    }


    sautdeligne();

    echo 'nombre de Factures : ' . $nb_factures;

    sautdeligne();

    echo 'nombre de lignes : ' . $nb_lignes;






    $writer = new XLSXWriter();
    $writer->writeSheet($array_datas);
    $writer->writeToFile('VENTES_DU_JOUR.xlsx');


    $writer = new XLSXWriter();
    $writer->writeSheet($array_datas_natacha);
    $writer->writeToFile('VENTES_DU_JOUR_natacha.xlsx');



    ?>



</body>

</html>
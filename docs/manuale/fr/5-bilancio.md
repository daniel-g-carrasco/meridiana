<a id="5-bilancio-ed-economia"></a>
# 5. Bilan et économie

Dans un centre de distribution avec des barres de chargement à l'est et un entrepôt à l'ouest, le design de plus haute hauteur peut encore laisser le début du transport de matinée dépendant de la grille. Commencez par une variante sans stockage ou un limite d'exportation. Comptez la production avec le temps choisi, vérifiez les changements ci-dessous [Consommation](4-consumi.md) et ouvert **Bilan et économie** avec Ctrl+5. Après chaque changement, sélectionnez **Calculer** et vérifier la variante, la source et le résumé des plantes calculées avant de comparer les chiffres.

<a id="autoconsumo"></a>
## Autoconsommation

Cette figure répond à la question d’un producteur. Combien de l’énergie générée atteint-elle les charges locales, directement ou à partir de la batterie ? Sans stockage, une heure avec 6 kWh de production et 2 kWh de demande donne 2 kWh d’utilisation locale et 4 kWh d’exportation. Si la prochaine heure n’a pas de soleil ou de stockage et nécessite encore 3 kWh, le réseau fournit ces 3 kWh. La consommation en soi pendant les deux heures est de 2 sur 6, environ 33%. Ne pas avoir deux mois de demande contre la génération cacherait cette échange.

dans **Bilan**Commencez par la dégradation de la production. Avec le stockage, le segment de la barre autonome représente l'utilisation directe et **Vers la batterie** représentant la charge. Le pourcentage de la tile compte l'énergie réellement retournée aux charges en plus de l'utilisation directe. En ajoutant la charge et le décharge comme énergie utile, on compte deux fois la même énergie.

<a id="autosufficienza"></a>
## Autoproduction

D’après l’utilisateur, les 2 kWh fournis dans l’exemple couvrent 40% de la demande de 5 kWh. Dans la seconde **Bilan** dégradation, ajouter l'approvisionnement direct, la décharge de la batterie et les importations de réseau pour chaque mois. Le montant doit correspondre à la consommation mensuelle. Si la consommation est élevée mais l'autosuffisance est faible, examinez l'expansion sur les plafonds inutilisés. Si vous exportez déjà du poids et que vous achetez de l'énergie le soir, essayez un profil de génération ultérieure ou modifiez la demande avant de taille de stockage.

dans **Année**Chaque colonne représente un jour et chaque ligne une heure d'énergie utilisée sur le site. Lire les zones lumineuses et sombres contre l'échelle du graphique. Pour interpréter un week-end lull, comparez la même période dans **Consommation > Année**. Si la demande de refroidissement continue mais que l'approvisionnement solaire disparaît, vérifiez le registre horaire. Si la demande diminue, l’opération du site est la restriction.

<a id="imporre-un-limite-allo-scambio"></a>
### Définir un délai d’exportation

Les propriétés économiques sous **Énergie injectée**et distinguer **sans limite** de zéro en **Limite d’exportation**. Le zéro empêche toutes les exportations. Entrez la limite en kW, recomputer et chercher le kWh raccourci dans les détails. Dans les 6 kWh heures supérieures, sans batterie et avec un limit de 1 kW, 2 kWh sont utilisés, 1 exporté et 3 courtifiés. La production disponible reste de 6 kWh. Inclut le raccourci à côté des segments de bar pour réconcilier le total.

Le seuil s’applique après utilisation directe et chargement. Si un canopie de stationnement fournit une charge hebdomadaire seulement, inspectez les Samedi d'été séparément. Une batterie déjà remplie le samedi ne peut pas absorber le surplus à l’infini. La mesure horaire soutient une estimation énergétique. Le comportement transitoire et la performance du contrôleur d'exportation nécessitent des données et des vérifications séparées.

<a id="configurare-una-batteria-reale"></a>
### Configurer une batterie réelle

dans **Installation > Équipement > Configuration**Utiliser **Choisir la batterie…**. Identifier le système complet et son énergie usable. Pour un retrofit avec un convertisseur indépendant, choisissez le couplage AC et une batterie spécifiée pour cette utilisation. Pour le couplage DC, sélectionnez l'onduleur hybride du projet au **Onduleur de stockage**. Si l'unité attendue est manquée, vérifiez d'abord les inversants installés dans la variante.

Entrez le nombre de **Systèmes de batterie complets en parallèle**. Deux systèmes avec 5 kWh utilisables fournissent chacun 10 kWh si le couple le permet. Ne pas entrer le nombre de modules internes dans un seul système. Un convertisseur partagé peut limiter la puissance même lorsque la capacité augmente. L’efficacité doit couvrir un voyage complet de circuit AC, soit explicitement indiqué sur cette base dans le fichier de données ou introduit par le concepteur. L’efficacité de la décharge seule est insuffisante.

Lire le résultat avant de s'appliquer. Pour **Configuration incompatible**Correction du couplage, du modèle ou de la quantité. Pour **Compatibilité inconnue**, chercher des preuves couvrant les modèles exacts, même dans une seule marque. Un pairing documenté peut toujours manquer de limites d'énergie de tension, de courant, de charge ou de décharge ou de la quantité autorisée. Si le calcul s’arrête, fournir des données documentées ou retourner à l’affaire sans stockage. Réservez la batterie après avoir remplacé un onduleur hybride. Utiliser **Retirer le stockage** de sortir le système du design de ce dialogue.

Choisir **Appliquer la configuration du stockage** et vérifier le modèle, **Combien** et coûts installés par kWh utilisable sous **Économie et équilibre > Stockage**. Vous pouvez également réouvrir le catalogue ou choisir **Pas de batterie** ici . Si vous modifiez la quantité, récupérez les limites dans la plante. Après computing, comparez la capacité et l'énergie fournies aux charges dans le résumé. La capacité mesure combien vous pouvez stocker à la fois. La deuxième figure ajoute les décharges au cours de l'année.

<a id="controllare-il-ciclo-giornaliero"></a>
### Vérifier le cycle quotidien

Le bilan commence par un stockage vide. Il charge des PV surplus et les décharges contre la demande résiduelle dans les limites de puissance et de capacité. En tant que vérifier, dans un cycle complet 4 kWh pris à 90% de l'efficacité tournée peut retourner 3.6 kWh donné suffisamment de demande et de temps. Laisser l’énergie encore en stockage à la fin de la période. Comparaissez les cas du même état initial et vérifiez les premières heures actives dans le registre.

Le programme utilise la production d'AC et applique une fois l'efficacité de tour-trip équivalente, même avec le couplage DC. Il ne donne pas de crédit pour récupérer le clipping onduleur. Le résultat ne représente pas l'arbitrage tarifaire, la charge de réseau sur nuit ou l'autonomie de sauvegarde. Si le stockage contribue peu, cherchez d'abord pour les heures surplus et ensuite pour la demande de réseau ultérieure. Une école fermée pendant des semaines peut manquer la deuxième condition.

<a id="il-primo-anno"></a>
## La première année

Ouvrir **Facture** et comparez les colonnes avec et sans le système mois par mois. Le calcul couvre la composante variable aux prix introduits. Éviter l’achat de 100 kWh à 0,25 €/kWh permet d’économiser 25 €. Vendre 40 kWh à 0,10 €/kWh sur la même période rapporte 4 € supplémentaires. Ne le retirez pas de nouveau de la colonne avec le système. Comparaison des différences mensuelles et comparaison avec **Économie, première année**permettant de rouler.

<a id="simulare-una-comunità-energetica"></a>
### Modéliser une communauté énergétique

Sous le profil italien, maintenez une variante de base et autorisez **L’installation est dans une communauté (CER)** dans l’autre . Entrez le pourcentage partagé, le prix de zone attendu en €/MWh, TRASE en €/kWh et le pourcentage de subventions de capitaux. Vérifiez la zone inférieure de l’adresse ou sélectionnez Nord, Centre ou Sud et îles explicitement. dans **Comment c’est calculé**Vérifiez la zone, les tarifs et les incitations séparément des ventes.

Avec 1,000 kWh exporté, une part 60% donne 600 kWh d'énergie partagée. L’estimation s’applique au pourcentage des exportations annuelles sans reconstruire les importations horaireuses des autres membres. Un délai d’exportation ou de stockage peut réduire cette base. Le modèle applique le tarif premium et le composant TRASE à l'énergie partagée pour les vingt premières années d'analyse. La subvention affecte l’ajustement tarifaire et ne se déduit pas automatiquement de l’investissement. Éligibilité du document et la base des hypothèses séparément.

<a id="valore-attuale-netto"></a>
## Valeur actuelle nette

Sous **Paramètres financiers** fixer le terme, le taux de réduction, la croissance des prix de l'énergie, la croissance des coûts en cours et la dégradation du module. Le profil italien commence à 25 ans, avec un taux de réduction de 4% et une croissance annuelle de 2% pour les deux séries. La valeur −1 pour la dégradation demande de reprendre la fiche technique. En cas d'absence, le calcul utilise 0.4% par an. La dégradation réduit la production de deux ans. Gardez-le séparé de la dégradation initiale induite par la lumière.

En valeur actuelle nette (NPV), les dépenses initiales sont comptées en plein. À 4%, un recouvrement net de 104 € par an à partir de maintenant vaut 100 € aujourd'hui. Le programme somme les flux découpés et déduit le débit initial. Un NPV positif indique un surplus dans les hypothèses mentionnées. Pour tester la dépendance à la croissance des prix, dupliquez le design et définissez la croissance des prix à zéro, laissant tout le reste inchangé. Vérifiez la différence en NPV avec l'énergie en kWh, qui devrait rester inchangé dans ce test.

<a id="il-rendimento"></a>
## Rentabilité

Sous **Investissement et frais d’exploitation** Choisissez entre le coût de la clé de tour par kWp et une quotation totale. Un total positif prend prévision et est supposé inclure la batterie. Sans un total, prenez par exemple 10 kWp à € 1,300/kWp plus 5 kWh utilisables à € 650/kWh. Le **Investissement** Le coffre doit montrer 16,250. Avec une citation complète de 15,000, elle devrait montrer €15,000. Lorsque vous supprimez le stockage, ajoutez également le total de la quota.

Dans le profil italien, les coûts de fonctionnement commencent à 20 €/kWp par an. Les défauts de remplacement d'inversion jusqu'à l'année 12 à 150 €/kW de puissance AC. Définissez l'année et le coût de la citation, ou utilisez l'année zéro pour exclure l'événement. Avec 8 kW AC, cherchez un remplacement de 1,200 dans l'année choisie. Le choix **Déduction fiscale sur 10 ans** Il divise le pourcentage spécifié de l'investissement en dix installations égales. Il ne faut pas le faire que comme une hypothèse documentée.

dans **Année par année** Cherchez un déficit dans le flux de trésorerie net lorsque l'onduleur est remplacé et pour l'effet des déductions se terminent. dans **Trésorerie**Voyez où le flux cumulatif de trésorerie récupère l’investissement. Différencier le paiement simple du paiement découpé dans les détails. Si la récupération est en dehors du délai d'étude, rappelez-le comme tel. L’analyse change la supposition économique.

Le **Taux de rentabilité interne** C’est la valeur qui rend NPV zéro. Si le programme ne peut pas le déterminer, vérifier les signes des flux de trésorerie et utiliser NPV au taux indiqué. **Coût actualisé** divise la valeur actuelle de l’investissement, de l’exploitation et du remplacement par la production réduite. Il couvre toute génération, y compris l'énergie qui n'en déplace pas les achats. Avec des exportations limitées, vérifiez le coût et les économies réelles aussi.

<a id="prezzi"></a>
## Prix

Sous **L’énergie achetée** - les coûts variables évitées pour F1, F2 et F3, y compris les taxes applicables. Les frais fixes restent sans importation. Pour un tarif faux, entrer la même valeur trois fois. Sous **Énergie injectée** Introduisez la valeur de vente par kWh. Le prix de 100/MWh est de 0.10/kWh. Si les ventes domine inattendamment NPV, vérifiez d'abord cette conversion.

Les prix initiaux italiens de 0.25/kWh pour achats et de 0.10/kWh pour vente sont indicatifs. Les défauts restants dans le **Comment c’est calculé** et **Contrôles**. Pour un atelier avec un changement d'après-midi, modifiez seulement F2 et vérifiez que le changement dans les économies reflète le kWh fourni en fait dans cette bande. Une batterie à décharger le soir évite les achats au prix de l'heure de décharge.

<a id="dalle-curve-di-taglia-alle-varianti"></a>
## De la taille à la variante

Ouvrir **Taille**. Comparaissez la consommation et l'autosuffisance en tant que changements de kWp, puis lisez NPV dans la même position horizontale. Le design marque le design actuel. La scale de la production, les puissances évaluées et toute citation totale sont proportionnelles. Il maintient la configuration de charge et de stockage. Un deuxième toit face au nord avec un haut parapet aura un profil différent. Avant d'adopter le maximum du graphique, mettez ce toit dans une variante et recomptez l'ombre.

Sous **Stockage** Comparaison de l'autosuffisance et de la NPV contre la capacité au lieu. Ces courbes explorent les batteries génériques avec une puissance en kW égale à la moitié de leur capacité en kWh, une efficacité de 90 % en rond et le coût spécifié de l'unité. Pour une quota totale, la comparaison remplace la batterie originale, estimant son coût au même prix d'unité. Si les couvertures et les NPV tombent entre 5 et 10 kWh, vérifiez le modèle commercial plus petit et sa puissance réelle.

<a id="confrontare-due-progetti-realizzabili"></a>
### Comparer deux concepts constructifs

Choisir **Variants > Nouvelle variante de cette ...** - Ctrl+Shift+N). Donnez les options de noms clairs comme « East Bays Without Storage » et « East Bays with Storage ». Vous pouvez renommer la variante active du menu. Sélectionnez l’un pour éditer sur la barre. Le site, les bâtiments, les obstacles et la consommation sont partagés. Les sous-marins, les équipements, les connexions, les pertes et l’économie distinguent les options. Utilisez des révisions distinctes pour comparer différentes géométries de bâtiments ou des modèles de changement.

courir **Les variantes sont comparées...** - Ctrl+Shift+C). Attendre chaque colonne pour terminer l'ordinateur. Si un erreur remplace les valeurs, retournez à cette variante et corrigez la cause. Comparaissez la capacité, le rendement et les nuances d'abord, puis la couverture, l'investissement, le NPV et le paiement. La meilleure valeur évoquée de chaque ligne peut appartenir à un design différent. Copiez la table et enregistrez le temps, le profil de charge et les dates de cité. Pour supprimer une variante, passez à une autre d'abord et vérifiez que le nom est supprimé.

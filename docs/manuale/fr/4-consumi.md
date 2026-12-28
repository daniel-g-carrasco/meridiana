<a id="4-consumi"></a>
# 4. Consommation

Combien d’énergie va utiliser le atelier pendant que le toit-à-garde est en production? Deux sites utilisant 12,000 kWh par an peuvent donner des réponses très différentes. L’un travaille du lundi au vendredi, l’autre fait des magasins froids toute la nuit. Avant de mesurer le système, établissez quand le site prend la puissance et vérifiez que la simulation reflète ses heures de fermeture.

<a id="da-dove-vengono"></a>
## Où il vient

Ouvrir **Consommation** avec Ctrl+4 et choisir **Base**. Utilisez un billet pour identifier le point d'approvisionnement. Entrez dans le **Code POD**Choisir **Alimentation** d'Utilisation à faible tension et à tension moyenne, et entrer **Puissance souscrite** dans le kW. Si le code est marqué, vérifiez la séquence IT, trois chiffres, E et huit chiffres. Il vérifie le format. En entrant le code ne reçoit pas les lectures de métres.

Définissez la limite de charge. Si le toit ne fournit que le atelier, laissez-le hors le métier de bureau séparé. Lorsqu’un générateur fonctionne déjà, les importations de réseau peuvent omettre la demande réunies sur le site. Reconstruire la demande sur les intervalles de matching des enregistrements disponibles avant de modéliser un remplacement. Si vous n’avez que des lectures d’importation, identifiez exactement quelle charge vous modélisez.

<a id="scegliere-la-base-e-conservare-le-misure"></a>
### Choisir une base et préserver les lectures

Utilisez des lectures si elles couvrent les opérations représentatives, les factures mensuelles si vous connaissez le modèle saisonnier, ou les bandes annuelles si tout ce que vous avez est une défaillance tarifaire. Avec un total, vous pouvez explorer plusieurs calendriers plausibles. Enregistrez la période et distinguer les lectures réelles des estimations et des ajustements. L'ajout de douze factures avec des dates de surcharge compte une partie du fardeau deux fois.

Économisez une révision avant de changer la base. Le détour d'une courbe mesurée supprime les lectures du calcul et des données actuelles. Le retour à un total annuel nette les défauts les plus fins. Undo les changements immédiatement pour les récupérer, ou réouverture de la révision ou importation du fichier d'origine à nouveau. Les variantes du même projet partagent les données de consommation.

<a id="dal-totale-annuo-a-una-settimana-di-lavoro"></a>
### De la semaine annuelle à la semaine ouvrable

Choisir **Total annuel**, entrer 12,000 sous **Consommation annuelle** et sélectionnez A **Profil type**. avec **Bureau**et vérifier **Semaine** Pour la différence entre un après-midi de semaine et le dimanche. Switch à **Constant** Sans changer le total et sans compter. La charge moyenne reste environ 1.37 kW, ou 12,000 kWh divisée par 8,760 heures. Dans le second cas, la courbe de durée devient horizontale. Si le total change aussi, vérifiez si le champ est toujours définit automatiquement.

Pour un ménage, distinguer l’occupation du jour de l’absence pendant les heures de travail. Pour l'industrie, comparez le changement d'une journée par semaine, deux changements y compris le samedi matin et l'opération continue. Les boutiques, les écoles et les hôtels ont chacun leur propre profil. La forme pond les heures, les types de jour et les mois différemment. Même si le total vient d’un compte, l’heure de sommet résultant reste une estimation.

Dans le profil italien, le zéro dans le champ annuel invite à l’estimation automatique. Jusqu’à 20 kWp, le programme assume une maison. Au-dessus de cette taille, il assume un business à changement unique avec une demande basée sur la production où elle est disponible, ou estimée à partir de la capacité du système. C’est une convention de modélisation. Sur un stock, la production et la consommation annuelles similaires peuvent donc être une conséquence de l’estimation elle-même. Vérifiez l'explication ci-dessous des champs et la source avant de tirer des conclusions sur les opérations du site.

<a id="ripartire-le-bollette-senza-perdere-la-stagionalità"></a>
### Conserver la demande saisonnière lors de l'entrée des factures

Sous **Annuel, par tranche**6,000 kWh pour F1, 4,000 pour F2 et 2,000 pour F3. Sélectionner **Calculer**, vérifiez le 12,000 kWh total et comparez les trois sommes dans la **Mois** table de table. Le changement du profil redistribue l'énergie dans chaque bande tout en conservant les trois énergies totales. Une bande de zéro avec deux bands complets ne contribue rien. Obtenez la lecture manquante avant d’accepter la division.

Si le service est terminé en août, vous pouvez passer à **Mois par mois et tranche (factures)**. Le réseau peut initialement contenir des chiffres ronds de la charge précédemment calculée. Remplacer tous, un mois par semaine, confirmant chaque cellule. Comparaissez les trois cellules de l'août avec la consommation en constante, puis les douze lignes avec le rapport annuel. Le calcul maintenant conserve chaque mois et la combinaison de bandes. Le profil détermine toujours les heures dans chaque combinaison qui comptent pour ces kWh.

<a id="preparare-il-csv-del-contatore"></a>
### Préparer le métro CSV

Travailler sur une copie avec une ligne de tête et un point de mesure. Placez le jour avant le mois et utilisez l'heure de départ de chaque intervalle. Si le fournisseur imprimera les lectures à la fin des intervalles, déplacez chaque lecture à son début, y compris la lecture de minuit. Gardez l'original pour vérifier les limites de la journée. Le lecteur reconnaît les tables, les commas et les semicollons. Avec un comme décimal, utilisez l'un des deux autres délimitateurs.

**Une ligne par intervalle.** Gardez la date et l'heure ensemble ou en deux colonnes, plus une seule colonne de valeur. Par exemple, avec le titre `Data,Ora,kW`La ligne `15/01/2025,08:15,4` Il représente une moyenne de 4 kW. Supprimer les comptes, les totals, l’énergie réactive et les exportations de la copie. Le lecteur peut traiter la dernière colonne numérique comme la lecture et combiner d'autres champs avec la date. Seul un total plausible ne peut pas identifier la colonne correcte.

**Une ligne par jour.** Gardez la date suivie par 24, 48 ou 96 colonnes numériques en conséquence, pendant des heures, demi-heure ou quart-heure respectivement, à partir de minuit. Supprimer la colonne quotidienne totale. Vérifiez que le nombre de lectures est cohérent. Pour les jours avec des heures répétées, préférez les lignes d'intervalle individuelles avec des offset UTC explicites.

<a id="importare-e-controllare-le-unità"></a>
### Unités d’importation et de vérification

Sélectionner **Courbe mesurée (CSV)**. Avant de choisir **Importer un CSV…**et Set **énergie par intervalle (kWh)** ou **puissance moyenne (kW)**. Vous pouvez également ouvrir le fichier picker avec **Courbe** ou **Computing > Importation d'une courbe de charge ...**. Vérifiez le nombre de valeurs importées et comptez l'année. Le nombre se réfère aux lectures reconnues, qui peuvent enregistrer les heures résultant.

Quatre quarts successifs, en moyenne 4 kW, représentent chacun 1 kWh de circoncision, ou 4 kWh en total. Si l'heure montre 16 kWh, vous lisez probablement kW en kWh. En revanche, si le fichier montre déjà quatre lectures de 1 kWh, le choix de kW donnerait seulement 1 kWh en total. Corrigez l’unité et réimportez. Pour les rangs timestampés, le programme convertit la puissance en utilisant l'espace médian entre des instants distinctes. Standardiser les données d’abord si la fréquence de l’échantillon change.

<a id="verificare-calendario-e-lacune"></a>
### Vérifier le calendrier et les lectures manquantes

Les lectures dans la même heure sont ajoutées ensemble. Les lignes doublées peuvent infliger la demande, tandis qu'un quart manquant peut le réduire sans laisser une heure manquante. Vérifiez les duplications, les signes négatifs, les lacunes et les changements d’échelle avant l’importation. Si aucun couple valide n'est trouvé, vérifiez le titre, le délimiteur, la date et le séparateur décimal sur une ligne ordinaire et une avec des valeurs fractionnelles.

Lorsque les heures rentrent, deux lectures locales à 02:00 peuvent représenter des instants différents. Les horaires de l’ISO comme `2025-10-26T02:00:00+02:00` et `2025-10-26T02:00:00+01:00` Laissez le programme les distinguer. Sans offset, des heures ambigues peuvent être perdues et des heures de printemps inexistantes peuvent se déplacer. Un défaut dans le calendrier seul est une preuve insuffisante d’un fermeture.

Le tableau de calcul donne des jours sur l'année de référence en regardant près de chaque date pour le même jour de la semaine. Il rejette une courbe si plus de 20% des heures sont absentes après l'alignement. Dans ce cadre, il interpola les lacunes et peut étendre les valeurs aux extrémités. Cette tolérance ne donne aucune garantie de la qualité des données. Si la saison de sommet est manquante, récupérer ce délai ou utiliser les factures et divulguer l'approximation.

<a id="ricostruire-il-carico-di-un-sito-misto"></a>
### Rétablir la demande sur un site d’utilisation mixte

Considérez un marché couvert avec des magasins froids et des canopies PV en cours de marche au-dessus des bannières. Si le refroidissement et la charge partagent un mètre, vérifiez si la courbe principale de la mesure comprend déjà les chargements avant d'ajouter des lectures. En un quart d'heure avec 6 kWh au métre principal, dont 2 sur les chargants, la consommation du site est encore 6 kWh. En les ajoutant à nouveau, il le fera atteindre 8 kWh précisément lorsque vous voulez évaluer la couverture solaire.

Pour modeler de nouveaux chargés, préparez une série séparée d'augmentations de prévision en dehors du programme, ajuster avec les intermédiaires de mesure et importer la somme dans une révision séparée. dans **Semaine** Cherchez l'augmentation lorsque les véhicules retournent, puis vérifiez que la charge de base de nuit est inchangée si la charge se termine pendant la journée. Si la demande augmente également les dimanches lorsque les véhicules sont en détour, vérifiez le calendrier utilisé pour construire la série.

Dans une école avec un toit placé et une salle de sport d'après-midi, la salle peut rester ouverte lorsque les salles de classe sont fermées. Comparaissez le profil scolaire avec les bandes tarifaires dans un mois de vacances et un mois d'enseignement. Si l'utilisation du soir est significative, conservez au moins les factures mensuelles et indiquez que les heures d'entraînement restent estimées. Déterminer si le terrain occidental sert cette charge nécessite des lectures qui distinguent tard après-midi de la soirée.

<a id="i-risultati"></a>
## Les résultats

dans **Comment c’est calculé**Identifier la base utilisée en fait. Si un profil synthétique apparaît toujours lorsque vous attendez des lectures, vérifiez que l'importation est terminée et que vous n'avez pas changé de modes. Pour l'inspection partagée et les commandes de copie voir [Charte](3-producibilita.md#leggere-e-conservare-un-grafico).

<a id="consumo-allanno"></a>
### Consommation annuelle

Comparaison de la liste avec la déclaration d'approvisionnement et **Mois** avec des factures individuelles. Pour les données mesurées, enquêtez également sur les différences dues à la cartographie du calendrier. dans **Année**Chaque colonne est un jour et chaque rangée est une heure. Une bande horizontale forte suggère une utilisation récurrente. Une colonne isolée garantit de vérifier les lectures de ce jour-là. **Journée type** Les heures et les mois sont en moyenne, en éloignant ces exceptions.

Pour chaque jour, en 24 lignes, le **Année** La matrix moyenne l’heure d’automne répétée et interpole l’heure manquante de printemps de ses voisins. La matrice annuelle de l'énergie utilisée sur le site suit la même convention. Pour réconcilier les totales, utilisez la série horaire avec des offset UTC et évitez le sommet des cellules de carte.

<a id="le-fasce"></a>
### Les bandes

Dans le calendrier italien du programme, **F1** couvre les jours de travail du lundi au vendredi de 08:00 jusqu'à mais sans 19:00. **F2** couvre de 07:00 à 08:00 et de 19:00 à 23:00 ces jours-ci et de 07:00 à 23:00 les Samedi. D'autres heures, les dimanches et les vacances publiques tombent en **F3**. Le check-in commence à 07:00 et 08:00 le mardi ordinaire. La différence affecte les économies lorsque [Prix](5-bilancio.md#prezzi) différent !

<a id="la-forma-dei-consumi"></a>
### Forme de la consommation

Lire **Heure la plus haute** Le plus haut de l'heure signifie pouvoir. Un petit start-up peut le dépasser. **Talon** C'est le cinquième pourcentage, un niveau atteint ou dépassé pendant environ 95% des heures. Une charge moyenne de 2 kW et un sommet de 8 kW donnent une **Facteur de charge** à 25 %. **Durée** Les heures sont en cours de descente. Un sommet à gauche suivie d'une longue section basse indique quelques heures exigeantes mais ne vous dit pas quand elles se produisent.

Retour à **Semaine** Ils sont localisés en moyenne dans la semaine. Comparer **Entre 8 et 18 h** et **Week-ends et jours fériés** avec les heures d’ouverture prévues. Ces actions peuvent être surlapées. Le samedi à 10:00 appartient à tous les deux. Si le site ne fonctionne que la nuit et que le graphique monte à midi, vérifiez le profil et la zone horaire avant de procéder au bilan.

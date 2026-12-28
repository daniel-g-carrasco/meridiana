<a id="3-producibilità"></a>
# 3. Production

Un plafond non bloqué, un plafond plat avec des lignes tapées et une canopie à côté d'un bâtiment peuvent avoir la même puissance évaluée. Ils diffèrent en ce qu'ils reçoivent la lumière du soleil, à quel point leurs cellules courent et à quel point les ombres se déplacent par-dessus les filets. Pour expliquer une différence dans la production, maintenez une variante de base et modifiez une condition à la fois.

Ouvrir **Production** avec Ctrl+3. Dans les propriétés, réviser les arées par orientation, refroidissement, inversions et pertes. Vérifiez le temps, puis sélectionnez **Calculer** ou de la F5. Suivez les progrès sur la barre de statut. Une fois terminé, vérifiez le résumé de la plante calculée et **Source**. Si un éditeur rend les résultats en vieillissement, les chiffres qui sont encore visibles décrivent le cours précédent. Si un erreur se produit, lisez les détails et résoudrez la cause avant de les enregistrer.

<a id="collegamento-dei-moduli"></a>
## Module de connexion

Commencez par le compte sous **Arrasée**. Pour chaque orientation, comparez le nombre de modules, kWp, tilt et azimuth avec le layout. Deux plaques de toit peuvent donner deux contributions distinctes. Un plafond de l'est-ouest sur un seul toit peut faire la même chose. Si vous attendez deux directions et que vous ne voyez qu'une, vérifiez le layout et l'orientation dans **Installation** avant de changer les coefficients de perte.

Partager les modules connectés avec les modules. Seuls les modules dans une chaîne connectés à une entrée d'un onduleur présent dans le design génèrent de l'énergie. Avec aucun module placé, il n'y a pas de règle à compter. Avec des modules mis, mais pas un connecté, la production est zéro. La comparaison PVGIS prend également en compte les connexions. Un module en dehors d'une chaîne reste sur le plan, contribue à la capacité DC installée et peut jeter une ombre.

Si vous ajoutez une ligne au-delà d'une lumière de toit, sélectionnez **Aller à l’Installation** et localiser les modules non connectés. Vérifiez l'onduleur et l'entrée, complétez les lignes si la configuration le permet ou redécouvrez la connexion affectée. Révision **Contrôles** Et puis, le F5. Si la capacité reste la même pendant que le module connecté compte et kWh augmente, vous avez mis une partie du layout existant en service. Enregistrez les modules qui ont été intentionnellement laissés désactifs.

<a id="il-meteo-del-sito"></a>
## Le temps du site

Hover sur **Source** au-dessus des résultats Lisez l’origine et la période et, pour un EPW, la station et la distance. Distinguer le temps choisi pour la prochaine course à partir de la source attachée aux chiffres sur l'affichage. Voyez aussi les derniers **Bilan et économie**Dans le **Consommation** Lorsque la demande est estimée à partir de la production, dans **Installation** pour les conditions dérivées de l'année et dans la légende de la carte. Identifier explicitement le temps synthétique.

Un an typique combine la radiation solaire horaire, la température et le vent et peut rassembler des mois de différents années. Utilisez-le pour comparer les concepts sur la même base météorologique. Expliquer une lecture de métre pour un mois particulier précédent nécessiterait également le temps de ce mois et les conditions d'exploitation réelles. Une discorde contre un an typique seul ne peut établir une faute.

<a id="pvgis"></a>
### PVGIS

Vérifiez d’abord la localisation de la carte et l’ascenseur disponible. Avec l’autorisation autorisée, Meridiana peut déjà avoir demandé les données. Choisir **Depuis PVGIS** pour les mettre à jour. Le service du Centre commun de recherche de la Commission européenne fournit l’année typique et, séparément, le profil horizontal lointain. Pour ces deux données, le programme essaye la version 5.3 et, si nécessaire, 6 beta.

Si l'année arrive mais l'horizon ne le fait pas, le temps peut toujours être utilisable. Dans une vallée, vérifiez spécifiquement la source de l'horizon avant d'évaluer la production du matin. Un tick permet l’utilisation du profil disponible. Il ne peut pas reconstruire la rivière par lui-même. Ouvrir **Détails** sur la barre de statut pour distinguer les problèmes de maintenance, de connexion et les données manquantes. Utiliser **Réessayer** lorsque le service est à nouveau disponible.

Un an valide pour le site reste disponible si une mise à jour échoue. Les données acquises restent dans le cache et sont inclus lorsque vous enregistrez le projet, ce qui permet la récalculation hors ligne sur un autre ordinateur. Si vous déplacez le site, vérifiez que de nouveaux données ont été obtenues. Le programme ne réutilisera pas le temps de l'ancien emplacement pour le nouveau point. Sous **Fiche > Configuration > Confidentialité** Vous pouvez désactiver l’accès au réseau pour le temps.

<a id="scegliere-una-stazione-e-importare-un-epw"></a>
### Choisir une station et importer un EPW

Pour un toit industriel sur la côte comparez la station et le site de l'exposition à l'air, l'altitude et la distance de la mer. Une station proche sur une rivière peut être moins représentative qu'une station plus lointaine sur la même côte. Gardez la raison et une révision avec le temps précédent. Le temps appartient au site partagé, donc une nouvelle variante seule ne peut pas séparer les deux données.

Choisir **Depuis EPW…** Sélectionnez le fichier local. Important soutient undo et fonctionne sans autorisation réseau. Il nécessite une période horaire complète de janvier à décembre avec les lignes de données 8,760 en ordre calendrier. Si le rejet est rejeté, vérifiez le titre, la fréquence, les valeurs manquantes et les jours supplémentaires. Obtenez un fichier cohérent sans remplir les lacunes avec des zéro. Vérifiez la station, la distance et la période après F5 et encore dans le rapport. Si les années source sont manquantes, conservez cette qualification dans la livrable.

L’horizon reste séparé de l’EPW. Dans les zones de temps fractionnels, un intervalle de production peut surplombre deux heures de consommation. Si 2 kWh s’étend sur des portions égales de chacun, le bilan allouera 1 kWh à chaque heure, assumant une puissance moyenne constante dans l’intervalle. Comparaison des intervalles sur la même base de temps lors de la vérification du registre.

<a id="gestire-la-riserva-onebuilding"></a>
### Gérer le Fallback de l'OneBuilding

dans **Nouveau projet** ou site **Propriétés**- permet **OneBuilding** Pour un EPW de retour. L’option commence par s’ouvrir. Un projet confidentiel nécessite également l’autorisation pour PVGIS. La désactivation du temps en ligne dans les paramètres de confidentialité maintient les deux services hors.

Lorsque PVGIS ne peut pas fournir l’année et que le site manque des données utiles, le programme recherche le catalogue européen local pour la station la plus proche dans les 30 km. Ce rayon est un programme de sélection de stations. La recherche utilise des coordonnées précises sur l'ordinateur. Demander l'archive de climate.onebuilding.org révèle la zone de la gare. Si aucune station appropriée n'est disponible, utilisez un EPW local vérifié.

Avec le temps en arrière en utilisation et les permis activés, le programme vérifie PVGIS à nouveau sur réouverture et tous les 30 minutes. **Conserver l’EPW** Réserver les chiffres. **Utiliser PVGIS** La période change et la réévaluation commence. **Annuler** récupérer les données antérieures. Réviser le choix avec **Depuis PVGIS**. Un EPW importé manuellement ne déclenche pas de vérifications périodiques.

<a id="interpretare-il-secondo-parere"></a>
### Interprétation de la deuxième opinion

Lorsque disponible, **PVGIS, second avis** Il affiche le résultat PVcalc à côté de la simulation. Lisez la période indiquée sur le fil, la technologie crystSi2025 et la moyenne 2005-2023 de la base de données SARAH3. La comparaison utilise son propre modèle et aggregera les pertes. Le moyen multi-annuel peut différer de l'année typique même avec une géométrie identique. Une réponse comparative manquante ne fait pas zéro la simulation locale.

Si Meridiana donne 10,500 kWh contre 10,000 kWh, la différence relative à PVGIS est +5%. Utiliser **Mois** pour le localiser. Une discrepance d'hiver pour un entrepôt derrière un bâtiment élevé suggère de vérifier les ombres à des angles faibles du soleil. Une différence uniforme demande de vérifier d'abord les hypothèses de capacité et de perte connectées. Testez ces lignes en modifiant une entrée à la fois dans la copie de comparaison.

<a id="ombre-e-mappa-di-irraggiamento"></a>
## Les ombres et la carte du soleil

Utilisez la vue 3D pour identifier l'objet qui jette l'ombre, la carte pour localiser son effet sur le plan concerné et le calcul annuel pour quantifier la conséquence électrique. Sur une terrasse de toit avec un couvercle de scène, vérifiez d'abord que le volume soit réellement projeté au-dessus du niveau du toit. Une exclution sans hauteur peut garder les modules clairs sans représenter le volume qui intercepte la lumière du soleil.

<a id="seguire-una-giornata-e-leggere-i-piani"></a>
### Une journée et la lecture des vols

Sur la barre solaire de la vue 3D, ouvrez le calendrier à partir de la date, choisissez le jour et déplacez le slider de temps au début du changement. Lire le temps de l’horloge. Commencez le jeu, arrêtez lorsque l'ombre atteint la première ligne et comparez le matin et l'après-midi. Répétez en hiver et en été du même point de vue. Si le soleil est au-dessous de l’horizon, changez le temps. Avant de corriger une ombre sur un côté inattendu, vérifiez le nord, l'emplacement du site et l'orientation du modèle importé.

Sur le plan ou en 3D, appelez-vous **Voir la carte du soleil** avec I. Attendre la prévision et ensuite le résultat détaillé. Si la légende dit **à mettre à jour**, laissez le traitement se terminer ou vérifier le temps avant de lire les valeurs. Sous **Couleur**Choisir **Toitures** d’étudier les surfaces disponibles avant la mise en place ou **Modules** Évaluer le layout réel. Si aucun module n'a été mis, retournez à la toiture.

dans **Automatique** mode, où les modules s'allongent loin du toit, la carte d'irradication annuelle donne la priorité au plan module. Pour comparer un layout de flush à un ballasté, lisez l'avion, l'unité et la source dans la légende et hover sur les mêmes lieux. Des couleurs similaires sur différentes échelles peuvent représenter des valeurs différentes.

Sur un modèle IFC avec un plafond irrégulier, certains modules peuvent s'asseoir sur un avion d'aide auxiliaire. Dans la section, vérifiez l'altitude centrale et le filet relatif au toit importé. Si la carte module montre une bande d'ombre que vous ne pouvez pas identifier sur le toit, vérifiez quel avion l'ombre traverse et à quelle hauteur. Correction de la géométrie de référence dans une révision et comparaison des mêmes modules avec le temps et les connexions inalterées.

<a id="scegliere-la-grandezza-da-confrontare"></a>
### Choisir ce qu'on compare

Sous **Afficher**Choisir **Perte %** - à isoler l'effet des obstacles relatives au même point sans leur effet. Si une localisation reçoit 1,000 kWh/m² et reçoit 900, la perte est 10%. Ne pas appliquer ce 10% sur la production de l'ensemble de la chaîne. Switch à **kWh/m²** Comparaison annuelle de l’énergie solaire sur chaque avion. Un terrain légèrement ombragé peut encore recevoir moins d'énergie qu'un mieux orienté.

avec **Heures de soleil**, choisissez le 21 décembre, le 21 juin ou la référence équinox du 20 mars. Comparaissez le bord près du parapet avec le centre du terrain. La durée de l'accès solaire décrit l'obstruction géométrique au jour choisi. Deux heures de faible soleil ne fournissent pas la même énergie que deux heures près du midi. Retour à l’irradication annuelle et recommencez la variante avant de faire une option finale.

<a id="separare-orizzonte-ostacoli-e-file"></a>
### Séparation de l'horizon, des obstacles et des nuances de ligne

dans **Pertes** Réservez les paramètres pour **Ombrage de l’horizon lointain** et **Ombrage des obstacles de la scène**. Dans une variante diagnostique, désactivez seulement la dernière, recommencez et enregistrez la différence kWh. Récupérer avant de tester l’horizon. Le premier test couvre des objets tels que les parapets, les structures de toit et les bâtiments voisins, le second le profil de terrain lointain. Les roues peuvent toujours s'ombre avec les obstacles de scène handicapés.

Pour les lignes entier-monter, comparez deux plaques avec le même modèle de lignes et module. Vérifiez si un espace plus large coûte une ligne entière. Sur un toit à l'est-ouest, inspectez les deux orientations à des heures opposées de la journée. Pour une canopie traversée diagonnellement par une ombre de tour, comparez deux arrêts de fil avec les mêmes modules. La zone ombragée peut rester identique alors que la perte électrique change. Vérifiez toujours que les connexions révisées sont réalisables.

<a id="i-risultati"></a>
## Les résultats

Lisez les quatre chiffres principaux ensemble. Lorsque vous comparez deux layouts sur le même bâtiment, enregistrez également les modules connectés, le set de données météorologiques, les pertes et la puissance AC. Cela séparera un rendement plus élevé par kWp de l'effet d'installation de plus de modules.

<a id="energia-allanno"></a>
### Énergie par an

Le fil montre l'énergie AC typique annuelle en kWh au métre après les pertes simulées. C’est le point de départ pour l’équilibre. Les ventes dépendent toujours de la demande, du stockage et des limites d'exportation. dans **Mois**Vérifiez que les énergies mensuelles ajoutent au total dans le cadre du roulement. **Journée type** Il montre la puissance moyenne par heure et par mois. Une courbe matinale plus élevée peut expliquer la préférence d'un pâturier pour le terrain à l'est.

<a id="producibilità-specifica"></a>
### Productible spécifique

Diviser l’énergie annuelle par le kWp évalué. Avec 12,000 kWh et 10 kWp vous obtenez 1,200 kWh/kWp. Une variante 9 kWp qui produit 11,250 kWh atteint 1,250 kWh/kWp mais fournit 750 kWh moins par an. Si vous avez élargi l'espace de rang, comparez l'énergie totale et la consommation de soi avant de choisir la deuxième option.

<a id="indice-di-prestazione"></a>
### Indice de performance

PR compare la performance spécifique avec l'énergie solaire incident sur les avions modules, pesée par la capacité d'array. Avec 1,200 kWh/kWp et 1,500 kWh/m² sur l'avion à une référence de 1 kW/m², le rapport est 0.80 ou 80%. Pour plusieurs orientations, utilisez la figure pesée dans **Comment c’est calculé**. Les données de station horizontale ou une valeur de toit unique donnerait des dénominateurs différents.

<a id="potenza"></a>
### Puissance

Lire le module kWp dans les conditions de test standard (STC), l'onduleur AC kW et le rapport DC/AC. Avec 10 kWp sur 8 kW AC, le ratio est de 1.25. Pour quantifier le clipping, recherchez la perte de surcharge et les données d'inversion individuelles. Une moyenne mensuelle rondée pour une heure donnée peut cacher les quelques heures lorsque l'un des inversors se sature alors que l'autre rentre en dessous de la capacité.

<a id="leggere-e-conservare-un-grafico"></a>
### Lire et économiser un tableau

Passez sur une barre, point ou cellule pour lire sa catégorie, sa série et sa valeur. Avec plusieurs séries, cliquez sur une entrée légendaire pour la cacher et cliquez à nouveau pour la restaurer. Dans la barre partagée, le titre se déplace de **Graphique** à **Tableau** Pour lire les valeurs de côté à côté et copier les lignes sélectionnées. Vérifiez si les colonnes représentent des énergies, des moyennes ou des pourcentages avant de les ajouter.

Sur des longues courbes comme **Durée** en consommation, utilisez la roue au-dessus du point d'intérêt ou tirez avec le bouton gauche pour zoomer dans un débit. Téléchargez avec le bouton moyen pour pan et double-click ou sélectionnez **Tout afficher** Réservez la gamme. Sur les diagrammes sans zoom, la roue tourne la page.

Pour copier avec le clavier, cliquez sur le point et appuyez sur Ctrl+C. Le menu ou Shift+F10 ouvre son menu. Cliquez droit sur un point et choisissez **Copier les valeurs** Pour un point de vérification, **Enregistrer en SVG…** pour un défilé vecteur ou **Enregistrer en PNG…** Pour une image. Vérifiez le zoom et la série visible d’abord. Ouvrez à nouveau l'image et vérifiez le titre, les unités et la gamme avant de la placer dans un rapport extérieur. Pour les données horaires complètes, utilisez le [Registre](6-relazione.md#esportare-le-serie-orarie).

<a id="perdite"></a>
## Pertes

Utilisez le **Pertes** Le diagramme pour suivre les étapes de la lumière du soleil à la mesure. Chaque changement est lié à son propre pas. Par exemple, perdre 10% de 100 et ensuite 10% des 90 feuilles restantes 81. En ajoutant les deux pourcentages, il serait incorrectement de 80 pour cent. Pour expliquer une différence entre les variantes, trouver le premier pas où les valeurs diffèrent.

<a id="trasposizione-riflessione-e-temperatura"></a>
### Transposition, réflexion et température

**Modèle de transposition** Perez 1990 est le point de départ, Hay et Davies et le modèle isotropic. Comparaissez-les avec le même temps si la radiation diffuse est importante lors de la sélection entre une façade de couverture et un toit. **Réflectance du sol (albédo)** Il commence à 0.20 et est une fraction. Un changement de valeur plus élevé reflète la radiation. Il ne calcule pas la génération arrière-side pour un module bifacial.

Pour le reflet de verre, vérifiez si le module a un profil d’angle d’incidence modifier (IAM), par exemple à partir d’un fichier PAN. Le modèle ASHRAE commence par b0 de 0.05. Avant d'attribuer une discrepance matinale à la soie, vérifiez le comportement à l'incidence de la graisse.

Sous **Arrasée**, définissez le réfrigérateur arrière pour chaque sous-marin pour correspondre au détail de la construction. Le modèle thermique offre une circulation d'air libre (Uc 29), un duct ventilé derrière les modules de toit parallèle (Uc 20) ou un dos isolé intégré (Uc 15). Pour une canopie ouverte et un toit intégré, comparez les températures cellulaires pendant les heures d'irradication élevées. Une partie plus isolée dissipera moins de chaleur. Vérifiez la perte de température et les conditions mises à jour dans la plante.

<a id="distinguere-le-perdite-elettriche"></a>
### Distinguir les pertes électriques

Suivez la séquence de la lumière qui atteint les cellules à la puissance DC. Le programme séparera l’effet du niveau d’irradication de celui de la température. Un module peut recevoir la même irradiation annuelle que l’autre mais passera plus de temps à faible lumière. Avant d'attribuer la différence au type de module, vérifiez le comportement décrit dans les étapes et toute approximation rapportée pour le fichier de données disponible.

Pour un bâtiment établi, identifiez une chaîne traversée par l'ombre de la plaque supérieure. La lumière perdue et la conséquence électrique pour les modules en série sont des contributions séparées. Par défaut, le calcul s'applique à l'effet électrique complet de l'ombre. Lors de l'évaluation des optimisateurs, vérifiez quels modules partagent chaque appareil et comparez l'énergie nette après la conversion. Les pertes de dispositif ou le clipping ultérieur peuvent absorber une partie d'un gain en hausse.

<a id="impostare-le-perdite-di-esercizio"></a>
### Déterminer les pertes opérationnelles

dans **Pertes** Commencez par les valeurs indiquées dans le projet. Une nouvelle configuration commence avec 2% de sol, une perte de qualité de module zéro et 1% d'erreur. Une perte de qualité négative représente un gain. Documentation de chaque changement. Pour un dépôt en poussière, comparez deux suppositions annuelles de sol sans traiter une lecture après des mois de sécheresse comme une moyenne annuelle fiable.

Conserver **LID selon la fiche technique du module** sélectionné pour utiliser la perte déclarée de premier an ou le recul de 1% en cas d'absence. Pour spécifier un pourcentage, nettoyez la boîte, entrez la figure et vérifiez son origine dans les étapes de calcul. Évitez de le compter à nouveau dans la dégradation annuelle utilisée pour le bilan.

Les pertes initiales de câble sont 1.5% DC à STC et 1% AC à la puissance AC évaluée. Ce sont des conditions de référence. Les pertes annuelles dépendent de la charge horaire. Pour une canopie loin de la substation, entrez des estimations des calculs de câbles dans les conditions correspondantes. La non-vélité commence à zéro et représente une réduction globale. Pour une fermeture de mi-été prévue, évaluer les heures spécifiques séparément.

<a id="come-è-calcolato"></a>
## Comment c’est calculé

Ouvrez la barre de ce nom ou suivez le lien du panneau d'aide à l'étape pertinente. Lisez la formule, l’explication, les chiffres et les unités, l’origine de chaque entrée, le résultat et la référence. Distinguer les choix de concepteurs des défauts, des données, des sources météorologiques et des quantités modélisées. Avec plusieurs rayons, vérifiez à quel point chaque étape se réfère avant de le comparer au total.

Lorsqu’un pas contient un exemple numérique, identifiez l’heure ou arrêtez-la et comparez les valeurs remplacées avec les quantités ci-dessous de la formule. Cliquez droit sur l’expression et choisissez **Copier la formule (LaTeX)** pour conserver sa source. Inclure les valeurs, les unités et les sources lors de la citation dans une note de calcul.

Finir avec **Ce que le modèle ne comprend pas**. Si le design dépend de la neige, de la réponse spectrale, des gains bifaciaux ou des pertes transformatrices, identifiez ce que la calcul couvre réellement et gardez les calculs supplémentaires séparés. Pour un onduleur à plusieurs entrées, vérifiez les données de chacune avant d’appliquer un résultat global aux différents MPPT. Établissez toute approximation qui pourrait affecter le choix dans le livrable.

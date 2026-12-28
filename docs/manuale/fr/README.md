<a id="manuale-di-meridiana"></a>
# Manuel de Meridiana

**Partez des pièces transmises par le client.** Un plan coté et une coupe permettent de commencer la modélisation. Avec une facture et une puissance cible, vous pouvez déjà estimer la consommation en laissant l’implantation provisoire. Pour un fichier IFC, vérifiez d’abord le repère spatial. Si vous reprenez un projet, identifiez les calculs déjà réalisés avant de modifier un paramètre.

Pour vous exercer, ouvrez l’[atelier de conception](laboratorio.md). Pour une action précise, consultez le [répertoire des commandes](comandi.md). Pour un signalement sur le dessin, ouvrez les [vérifications](verifiche.md). Avant de déléguer une tâche, lisez la rubrique [serveur MCP](#server-mcp-in-sola-lettura).

<a id="inizio"></a>
## Un premier travail, de la recherche à l’enquête

**Démarrez un record de travail.** Pour chaque note d'entrée source, date, unité et confiance. Distinguer la longueur de la bande de la projection horizontale, l'altitude au-dessus d'un toit à l'élévation au-dessus du sol et nommer la puissance de l'énergie au-delà d'un intervalle. Demander des niveaux manquants de la part du contrôleur. Si le travail doit continuer, enregistrez quelle variante ou révision contient l'hypothèse.

**Choisissez le fichier > Nouveau.** Nommez le projet, localisez le site, vérifiez le profil réglementaire et décidez quels services peuvent recevoir des informations. Connectez le travail local si nécessaire. Sauver le premier `.mer` Avant de dessiner. Pour un document entrant, vérifiez le nom, le site, la variante et la source météo. Utilisez le sauvetage pour travailler sur une copie.

**Définir les points de vue.** Dans Modélisation, gardez le plan et 3D à côté. Choisissez un bâtiment dans l'arbre, vérifiez sa résolution évoquée et lisez Propriétés. Cache temporairement un panneau si l'espace est étroit. Isolez une zone avec la boîte de section pour lire une différence d'altitude. Si un élément disparaît, réinstallez la boîte et ajustez le dessin avant de le récupérer.

**Mouvement entre phases.** Utilisez les panneaux ou la roue au-dessus d’eux. Dans Plant, comparez les modules placés, les modules connectés et les entrées. Dans la production, vérifiez l'année météo et les causes de perte. Consommation, vérifiez la source de charge. Dans Balance et économie, comparez les échanges, les stocks et les hypothèses financières. Dans le rapport, réviser les alertes et ouvrir le PDF exporté. Un résultat visible peut appartenir à une course antérieure. Attendre que l’actualisation soit terminée.

<a id="copie"></a>
### Variant, copie et révision

**Une variante** Comparer les alternatives sur le même site. Dans la configuration actuelle, choisissez Nouvelle variante de cette variante, nommez-la après le changement et variez une famille d'entrée à la fois. Le classement, les produits, les circuits et les économies peuvent différer. Les bâtiments, les exclusions, la consommation et les paramètres de rapport sont partagés. Changement de l'obstacle qui éclipe deux champs change la base des deux alternatives.

**Une révision** Il enregistre une nouvelle base commune ou il congelera un problème. Utilisez Save comme nouvelle révision et vérifiez le titre. Gardez deux fichiers pour tester différents profils de charge. Enregistrez les dates d'entrée et la version du programme dans la comparaison. Lorsque vous récupérez une session fermée sans l'épargne attendue, vérifiez quelle version vous ouvrez avant d'accepter la récupération. Sauver la copie récupérée séparément et comparer les dernières modifications.

<a id="disposizione"></a>
### Layout et clavier

Le panneau Project vous aide à identifier et à sélectionner des objets. Les propriétés modifient l’objet actif. La fermeture de l'arbre persiste par le biais des changements phases à l'intérieur de la fenêtre. Lors de la réouverture, Project et Propriétés revient sur leurs respectifs côtés ou ensemble à droite dans une fenêtre étroite. La largeur de la colonne et les options manuelles de vérification par étape peuvent être restaurées du profil local. Les filtres de contrôle et la ligne actuelle appartiennent à la fenêtre. Ne vous reliez pas à deux fenêtres synchronisant les préférences en temps réel.

Pour le travail répétable, enregistrez le nom de commande ainsi que le raccourci. Dans un champ texte, Undo peut affecter le projet qui est en édition. Confirmez ou quittez le champ avant de déconnecter la géométrie. Si un coup de fil apparaît inactif, lisez la combinaison sauvée et vérifiez d'abord le focus, la phase et la sélection.

<a id="i-capitoli"></a>
## Les chapitres

1. [Modélisation](1-modello.md): le site, les bâtiments, les sous-marins, les exclusions, la disposition du module.
2. [Installation](2-impianto.md)Onduleurs et cordes.
3. [Production](3-producibilita.md): l’année heure par heure, les résultats, les pertes.
4. [Consommation](4-consumi.md)• D’où vient la consommation et de sa forme.
5. [Bilan et économie](5-bilancio.md): Consommation, facture, flux de trésorerie.
6. [Rapport](6-relazione.md): les livraisons
7. [Contrôles](verifiche.md)Les sources, les niveaux, les fixations.
8. [Workshop de design](laboratorio.md) avec onze fichiers pratiques.
9. [Commande de référence](comandi.md) avec des coupures de défaut.
10. [Manuel d'exploitation pour agents](agente.md) Pour les clients Meridio et MCP.

<a id="come-chiedere-aiuto"></a>
## Comment demander de l’aide

- **Aide contextuelle.** Cliquez sur la marque de la question à côté d'un groupe Propriétés ou d'un résultat. La boîte d'aide explique l'élément et montre la source quand elle est disponible. Si Meridio est activé, **Demander à Meridio** Ouverture de la conversation avec un projet de question. Vous pouvez le modifier avant de l'envoyer.
- Pour plus de détails, sélectionnez un chapitre des contenus de ce manuel. Pour suivre un calcul, ouvrir **Comment c’est calculé** sur la page des résultats. La boîte d'aide n'a pas de liens directs vers l'un ou l'autre de la destination.
- **F1** Il explique le champ avec un focus de clavier, dans toute la fenêtre.
- **Shift+F1** (Qu’est-ce que cela?) transforme le indicateur en un signe de question : le clic suivant explique ce qu’il touche.
- **Ctrl+?** Ouverture de la liste des raccourcis.

Les trois commandes sont également dans le menu Aide. Une clé F n’est jamais la seule route (sur les ordinateurs portables, les clés F sont souvent des clés médiatiques).

**Voir > écran complet** (F11) remplit l'écran sans le cadre de fenêtre et la barre de tâches. F11 rétablit la fenêtre comme elle était, maximisée ou dans sa position. Esc ne laisse pas l'écran complet, car les outils l'utilisent. La fenêtre ne démarre jamais sur l’écran complet.

<a id="menu-del-testo"></a>
## Menu de texte

Dans un champ, ouvrez le menu avec le bouton droit de souris, la clé Menu ou Shift+F10.
Une longue presse est disponible lorsque la plateforme la reconnaît. Le menu propose un
Redoubler, couper, copier, emballer, supprimer et sélectionner tous; les commandes non disponibles sont désactivées.
La décharge s’applique à la sélection. Pendant l’édition, les courts-courts agissent sur le texte;
L’ouverture du menu maintient le projet. Les mots de passe ne peuvent pas être copiés.

Dans le texte de lecture, vous pouvez sélectionner un extrait. Copie utilisant la sélection, ou tout
Le texte quand il n’y a pas de sélection. Avec une sélection partielle, Copier tout ou Copier le message
Il est également disponible. Les valeurs réduites sont copies en plein. Dans Meridio Bubbles Copie
produit un texte lisible; Copie comme Markdown ne apparaît que lorsque le message a un
Formater la source et copier l'ensemble du message déjà affiché. Le texte est fixé
Lorsque le menu s'ouvre, même si une réponse est encore arrivée.

Pour les chiffres, Paste et Ctrl+V acceptent un comma décimal ou un point et l'unité du champ
Le suffix. Les conversions d'unités, telles que les centimètres à mètres, et les expressions sont
Il est disponible dans les champs quantitatif qui les soutiennent déjà. Une valeur ambiguë comme celle-ci
comme 1.500, une unité incompatible, plusieurs lignes ou un numéro extérieur est rejetée
Sans changer le champ. Un gâteau valide peut être non-conduit avec un Undo.

Les tables copier une cellule avec son unité ou les lignes sélectionnées en tant que TSV, dans l'ordre affiché.
Les graphiques copie le point actif avec ses séries et unités; les formules offrent la formule de copie
( Le latex est Les vérifications conservent Ask Meridio; la copie d'une ligne comprend ses détails et sa source,
Sans duplications.

<a id="impostazioni"></a>
## Réglages

Ouvrir **Fiche > Settings** avec `Ctrl+,`. Éditer une valeur à la fois. Les préférences s’appliquent immédiatement. Utilisez le dernier changement pour revenir. Les défauts de restauration affectent la section actuelle et nécessitent une confirmation. Les paramètres de profil local peuvent différer sur un autre ordinateur.

<a id="scrivania"></a>
### Apparition, navigation et clavier

dans **Apparence** Choisissez le thème, l'accent, les fonds, la phonette, la taille du texte et la densité de liste. Augmentez la taille du type en regardant une table avec des unités longues, puis vérifiez la légibilité. Ajuster l'icône de la colonne, la couleur et la deuxième couleur. Sur un ordinateur portable, considérez la position de la barre d'outils de phase, la barre de menu et l'espace pour Aider. Réduire les mouvements ou les transitions de phase selon les besoins. Distinguer l'affichage des filets des assignations électriques.

dans **Navigation** Essayez le style de souris, orbite et centre d'orbite dans un coin. Avec le pivot affiché sur le coffre, zoomez-vous et vérifiez que le référence reste sous l'indice. Le service de la carte de terrain utilise le service de la carte. dans **Clavier** Trouvez une action par nom, attribuez son coup de fil, résoudrez les conflits et testez-le après qu'il a quitté le champ de recherche.

<a id="consensi"></a>
### Confidentialité, autorisations et sources externes

**Déterminer avant l’ouverture.** Pour le travail local, vérifiez le site global de la recherche, le temps, les filets et les changements d'actualisation dans Privacy. Utilisez un projet réservé. Déconnecter les connexions externes et travailler avec des entrées locales vérifiées. La politique d’accès est réservée. Pour protéger les copies exportées et les dossiers partagés, vous devez également contrôler les destinations et les permis.

**Adresse de .** La recherche envoie le texte entré à Nominatim. Dans un projet réservé, les coordonnées entrent localisées. Vérifiez la prévision du site avant de commencer. Le nom donné à un projet ne détermine pas sa position.

**Les cartes.** Les demandes de service de carte révèlent l'espace sur l'écran. Si les cartes sont handicapées à l'échelle mondiale, une subvention de projet seule est insuffisante. Un projet réservé a également besoin de son propre permis. Une plaque cachée peut rester visible après la révocation. Dans les Mapeurs, sélectionnez la source initiale, vérifiez les sources de la carte et ajuster le veau de la carte pour contraste de ligne. Évitez la partage d’URL personnalisées contenant des identifiants.

**Météo .** PVGIS reçoit des coordonnées. Pour permettre ce service uniquement sur un projet réservé, gardez les cartes hors et permettent l’accès météorologique et la concession du projet. Le OneBuilding Fallback a également son propre permis. La sélection de la station se fait localement et le fournisseur voit la demande d'archive. Vérifier la provenance du résultat. Avec un EPW existant, comparez la période et la distance avant de la remplacer.

**Les assistants.** Différence du modèle local, du profil cloud et du client MCP. La permission de carte ne permet pas l'un d'eux. Vérifiez les lectures, les annexes et le destinataire même lorsque un client fonctionne sur le même PC. Un client peut transmettre le contenu à un fournisseur à distance. La révocation du consentement limite la communication future sans retirer les données déjà envoyées.

<a id="operativo"></a>
### Conversation, rapport et performance

dans **Assistant** décider si vous devriez préparer Meridio sur le start-up et accéder à la conversation avec les panneaux. Pour une bougie flottante, ajuster la largeur et l'altitude avant de réviser deux vues. Vérifiez le modèle local et le type de serveur, les profils cloud et les consentements. Si les réponses paroles sont activées, sélectionnez le moteur vocal, le haut-parleur, le rang et la vitesse. Pour le Kokoro local, vérifiez le modèle et l'interprète Python. Test avec une phrase sans données de projet.

dans **Rapport** Définissez le profil du concepteur pour utiliser pour les projets sans leur propre sélection. Vérifiez le titre dans le projet ouvert. Les détails du concepteur, le profil réglementaire et la sélection de chapitres sont trois paramètres distinctes.

dans **Performances** Commencez par la gestion automatique de la mémoire. Pour un campus grand, essayez de sauvegarder la mémoire et vérifiez la qualité 3D en partie. Pour les calculs de l'année de fond, définissez le temps idle avant le début et le nombre de processus. Sur un ordinateur portable, vérifiez aussi l’attente sur la batterie. Pour mesurer l’effet, répéter la même action sans changer de géométrie ou de météo entre les tentatives.

<a id="clienti-e-commesse"></a>
## Clients et affaires

**Fiche > Clients et emplois** affiche trois colonnes : clients, emplois et détails avec des projets liés et des dossiers. **Nouveau client** et **Nouvelle affaire** Il faut les ajouter sans fenêtres séparées. Le code de travail a cinq chiffres et reste texte, conservant les zéro de pointe. Le registre est une base de données SQLite sur le PC, avec des transactions et un `.bak` Copie mise à jour après chaque écriture. Si la base de données ne peut pas être ouverte, Meridiana vous avertit sans l'excuser et utilise un registre temporaire, de sorte que les projets restent utiles.

dans **Fiche > Nouvelle**Dans les données facultatives, choisissez un client et un emploi. Le nom du client est entré dans le rapport. Un emploi réservé arrête la recherche en ligne et se fera dès que vous le sélectionnez. En épargnant, Meridiana relie le fichier au travail et écrit les ID de série dans le projet, du format 18. Économiser R02 et réouvrir R01 maintient le même lien.

**Fiche > Ouverture** ouvre un projet Meridiana (.mer) ou un projet PVsyst (.PRJ, également avec Ctrl+I). Le projet PVsyst et ses variantes deviennent un nouveau projet ; Meridiana dit d'abord ce qu'il approchait ou ne pouvait pas trouver. D'autres fichiers sont importés lorsque nécessaire: le modèle IFC en Modélisation (Buying button dropdown, From IFC), les modules PVsyst (.PAN) et les inversants (.OND) de leurs catalogues en Plant (Importation de PVsyst...), l'année typique PVGIS et l'horizon en Production, la courbe de charge en Consommation, une image sous le dessin du menu Background sur la barre de plan.

<a id="registro"></a>
### Registre et fichiers partagés

sur la page du registre, **Lier un dossier…** Ajouter une dossier existante au travail sans déplacer les fichiers. Chaque dossier a sa boîte de contrôle. Seulement lorsque vous avez activé, Meridiana écrit et met à jour `.meridiana-commessa.json`. En l’abandonnant, il supprime le manifeste et sa copie. Un travail réservé n’a jamais un manifeste. Si une dossier est inaccessible, l'erreur est affichée et l'opération est retraitée sur l'écriture suivante sans arrêter d'autres dossiers.

**Exporter le registre…** Créez un JSON de clients, de emplois, de projets et de dossiers. Si elle contient des emplois réservés, Meridiana prévient que le fichier n'est pas crypté avant de l'écrire. Les consentements de dossier ne voyagent pas dans le fichier : ils restent locaux et un dossier importé commence toujours sans manifeste. Pour changer de chemin ou d’emploi, il faut un nouveau consentement. **Importer le registre…** Il est présenté dans le premier cas de nouveaux, mis à jour, inéchangeables et conflitants. **Appliquer l’import** fusion par ID et maintient les enregistrements absents du fichier. Les codes, les chemins ou les champs invalides bloquent tout, sans duplications silencieuses ou écriture partielle.

<a id="posa-pensiline-e-modello-bim"></a>
## Layout, canopies et modèle BIM

Le **Modélisation** La phase est uniquement pour le modèle: Edit, Draw (construction, à partir d'un modèle, canopy, pitch, ridge, exclusion) et Precision. Les modules sont mis en place dans le **Installation** phase, dans les modules de commande, inversants, stockage. Le groupe Modules a un bouton, **Poser** (S), qui attire le sous-marché avec ses modules. Le menu a aussi **Rangée de modules** ( L ) **Zone à calepinage automatique** (un espace rempli par un layout automatique avec des marges, les règles de brigade d'incendie et la puissance cible, la même entrée que le toit à droite), **Remplir** et **Vider** (pour le sous-marché sélectionné, comme dans son menu).

Pour les paires orient-ouest, choisissez les paires orient-ouest montant dans les Propriétés du sous-marin, puis **Remplir** ou **Rangée de modules**. La proposition électrique séparera les deux orientations.

**Ombrière** - attrape la structure : espaces par ligne, une ou deux lignes, largeur et profondeur de l'espace, hauteur claire, couverture, rotation et colonnes (cantillés sur une ligne ou sur deux lignes). Les colonnes et les rayons apparaissent dans la vue 3D, les ombres, le rapport et l'IFC. Placez ensuite les modules dans la plante en cliquant droit sur la canopie (sur le plan ou dans la vue 3D): **Modules sur une ombrière…**. Les contrôles structurels ne sont pas inclus.

Le **Plan d’appui auxiliaire** peut également être activé sur un sous-marin existant: l'élévation centrale, le tint et l'azimuth sont indépendants des bords du modèle reçu. Lorsque les personnes handicapées sont enregistrées, et la référence de bâtiment/pitch originale est à nouveau applicable. Mouvant et tourant le sous-field, il mènera également l'avion. Pendant l'importation de l'IFC, les surfaces qui ne peuvent pas être représentées exactement par la frontière du plafond génèrent des zones auxiliaires explicites dans le résumé, initialement sans modules.

L'IFC4 exporté conserve les identifiants de modules, les types et les propriétés de catalogue/layout/plant. Les avions aideurs sont des références virtuelles, séparées des éléments construits. Les propriétés IFC ne sont pas automatiquement énumérées aux familles paramétriques de Revit. Le `.mer` Le projet intègre les données et les ressources; le schéma 20 conserve les identités BIM, les avions de soutien et les groupes physiques de modules sur les optimisateurs.

<a id="dimensionamento-e-limiti-del-calcolo"></a>
## Les limites de calcul et de mesure

**Taille** Recherche d'inversateurs et de filets dans une tâche annulable. Si vous modifiez le projet en attendant, la proposition antérieure n'est pas appliquée. Le critère préfère moins d'onduleurs, puis moins de modèles, puis le rapport DC/AC le plus proche. La recherche vérifie l'attribution globale dans les limites et le catalogue fournis, avec un budget déclaré. Si elle ne se termine pas, elle ne applique pas non plus une option comme optimale et ne déclare pas une solution impossible. **Proposer** et **Compléter** Il fonctionne également dans des tâches annulables et maintient les connexions jusqu'à ce que la nouvelle recherche soit terminée et vérifiée. Si les entrées sont insuffisantes, elles peuvent connecter certains modules et signaler combien de personnes restent désaccompagnées; **Taille** Il faut une solution pour tous les modules. Le nombre de MPPT, les paires de connecteurs physiques et les limites courantes partagées sont des informations distinctes. Les entrées sur le même MPPT partagent la tension opérationnelle. Les limites conditionnelles sur le nombre de fil sont appliquées lorsqu'elles sont présentes dans la feuille de données du modèle.

Un module non connecté ne contribue pas à la production. Shade affecte le courant commun de la chaîne : elle ne déconnecte pas tous les modules après l'une sombre. Le calcul combine les courbes courant-tension échantillonnées des groupes de cellules, des diodes de dérivation, des chaînes et des MPPT. Lorsque le diagramme interne du fabricant est manqué, les positions cellulaires et les connexions sont déclarées assumptions. Les points chauds, l'avalanche réverse et le firmware propriétaire ne sont pas simulés ; les comparaisons numériques ne remplacent pas les mesures expérimentales.

Deux modules sur un optimisateur partagent son MPPT. Dans le menu de la bande, **Modules par optimiseur** Il distingue les paires et les modules. Les groupes sont préservés après les retraitements et la reversion de la ligne. Les modèles SolarEdge soutenus appliquent des limites d'entrée et de sortie horaires documentées. Des données manquantes et des architectures non soutenues sont signalées. Chaque onduleur a sa propre conversion et sa propre limitation : la capacité de réservation sur une autre unité ne compensera pas sa clips. Le rapport et le CSV donnent des résultats par inversateur; les hypothèses restent dans **Comment est-il calculé > Ce que le modèle ne comprend pas**.

<a id="prodotti"></a>
### Catégorie de données et stockage

Les fenêtres de catalogue vous permettent d’ajouter des produits personnels, de copier un pour le corriger et de comparer deux à quatre lignes. Chaque dossier personnel nécessite des données essentielles et une source. L'examen humain ne hérite pas d'une preuve antérieure que les valeurs ont été vérifiées. Des champs techniques supplémentaires sont actuellement en mesure d’éditer dans JSON avec des unités explicites. Un record incohérent ne peut pas être sélectionné.

Configurez le stockage dans la plante, à côté des inversions. Le couplage AC nécessite son propre convertisseur; le couplage DC nécessite un onduleur hybride, un couplage documenté et des limites de tension, de courant, de puissance et de quantité. Le seul produit ne prouve pas de compatibilité. Les quantités parallèles nécessitent un limite déclaré. Il y a un changement inattendu. Les résultats restent dans l’équilibre énergétique et économique. Le modèle actuel utilise un équivalent AC-bus et une efficacité globale introduite par le concepteur: il ne récupère pas l'énergie PV perdue pour cliquer sur le côté DC.

<a id="esportazione-della-variante-fv"></a>
## Exportation de la variante PV

**Fiche > Exportation de la variante PV (JSON) ...** Il enregistre une copie indépendante de la variante active dans le noyau PV ouvert 0.1.0. Pour exporter une autre variante, sélectionnez-la et exécutez la commande à nouveau, en choisissant un nouveau fichier. Le JSON contient les modules placés, les groupes de layout, les inversors configurés et les connexions représentatives, dans l'ordre traversal de la ligne de Meridiana. Cette commande ne garantit pas la polarité terminale.

L’extension du document présente la couverture et les omissions, y compris d’autres données variantes, structures, optimisateurs, résultats et annexes. Les racks fixes sont représentés par leurs lignes modules. Dans d'autres sous-compagnies, chaque table de change correspond à une ligne et à son visage. Le `.mer` Le projet conserve les données de travail.

Les exportations suivantes utilisent le `pv-export-identities` Les données du profil de Meridiana. Gardez le registre pour continuer à exporter avec les mêmes identifiants. Les modules placés automatiquement sont identifiés par leurs slots de réseau. Les inversants identiques et non verrouillés ne peuvent être distingués que par des unités numérisées. Les identités que le format natif ne peut pas distinguer, telles qu’une remplacement avec la même clé entre les exportations, doivent être vérifiées contre le projet source.

La variante source ouverte dans un sauveté `.mer` Projet, utilisation **Fichiers > Connexions PV d'importation (JSON)** comparer une proposition à la révision exportée du même profil. La prévision montre la couverture, les changements dans les destinations MPPT et l'ordre de série pour les lignes existantes, et les conflits. Chaque ligne conserve ses modules. Si la proposition n’a pas de conflit, **Enregistrer la copie du projet…** Application des modifications dans un nouveau fichier.

La réexportation de la copie conserve des extensions facultatives compatibles et porte les résultats reçus en tant que records historiques avec leurs digestes d’entrée. Une dépendance incompatible, une extension critique inconnue ou un changement de fichier après que la prévision bloque le sauvetage.

<a id="profili-della-relazione"></a>
## Profil de rapport

Complet et compact, choisissez **Présentation client**, **Revue de conception électrique** ou **Énergie et hypothèses**Puis ajuster les chapitres. Les trois nouveaux profils conservent des vérifications. Les tables répètent leur titre sur les pages et les listes affichent des formules, des entrées, des unités, des sources et des résultats.

<a id="come-leggere-i-numeri"></a>
## Comment lire les chiffres

Chaque numéro indique d'où il vient, avec l'un des six types de source: une valeur que vous avez introduite; un défaut Meridiana, identifié comme tel; données (PVGIS, un fichier de données, un catalogue); un standard avec édition, article et page; un modèle publié (Perez 1990, le modèle thermique PVsyst); le résultat d'un pas précédent. Comment il est calculé, sur chaque page des résultats, montre les étapes avec les formules. Le rapport PDF les inclut et liste les valeurs encore à leur défaut à la fin.

<a id="meridio-lassistente"></a>
## Meridio, l’assistant

Pour essayer Meridio, sélectionnez un objet et demandez « Quelle entrée dans ce contrôle est toujours une estimation ? » Ouvrez la source cité et comparez-la avec le champ dans la fenêtre. Pour un changement proposé, demandez l'objet, la valeur actuelle et la nouvelle valeur. Vérifiez la différence avant de l’appliquer.

- **Meridio** Sur la barre de statut, le personnage est en train de se débarrasser. Cette option est partagée avec les paramètres et rappelée lors de la reprise.
- **Ctrl+L**, ou un clic sur le personnage, ouvre la conversation. Meridio lit le projet (checs, résultats, règles, manuel) et réponses avec des sources. Si une figure vient d’un défaut ou d’une estimation, elle dit cela. Il ne change rien par lui-même : il propose, et vous appliquez la proposition avec un clic et envoyez-la avec Ctrl+Z.
- **où il est atteint des normes et des seuils**: uniquement à partir de sources liées au programme, à savoir les règles et les contrôles avec leurs sources, les 80 activités dans l'Allegato I de DPR 151/2011, ce manuel et les documents que vous joignez. Il répond d'abord à la question, puis dit sur quoi il se base et sur quels données de projet il lit. Si la réponse dépend des données manquantes, elle explique chaque cas et demande ces données. Si aucune source n'a la réponse, elle le dit et nomme le document qui le fournirait. Il ne fait pas de figure de la mémoire.
- **Choisir un modèle.** Meridio utilise le modèle local sur votre PC par défaut. dans **Définition > Assistant** Vous pouvez configurer un profil cloud pour GPT / OpenAI, Claude / Anthropic, Qwen / Alibaba Cloud, Gemini / Google, Kimi / Moonshot, Mistral ou DeepSeek. Vérifiez le modèle et l'adresse API, entrez votre clé et donnez le consentement au fournisseur sélectionné. Pour un projet réservé, Meridio n'utilise que le modèle local.

<a id="allegati"></a>
### Documents et images dans une conversation

Meridio accepte les PDF avec du texte et les fichiers TXT, MD et CSV en UTF-8, y compris par glisser-déposer. Limites de quatre fichiers, 10 Mo par fichier, 40 pages par PDF et 60 000 caractères au total. L'extraction est locale ; les scans ont besoin d'OCR d'abord. Le texte n'est envoyé que avec le message. L’utilisation du cloud nécessite un consentement spécifique même lorsque un message ultérieur transmet des documents déjà dans la conversation. Les projets réservés restent locaux. Lorsqu’une conversation contient des documents, les outils qui agissent sur le projet sont désactivés : démarrer une nouvelle conversation pour les utiliser à nouveau. Une carte proposée reste un projet à réviser.

Meridio voit également des images (PNG, JPEG, WebP, GIF): utilisez Attach..., les pousser dans le chat ou les ajouter avec Ctrl+V dans le champ. Le bouton d'image à côté d'Attach... montre la vue de phase comme vous le voyez, sans la bougie et les fenêtres. Avant l'envoi, l'image est réduite sur le PC (la plus longue page 1568 px, pas de métadonnées, à maximum 5 MB). Le cloud demande le consentement à chaque fois : une capture d’écran peut afficher des adresses et des noms que les alliances ne couvrent pas. L'utilisation locale a besoin de modèles avec vision (Gemma 4, Qwen VL, LLaVA); si le modèle ne peut pas voir, Meridio dit ainsi.

<a id="progetti-e-attività-locali"></a>
### Projets et tâches locaux

- Meridio à la recherche `.mer` Les fichiers dans les dossiers liés aux emplois. L'index reste sur le PC et les mises à jour dans le fond. Recherche par texte, travail, client, type, puissance, date ou distance. "Le dernier tir similaire" ne montre qu'une révision valide par série et explique le type, la puissance, la montée, le fil, la distance et la révision. Il vous aide à rechercher; il n'est pas une évaluation technique.
- Avant l'ouverture, Meridio montre une carte avec la route et la révision. Seulement **Ouvrir** Les revenus, avec le courant habituel pour sauver ou débarrasser le travail non sauvé. **Annuler** Dans ce moment, il conserve le projet et la carte.
- **Liste des tâches** Lire le texte, la date et l'état du registre local. La création et la réalisation sont toujours effectuées par une carte de confirmation. Meridio ne remplit pas ses tâches par lui-même.
- L’index reste sur votre PC. Pour les recherches utilisant un modèle cloud, Meridio exclue des projets réservés des résultats et remplacera les noms, les chemins et les codes de travail reconnus par des alliances. Les questions sur les projets réservés restent sur votre PC. Lorsque vous passez d'un modèle local à la cloud ou que vous changez des fournisseurs de cloud ou des adresses API, votre premier message commence une nouvelle conversation sans envoyer l'historique antérieure.

<a id="un-modello-locale-in-pochi-passi"></a>
### Un modèle local en quelques étapes

Fiche > Configurations > Assistant > **Modèles locaux sur ce PC** Il trouve automatiquement des programmes de service de modèle (Ollama, LM Studio, llama.cpp, Jan, Lemonade, Docker Model Runner, tout serveur compatible avec OpenAI). Il dit quels sont en cours et qui ne sont que installés, liste les modèles et recommande un modèle légèrement pesant qui peut utiliser des outils: parmi les modèles appropriés il préfère celui qui correspond à la mémoire graphique ou laisse plus de RAM gratuit.
- **L’utiliser** Il met le serveur, le modèle et le type serveur dans les champs. Le choix est valable et est immédiatement sauvé.
- **Tester** Il pose une petite question : il doit retourner une appel d’outil, comme les utilisateurs de Meridio. La première fois, le modèle se charge du disque; cela peut prendre une minute.
- **Si rien n’est installé**, la page donne des étapes avec des commandes à copier : installer Ollama (de ollama.com/download, ou `winget install Ollama.Ollama`(Dévoquer le modèle adapté au PC, par exemple `ollama pull qwen3.5:9b` sur un PC avec 32 GB de RAM et une carte graphique de 8 GB. Ollama n'a pas besoin d'autre configuration : Meridiana demande le contexte et est handicapée par la raisonner elle-même.
- Si vous préférez llama.cpp : `winget install llama.cpp`Et puis `llama-server -hf unsloth/Qwen3.5-9B-GGUF:Q4_K_M -c 16384` (le port 9931 est le défaut de Meridio).
- Si le modèle local ne répond pas pendant que vous posez une question, Meridio trouve un autre modèle sur votre PC et le propose avec un clic.

- La recommandation de défaut est **M3 5 - 9B**, un téléchargement d'environ 6.6 GB, estimé pour correspondre à une carte graphique 8 GB; avec peu de mémoire il suggère la 4B. Une option explicite sauvée est conservée. Des modèles plus grands sont disponibles pour sélectionner.
- Ouvrir Meridio ou se concentrer sur le champ de question prépare le modèle local dans le fond si il n'est pas déjà chargé. **Préparation du modèle…** apparaît dans le champ : vous pouvez écrire et envoyer ; la question attend la préparation. Si la mémoire libre est insuffisante ou ne peut pas être lu, la préparation est échappée et le champ explique pourquoi; vous pouvez toujours envoyer une question.
- **Préparer Meridio au démarrage du programme**Dans Settings > Assistant, il est désactivé par défaut. Lorsque vous êtes activé, le travail commence trois secondes après l'ouverture de la fenêtre, à faible priorité dans la couche de travail, avec le même contrôle de mémoire libre.
- Windows partage le modèle sur le même serveur. Ollama la garde chargée pendant 30 minutes; fermer Meridiana ne la décharge pas parce que une autre fenêtre peut l'utiliser.

<a id="installare-e-aggiornare"></a>
## Installation et mise à jour

- **Windows**: le `meridiana-setup-vX.Y.Z-windows-x64.exe` l'installateur des éditions sur GitHub installe le programme uniquement pour vous, sans droits d'administrateur, et ouvre `.mer` Les fichiers avec Meridiana. Le zip portable est le même programme dans une dossier. Les paramètres demeurer dans `%APPDATA%\Meridiana`Recouvrer des copies et caches dans `%LOCALAPPDATA%\Meridiana`La déconnexion ne les touche pas.
- **Linux** · Pour Flatpak, vérifiez l'origine du stockage et la branche stable. Pour une nouvelle installation depuis le dépôt partagé, utilisez le dépôt distant `neitela` avec le descripteur `https://flatpak.neitela.com/neitela.flatpakrepo`. Si le dépôt distant `neistar` est déjà configuré, continuez à l’utiliser sans ajouter `neitela`. Le détecteur de la branche est `io.github.daniel_g_carrasco.meridiana//stable`.
- **Meridio.** Il utilise le modèle local pour les projets réservés. Si vous choisissez un modèle cloud, fournissez la clé et le consentement de l'API, Meridio envoie la conversation et les données qu'il lit pour répondre, telles que des résumés, des vérifications et des résultats, à l'adresse API configurée pour les projets non réservés. Il remplace les identifiants reconnus par des alliages et demande avant d'envoyer le texte de document extrait et les images jointes, y compris lorsqu'il les transmet dans la même conversation. Les images peuvent afficher des noms ou des adresses. Meridio envoie ce contenu sans télécharger le fichier du projet.
- **clients de MCP.** Le [Le serveur uniquement](#server-mcp-in-sola-lettura) permet aux clients de lire les projets énumérés par manuel, sous réserve d’autorisations d’accès pour les projets réservés. Le résumé peut inclure le nom du projet, l'adresse du site et les noms de bâtiments. Le client peut transmettre des données à des services externes, y compris les services cloud. Les changements nécessitent un [Ouverture de la fenêtre Meridiana](#sessione-aperta-di-meridiana) avec l’édition autorisée pour la séance. Par défaut, Meridiana vous demande de confirmer chaque action. Vous pouvez accorder la confiance à la session dans les limites décrites ici.

<a id="aggiornamenti-documenti-e-assistenza"></a>
## Actualités, documents et support

Dans Settings > Privacy, vous pouvez autoriser les vérifications d'actualisation et, sur Windows installé, l'installation automatique des mises à jour signées. Un projet avec des changements non sauvés blocs d'installation; vous pouvez annuler le téléchargement ou retirer le consentement. Les versions portables et source sont mises à jour manuellement. Flatpak suit le repository configuré et le centre logiciel du système: un nouveau numéro de version sur GitHub ne prouve pas qu'un Flatpak installable existe.

À partir de l'aide ou du fichier > l'aide, vous pouvez commencer la visite guidée et préparer un rapport de problèmes. Meridio reconnaît également "Start the guided tour" et "Report a bug" sans se connecter à un modèle. La visite peut être interrompue, arrêté et réinitialisée ; elle ne change pas le projet. Pour essayer sans le menu : `meridiana --tour 5` ouvre à la cinquième étape (le numéro ou le nom de la étape); `meridiana --tour nuovo` Simulez la première startup. Ils utilisent des paramètres temporaires et ne touchent pas les vôtres. Le rapport de l'événement montre un projet éditable, avec des données système facultatives, contexte et lignes de diagnostic sélectionnées. Les masques de prévision reconnaissent les chemins et les credentials: toujours le vérifier. Le projet Open GitHub ouvre un formulaire public sans envoyer le rapport. Vous pouvez plutôt copier ou enregistrer le projet dans un nouveau fichier.

<a id="server-mcp-in-sola-lettura"></a>
## MCP serveur

Distinguer la lecture d'un fichier autorisé de la connexion à la fenêtre ouverte. Avant d’écrire un brevet d’opération, lisez le [Manuel d'agent](agente.md).

<a id="lettura-del-progetto-salvato"></a>
### Lire un projet sauvé

À partir d'un chèque source, installez les dépendances facultatives avec `python -m pip install ".[mcp]"`. Configurez le client pour démarrer `python -B -m meridiana.app.mcp` Un stdio séparé. Passez des chemins absolus à `--profile` et `--allowlist`. Utilisez un profil existant en dehors des directeurs de projet autorisés. Le serveur lit les préférences de `quick-profile/config/config.json` dans ce profil.

Préparez une liste JSON privée lisible par vos comptes et les administrateurs de système. Liste des fichiers individuels pour autoriser. Gérer chaque manipulation avec `python -c "import secrets; print(secrets.token_hex(16))"` et remplacer la valeur dans l'exemple Windows.

`{"version": 1, "projects": [{"handle": "4591fe12c4ec5f2cb025f8df87af504a", "path": "C:\\MCP\\documents\\example.mer"}]}`

Linux limite les permis `chmod 600`. Sur Windows, supprimez l'héritage ACL sur la liste seule, donnez votre compte accès à la lecture et conservez-le en tant que propriétaire. Le serveur refuse les listes partagées et les listes avec des permissions inestimables.

Donnez au client la main. `get_active_project` ouvre le snapshot sur le disque et retourne sa révision, `headless_read_only` mode, disponibilité et `dirty=false`. `project_summary`, `read_checks`, `read_selection`, `read_results` et `read_pedigree` Il faut la gestion et la révision. `search_manual` - lire le manuel public en utilisant le profil spécifié dans la demande, `it` Pour l’Italie, `at`, `be`, `ch`, `de`, `es`, `fr`, `gb`, `nl`, `pt`, `generic` Pour la norme ou `pl` pour la Pologne. Le profil détermine quelles sections vous pouvez trouver, indépendamment du langage manuel. `read_more` Utilisez l’ID de réponse, le numéro de page et le contexte original. Les pages restent dans les 16 KiB, expirent après cinq minutes et peuvent être lues par le processus d'émission.

Résultats annuels manquants et revenus de calcul `not_computed`. Les vérifications non délivrées `pending`. La sélection est vide avec raison `headless_no_selection`. Les nombres disponibles conserveront leurs unités et leurs ratios.

dans **Configuration > Confidentialité > MCP accès aux projets réservés**, **Demander** C’est le défaut. Le client doit soutenir la confirmation. Le consentement s’applique au processus, à la gestion et à la révision. Si le client manque de support, le serveur revient `consent_required`. **Toujours bloquer** Les lectures réservées. **Toujours autoriser** Les subventions lisent l’accès aux projets réservés sur la liste. L’alerte explique que le client peut transmettre des données à des services externes ou au cloud.

Le serveur enregistre chaque projet lu dans `mcp-audit.log` avant de retourner les données. Les enregistrements d’audit sont opaques, les identifiants, les outils, le protocole et les résultats. Si le logement échoue, le serveur refuse la lecture. Modifier le fichier, la liste ou la politique révoque les subventions et les pages. A `stale_context` La réponse nécessite une réouverture. La fermeture du client ou stdin finit le processus.

<a id="sessione-aperta-di-meridiana"></a>
### La fenêtre ouverte de Meridiana

Ouvrez le projet à Meridiana et choisissez **Aide > Connectez un assistant ...**. Choisissez ce que l’assistant peut faire : **Lecture seule**ou **Lecture, navigation et modifications**. Meridiana copie une ligne avec le code de session sur le clipboard. La première fois, utilisez **Copier pour Claude Code** ou **Copier pour Codex**, appuyez la ligne dans un terminal et rebotez le client. Les connexions ultérieures **Copier le code** Un reboot du serveur dans le client suffit. Le code sert un client et cesse de fonctionner lorsque la fenêtre s'écroule. Meridiana ne écrit jamais dans les fichiers du client.

À partir d'un chèque source, installez les dépendances facultatives avec `python -m pip install ".[mcp]"`. Le client démarre le lanceur Meridiana garde dans sa dossier de données : il fonctionne `python -m meridiana --mcp --window clipboard` avec la même installation que la fenêtre. Avec le **Flatpac** Le lanceur se fait `flatpak run --command=meridiana io.github.daniel_g_carrasco.meridiana` Le canal est en `$XDG_RUNTIME_DIR/app/io.github.daniel_g_carrasco.meridiana`.

Le client lit le projet ouvert, y compris les changements non sauvés. Par défaut, avant d’appliquer une proposition, de refuser ou de rédiger un pas, Meridiana affiche les opérations et les valeurs avant et après dans sa fenêtre. Choisir **Oui** pour continuer. **Non** Il est sélectionné par défaut. Appuyer sur Enter ou Esc ou laisser passer 60 secondes sans répondre compte aussi comme Non.

Pour autoriser les éditions ultérieures, tick **Autoriser pour cette session** dans la fenêtre de Meridiana avant de choisir **Oui**. Le formulaire de la clientèle accepte seulement Oui ou Non. Un panneau ouvert apparaît sur la barre de statut alors que la confiance est active. Cliquez sur le site pour révoquer la confiance. Meridiana demande toujours la confirmation pour undo ou rédiger un pas manuel. Il réclame également 30 demandes automatiquement approuvées en 60 secondes ou 500 en session.

Pour un projet réservé, les choix dans **Configuration > Confidentialité** appliquer ! **Toujours bloquer** empêcher une connexion. avec **Demander**Lisez l’alerte avant de décider. **Aide > Connectez un assistant ...** et aussi des offres **Retirer la confiance** et **Déconnecter**. L’ouverture d’un autre projet désactifie l’assistant.

| Toil | Opération de fenêtre ouverte |
| --- | --- |
| `open_document` | La gestion, la révision et le résumé du projet ouvert. |
| `project_summary`, `read_selection`, `read_checks`, `read_results`, `read_pedigree` | Lire le projet, la sélection, les vérifications, les résultats et leur provenance dans la mémoire. |
| `search_manual`, `read_more` | Recherchez le manuel et récupérez les pages d'une longue réponse. |
| `edit`, `fix` | Prévoir un édition autorisé (buildings, sous-faux, exclusions, énergie, consommation, économie) ou une fixation directe d'un chèque. |
| `propose_group` | - Présentation d'un groupe commandé de `edit` et `fix`. |
| `apply_change` | Appliquez la proposition en un et à un pas après la confirmation ou sous la confiance accordée pour la séance. |
| `change_status` | Lire le résultat d’une proposition. |
| `undo`, `redo` | Un ou un pas de réévaluation selon les règles de confirmation de la session. |

Si le projet change entre la prévision et la confirmation, la réponse est `stale_context`Lire encore et préparer une nouvelle prévision. Les changements MCP entrent dans l'historique de la fenêtre. Utiliser **Enregistrer**, **Sauver comme** ou **Enregistrer en nouvelle révision** (Ctrl+Shift+R), qui écrit un nouveau fichier à côté de lui avec le suffix `_R01`, `_R02`... et quitte le précédent comme il était. Le log technique `mcp-audit.log`Dans la dossier d'état du profil, les changements et les réponses sont enregistrés sans titres de projet, sentiers ou valeurs. Demandes jusqu'à 32 KiB, réponses jusqu'à 16 KiB. Les fixations impliquant des commandes, des calculs ou des demandes réseau restent des opérations de fenêtre.

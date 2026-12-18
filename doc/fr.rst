Spatial Risk
============
*Cartographier les zones où un événement tel que la déforestation, la dégradation forestière ou le feu est le plus probable, à partir des événements passés et de leurs facteurs*

.. labels-ok: Apps; Map; Source Code; Documentation; Report Bug; Logger

**Spatial Risk** est une application SEPAL qui cartographie le risque d'un événement dans une zone d'intérêt (AOI). L'événement est tout changement fourni sous forme de carte des endroits où il s'est produit : le plus souvent la déforestation, mais aussi la dégradation forestière, l'exploitation forestière sélective ou le feu. L'application :

-   rassemble les couches qui expliquent l'événement (couvert forestier à plusieurs dates, surface brûlée, altitude, routes, aires protégées, entre autres) depuis Google Earth Engine (GEE) ou depuis vos propres fichiers ;
-   les aligne sur une même grille et en dérive des couches de changement forestier et de distance ;
-   tire des points d'échantillonnage et entraîne des modèles statistiques et d'apprentissage automatique sur les événements passés ;
-   prédit, avec chaque modèle, une carte de risque pour toute l'AOI ; et
-   évalue les cartes de risque par rapport aux événements observés sur une période ultérieure, afin de comparer les modèles.

Un outil distinct répartit une quantité attendue de déforestation dans une zone de projet à partir d'une carte de risque. Les rasters, les points d'échantillonnage, les modèles, les cartes de risque et les tableaux d'évaluation sont enregistrés sous forme de fichiers dans votre espace SEPAL.

Cet article s'adresse aux utilisateurs de SEPAL : analystes du suivi des forêts et de la REDD+ (réduction des émissions dues à la déforestation et à la dégradation des forêts), et toute personne qui cartographie le risque d'un événement affectant les terres. Il décrit chaque partie de l'application, dans l'ordre d'utilisation. La plupart des exemples portent sur la déforestation, l'événement pour lequel la méthode a été conçue ; `Événements autres que la déforestation <risk-background-events_>`_ explique ce qui change pour les autres.

L'application succède au `plugin QGIS deforisk <https://deforisk-qgis-plugin.org/>`_ et transpose la même approche dans SEPAL, où la préparation des données et les modèles s'exécutent dans votre session SEPAL.

.. _risk-workflow:

Aperçu du flux de travail
-------------------------

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/workflow.gif
    :alt: Neuf étapes se déverrouillent l'une après l'autre à mesure que chacune transmet sa sortie à la suivante ; l'échantillonnage n'alimente l'entraînement que pour les modèles statistiques ; l'inférence déverrouille aussi l'outil d'allocation ; un arc revient à l'étape des variables

Le panneau **Flux de travail** contient neuf étapes, à parcourir de haut en bas. Une étape reste verrouillée tant que la précédente n'a pas produit ce dont elle a besoin. Les autres parties de l'application s'ouvrent depuis la barre latérale gauche (voir `La fenêtre de l'application <risk-window_>`_).

.. list-table::
    :header-rows: 1
    :widths: 22 46 32

    *   -   Partie
        -   Rôle
        -   Disponible lorsque
    *   -   `Projet <risk-project_>`_
        -   Créer, enregistrer, ouvrir, renommer ou supprimer un projet, le dossier qui contient tout votre travail.
        -   Toujours
    *   -   1. `Zone d'intérêt <risk-aoi_>`_
        -   Sélectionner la zone à analyser. Toutes les étapes suivantes sont découpées sur cette emprise.
        -   Toujours
    *   -   2. `Variables <risk-variables_>`_
        -   Ajouter les couches d'entrée des modèles de risque.
        -   Une AOI est sélectionnée
    *   -   3. `Harmonisation <risk-harmonization_>`_
        -   Définir le raster de référence et la projection, puis aligner toutes les variables sur cette grille.
        -   Le projet contient au moins une variable
    *   -   4. `Couches dérivées <risk-derived_>`_
        -   Construire de nouvelles couches à partir des couches harmonisées : changement entre deux années (par exemple la perte de forêt), lisière et distance.
        -   Au moins une variable est harmonisée
    *   -   5. `Jeu de données <risk-dataset_>`_
        -   Regrouper les couches dont un modèle apprend : une cible, l'événement, et ses variables explicatives.
        -   Au moins une variable est harmonisée
    *   -   6. `Échantillonnage <risk-sampling_>`_
        -   Tirer des ensembles nommés de points d'échantillonnage à partir d'un raster.
        -   Au moins une variable raster est harmonisée
    *   -   7. `Entraîner <risk-train_>`_
        -   Choisir un modèle, régler ses paramètres et l'entraîner.
        -   Le projet contient un jeu de données
    *   -   8. `Inférence <risk-inference_>`_
        -   Appliquer un modèle entraîné à un jeu de données pour produire une carte de risque, ou importer une carte de risque.
        -   Le projet contient un modèle
    *   -   9. `Évaluation <risk-evaluation_>`_
        -   Évaluer les cartes de risque par rapport à une couche d'événements observés.
        -   Le projet contient une prédiction
    *   -   `Résumé du projet <risk-summary_>`_
        -   Listes en lecture seule de tout ce que contient le projet ouvert.
        -   Un projet est ouvert
    *   -   `Outils <risk-tools_>`_
        -   Outils hors du flux principal : `Allocation de la déforestation <risk-allocation_>`_.
        -   Un projet est ouvert

Les étapes sont des espaces de travail, et non un assistant à sens unique : revenez à tout moment à n'importe quelle étape déverrouillée pour ajouter une variable, un jeu de données ou un modèle.

.. _risk-setup:

Mise en route
-------------

Prérequis :

-   un compte SEPAL ; et
-   un compte GEE connecté à SEPAL. L'application s'en sert pour rechercher les limites administratives et pour télécharger les couches.

Pour lancer l'application, ouvrez le menu **Apps** de SEPAL, recherchez l'application et sélectionnez-la. L'application s'exécute dans votre session SEPAL et conserve vos projets dans votre espace SEPAL, sous ``module_results/spatial_risk_module/``.

.. note::

    Le lancement peut prendre plusieurs minutes.

.. _risk-window:

La fenêtre de l'application
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-window | The whole app window with the demo project martinique open and the Project dialog closed: the collapsed rail on the left, the map framed on Martinique with one harmonized layer and its legend at the bottom centre, the Workflow panel on the right on step 3 / 9 Harmonization, and the task log button in the lower-right corner. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/intro-window.png
    :alt: La fenêtre de l'application : la barre latérale à gauche, la carte au centre et le panneau Flux de travail à droite

La carte occupe toute la fenêtre. Une étroite barre d'icônes longe le bord gauche, et le panneau **Flux de travail** se trouve à droite. Au démarrage de l'application, la boîte de dialogue `Projet <risk-project_>`_ s'ouvre par-dessus la carte.

La barre latérale gauche
""""""""""""""""""""""""

Pour utiliser la barre latérale :

-   Survolez une icône pour afficher son nom.
-   Sélectionnez la flèche située sur le bord de la barre pour la déplier et afficher les noms. La barre dépliée affiche en haut le nom de l'application, suivi d'un point ("Spatial Risk ●") tant que le projet ouvert comporte des modifications non enregistrées.
-   Sélectionnez l'épingle en haut de la barre dépliée pour la garder dépliée. Une barre dépliée mais non épinglée se replie lorsque vous sélectionnez un endroit de la carte.

De haut en bas, la barre contient :

-   **Map** : affiche la carte sans boîte de dialogue par-dessus ;
-   **Projet** : ouvre la boîte de dialogue `Projet <risk-project_>`_ ;
-   **Résumé du projet** : ouvre la boîte de dialogue `Résumé du projet <risk-summary_>`_ ; et
-   **Outils** : ouvre la boîte de dialogue `Outils <risk-tools_>`_.

Chaque boîte de dialogue se ferme avec la croix de son coin supérieur droit.

.. note::

    Tant que l'une de ces boîtes de dialogue est ouverte, la barre ne réagit pas. Fermez d'abord la boîte de dialogue.

En bas de la barre se trouvent trois liens vers le dépôt GitHub de l'application (**Source Code**, **Documentation** et **Report Bug**), puis deux boutons :

-   Le bouton de thème alterne, à chaque sélection, entre le thème sombre (icône de lune), le thème clair (icône de soleil) et un thème automatique qui suit le réglage de votre système. Le navigateur mémorise le thème pour la session suivante.
-   Le sélecteur de langue change la langue de l'application : anglais, espagnol, français ou portugais. Les libellés changent aussitôt, y compris les légendes déjà affichées sur la carte.

Dans une fenêtre de navigateur de moins de 960 pixels de large, la barre latérale devient une barre en haut de la fenêtre, le panneau **Flux de travail** s'ancre en bas, et l'indicateur de tâche décrit dans `Messages et tâches <risk-window-feedback_>`_ est masqué.

Le panneau Flux de travail
""""""""""""""""""""""""""

.. shot: intro-workflow-header | The top of the Workflow panel for the demo project on the Harmonization step: the strip of nine segments (all nine filled, the third with a ring), then the row with the left arrow, the badge "3 / 9", the name Harmonization, the count chip "17 rasters", the caret and the right arrow. Crop to the header.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/intro-workflow-header.png
    :alt: L'en-tête du panneau Flux de travail, avec la bande de segments d'étape et la ligne de titre

Le panneau **Flux de travail** affiche une étape à la fois. Fermez-le avec la croix de son en-tête, et rouvrez-le avec l'onglet situé sur le bord droit de la fenêtre.

L'en-tête du panneau comporte deux lignes.

La première ligne est une bande de neuf segments, un par étape :

-   un segment plein est une étape qui a déjà des résultats ;
-   un segment gris uni est une étape déverrouillée mais encore vide ;
-   un segment hachuré est une étape verrouillée ; et
-   un anneau marque l'étape affichée.

Survolez un segment pour lire le nom de l'étape et ce qu'elle contient (par exemple "Variables · 4 variables") ou, pour une étape verrouillée, ce qui manque. Sélectionnez un segment pour ouvrir son étape. Un segment verrouillé ne fait rien.

La seconde ligne affiche :

-   un badge avec la position de l'étape (par exemple "3 / 9") ;
-   le nom de l'étape ;
-   une pastille indiquant ce que contient l'étape : le nom de l'AOI pour **Zone d'intérêt**, un décompte pour les autres étapes (par exemple "4 variables", "5 rasters", "2 sorties", "1 jeu de données", "2 plans d'échantillonnage", "3 modèles", "3 prédictions", "1 évaluation"), ou "rien pour l'instant" ; et
-   une flèche de chaque côté, pour passer à l'étape précédente ou suivante. Les flèches sautent les étapes verrouillées.

Sélectionnez le nom pour ouvrir la liste des neuf étapes. Chaque étape déverrouillée affiche son numéro et ce qu'elle contient. Une étape verrouillée affiche un cadenas et la raison, et ne peut pas être sélectionnée :

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Étape
        -   Raison affichée tant qu'elle est verrouillée
    *   -   **Variables**
        -   "Sélectionnez d'abord une zone d'intérêt"
    *   -   **Harmonisation**
        -   "Ajoutez d'abord au moins une variable"
    *   -   **Couches dérivées**
        -   "Harmonisez d'abord les variables"
    *   -   **Jeu de données**
        -   "Harmonisez d'abord les variables"
    *   -   **Échantillonnage**
        -   "Harmonisez d'abord au moins une variable raster"
    *   -   **Entraîner**
        -   "Créez d'abord un jeu de données"
    *   -   **Inférence**
        -   "Entraînez d'abord un modèle"
    *   -   **Évaluation**
        -   "Lancez l'inférence pour créer des prédictions"

La carte
""""""""

La carte affiche l'AOI du projet ouvert et toutes les couches que vous ajoutez depuis une étape : variables, couches harmonisées et dérivées, points d'échantillonnage, cartes de risque et cartes de densité de déforestation. L'ouverture ou la création d'un autre projet retire les couches du précédent et cadre la nouvelle AOI.

Le contrôle des couches de la carte liste ces couches et deux fonds de carte : un fond CartoDB clair ou sombre, qui suit le thème, et Google Satellite. Après un changement de thème, le fond de carte revient à CartoDB.

Une légende flotte en bas au centre de la carte dès qu'une couche dotée d'une légende s'y trouve. Lorsque plusieurs couches de ce type sont sur la carte, la légende comporte un sélecteur pour choisir la couche qu'elle décrit. Par défaut, elle montre la couche la plus récente. Sélectionnez la flèche de la légende pour la replier ou la déplier.

.. _risk-window-feedback:

Messages et tâches
""""""""""""""""""

L'application rend compte de ce qu'elle fait à deux endroits.

Les *messages* apparaissent dans le coin supérieur droit :

-   Un message de confirmation, d'information ou de mise en garde disparaît au bout de trois secondes, ou lorsque vous le sélectionnez.
-   Un message d'erreur reste affiché jusqu'à ce que vous le sélectionniez, afin de pouvoir être lu.
-   Un message répété plusieurs fois de suite est affiché une seule fois, avec un compteur (par exemple "(x2)").

Les *tâches* sont les opérations longues : téléchargements, harmonisation, échantillonnage, entraînement, inférence, évaluation et allocation. Elles s'exécutent en arrière-plan, de sorte que le reste de l'application demeure utilisable. Pendant qu'une tâche s'exécute, un indicateur dans le coin inférieur droit affiche son titre et sa dernière étape. Les titres des tâches sont :

.. list-table::
    :header-rows: 1
    :widths: 55 45

    *   -   Titre
        -   Lancée depuis
    *   -   "Téléchargement des couches GEE", "Téléchargement de la couche (i)/(n) : '(nom)'", "Téléchargement de la couche '(nom)'"
        -   `Variables <risk-variables_>`_ et `Harmonisation <risk-harmonization_>`_
    *   -   "Harmonisation des variables", "Harmonisation de (nom)"
        -   `Harmonisation <risk-harmonization_>`_
    *   -   "Génération de la couche de changement (opération)", "Application de (opération) à '(nom)'"
        -   `Couches dérivées <risk-derived_>`_
    *   -   "Génération de l'échantillon '(nom)'"
        -   `Échantillonnage <risk-sampling_>`_
    *   -   "Entraînement du modèle '(nom)'"
        -   `Entraîner <risk-train_>`_
    *   -   "Prédiction : (modèle) sur (jeu de données)", "Importation de la prédiction '(nom)'"
        -   `Inférence <risk-inference_>`_
    *   -   "Évaluation des prédictions ((référence))"
        -   `Évaluation <risk-evaluation_>`_
    *   -   "Allocation de la déforestation pour « (nom) »"
        -   `Allocation de la déforestation <risk-allocation_>`_

Pendant un téléchargement, l'indicateur alterne entre la couche et ses tuiles (par exemple "'(nom)' — tuile 3/12"), ou affiche "'(nom)' — en file d'attente, en attente de la fin d'un autre téléchargement".

.. shot: intro-task-log | The lower-right corner of the window with the Logger panel open during a harmonization of the demo project: the header "Logger" with its cross, and timestamped lines START Harmonizing variables, several STEP lines and one DONE line. Crop to the panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/intro-task-log.png
    :alt: Le panneau Logger avec les lignes d'une tâche d'harmonisation

Pour lire l'historique de la session, sélectionnez le bouton en forme d'horloge à côté de l'indicateur. Le panneau **Logger** liste chaque tâche avec l'heure de chaque ligne :

-   "START" : la tâche a commencé ;
-   "STEP" : une étape de la tâche ;
-   "DONE" : la tâche est terminée ;
-   "FAIL" : la tâche a échoué, avec l'erreur ; et
-   "CNCL" : la tâche a été annulée.

Avant la première tâche, le panneau affiche "No activity yet." Fermez-le avec sa croix.

Une tâche en échec affiche aussi un message d'erreur, et sa ligne dans la liste de l'étape prend le statut "échec" avec les détails.

.. _risk-project:

Projet
------

Tout le travail se fait dans un *projet* : une AOI, ses variables, ses jeux de données, ses plans d'échantillonnage, ses modèles, ses prédictions et ses évaluations. Un projet est un dossier de votre espace SEPAL.

Utilisez la boîte de dialogue **Projet** pour créer, enregistrer, ouvrir, renommer et supprimer des projets. Elle s'ouvre d'elle-même au démarrage de l'application. Par la suite, sélectionnez **Projet** dans la barre latérale gauche.

.. important::

    L'application n'enregistre pas le projet d'elle-même après chaque modification. Une tâche en arrière-plan écrit le fichier de projet lorsqu'elle se termine, mais les réglages que vous modifiez entre-temps ne sont conservés qu'une fois **Enregistrer** sélectionné. Enregistrez avant de fermer l'onglet du navigateur ou d'ouvrir un autre projet.

Lorsqu'aucun projet n'est ouvert
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-continue | The Project dialog right after the app starts, with saved projects and none open: the tinted card "Continue where you left off" with the name martinique, the Continue button and "modified 2 hr ago", then the buttons New project and "Manage projects… (1)". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/intro-project-continue.png
    :alt: La boîte de dialogue Projet sans projet ouvert, proposant de reprendre le dernier projet

S'il existe des projets enregistrés, la boîte de dialogue propose le dernier modifié dans une carte intitulée **Reprendre là où vous vous étiez arrêté**, avec son nom et la date de sa modification (par exemple "modifié il y a 2 h"). Sélectionnez **Reprendre** pour l'ouvrir.

En l'absence de projet enregistré, la boîte de dialogue affiche **Aucun projet ouvert** et "Créez un projet, puis définissez sa zone d'intérêt dans l'onglet Zone d'intérêt — ou ouvrez-en un enregistré."

En dessous se trouvent deux boutons :

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Bouton
        -   Description
    *   -   **Nouveau projet**
        -   Demande un nom et crée un projet vide (voir `Créer un projet <risk-project-create_>`_).
    *   -   **Gérer les projets… (3)**
        -   Liste les projets enregistrés, pour en ouvrir, renommer ou supprimer un (voir `Ouvrir, renommer et supprimer des projets <risk-project-manage_>`_). Le libellé indique leur nombre. En l'absence de projet enregistré, le bouton affiche **Aucun projet enregistré** et est désactivé.

.. tip::

    Il n'est pas obligatoire de créer d'abord un projet. Allez directement à l'étape `Zone d'intérêt <risk-aoi_>`_ et sélectionnez une zone : l'application crée un projet nommé d'après la zone et la date du jour (par exemple ``Martinique_20261126``). Si ce nom est déjà pris, elle ajoute ``_2``, ``_3`` et ainsi de suite.

Lorsqu'un projet est ouvert
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-open | The Project dialog with the demo project open and saved: the tinted card with martinique in bold, the "saved" chip and the pencil icon, the line "10 raw · 17 harmonized · 5 models", the line "saved 5 min ago", then the buttons New, Manage and Save. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/intro-project-open.png
    :alt: La boîte de dialogue Projet avec un projet ouvert

La boîte de dialogue affiche une carte avec :

-   le nom du projet ;
-   une pastille : **enregistré** lorsque rien n'a changé depuis le dernier enregistrement ou depuis l'ouverture du projet, ou **non enregistré**, en orange, dès que quelque chose change ;
-   une icône de crayon, pour renommer le projet ;
-   le nombre de variables et de modèles (par exemple "9 brutes · 12 harmonisées · 3 modèles") ; et
-   la date du dernier enregistrement du projet (par exemple "enregistré il y a 5 min"), ou "jamais enregistré".

Sous la carte se trouvent trois boutons : **Nouveau** crée un autre projet, **Gérer** ouvre la liste des projets enregistrés, et **Enregistrer** enregistre le projet ouvert.

La pastille **non enregistré** est aussi affichée dans la boîte de dialogue **Résumé du projet**, et un point suit le nom de l'application en haut de la barre dépliée ("Spatial Risk ●").

.. _risk-project-create:

Créer un projet
^^^^^^^^^^^^^^^

.. shot: intro-project-new | The "New Project" form open over the Project dialog, with martinique typed in the Project name field and the Create button enabled. Crop to the form.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/intro-project-new.png
    :alt: Le formulaire Nouveau projet avec un nom de projet saisi

Pour créer un projet :

1.  Sélectionnez **Nouveau projet** (ou **Nouveau** lorsqu'un projet est ouvert).
2.  Si le projet ouvert comporte des modifications non enregistrées, la boîte de dialogue **Abandonner les modifications non enregistrées ?** s'ouvre. Sélectionnez **Annuler** pour revenir en arrière et enregistrer, ou **Abandonner et créer** pour continuer sans enregistrer.
3.  Saisissez un nom dans le champ **Nom du projet** du formulaire **Nouveau projet**.
4.  Sélectionnez **Créer** (ou appuyez sur Entrée).

Le nom n'accepte que des lettres, des chiffres, des espaces, des tirets (``-``) et des tirets bas (``_``). Les espaces en début et en fin de nom sont supprimés. Le nom ne doit pas être vide et doit différer de celui de tous les projets enregistrés. Il est vérifié pendant la saisie :

-   "Utilisez uniquement des lettres, chiffres, espaces, tirets et tirets bas" : retirez les autres caractères.
-   "Un projet nommé '(nom)' existe déjà." : choisissez un autre nom, ou sélectionnez **Le charger à la place** pour ouvrir **Gérer les projets** avec ce projet sélectionné.

L'application confirme avec "Projet '(nom)' créé.", la boîte de dialogue se ferme et la carte est vidée. Le nouveau projet est vide et marqué **non enregistré** : il est écrit dans votre espace SEPAL la première fois que vous sélectionnez **Enregistrer**, ou à la fin de sa première tâche. Commencez par l'étape `Zone d'intérêt <risk-aoi_>`_.

.. _risk-project-save:

Enregistrer un projet
^^^^^^^^^^^^^^^^^^^^^

Pour enregistrer le projet ouvert, sélectionnez **Projet** dans la barre latérale gauche, puis **Enregistrer**.

L'application enregistre le fichier de projet avec l'AOI, et confirme avec "Enregistré dans (chemin du fichier de projet)". Deux rappels peuvent suivre le chemin :

-   "(note : aucune variable pour l'instant)" : le projet n'a aucune variable ; ou
-   "(note : aucun raster de référence défini)" : le projet a des variables mais pas de raster de référence (voir `Harmonisation <risk-harmonization_>`_).

La pastille affiche alors **enregistré**.

Lorsqu'un projet jamais enregistré durant cette session porte le nom d'un projet déjà présent dans votre espace SEPAL, la boîte de dialogue **Écraser le projet existant ?** demande "Un projet enregistré nommé '(nom)' existe déjà. L'écraser ?". Sélectionnez **Écraser** pour remplacer le fichier de projet enregistré, ou **Annuler** pour le conserver.

.. _risk-project-manage:

Ouvrir, renommer et supprimer des projets
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-manage | The "Manage projects" dialog with the one saved project of the demo, martinique, selected and carrying the outlined "open" chip, its row showing the chips ("10 raw", "17 harmonized", "5 models", "9 predictions"), "modified 5 min ago", and on the right its size, a pencil and a red bin; the Search projects field empty; Cancel and Load at the bottom. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/intro-project-manage.png
    :alt: La boîte de dialogue Gérer les projets avec trois projets enregistrés

**Gérer les projets** liste tous les projets enregistrés, par ordre alphabétique, avec :

-   une pastille **ouvert** sur le projet actuellement ouvert ;
-   des pastilles indiquant son nombre de variables sources ("9 brutes"), de couches harmonisées et dérivées ("12 harmonisées"), de modèles ("3 modèles (2 entraînés)") et de prédictions ("3 prédictions"). La pastille des modèles est colorée lorsqu'au moins un modèle est entraîné, et celle des prédictions lorsqu'il existe au moins une prédiction ;
-   la date de sa dernière modification (par exemple "modifié il y a 2 jours") ;
-   sa taille sur le disque, mesurée à l'ouverture de la boîte de dialogue ("…" tant qu'elle n'est pas connue) ; et
-   une icône de crayon et une icône de corbeille rouge.

Un projet dont le fichier ne peut pas être lu affiche la raison, ou "fichier de projet illisible", à la place des pastilles. Il ne peut pas être ouvert, mais il peut être supprimé.

En l'absence de projet enregistré, la boîte de dialogue affiche "Aucun projet enregistré."

Pour ouvrir un projet :

1.  Saisissez du texte dans le champ **Rechercher des projets** pour ne garder que les projets dont le nom le contient, en majuscules ou en minuscules. Si aucun ne correspond, la liste affiche "Aucun projet ne correspond à '(texte)'."
2.  Sélectionnez un projet.
3.  Sélectionnez **Charger** (ou appuyez sur Entrée).

L'application confirme avec "Projet '(nom)' chargé.", ferme la boîte de dialogue, cadre l'AOI sur la carte et déverrouille les étapes que le projet a atteintes.

.. attention::

    L'ouverture d'un projet, avec **Charger** ou **Reprendre**, remplace le projet ouvert sans demander de confirmation. Les modifications non enregistrées du projet ouvert sont perdues : sélectionnez d'abord **Enregistrer**.

Pour renommer un projet :

1.  Sélectionnez l'icône de crayon sur sa ligne, ou à côté du nom du projet ouvert.
2.  Saisissez le nouveau nom dans le champ **Nom du projet**. Il suit les mêmes règles que le nom d'un nouveau projet.
3.  Sélectionnez **Renommer** (ou appuyez sur Entrée). Le bouton reste désactivé tant que le nom n'est pas valide ou n'a pas changé.

L'application renomme le dossier du projet et son fichier de projet, et confirme avec "Projet '(ancien nom)' renommé en '(nouveau nom)'." Lorsque le projet renommé est le projet ouvert, l'application le rouvre à partir des fichiers enregistrés, raison pour laquelle il doit d'abord être enregistré.

Pour supprimer un projet :

1.  Sélectionnez l'icône de corbeille rouge sur sa ligne. La boîte de dialogue **Supprimer le projet ?** indique la taille du dossier du projet.
2.  Saisissez le nom du projet dans le champ de confirmation, à l'identique, en respectant les majuscules et les minuscules.
3.  Sélectionnez **Supprimer** (ou appuyez sur Entrée).

L'application confirme avec "Projet '(nom)' supprimé." et **Gérer les projets** reste ouvert.

.. attention::

    La suppression efface tout le dossier du projet : rasters, échantillons, modèles entraînés et prédictions. Elle est irréversible.

    La suppression du projet ouvert le ferme d'abord, et ses modifications non enregistrées sont perdues. La boîte de dialogue le signale : "Ce projet est actuellement ouvert. Il sera fermé et les modifications non enregistrées seront perdues."

Où se trouvent les fichiers
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Chaque projet est un dossier portant le nom du projet, sous ``module_results/spatial_risk_module/`` dans votre espace SEPAL :

.. list-table::
    :header-rows: 1
    :widths: 35 65

    *   -   Dans le dossier du projet
        -   Contenu
    *   -   ``<project name>_project.json``
        -   Le fichier de projet : la liste des variables, des jeux de données, des plans d'échantillonnage, des modèles, des prédictions et des évaluations, ainsi que leurs réglages. Un dossier sans ce fichier n'est pas listé comme projet.
    *   -   ``aoi.geojson``
        -   Le contour de l'AOI.
    *   -   ``data_raw/``
        -   Les couches sources téléchargées ou préparées à l'étape `Variables <risk-variables_>`_.
    *   -   ``data/``
        -   Les rasters harmonisés et dérivés, tous sur la grille du projet.
    *   -   ``samples/``
        -   Les plans d'échantillonnage.
    *   -   ``allocation/``
        -   Un dossier par exécution de l'outil `Allocation de la déforestation <risk-allocation_>`_.

Les autres dossiers contiennent les modèles, les cartes de risque et les résultats d'évaluation. Le chapitre de chaque étape précise ce qu'elle écrit.

.. note::

    Ne déplacez pas, ne renommez pas et ne modifiez pas ces fichiers pendant que l'application s'exécute. Utilisez l'icône de crayon pour renommer un projet : le fichier de projet stocke le chemin complet de chaque couche, et l'application les met tous à jour.

Messages courants
^^^^^^^^^^^^^^^^^

"Aucun projet à enregistrer. Créez ou chargez d'abord un projet."
    **Enregistrer** a été sélectionné alors qu'aucun projet n'était ouvert. Créez d'abord un projet, ou ouvrez-en un.

"Enregistrez le projet avant de le renommer."
    Le projet ouvert comporte des modifications non enregistrées ou n'a jamais été enregistré. Sélectionnez **Enregistrer**, puis sélectionnez de nouveau l'icône de crayon.

"Une tâche en arrière-plan écrit encore dans ce projet. Attendez qu'elle se termine avant de renommer."
    Un téléchargement, une harmonisation, un entraînement ou une autre tâche de ce projet est encore en cours. Attendez qu'elle se termine (suivez-la dans l'indicateur de tâche), puis renommez.

"Une tâche en arrière-plan écrit encore dans ce projet. Attendez qu'elle se termine avant de supprimer."
    De même, pour une suppression. Le champ de confirmation est masqué jusqu'à la fin de la tâche : sélectionnez **Annuler**, patientez, puis sélectionnez de nouveau l'icône de corbeille rouge.

"Une tâche en arrière-plan écrit encore dans ce projet. Attendez qu'elle se termine avant de le recharger."
    Le projet que vous ouvrez a encore une tâche en cours, lancée avant que vous ne le quittiez. Attendez la fin de la tâche, puis sélectionnez de nouveau **Charger**.

"Certaines couches cloud n'ont pas pu être reconstruites et ne sont pas listées : (noms). Elles restent enregistrées dans le projet ; rechargez-le quand Earth Engine est joignable."
    Le projet s'est ouvert, mais les couches GEE listées, qui n'étaient pas encore téléchargées, n'ont pas pu être préparées de nouveau. Vérifiez votre connexion à GEE, puis rouvrez le projet avec **Gérer** et **Charger**. Rien n'est perdu.

.. _risk-summary:

Résumé du projet
----------------

.. shot: intro-summary-models | The Project Summary dialog for the demo project on the Trained models tab: the header with martinique, the "saved" chip and the line "AOI: Martinique — years: 2001, 2010, 2020 — 10 raw · 17 processed · …", the seven tabs, and the table "Models (5)" with its line "5 model(s) · 5 trained" and the columns Name, Type, Year, Samples, Deviance, Params. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/intro-summary-models.png
    :alt: La boîte de dialogue Résumé du projet sur l'onglet Modèles entraînés

La boîte de dialogue **Résumé du projet** rassemble, en un seul endroit, tout ce que contient le projet ouvert. Elle est en lecture seule : rien ne peut y être lancé, modifié ou supprimé. Utilisez-la pour vérifier un projet avant un entraînement ou un rapport, et rendez-vous à l'étape correspondante pour modifier quelque chose.

Pour l'ouvrir, sélectionnez **Résumé du projet** dans la barre latérale gauche. Si aucun projet n'est ouvert, elle affiche "Aucun projet ouvert. Créez ou chargez d'abord un projet."

L'en-tête affiche :

-   le nom du projet et sa pastille **enregistré** ou **non enregistré** ; et
-   une ligne avec le nom de l'AOI, les années trouvées dans les couches du projet, et le nombre de variables brutes, de couches traitées, de jeux de données, d'échantillons, de modèles, de prédictions et d'évaluations.

En dessous se trouvent sept onglets. Chacun contient un tableau, avec son titre suivi du nombre de lignes, une ligne de totaux et, lorsqu'il est vide, un court message. Une valeur non définie est affichée sous la forme "—". Survolez une cellule tronquée pour la lire en entier.

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Onglet
        -   Tableau
    *   -   **Variables brutes**
        -   **Variables sources** : les couches ajoutées à l'étape `Variables <risk-variables_>`_. Totaux : le nombre de couches, et combien sont vectorielles et raster. Colonnes :

            -   **Nom**, avec une pastille **réf** sur le raster de référence ;
            -   **Type** : vecteur ou raster ;
            -   **Type de raster** ; et
            -   **Année**.

            Vide : "Aucune variable brute."
    *   -   **Variables harmonisées**
        -   **Variables dérivées** : les couches sur la grille du projet, aussi bien celles produites à l'étape `Harmonisation <risk-harmonization_>`_ que celles produites à l'étape `Couches dérivées <risk-derived_>`_. Totaux : comme ci-dessus. Colonnes :

            -   **Nom** ;
            -   **Dérivé de** : la variable source dont le nom forme le début du nom de la couche, ou "—" ;
            -   **Type de raster** ; et
            -   **Année**.

            Vide : "Aucune variable harmonisée."
    *   -   **Jeux de données**
        -   **Jeux de données** : les jeux de données de l'étape `Jeu de données <risk-dataset_>`_. Totaux : le nombre de jeux de données. Colonnes :

            -   **Nom** ;
            -   **Cible** : la couche à prédire ;
            -   **Vars** : le nombre de variables explicatives ; et
            -   **Année**.

            Vide : "Aucun jeu de données enregistré."
    *   -   **Échantillons**
        -   **Plans d'échantillonnage** : les ensembles de points de l'étape `Échantillonnage <risk-sampling_>`_. Totaux : le nombre de plans et de points. Colonnes :

            -   **Nom** ;
            -   **Stratégie**, suivie de la répartition lorsque le plan en a une ;
            -   **Points (par classe)** : le nombre de points et, pour un plan stratifié, le nombre par classe (les dix premières classes, puis par exemple "+2 autres") ; et
            -   **Graine**.

            Vide : "Aucun plan d'échantillonnage généré."
    *   -   **Modèles entraînés**
        -   **Modèles** : les modèles de l'étape `Entraîner <risk-train_>`_. Totaux : le nombre de modèles, et combien sont entraînés. Colonnes :

            -   **Nom**, avec une coche verte une fois le modèle entraîné ;
            -   **Type** ;
            -   **Année** ;
            -   **Échantillons** : le nombre de points d'échantillonnage utilisés ;
            -   **Déviance**, arrondie à trois décimales ; et
            -   **Paramètres** : les paramètres du modèle.

            Vide : "Aucun modèle entraîné."
    *   -   **Prédictions**
        -   **Prédictions** : les cartes de risque de l'étape `Inférence <risk-inference_>`_. Totaux : le nombre de prédictions, et combien sont actives. Colonnes :

            -   **Modèle** ;
            -   **Jeu de données** ;
            -   **Année** ;
            -   **Fenêtre** ; et
            -   **Active** : une coche, ou "—".

            Vide : "Aucune prédiction générée."
    *   -   **Évaluations**
        -   **Évaluations** : les exécutions enregistrées de l'étape `Évaluation <risk-evaluation_>`_. Totaux : le nombre d'évaluations. Colonnes :

            -   **Nom** ;
            -   **# Préd** : le nombre de prédictions comparées ;
            -   **Tailles de cellule** ;
            -   **Métriques** : les métriques choisies, ou "all" ; et
            -   **Créé**.

            Vide : "Aucune évaluation enregistrée."

Les tableaux suivent le projet : une couche, un modèle ou une prédiction apparaît dans son onglet dès que son étape l'a créé.

.. _risk-aoi:

Zone d'intérêt
--------------

.. labels-ok: Methode de selection d'AOI; Définition administrative; Géometries personnalisées; Pays/Province; Niveau administratif 1; Niveau administratif 2; Fichier de vecteur; Dessiner une forme; Fichier de point; Nom de l'Asset; Selectionner un nom d'AOI; Selectionner un Asset; Selectionner cet AOI; Fichier de tableau; colonne; valeur; Id; latitude; longitude

La zone d'intérêt (AOI) est la zone pour laquelle le projet cartographie le risque. Chaque variable prédéfinie est découpée sur cette emprise lorsqu'elle est récupérée depuis Google Earth Engine (GEE), et toutes les étapes suivantes travaillent à l'intérieur.

Ouvrez l'étape **Zone d'intérêt**, la première du panneau **Flux de travail**. L'étape est toujours disponible, même sans projet ouvert. Une fois une zone sélectionnée, l'en-tête de l'étape affiche le nom de la zone.

.. shot: aoi-admin | The Area of Interest step with AOI selection method = Country/Province, Country/Province = Martinique, after Select AOI: the Martinique outline drawn on the map, zoomed to it. Crop to the Workflow panel plus the map.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/aoi-admin.png
    :alt: La Martinique sélectionnée comme zone administrative et dessinée sur la carte

Sélectionner la zone
^^^^^^^^^^^^^^^^^^^^

Pour sélectionner l'AOI :

1.  Choisissez une méthode dans le menu déroulant **Methode de selection d'AOI**.
2.  Renseignez les champs de la méthode.
3.  Sélectionnez **Selectionner cet AOI** (ou appuyez sur la touche Entrée). Le bouton reste désactivé tant que les champs ne sont pas complets.

L'application confirme avec "L'AOI a été selectionnée".

.. shot: aoi-methods | The Area of Interest step with the AOI selection method dropdown open, showing the two groups (Administrative definitions, Custom geometries) and the seven methods. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/aoi-methods.png
    :alt: Les méthodes de sélection de l'AOI, en deux groupes

Le menu déroulant liste les méthodes en deux groupes, **Définition administrative** et **Géometries personnalisées** :

.. list-table::
    :header-rows: 1
    :widths: 20 45 35

    *   -   Méthode
        -   Champs
        -   Remarques
    *   -   **Pays/Province**
        -   **Pays/Province** : un pays.
        -   Les limites proviennent de l'édition 2024 des Global Administrative Unit Layers (GAUL) de l'Organisation des Nations Unies pour l'alimentation et l'agriculture (FAO), lues depuis GEE.
    *   -   **Niveau administratif 1**
        -   **Pays/Province**, puis **Niveau administratif 1** : une unité de premier niveau (une région, un État ou un département).
        -   Chaque liste se remplit une fois le niveau supérieur choisi.
    *   -   **Niveau administratif 2**
        -   **Pays/Province**, **Niveau administratif 1**, puis **Niveau administratif 2** : une unité de deuxième niveau (une province ou un district).
        -
    *   -   **Fichier de vecteur**
        -   **Fichier de vecteur** : un fichier .shp, .geojson, .gpkg ou .kml de votre dossier SEPAL. **colonne** et **valeur** : filtre facultatif.
        -   Si **colonne** reste sur "All features", toutes les entités du fichier forment l'AOI. Choisissez une colonne, puis une valeur, pour ne garder que les entités correspondantes.
    *   -   **Dessiner une forme**
        -   Des formes dessinées sur la carte avec les outils de dessin qui apparaissent, et un nom facultatif dans **Selectionner un nom d'AOI**.
        -   L'ensemble des formes dessinées constitue l'AOI. Sans nom, l'AOI s'appelle ``drawn_`` suivi de la date et de l'heure.
    *   -   **Fichier de point**
        -   **Fichier de tableau** : un tableau .csv ou .txt. **Id**, **latitude** et **longitude** : trois colonnes différentes du tableau.
        -   Les coordonnées sont lues en degrés décimaux (WGS84).
    *   -   **Nom de l'Asset**
        -   **Selectionner un Asset** : une table GEE (collection d'entités) ou une image GEE que vous pouvez lire, choisie dans la liste de vos assets ou saisie par son identifiant complet.
        -   Pour une table, "Column" et "Value" ne gardent que les entités correspondantes, comme pour un fichier vectoriel.

.. tip::

    Tout ce qui suit cette étape (téléchargements, harmonisation, échantillonnage, inférence) s'alourdit avec la taille de la zone. Commencez par une province ou un district le temps de prendre en main l'application.

Ce qui se passe lorsqu'une zone est sélectionnée
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Lorsqu'une zone est sélectionnée :

-   La zone est dessinée sur la carte et la carte zoome dessus.
-   Si aucun projet n'est ouvert, l'application en crée un, nommé d'après la zone et la date du jour (par exemple ``Martinique_20261126``). Si un projet de ce nom existe déjà, le nouveau reçoit ``_2``, ``_3`` et ainsi de suite. Voir `Projet <risk-project_>`_.
-   La zone est enregistrée avec le projet. Une zone dessinée et une zone lue depuis un fichier vectoriel ou un fichier de points sont aussi écrites dans ``aoi.geojson`` (en WGS84) dans le dossier du projet. Une zone administrative et un asset GEE ne sont enregistrés que comme référence (le code administratif ou l'identifiant de l'asset) et relus depuis GEE à chaque ouverture du projet.
-   L'étape `Variables <risk-variables_>`_ se déverrouille.

Lorsqu'un projet est rouvert, l'étape affiche la méthode et les champs avec lesquels la zone a été sélectionnée, et la zone est dessinée sur la carte. Une zone issue d'un fichier vectoriel ou d'un fichier de points est dessinée à partir de la copie enregistrée dans le projet : le fichier n'est pas relu.

Changer l'AOI
^^^^^^^^^^^^^

Pour changer l'AOI, sélectionnez une autre zone de la même manière. La nouvelle zone remplace aussitôt l'AOI du projet.

.. attention::

    Changer l'AOI ne modifie rien d'autre dans le projet. Les variables déjà ajoutées gardent la zone avec laquelle elles ont été ajoutées, et les fichiers déjà téléchargés, harmonisés, échantillonnés ou prédits restent découpés sur l'ancienne zone. Pour travailler sur une autre zone, créez un nouveau projet (voir `Projet <risk-project_>`_).

Messages courants
^^^^^^^^^^^^^^^^^

"L'AOI a été selectionnée"
    La zone est sélectionnée, dessinée sur la carte et enregistrée avec le projet.

"Veuillez dessiner une forme sur la carte"
    **Dessiner une forme** a été choisi, mais la carte ne contient aucune forme. Dessinez au moins une forme avec les outils de dessin, puis sélectionnez de nouveau **Selectionner cet AOI**.

"No features found where (column) = (value)"
    Aucune entité du fichier vectoriel n'a cette valeur dans cette colonne. Choisissez une autre valeur, ou remettez **colonne** sur "All features".

"Duplicate column selected — each column must be different"
    Dans **Fichier de point**, la même colonne est choisie deux fois parmi **Id**, **latitude** et **longitude**. Choisissez trois colonnes différentes.

"Il semble que vous n'ayez pas accès à l'Asset selectionné ou qu'il n'existe pas."
    L'identifiant de l'asset GEE est erroné, ou l'asset n'est pas partagé avec votre compte GEE. Vérifiez l'identifiant et les paramètres de partage de l'asset dans GEE.

.. _risk-variables:

Variables
---------

Une *variable* est une couche d'entrée du modèle de risque : le couvert forestier d'une année donnée, l'altitude, les routes, les aires protégées, etc. L'étape **Variables** rassemble les *variables sources* du projet, c'est-à-dire les couches telles qu'elles proviennent de leur source. L'étape `Harmonisation <risk-harmonization_>`_ les ramène ensuite toutes sur une même grille.

Ouvrez l'étape **Variables** du panneau **Flux de travail**. Tant qu'aucune AOI n'est sélectionnée, l'étape est verrouillée et affiche "Sélectionnez d'abord une zone d'intérêt".

Une variable est soit :

-   **Prédéfinie** : une couche prête à l'emploi, construite dans GEE à partir d'un jeu de données publié et découpée sur votre AOI (voir `Le catalogue prédéfini <risk-variables-catalogue_>`_) ; soit
-   **Utilisateur** : vos propres données, sous forme de fichier raster, de fichier vectoriel ou d'asset image GEE (voir `Ajouter votre propre variable <risk-variables-custom_>`_).

Trois propriétés d'une variable comptent dans les étapes suivantes :

-   Son *type de données* : raster ou vecteur. Une variable vectorielle est rastérisée lors de l'harmonisation.
-   Son *type de raster* : **Continu** pour des valeurs mesurées (comme l'altitude) ou **Catégoriel** pour des classes et des masques 0/1. Il détermine la façon dont la couche est rééchantillonnée, dessinée et utilisée par les modèles.
-   Son *année*. Une variable *statique* n'a pas d'année (altitude, cours d'eau). Une variable *temporelle* décrit une année et s'ajoute une fois par année voulue (le couvert forestier en 2001, 2010 et 2020 donne trois variables).

Chaque variable est stockée sous une *clé* : son nom, suivi de ``_`` et de son année lorsqu'elle en a une (par exemple ``forest_tmf_2010``). La clé est aussi le nom du fichier téléchargé. Deux variables ne peuvent pas partager la même clé.

La liste des variables
^^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-list | The Variables step of the demo project before the download: the New variable button, the Source variables (10) table with forest_tmf for 2001, 2010 and 2020, subj, altitude, slope, roads, rivers, towns (2010) and protected_area, all with the status "pending", the subtitle "raster · cloud" and the Download icon, and under the table the Download 10 pending button. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/variables-list.png
    :alt: L'étape Variables avec des variables sources téléchargées et en attente

De haut en bas, l'étape contient :

-   une description d'une ligne avec un bouton d'information, qui ouvre **À propos des variables et des sources de données** ;
-   le bouton **Nouvelle variable** ;
-   le tableau **Variables sources**, avec le nombre de variables entre parenthèses et une flèche pour le replier ; et
-   le bouton de téléchargement groupé, affiché uniquement tant que certaines variables ne sont pas encore téléchargées (voir `Télécharger les variables <risk-variables-download_>`_).

Tant qu'il n'y a aucune variable, le tableau affiche "Aucune variable ajoutée."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Colonne
        -   Description
    *   -   **Nom**
        -   Le nom de la variable. En dessous, une ligne indique le type de données et l'endroit où se trouvent actuellement les données : "raster · nuage" pour une couche GEE pas encore téléchargée, "raster · local" ou "vector · local" pour un fichier de votre dossier SEPAL. Une pastille **réf** marque la variable à partir de laquelle le raster de référence du projet est construit (voir `Harmonisation <risk-harmonization_>`_).
    *   -   **Année**
        -   L'année d'une variable temporelle. Vide pour une variable statique.
    *   -   **Statut**
        -   "en attente" : une couche GEE qui attend d'être téléchargée ; "en cours" : son téléchargement est en cours ; ou "prêt" : la variable est un fichier local.
    *   -   **Actions**
        -   Les boutons de la ligne (voir ci-dessous). Survolez un bouton pour voir son nom.

Les actions de la ligne, de gauche à droite :

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Action
        -   Description
    *   -   **Télécharger**
        -   Télécharge cette variable depuis GEE. Affiché uniquement sur les lignes "en attente". Pendant le téléchargement, le bouton est un sablier.
    *   -   **Afficher sur la carte** / **Retirer de la carte**
        -   Dessine la couche sur la carte, ou l'en retire (voir `Afficher une variable sur la carte <risk-variables-map_>`_). Un asset GEE saisi sous la forme d'un identifiant qui ne commence ni par ``users/`` ni par ``projects/`` n'a pas de bouton de carte tant qu'il n'est pas téléchargé.
    *   -   **Modifier**
        -   Ouvre la boîte de dialogue **Modifier la variable** (voir `Modifier une variable <risk-variables-edit_>`_).
    *   -   **Supprimer**
        -   Retire la variable du projet (voir `Retirer une variable <risk-variables-remove_>`_).

**Modifier** et **Supprimer** sont désactivés sur une ligne pendant son téléchargement.

Ajouter une variable prédéfinie
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-add-predefined | The Add Variable dialog with Source = Predefined, Variable = Forest cover (Hansen GFC), the read-only Variable type (Google Earth Engine asset), Tree cover threshold (%) = 30, Year = 2020 with its hint "Forest cover on 1 January 2020, i.e. the state at the end of 2019.", the read-only Raster type (Categorical), the collapsed Visualization parameters panel and the line "Will be saved as 'forest_gfc_tc30_2020'.". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/variables-add-predefined.png
    :alt: La boîte de dialogue Ajouter une variable renseignée pour une couche prédéfinie de couvert forestier

Pour ajouter une variable prédéfinie :

1.  Sélectionnez **Nouvelle variable**. La boîte de dialogue **Ajouter une variable** s'ouvre.
2.  Laissez **Source** sur **Prédéfinie**.
3.  Choisissez une couche dans **Variable**. La liste est regroupée par thème. Une fois une couche choisie, l'icône d'information à droite du champ ouvre une description de la couche : comment elle est construite et d'où viennent les données.
4.  Renseignez les champs propres à la couche : ses paramètres, et son **Année** ou son **Année de début** et son **Année de fin** (voir `Le catalogue prédéfini <risk-variables-catalogue_>`_).
5.  Facultatif : ouvrez **Paramètres avancés** ou **Paramètres de visualisation** pour les modifier (voir ci-dessous).
6.  Sélectionnez **Ajouter** (ou appuyez sur la touche Entrée).

La boîte de dialogue se ferme et la variable rejoint la liste avec le statut "en attente". Rien n'est encore téléchargé (voir `Télécharger les variables <risk-variables-download_>`_).

Pour quitter la boîte de dialogue sans rien ajouter, sélectionnez **Annuler** ou appuyez sur la touche Échap. Sélectionner un point en dehors de la boîte de dialogue ne la ferme pas.

Les champs du formulaire :

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Champ
        -   Ce qu'il fait
    *   -   **Source**
        -   **Prédéfinie** ou **Utilisateur**. Par défaut : **Prédéfinie**.
    *   -   **Variable**
        -   La couche du catalogue.
    *   -   **Type de variable**
        -   En lecture seule : chaque couche prédéfinie est un **Asset Google Earth Engine**.
    *   -   Les paramètres de la couche
        -   Des champs qui dépendent de la couche, chacun accompagné d'une indication en dessous. Ils partent des valeurs par défaut du catalogue. Une **Région MapBiomas** est présélectionnée d'après le pays de l'AOI.
    *   -   **Année**
        -   Pour une couche temporelle : l'année, choisie parmi les années couvertes par la source, de la plus récente à la plus ancienne. Le champ part de l'année la plus récente. Pour les couches de couvert forestier, l'indication précise la date, par exemple "Couvert forestier au 1er janvier 2020, soit l'état à la fin de 2019."
    *   -   **Année de début** et **Année de fin**
        -   Pour une couche qui cartographie un changement sur une période, à la place de **Année**. Les deux sont vides au départ et doivent être choisies. L'année de fin doit être postérieure à l'année de début. La forêt est prise au 1er janvier de l'année de début, et les événements sont comptés jusqu'au 31 décembre de l'année précédant l'année de fin.
    *   -   **Période**
        -   Pour la plupart des couches de changement, au-dessus des deux années : **Sur une période** (par défaut) demande **Année de début** et **Année de fin** ; **Une année** demande une seule **Année** et cartographie les changements de cette année civile. Pour plusieurs couches de climat et de feu, un champ du même nom se trouve sous **Année** et permet de choisir **Année entière** (par défaut) ou un mois, de **Janvier** à **Décembre**.
    *   -   **Type de raster**
        -   En lecture seule : **Continu** ou **Catégoriel**. Pour certaines couches, il dépend d'un paramètre (par exemple la **Mesure** des feux actifs).
    *   -   **Paramètres avancés**
        -   Un panneau replié contenant les paramètres que la plupart des utilisateurs ne modifient pas, affiché pour les couches qui en ont. Son titre compte les valeurs qui diffèrent des valeurs par défaut, par exemple "(modifiés : 2)". **Rétablir les valeurs par défaut** les rétablit toutes.
    *   -   **Paramètres de visualisation**
        -   Un panneau replié contenant les couleurs de la couche sur la carte (voir `Paramètres de visualisation <risk-variables-vis_>`_).

Sous les champs, une ligne indique la clé que recevra la variable, par exemple "Sera enregistré sous 'forest_gfc_tc30_2020'.". Les paramètres font partie du nom : une valeur différente de la valeur par défaut y ajoute un code court (``roads_grip``, ``slope_pct``, ``precipitation_sep``), et quelques paramètres sont toujours écrits (``forest_gfc_tc30``, ``temperature_2m_median``). La même couche peut donc être ajoutée plusieurs fois avec des réglages différents, chacune comme une variable à part entière.

Si la clé est déjà utilisée dans le projet, la ligne affiche "'forest_gfc_tc30_2020' existe déjà — la création le remplacera." et **Ajouter** demande confirmation dans la boîte de dialogue **Remplacer la variable ?**. Remplacer une variable déjà téléchargée la remet à "en attente" : elle doit être téléchargée de nouveau.

Une année, un mois ou une source pour lesquels le jeu de données n'a pas de données sont refusés en rouge dans la boîte de dialogue, avant tout envoi à GEE.

.. _risk-variables-catalogue:

Le catalogue prédéfini
^^^^^^^^^^^^^^^^^^^^^^

Le catalogue contient 26 couches réparties en huit groupes. Dans les tableaux ci-dessous, *avancé* désigne un paramètre qui se trouve dans le panneau **Paramètres avancés**, et la première valeur listée pour un paramètre est sa valeur par défaut, sauf mention contraire. Toutes les couches sont des rasters découpés sur l'AOI. Les couches binaires valent 1 là où l'élément est présent et 0 ailleurs.

Relief
""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Données
        -   Ce qu'elle fournit
        -   Paramètres
    *   -   **Altitude (MNT)**
        -   Un modèle numérique de terrain (MNT) : NASA SRTM 30 m par défaut.
        -   Altitude en mètres. Continue, statique.
        -   **Source d'altitude** (avancé) : **SRTM (NASA)**, **Copernicus GLO-30** ou **NASADEM**.
    *   -   **Pente (MNT)**
        -   Les mêmes modèles numériques de terrain.
        -   Pente du terrain. Continue, statique.
        -   **Source d'altitude** (avancé), comme pour l'altitude. **Unité de pente** (avancé) : **Degrés** ou **Pourcentage** (45° = 100 %).

Infrastructures
"""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Données
        -   Ce qu'elle fournit
        -   Paramètres
    *   -   **Aires protégées (WDPA)**
        -   La base de données mondiale sur les aires protégées (WDPA) et, en option, la base de données des autres mesures de conservation efficaces par zone (AMCE).
        -   Masque binaire, 1 = à l'intérieur d'une aire protégée. Statique avec **Actuel**, une variable par année avec **Par année**.
        -   **Période** : **Actuel** (tous les sites présents aujourd'hui dans la base) ou **Par année** (les sites désignés au 31 décembre de l'**Année** choisie, à partir de 2000 ; les limites sont celles d'aujourd'hui). Avancé : **Statut** (par défaut : **Désigné**, **Inscrit**, **Établi** et **Proposé** ; **Adopté** peut être ajouté), **Types de site** (**Aires protégées**, par défaut, et **AMCE**), **Catégories UICN** (quatre groupes de catégories de l'Union internationale pour la conservation de la nature, tous sélectionnés), **Type de désignation** (**Nationale**, **Internationale**, **Régionale**, toutes sélectionnées) et **Aires marines** (**Inclure les aires marines** ou **Exclure les aires marines**).
    *   -   **Routes (OSM / GRIP4)**
        -   OpenStreetMap (OSM) par défaut, ou le Global Roads Inventory Project (GRIP4), un instantané datant d'environ 2018.
        -   Masque binaire, 1 = route. Statique.
        -   **Source des routes** (avancé) : **OpenStreetMap** ou **GRIP4 (~2018)**. Avec GRIP4, **Types de voie** (avancé) : **Autoroutes**, **Routes principales**, **Routes secondaires**, **Routes tertiaires** et **Routes locales**, tous sélectionnés par défaut. Un type de voie absent de l'AOI donne une couche entièrement à zéro.
    *   -   **Villes / zones urbaines (JRC GHSL)**
        -   La Global Human Settlement Layer (GHSL) du Centre commun de recherche (JRC).
        -   Masque binaire, 1 = urbain, pour l'époque quinquennale la plus proche de l'année choisie. Temporelle.
        -   **Année** : à partir de 1975. **Définition de l'urbain** (avancé) : **Seuils de population + bâti** (par défaut), avec **Seuil de population** (1 à 999, 15 personnes par cellule de 100 m par défaut) et **Seuil de bâti (m²)** (1 à 999, 90 par défaut) ; ou **Classes du modèle d'établissements (SMOD)**, avec **Classes d'établissement** (sept classes à 1 km ; les quatre classes urbaines sont sélectionnées par défaut).

Eau
"""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Données
        -   Ce qu'elle fournit
        -   Paramètres
    *   -   **Cours d'eau (OSM)**
        -   La couche OSM Water Layer.
        -   Masque binaire, 1 = eau. Statique.
        -   **Classes d'eau** (avancé) : **Grand lac ou fleuve**, **Rivière principale**, **Canal** et **Petit cours d'eau** sont sélectionnés ; **Océan** peut être ajouté.
    *   -   **Eaux de surface (JRC GSW)**
        -   JRC Global Surface Water, version 1.4 (1984 à 2021, 30 m).
        -   Masque binaire, 1 = eau. Statique. Les changements postérieurs à 2021 manquent.
        -   **Occurrence minimale d'eau (%)** (avancé) : 1 à 100, 1 par défaut. **Types d'eau** (avancé) : **Permanente** et **Saisonnière** sont sélectionnées ; **Éphémère** peut être ajoutée.
    *   -   **Eaux de surface (MapBiomas)**
        -   MapBiomas Water pour le Brésil, la Bolivie et le Pérou.
        -   Masque binaire, 1 = eau durant l'année ou le mois choisi. Temporelle.
        -   **Région MapBiomas** : **Brésil**, **Bolivie** ou **Pérou**. **Année** : à partir de 1985. **Période** : **Année entière** ou un mois (le Pérou n'a que des cartes annuelles).

Forêt
"""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Données
        -   Ce qu'elle fournit
        -   Paramètres
    *   -   **Couvert forestier (Hansen GFC)**
        -   Hansen Global Forest Change (GFC).
        -   Masque binaire, 1 = forêt au 1er janvier de l'année choisie : les pixels au-dessus du seuil de couvert arboré en 2000, moins la perte de toutes les années antérieures. Temporelle.
        -   **Seuil de couvert arboré (%)** : 1 à 100, 30 par défaut. **Année** : à partir de 2001.
    *   -   **Couvert forestier (JRC TMF)**
        -   JRC Tropical Moist Forest (TMF), changements annuels.
        -   Masque binaire, 1 = forêt au 1er janvier de l'année choisie. Temporelle.
        -   **Année** : à partir de 2001. **Définition de la forêt** (avancé) : **Forêt non perturbée uniquement**, **Forêt non perturbée + dégradée** ou **Non perturbée + dégradée + repousse**.
    *   -   **Occupation du sol (MapBiomas)**
        -   L'occupation du sol annuelle MapBiomas de la région choisie.
        -   Un masque 0/1 des groupes d'occupation du sol sélectionnés, un masque 0/1 d'une classe, ou une carte avec une classe par groupe. Temporelle.
        -   **Région MapBiomas** : **Brésil**, **Pan-Amazonie**, **Bolivie**, **Colombie**, **Équateur**, **Paraguay**, **Pérou** ou **Venezuela**. **Sortie** : **Masque des groupes choisis**, **Masque d'une classe** ou **Une classe par groupe**. Avec le masque, **Groupes à 1** : **Forêt** (par défaut), **Autre végétation naturelle**, **Agriculture**, **Non végétalisé**, **Eau**. Avec une classe, **Classe à 1** : une classe de la légende MapBiomas de la région, par exemple **Palmier à huile**, **Exploitation minière** ou **Infrastructure urbaine** ; une classe qui a des sous-classes les inclut. **Année** : à partir de 1985 ; la dernière année dépend de la région.

Changement forestier
""""""""""""""""""""

Ces couches sont des *cibles* prêtes à l'emploi : l'événement que le modèle apprend à prédire. Elles valent 1 là où la forêt présente au début a changé pendant la période, 0 là où elle s'est maintenue, et sont sans données là où il n'y avait pas de forêt au début. Toutes prennent une **Année de début** et une **Année de fin**.

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Données
        -   Ce qu'elle fournit
        -   Paramètres
    *   -   **Déforestation (Hansen GFC)**
        -   Hansen GFC.
        -   1 = forêt au 1er janvier de l'année de début, perdue avant le 1er janvier de l'année de fin.
        -   **Seuil de couvert arboré (%)** : 1 à 100, 30 par défaut. **Période**, puis les années, à partir de 2001.
    *   -   **Déforestation (JRC TMF)**
        -   JRC TMF, changements annuels.
        -   1 = forêt au début qui, à la fin, est une terre déboisée, une repousse ou une nouvelle surface en eau. La dégradation seule ne compte pas.
        -   **Période**, puis les années, à partir de 2001. **Définition de la forêt** (avancé), comme pour le couvert forestier TMF.
    *   -   **Déforestation (MapBiomas)**
        -   Le produit MapBiomas de déforestation et de végétation secondaire.
        -   1 = végétation au début, défrichée avant l'année de fin.
        -   **Région MapBiomas** : **Brésil**, **Bolivie**, **Paraguay** ou **Pérou**. **Période**, puis les années ; la première année dépend de la région. **Végétation prise en compte** (avancé) : **Végétation primaire** ou **Végétation primaire et secondaire**.
    *   -   **Dégradation forestière (JRC TMF)**
        -   JRC TMF, changements annuels.
        -   1 = forêt non perturbée au début, enregistrée comme dégradée au cours d'une année quelconque de la période ; 0 = forêt encore non perturbée à la fin.
        -   **Période**, puis les années, à partir de 2001.
    *   -   **Exploitation forestière sélective (MapBiomas Brésil)**
        -   La collection de dégradation de MapBiomas Brésil (1988 à 2024). L'AOI doit se trouver à l'intérieur du Brésil.
        -   **Par année** : 1 = exploité durant l'année. **Sur une période** : 1 = exploité au moins une fois durant la période ; les pixels qui n'étaient pas de la forêt native au début sont exclus.
        -   **Période** : **Par année** (par défaut, avec une **Année**) ou **Sur une période** (avec une **Année de début** et une **Année de fin**).

Feu
"""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Données
        -   Ce qu'elle fournit
        -   Paramètres
    *   -   **Surface brûlée (MODIS / VIIRS)**
        -   Les produits mensuels de surface brûlée MODIS MCD64A1 (depuis novembre 2000) ou VIIRS VNP64A1 (depuis mars 2012), environ 463 m.
        -   Masque binaire, 1 = brûlé durant l'année ou le mois choisi. Temporelle.
        -   **Année** : à partir de 2001. **Période** : **Année entière** ou un mois. **Capteur** (avancé) : **MODIS (MCD64A1)** ou **VIIRS (VNP64A1)**.
    *   -   **Surface brûlée (MapBiomas)**
        -   MapBiomas Fire pour le Brésil, la Colombie, le Paraguay et le Pérou, 30 m.
        -   Masque binaire, 1 = brûlé durant l'année ou le mois choisi. Temporelle.
        -   **Région MapBiomas**. **Année** ; la première année dépend de la région. **Période** : **Année entière** ou un mois. **Source de la surface brûlée** (avancé) : **Collection MapBiomas Feu** ou **Moniteur des feux (Brésil, mensuel)**, pour les mois récents à partir de janvier 2019.
    *   -   **Feux actifs (MODIS / VIIRS / FIRMS)**
        -   Détections de feux actifs, environ 1 km.
        -   Pour l'année ou le mois choisi : un masque 0/1 de toute détection, le nombre de jours de feu, ou la puissance radiative maximale du feu en mégawatts (MW). Temporelle. Catégorielle pour le masque, continue pour les deux autres mesures.
        -   **Mesure** : **Toute détection (0/1)**, **Jours de feu** ou **Puissance radiative maximale (MW)**. **Année** : à partir de 2001. **Période**. Avancé : **Confiance de détection** (**Basse et plus**, **Nominale et plus** par défaut, **Haute seulement**) et **Source** (**MODIS (MOD14A1 + MYD14A1)**, **VIIRS (VNP14A1)** ou **NASA FIRMS**, qui ne fournit pas de puissance radiative).
    *   -   **Historique des feux (MODIS)**
        -   La surface brûlée MODIS par défaut, ou les feux actifs MODIS.
        -   Au début de l'année ou du mois choisi, en remontant un certain nombre d'années en arrière : combien de ces intervalles de 12 mois ont connu un feu, ou le nombre d'années entières depuis le dernier feu. La période elle-même n'est jamais incluse. Continue, temporelle.
        -   **Mesure** : **Années avec feu** ou **Années depuis le dernier feu**. **Fenêtre (années)** : 1 à 20, 10 par défaut. **Année**. **Période**. **Données de feu** (avancé) : **Surface brûlée** ou **Feux actifs**.
    *   -   **Historique des feux (MapBiomas)**
        -   La surface brûlée annuelle de MapBiomas Fire, 30 m.
        -   Au 1er janvier de l'année choisie, en remontant un certain nombre d'années en arrière : combien de ces années ont brûlé, ou le nombre d'années entières depuis le dernier feu. Continue, temporelle.
        -   **Région MapBiomas** : **Brésil**, **Colombie**, **Paraguay** ou **Pérou**. **Mesure** et **Fenêtre (années)**, comme ci-dessus. **Année**.

Climat
""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Données
        -   Ce qu'elle fournit
        -   Paramètres
    *   -   **Précipitations (ERA5-Land / CHIRPS)**
        -   Les totaux mensuels ERA5-Land (environ 11 km) ou les pluies journalières CHIRPS (environ 5,5 km, entre 50°S et 50°N uniquement).
        -   Précipitations totales en mm pour l'année ou le mois choisi. Continue, temporelle.
        -   **Année** : à partir de 2001. **Période** : **Année entière** ou un mois. **Données de pluie** (avancé) : **ERA5-Land** ou **CHIRPS**.
    *   -   **Température 2 m (ERA5-Land)**
        -   ERA5-Land, environ 11 km.
        -   Température de l'air à 2 m en °C pour l'année ou le mois choisi. Continue, temporelle.
        -   **Métrique d'agrégation** : **Moyenne**, **Maximum**, **Minimum** ou **Médiane** (par défaut). Elle combine les 12 moyennes mensuelles pour une année entière, ou les moyennes journalières pour un seul mois. **Année** : à partir de 2001. **Période**.
    *   -   **Période sèche (CHIRPS / ERA5-Land)**
        -   Les pluies journalières de CHIRPS (par défaut) ou d'ERA5-Land.
        -   Sécheresse au début de l'année ou du mois choisi, mesurée sur une fenêtre rétrospective. Continue, temporelle. Les résultats dépendent fortement de la source et du seuil.
        -   **Mesure** : **Jours sans pluie**, **Jours secs** ou **Pluie totale (mm)**. **Seuil de pluie (mm/jour)** : 1 à 50, 1 par défaut (non demandé pour la pluie totale). **Fenêtre (jours)** : 7 à 999, 365 par défaut. **Année** : à partir de 2001. **Période**. **Données de pluie** (avancé) : **CHIRPS** (par défaut) ou **ERA5-Land**.

Unités administratives
""""""""""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Données
        -   Ce qu'elle fournit
        -   Paramètres
    *   -   **Sous-juridiction (FAO GAUL)**
        -   FAO GAUL, édition 2024.
        -   Un raster catégoriel dans lequel chaque unité administrative de l'AOI a sa propre valeur. Statique. Il sert à stratifier les modèles Jurisdictional and Nested REDD+ (JNR) (voir `Les modèles <risk-models_>`_).
        -   **Niveau administratif** (avancé) : **District (niveau 2)** (par défaut) ou **Province (niveau 1)**.

.. note::

    Une couche MapBiomas nécessite une AOI située à l'intérieur de la région choisie. La vérification a lieu au téléchargement de la couche, et le téléchargement de cette couche s'arrête si moins de 95 % de l'AOI se trouve dans la région.

.. _risk-variables-custom:

Ajouter votre propre variable
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-add-custom | The Add Variable dialog with Source = User, Name = "concessions", Variable type = Local raster file, a GeoTIFF picked in Select file, Year (optional) empty, Raster type = Categorical, the Visualization parameters panel open with the two classes 0 Absent and 1 Present, the Palette button and the legend preview, and the line "Will be saved as 'concessions'.". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/variables-add-custom.png
    :alt: La boîte de dialogue Ajouter une variable renseignée pour un fichier raster local

Pour ajouter votre propre couche :

1.  Sélectionnez **Nouvelle variable**.
2.  Réglez **Source** sur **Utilisateur**.
3.  Saisissez un **Nom**.
4.  Choisissez le **Type de variable** : **Fichier raster local**, **Asset Google Earth Engine** ou **Fichier vectoriel local**.
5.  Renseignez les champs de ce type (voir le tableau ci-dessous).
6.  Sélectionnez **Ajouter** (ou appuyez sur la touche Entrée).

.. list-table::
    :header-rows: 1
    :widths: 25 20 55

    *   -   Champ
        -   Affiché pour
        -   Ce qu'il fait
    *   -   **Nom**
        -   Tous les types
        -   Le nom de la variable dans les listes, les légendes et les noms de fichier. Obligatoire. La ligne sous le champ indique la clé que reçoit la variable ("Sera enregistré sous '…'.") ou avertit que la clé existe déjà.
    *   -   **Type de variable**
        -   Tous les types
        -   L'origine de la couche. Par défaut : **Fichier raster local**.
    *   -   **Sélectionner un fichier**
        -   Fichiers raster et vectoriels
        -   Un fichier de votre dossier SEPAL. Un fichier raster est un fichier .tif, .tiff, .vrt ou .nc. Un fichier vectoriel est un fichier .geojson, .json, .gpkg ou .shp.
    *   -   **Selectionner un Asset**
        -   Asset GEE
        -   Une image GEE, choisie dans la liste de vos assets image ou saisie par son identifiant complet. Les tables ne sont pas listées : une variable issue d'un asset GEE est un raster.
    *   -   **Bande**
        -   Fichier raster et asset GEE
        -   Affiché uniquement lorsque le raster a deux bandes ou plus : une variable utilise une seule bande. Le champ part de la première bande. Un raster à une seule bande est utilisé tel quel.
    *   -   **Échelle (m, facultatif)**
        -   Asset GEE
        -   La taille de pixel, en mètres, utilisée lors du téléchargement de l'asset. Si le champ reste vide, l'asset est téléchargé à 30 m.
    *   -   **Année (facultatif)**
        -   Tous les types
        -   L'année d'une couche temporelle, afin que le même nom puisse être ajouté une fois par année. Laissez vide pour une couche statique.
    *   -   **Type de raster**
        -   Fichier raster et asset GEE
        -   **Continu** pour des valeurs mesurées ou **Catégoriel** pour des classes et des masques 0/1. Par défaut : **Catégoriel**.
    *   -   **Méthode de rastérisation**
        -   Fichier vectoriel
        -   La façon dont les entités deviennent des pixels lors de l'harmonisation : ``binary`` donne 1 là où une entité est présente et 0 ailleurs ; ``unique`` donne une valeur par entité. Par défaut : ``binary``.
    *   -   **Paramètres de visualisation**
        -   Tous les types
        -   Un panneau replié contenant les couleurs de la couche sur la carte (voir `Paramètres de visualisation <risk-variables-vis_>`_).

Dès qu'un raster est choisi, l'application lit ses bandes ("Lecture des bandes…"). **Ajouter** reste désactivé pendant leur lecture, et si elles ne peuvent pas être lues ("Impossible de lire les bandes : …").

Un fichier local est utilisé là où il se trouve : l'application ne le copie pas dans le projet. Un asset GEE est ajouté avec le statut "en attente" et se télécharge comme une couche prédéfinie, découpé sur l'AOI.

.. tip::

    Une variable n'a pas besoin d'être sur la grille, l'emprise ou le système de coordonnées de référence du projet. L'étape `Harmonisation <risk-harmonization_>`_ aligne toutes les couches.

.. _risk-variables-vis:

Paramètres de visualisation
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Le panneau **Paramètres de visualisation** définit la façon dont une couche est dessinée sur la carte et dans sa légende. Il ne modifie jamais les données. Ses champs dépendent du type de raster, et un aperçu de la légende termine le panneau.

.. shot: variables-vis-continuous | The Add Variable dialog for a User variable of type Local raster file with Raster type = Continuous and the Visualization parameters panel open: Colour ramp (low to high) = Viridis with its colour bar, the Invert ramp switch, Min and Max filled in after Stretch to the layer's values (2–98 %), the hint under that button, and the gradient legend preview with its three ticks. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/variables-vis-continuous.png
    :alt: Les champs de visualisation d'une couche continue

Pour une couche continue :

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Option
        -   Ce qu'elle fait
    *   -   **Dégradé de couleurs (du bas vers le haut)**
        -   Les couleurs de la valeur la plus basse à la plus haute : **Niveaux de gris** (par défaut pour vos propres couches), **Bleus**, **Verts**, **Oranges**, **Froid à chaud**, **Viridis**, **Relief**, **Chaleur** ou **Magma**. Une couche prédéfinie dont le dégradé propre n'est aucun de ceux-ci le propose aussi, en tête de liste, sous le nom **Par défaut**.
    *   -   **Inverser le dégradé**
        -   Inverse le dégradé.
    *   -   **Min** et **Max**
        -   Les valeurs aux deux extrémités du dégradé. Laissez les deux vides pour que l'application étire le dégradé sur les valeurs propres de la couche. Renseignez les deux ou aucun, avec **Min** inférieur à **Max**.
    *   -   **Étirer sur les valeurs de la couche (2–98 %)**
        -   Uniquement pour vos propres couches. Lit les 2e et 98e centiles de la couche (pour un asset GEE, sur l'AOI) et les écrit dans **Min** et **Max**.

Pour une couche catégorielle, le panneau liste les classes, une ligne par valeur :

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Option
        -   Ce qu'elle fait
    *   -   **Trouver les classes dans la couche**
        -   Uniquement pour vos propres couches. Liste les valeurs trouvées dans un échantillon de la couche (pour un asset GEE, sur l'AOI). Les classes déjà listées gardent leur couleur, leur libellé et leur visibilité. Une valeur rare peut passer inaperçue : ajoutez-la à la main. Pour un fichier vectoriel avec la méthode ``unique``, le bouton liste une classe par entité, dans l'ordre du fichier, nommée d'après la première colonne de texte du fichier.
    *   -   Carré de couleur
        -   Ouvre un sélecteur de couleur pour la classe.
    *   -   **Libellé**
        -   Le nom de la classe dans la légende.
    *   -   Icône d'œil
        -   Masque ou affiche la classe. Une classe masquée est dessinée en transparent, de même que toute valeur non listée. Au moins une classe doit rester visible.
    *   -   Icône de croix
        -   Retire la classe de la liste.
    *   -   **Ajouter une valeur**
        -   Ajoute une classe pour le nombre entier saisi (sélectionnez l'icône plus ou appuyez sur la touche Entrée).
    *   -   **Palette**
        -   Recolore toutes les classes à partir d'une palette : **Set1**, **Set2**, **Tab10** ou **Paired**.

Une couche catégorielle contient au plus 50 classes. Une nouvelle couche ajoutée par vos soins commence avec deux classes, 0 (**Absent**) et 1 (**Présent**). Pour un fichier vectoriel avec la méthode ``binary``, la classe 0 est masquée au départ, de sorte que seules les entités sont dessinées par-dessus le fond de carte. Un fichier vectoriel avec la méthode ``unique`` commence sans classe et peut être ajouté sans aucune : il est alors dessiné avec des couleurs automatiques.

Pour une couche prédéfinie, le panneau part des couleurs propres au catalogue. Dès qu'un champ s'en écarte, le titre du panneau affiche "Paramètres de visualisation (modifiés)", et **Rétablir le style par défaut** restaure le style du catalogue. La couche **Sous-juridiction (FAO GAUL)** n'a pas de champs : "Les couleurs sont attribuées au hasard, une par valeur."

.. _risk-variables-download:

Télécharger les variables
^^^^^^^^^^^^^^^^^^^^^^^^^

Une couche GEE, prédéfinie ou issue de votre propre asset, doit être téléchargée avant de pouvoir être harmonisée. Pour télécharger :

-   une seule variable, sélectionnez **Télécharger** sur sa ligne ; ou
-   toutes les variables pas encore téléchargées, sélectionnez le bouton sous le tableau, par exemple **Télécharger 2 en attente**.

Le nombre affiché sur le bouton compte les variables "en attente" dont le téléchargement n'a pas commencé. Pendant les téléchargements, le bouton est affiché avec un simple contour et un sablier. Il lance toujours les variables qui ne sont pas encore en cours de téléchargement. Lorsque toutes les variables en attente sont déjà en cours de téléchargement, il affiche **Télécharger** et ne fait rien. Le bouton disparaît une fois toutes les variables locales.

.. shot: variables-download | The Variables step of the demo project while the bulk download of its ten variables runs: the rows being downloaded with the status "running" and an hourglass in place of their Download button, their Edit and Delete icons greyed, the outlined bulk button with its hourglass, and the task notification "Downloading layer …/10: '…'" with its tile count "'…' — tile …/…". Crop to the Workflow panel plus the notification.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/variables-download.png
    :alt: Deux variables en cours de téléchargement, avec leur notification de progression

Ce que fait un téléchargement :

-   GEE construit la couche et la découpe sur l'AOI. L'application la récupère tuile par tuile et écrit un GeoTIFF par variable dans le dossier ``data_raw`` du projet, nommé d'après la clé de la variable (par exemple ``forest_tmf_2010.tif``).
-   Le fichier est en coordonnées géographiques (EPSG:4326). Sa taille de pixel est de 30 m, sauf pour les couches dont la source est plus grossière (par exemple environ 463 m pour la surface brûlée MODIS et environ 11 km pour ERA5-Land) et pour votre propre asset doté d'une **Échelle (m, facultatif)**.
-   Les rasters sont exportés un par un. Un téléchargement lancé pendant qu'un autre s'exécute attend son tour.
-   Une fois son fichier écrit, la variable devient un raster local : sa ligne affiche "raster · local" et "prêt". Le projet est enregistré.

Une notification suit le travail : "Téléchargement des couches GEE" pour un téléchargement groupé ou "Téléchargement de la couche '(nom)'" pour une seule ligne, puis pour chaque couche "Téléchargement de la couche 1/3 : '(nom)'", ses tuiles ("'(nom)' — tuile 3/12") et, lorsqu'elle attend derrière un autre téléchargement, "'(nom)' — en file d'attente, en attente de la fin d'un autre téléchargement".

Dans un téléchargement groupé, une couche qui échoue n'arrête pas les autres : les couches téléchargées avant et après elle sont conservées, et la notification se termine par "Échec du téléchargement : …" et la raison.

Si un fichier portant le nom de la variable se trouve déjà dans le projet (par exemple après le retrait de la variable sans suppression de son fichier), l'application demande d'abord, dans la boîte de dialogue **Cette couche est déjà téléchargée** ou **Certaines couches sont déjà téléchargées**. La boîte de dialogue liste chaque fichier avec sa taille et sa date :

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Bouton
        -   Ce qu'il fait
    *   -   **Retélécharger**
        -   Télécharge de nouveau et remplace les fichiers.
    *   -   **Conserver l'existant**
        -   Utilise les fichiers tels quels et ne télécharge que les autres couches.
    *   -   **Annuler**
        -   Ne lance rien.

.. _risk-variables-subj:

L'avertissement sur les sous-juridictions
"""""""""""""""""""""""""""""""""""""""""

La couche **Sous-juridiction (FAO GAUL)** attribue à chaque unité administrative un numéro, à partir de 1. Lors de son téléchargement, l'application compte les unités de l'AOI :

-   Jusqu'à 254 unités, la couche est enregistrée en raster 8 bits et rien n'est affiché.
-   À partir de 255 unités, la couche est enregistrée en raster 16 bits pour que chaque unité garde sa propre valeur, et un avertissement le signale : "(nom) : (n) unités administratives, enregistré en raster 16 bits pour que chaque unité garde sa propre valeur."
-   Au-delà de 999 unités, l'avertissement ajoute que la stratification JNR distingue au plus 999 unités : "utilisez le niveau province ou une AOI plus petite pour les modèles JNR." Pour suivre ce conseil, ajoutez de nouveau la couche avec **Niveau administratif** réglé sur **Province (niveau 1)**, ou travaillez sur une AOI plus petite.

.. _risk-variables-map:

Afficher une variable sur la carte
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Sélectionnez **Afficher sur la carte** sur une ligne pour dessiner la variable. Le bouton affiche un sablier pendant le chargement de la couche, puis devient **Retirer de la carte**. Plusieurs variables peuvent être sur la carte en même temps.

-   Une couche GEE "en attente" est dessinée par GEE, avant tout téléchargement. C'est le moyen le plus rapide de vérifier une couche et ses paramètres.
-   Un raster local est dessiné à partir de son fichier.
-   Un fichier vectoriel local est dessiné sous forme de contours, dans les couleurs de ses classes.

Une variable raster ajoute sa légende à la carte : une pastille de couleur par classe pour une couche catégorielle, ou une barre de couleurs avec sa valeur la plus basse et sa valeur la plus haute pour une couche continue, avec l'unité lorsque le catalogue la connaît (par exemple les mètres pour l'altitude). Une couche dessinée avec des couleurs aléatoires, comme les sous-juridictions, porte la mention "Catégoriel — couleurs attribuées au hasard". Une variable vectorielle n'a pas de légende.

Les couleurs sont celles des `Paramètres de visualisation <risk-variables-vis_>`_ de la variable. Une de vos propres couches qui n'en a pas est dessinée en noir et blanc (catégorielle) ou en nuances de gris étirées sur ses valeurs (continue).

L'ouverture d'un autre projet vide la carte.

.. _risk-variables-edit:

Modifier une variable
^^^^^^^^^^^^^^^^^^^^^

Sélectionnez **Modifier** sur une ligne pour ouvrir la boîte de dialogue **Modifier la variable**. C'est la boîte de dialogue **Ajouter une variable**, renseignée avec les réglages de la variable, et son bouton affiche **Enregistrer**. Une couche prédéfinie déjà téléchargée s'ouvre sur son formulaire du catalogue, avec ses paramètres.

Ce que fait **Enregistrer** dépend de ce qui a changé :

.. list-table::
    :header-rows: 1
    :widths: 35 65

    *   -   Modification
        -   Effet
    *   -   Rien
        -   La boîte de dialogue se ferme. La variable reste intacte.
    *   -   Uniquement les **Paramètres de visualisation**
        -   Les nouvelles couleurs sont enregistrées. Les fichiers et la copie harmonisée sont conservés, et une couche qui se trouve sur la carte est redessinée.
    *   -   Tout autre élément (la couche, un paramètre, l'année, le nom, le fichier, l'asset, la bande, l'échelle, le type de raster ou la méthode de rastérisation)
        -   La variable est reconstruite. Une couche GEE repasse à "en attente" et doit être téléchargée de nouveau. Sa copie harmonisée est abandonnée, la variable doit donc être harmonisée de nouveau. Sa couche est retirée de la carte.

.. attention::

    Si la variable modifiée est la source du raster de référence, celui-ci est réinitialisé, et l'application avertit : "Le raster de référence a été réinitialisé car sa couche source '(nom)' a changé — redéfinissez-le à l'étape Harmonisation."

Les détails d'une variable (ses paramètres, l'utilisation ou non des couleurs du catalogue, sa grille et le chemin de son fichier) sont affichés par le bouton **Détails** de l'étape `Harmonisation <risk-harmonization_>`_, et non dans cette étape.

.. _risk-variables-remove:

Retirer une variable
^^^^^^^^^^^^^^^^^^^^

.. shot: variables-remove | The "Remove variable?" dialog for the downloaded altitude variable: the message "Remove 'altitude' from this project? This cannot be undone.", the unticked checkbox "Also delete the file from disk (… MB)", the file path data_raw/altitude.tif under it, and the Cancel and Remove buttons. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/variables-remove.png
    :alt: La boîte de dialogue Retirer la variable avec sa case à cocher pour supprimer le fichier

Pour retirer une variable :

1.  Sélectionnez **Supprimer** sur sa ligne. La boîte de dialogue **Retirer la variable ?** s'ouvre.
2.  Facultatif : cochez "Supprimer aussi le fichier du disque (taille)" pour supprimer aussi le fichier de la variable. La boîte de dialogue liste les fichiers concernés.
3.  Sélectionnez **Retirer**.

La variable quitte la liste et la carte, et le projet est aussitôt enregistré. Cette action est irréversible.

La case n'est jamais cochée d'avance, et elle n'est proposée que si la cocher supprimerait quelque chose :

-   Pour une couche téléchargée, elle supprime le GeoTIFF du dossier ``data_raw`` du projet et les fichiers qui l'accompagnent. L'application confirme : "1 fichier(s) supprimé(s) du disque (…)." Si la case n'est pas cochée, le fichier reste, et l'application le retrouve si la même variable est ajoutée et téléchargée plus tard.
-   Un fichier situé hors du dossier du projet, comme l'un de vos propres fichiers raster ou vectoriels, n'est jamais supprimé. La boîte de dialogue le signale : "Le fichier se trouve hors du dossier de ce projet (…) et sera conservé : seuls les fichiers créés par l'application sont supprimés."
-   Un fichier qu'une autre variable du projet utilise également est conservé : "Le fichier est aussi utilisé par « (nom) » et sera conservé."
-   Une couche "en attente" n'a pas de fichier, la boîte de dialogue n'affiche donc pas de case à cocher.

Si la variable est la source du raster de référence, la boîte de dialogue ajoute "Elle est la source du raster de référence, celui-ci sera donc également effacé.", et après le retrait le raster de référence doit être redéfini à l'étape `Harmonisation <risk-harmonization_>`_.

Messages courants
^^^^^^^^^^^^^^^^^

"Sélectionnez une variable dans la liste."
    **Ajouter** a été sélectionné avec **Source** sur **Prédéfinie** et aucune couche choisie. Choisissez une couche dans **Variable**.

"L'année est requise pour cette variable."
    La couche est temporelle. Choisissez une **Année**.

"(champ) : choisissez une année dans la liste."
    Une **Année de début**, une **Année de fin** ou l'**Année** est vide, ou n'est pas proposée pour les réglages actuels. Choisissez-la de nouveau dans sa liste.

"L'année de fin doit être postérieure à l'année de début."
    Choisissez une **Année de fin** postérieure à l'**Année de début**.

"(champ) doit être un nombre entier compris entre (min) et (max)."
    Un paramètre numérique est vide, n'est pas un nombre entier ou est hors plage. Saisissez une valeur dans la plage indiquée.

"Sélectionnez au moins une option pour (champ)."
    Un paramètre à choix multiples n'a aucune option sélectionnée. Sélectionnez-en au moins une.

"Pas de données pour (année) : cette couche a besoin de données du (début) au (fin) et la source choisie couvre (première) à (dernière). Choisissez une autre année, période ou source."
    Le jeu de données ne couvre pas la période demandée. Choisissez une autre **Année**, une autre **Période**, ou une autre source dans **Paramètres avancés**.

"NASA FIRMS ne fournit pas de puissance radiative du feu. Choisissez MODIS ou VIIRS comme source, ou une autre mesure."
    Pour les feux actifs, changez la **Source** dans **Paramètres avancés**, ou la **Mesure**.

"MapBiomas (région) fournit cette couche de (première) à (dernière)."
    L'année est en dehors de la collection de cette région. Choisissez une année dans la plage, ou une autre **Région MapBiomas**.

"Seulement (n) % de l'AOI se trouve dans MapBiomas (région) (au moins 95 % requis). Choisissez la région MapBiomas qui contient l'AOI."
    Affiché lors du téléchargement d'une couche MapBiomas. Modifiez la variable et choisissez la région qui contient l'AOI. Si aucune région ne la contient, la couche ne peut pas être utilisée pour cette AOI.

"Le nom de la variable est requis."
    Saisissez un **Nom** pour votre propre variable.

"Impossible de lire les bandes : (erreur)"
    Le fichier raster ou l'asset GEE n'a pas pu être ouvert. Vérifiez que le fichier est un raster valide, ou que l'asset existe et qu'il est partagé avec votre compte GEE, puis choisissez-le de nouveau.

"Min et Max doivent être des nombres, Min inférieur à Max, ou tous deux vides."
    Dans **Paramètres de visualisation**, renseignez à la fois **Min** et **Max**, ou videz les deux.

"Trouvez les classes ou ajoutez une valeur."
    Une couche catégorielle n'a aucune classe listée. Sélectionnez **Trouver les classes dans la couche**, ou saisissez une valeur dans **Ajouter une valeur**.

"Affichez au moins une classe."
    Toutes les classes sont masquées. Sélectionnez l'icône d'œil d'au moins une classe.

"Saisissez un nombre entier qui n'est pas déjà dans la liste."
    La valeur saisie dans **Ajouter une valeur** n'est pas un nombre entier, ou figure déjà dans la liste.

"Cette couche a des valeurs non entières : passez son type de raster en continu."
    **Trouver les classes dans la couche** a trouvé des valeurs décimales. Réglez **Type de raster** sur **Continu**.

"Plus de 50 valeurs : cette couche semble continue."
    **Trouver les classes dans la couche** a trouvé plus de valeurs qu'une couche catégorielle ne peut en lister. Réglez **Type de raster** sur **Continu**, ou listez à la main les valeurs à dessiner.

"Plus de 50 entités : la couche est dessinée avec des couleurs automatiques."
    Un fichier vectoriel avec la méthode ``unique`` a plus d'entités que la liste des classes ne peut en contenir. La variable peut tout de même être ajoutée.

"Seuls 0 et 1 ont été trouvés : 0 est d'abord masqué (transparent). Cliquez sur son œil pour le dessiner."
    Ce n'est pas une erreur. Sélectionnez l'icône d'œil de la classe 0 pour la dessiner aussi.

"'(clé)' existe déjà — la création le remplacera."
    Une variable portant le même nom et la même année se trouve déjà dans le projet. Changez le nom, l'année ou un paramètre pour garder les deux, ou confirmez le remplacement.

"Échec du téléchargement : (erreur)"
    Le téléchargement d'une couche s'est arrêté. La raison suit le message. Les couches téléchargées avant l'échec sont conservées. Corrigez la cause lorsque le message en indique une (par exemple une région MapBiomas), puis sélectionnez de nouveau **Télécharger**.

"Le raster de référence a été réinitialisé car sa couche source '(nom)' a changé — redéfinissez-le à l'étape Harmonisation."
    La variable à partir de laquelle le raster de référence était construit a été modifiée ou remplacée. Redéfinissez le raster de référence à l'étape `Harmonisation <risk-harmonization_>`_.

"Le raster de référence a été réinitialisé car sa couche source '(nom)' a été retirée — redéfinissez-le à l'étape Harmonisation."
    De même, après le retrait de la variable.

"Impossible d'afficher '(clé)' sur la carte : (erreur)"
    La couche n'a pas pu être dessinée. La raison suit le message.

"Impossible de supprimer les fichiers : (erreur)"
    La variable a été retirée du projet, mais son fichier n'a pas pu être supprimé. La raison suit le message.

"Aucun projet actif — terminez d'abord l'étape Zone d'intérêt."
    Aucun projet n'est ouvert. Sélectionnez une zone à l'étape `Zone d'intérêt <risk-aoi_>`_, ou ouvrez un projet.

.. _risk-harmonization:

Harmonisation
-------------

Les variables sources viennent d'origines différentes : chacune a son propre système de coordonnées de référence (SCR), sa taille de pixel et son emprise, et certaines sont des fichiers vectoriels. Un modèle ne peut lire que des couches qui se superposent pixel par pixel. L'étape **Harmonisation** ramène chaque variable source sur une seule grille, la *grille de référence* : même SCR, même taille de pixel et même emprise. Les rasters y sont reprojetés et rééchantillonnés, et les couches vectorielles y sont rastérisées. Les résultats sont les *variables harmonisées* qu'utilisent les étapes suivantes.

Ouvrez l'étape **Harmonisation** du panneau **Flux de travail**. Elle reste verrouillée tant que le projet n'a pas de variable : "Ajoutez d'abord au moins une variable" (voir `Variables <risk-variables_>`_). L'étape indique ensuite le nombre de rasters harmonisés et dérivés du projet, par exemple "3 rasters".

L'étape se lit de haut en bas :

-   une ligne d'aide avec une icône d'information, qui ouvre **À propos de l'harmonisation** ;
-   le bouton **RÉFÉRENCE**, qui indique la grille de référence et ouvre son formulaire ;
-   la liste **Variables**, avec une ligne par variable source et son statut d'harmonisation ; et
-   le bouton **Harmoniser N en attente**, affiché tant qu'au moins une couche reste à harmoniser.

.. shot: harmonization-list | The Harmonization step of the demo project martinique after the harmonization: the REFERENCE button reading "forest_tmf · EPSG:5490 · 30 m", the Variables (10) list with forest_tmf 2001 (with its "ref" chip), 2010 and 2020, subj, altitude, slope, roads, rivers, towns (2010) and protected_area, all "ready" with their map, details and delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/harmonization-list.png
    :alt: L'étape Harmonisation avec la grille de référence définie et la plupart des variables harmonisées

.. _risk-harmonization-reference:

La grille de référence
^^^^^^^^^^^^^^^^^^^^^^

La grille de référence est définie par un raster du projet, le *raster de référence*, reprojeté dans le SCR et à la taille de pixel de votre choix. La copie reprojetée fixe les trois propriétés que partagent ensuite toutes les couches harmonisées : le SCR, la taille de pixel et l'emprise.

Tant qu'aucune référence n'est définie, le bouton **RÉFÉRENCE** est orange et affiche "Non définie — choisissez un raster et un CRS", et rien ne peut être harmonisé. Une fois la référence définie, il résume le choix, par exemple "forest_tmf · EPSG:5490 · 30 m".

Définir la référence
""""""""""""""""""""

.. shot: harmonization-reference | The "Reference & projection" dialog of the demo project: Reference raster = forest_tmf_2001, EPSG = EPSG:32620 (filled by the crosshairs icon, with its tooltip "Suggest the UTM zone of the reference raster" visible), Resolution (m) = 30, and the Cancel and Set reference buttons.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/harmonization-reference.png
    :alt: La boîte de dialogue Référence et projection avec un raster, un code EPSG et une résolution

1.  Sélectionnez le bouton **RÉFÉRENCE**. La boîte de dialogue **Référence et projection** s'ouvre.
2.  Choisissez le **Raster de référence**. Choisissez la couche dont le détail spatial compte le plus, en général la couche de couvert forestier dont la cible de déforestation est dérivée.
3.  Saisissez le code **EPSG** du SCR d'analyse, ou sélectionnez l'icône de mire du champ pour y inscrire la zone UTM (Universal Transverse Mercator) du raster.
4.  Vérifiez la **Résolution (m)**.
5.  Sélectionnez **Définir la référence**. La boîte de dialogue se ferme et le bouton affiche "Définition de la grille de référence…" pendant la reprojection du raster. Le formulaire ne peut pas être ouvert et rien ne peut être harmonisé avant la fin de la reprojection.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Option
        -   Rôle
    *   -   **Raster de référence**
        -   Le raster qui définit la grille. La liste contient toutes les variables raster du projet, nommées comme dans le projet (une couche qui porte une année se termine par celle-ci, par exemple ``forest_tmf_2010``). Les variables vectorielles n'y figurent pas. Le raster doit être sur le disque : une couche encore dans le nuage doit d'abord être téléchargée dans `Variables <risk-variables_>`_. Pas de valeur par défaut.
    *   -   **EPSG**
        -   Le SCR de la grille, sous forme de code EPSG avec ou sans son préfixe (``5490`` ou ``EPSG:5490``). Vide par défaut : le choix d'un raster ne le remplit jamais. L'icône de mire ("Suggérer la zone UTM du raster de référence") lit le raster et inscrit le code de sa zone UTM, que vous pouvez encore modifier. Utilisez un SCR projeté en mètres.
    *   -   **Résolution (m)**
        -   La taille de pixel de toutes les couches harmonisées. Ce doit être un nombre supérieur à zéro. 30 par défaut. Quand un raster est choisi, le champ prend la taille de pixel de cette couche, arrondie au mètre ; il reste modifiable.

Avec un SCR géographique (par exemple EPSG:4326), le formulaire affiche "… est un système géographique : la taille de pixel est donc lue en degrés et non en mètres. Un système projeté comme UTM est généralement préférable." Ce n'est qu'un conseil : la référence peut tout de même être définie.

Le raster de référence est reprojeté avec la méthode de rééchantillonnage de son type de raster (plus proche voisin pour une couche catégorielle, bilinéaire pour une couche continue). Dans la liste **Variables**, sa ligne porte la puce **réf**. Le raster de référence est une variable source comme les autres : sa propre ligne doit encore être harmonisée.

Modifier la référence
"""""""""""""""""""""

Pour changer le raster, le SCR ou la taille de pixel, rouvrez le formulaire depuis le bouton **RÉFÉRENCE** : il affiche le choix actuel. Sélectionnez **Définir la référence** pour appliquer le nouveau.

Une nouvelle référence déplace la grille, et les couches harmonisées sur l'ancienne ne correspondent donc plus :

-   Chaque ligne dont la couche harmonisée n'est pas sur la nouvelle grille repasse à "en attente", et **Harmoniser N en attente** la compte de nouveau. Les anciens fichiers restent sur le disque jusqu'à ce que la couche soit harmonisée à nouveau, ce qui les écrase.
-   La couche harmonisée d'une telle ligne ne peut plus être ajoutée à la carte ni retirée tant qu'elle n'est pas harmonisée à nouveau.
-   Les `couches dérivées <risk-derived_>`_ ne sont pas suivies : elles restent "prêt" sur l'ancienne grille. Créez-les à nouveau une fois leurs entrées harmonisées.
-   Les jeux de données, échantillons et modèles construits sur l'ancienne grille ne sont pas mis à jour non plus.

.. attention::

    Définissez la référence avant d'harmoniser un grand projet, et ne la modifiez qu'en cas de besoin : chaque couche doit être harmonisée à nouveau, et chaque couche dérivée créée à nouveau.

Modifier dans `Variables <risk-variables_>`_ la variable source dont dépend la référence efface cette dernière : "Le raster de référence a été réinitialisé car sa couche source '…' a changé — redéfinissez-le à l'étape Harmonisation."

.. _risk-harmonization-list:

La liste des variables
^^^^^^^^^^^^^^^^^^^^^^

La liste **Variables** comporte une ligne par variable source traitée par l'étape : chaque raster, et chaque variable vectorielle active.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Partie de la ligne
        -   Description
    *   -   **Nom**
        -   Le nom de la variable, la puce **réf** sur le raster de référence et, sous le nom, son type et son origine : "raster" ou "vector", puis **local** (le fichier est sur le disque) ou **nuage** (la couche est encore dans Google Earth Engine (GEE)).
    *   -   **Année**
        -   L'année d'une variable qui en porte une, sinon vide.
    *   -   **Statut**
        -   Le statut d'harmonisation de la ligne (voir ci-dessous).
    *   -   **Harmoniser**
        -   Harmonise cette seule variable. Affiché sur chaque ligne qui n'est pas "prêt" ; disponible sur les lignes "en attente" et "non chargée" une fois la référence définie.
    *   -   **Afficher sur la carte** / **Retirer de la carte**
        -   Ajoute la couche harmonisée à la carte, ou l'en retire. La couche est nommée avec le préfixe ``[H]`` dans la liste des couches de la carte, et sa légende est ajoutée avec elle. Disponible sur les lignes "prêt" ; sur une autre ligne, seule une couche déjà sur la carte peut en être retirée.
    *   -   **Détails**
        -   Ouvre les détails de la ligne (voir `La boîte de dialogue Détails <risk-harmonization-details_>`_). Toujours disponible.
    *   -   **Supprimer**
        -   Retire la couche harmonisée (voir `Retirer une couche harmonisée <risk-harmonization-remove_>`_). Disponible sur les lignes "prêt".

Les valeurs du statut :

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Statut
        -   Signification
    *   -   "prêt"
        -   La variable est harmonisée sur la grille de référence actuelle.
    *   -   "en attente"
        -   La variable doit être harmonisée : elle ne l'a jamais été, aucune référence n'est définie, la référence a changé, la variable a été modifiée dans `Variables <risk-variables_>`_, son type de raster ou sa méthode de rastérisation ne correspond plus à la couche harmonisée, ou la couche est catégorielle et a été harmonisée par une version de l'application qui n'enregistrait pas ses catégories.
    *   -   "non chargée"
        -   La variable est encore dans le nuage. L'harmoniser la télécharge d'abord.
    *   -   "en cours"
        -   Une exécution traite la variable.
    *   -   "contrôle…"
        -   L'application lit les fichiers pour trancher. Cela n'arrive que dans les projets harmonisés avec une version antérieure de l'application ; "Vérification des couches à harmoniser…" s'affiche alors sous la liste.

Comment les variables sont harmonisées
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/harmonization.gif
    :alt: Une grille de référence tombe sur un raster catégoriel, un raster continu et des lignes vectorielles ; les cellules catégorielles copient la classe la plus proche, les cellules continues mélangent les valeurs et les cellules que croisent les lignes prennent une seule valeur ; les trois résultats s'empilent, alignés cellule par cellule

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Variable
        -   Traitement
    *   -   Raster catégoriel
        -   Reprojeté sur la grille de référence avec un rééchantillonnage au plus proche voisin, afin de n'inventer aucune nouvelle valeur de classe. Les valeurs distinctes du résultat sont ensuite lues et enregistrées comme catégories de la couche, dont l'entraînement des modèles a besoin.
    *   -   Raster continu
        -   Reprojeté sur la grille de référence avec un rééchantillonnage bilinéaire.
    *   -   Vecteur, **Méthode de rastérisation** binary
        -   Reprojeté dans le SCR de référence et inscrit sur la grille : 1 là où une entité est présente, 0 ailleurs. Le résultat est enregistré comme couche continue.
    *   -   Vecteur, **Méthode de rastérisation** unique
        -   Reprojeté dans le SCR de référence et inscrit sur la grille avec une valeur par entité, numérotée à partir de 1 dans l'ordre du fichier, et 0 ailleurs. Le résultat est une couche catégorielle. Le fichier peut contenir au plus 255 entités.

Le type de raster et la méthode de rastérisation sont des propriétés de la variable source, définies dans `Variables <risk-variables_>`_. Un raster conserve son propre type de données. Une variable vectorielle inactive n'est pas harmonisée et n'a pas de ligne.

Harmoniser les variables
^^^^^^^^^^^^^^^^^^^^^^^^

Pour harmoniser tout ce qui doit l'être :

1.  Définissez la référence (voir `La grille de référence <risk-harmonization-reference_>`_).
2.  Sélectionnez **Harmoniser N en attente** sous la liste. Le nombre compte les lignes "en attente", "non chargée" ou "contrôle…".
3.  Attendez la fin de l'exécution. Le bouton et les lignes concernées affichent un sablier, et la tâche "Harmonisation des variables" rend compte de la progression (voir `La fenêtre de l'application <risk-window_>`_). Vous pouvez continuer à utiliser les autres étapes.

L'exécution télécharge d'abord chaque variable encore dans le nuage, puis vérifie chaque couche sur le disque et ne traite que celles qui en ont besoin : d'abord les rasters, puis les vecteurs. Une couche déjà sur la grille de référence est ignorée. Un fichier source plus récent que sa couche harmonisée (par exemple, téléchargé à nouveau) est harmonisé à nouveau, même si sa ligne indiquait "prêt". Chaque couche est enregistrée dans le projet dès qu'elle est terminée : une exécution qui échoue conserve donc les couches terminées avant l'échec.

Pour harmoniser une seule variable, sélectionnez l'icône **Harmoniser** de sa ligne. Seule cette variable est téléchargée, si nécessaire, puis harmonisée ; sa tâche porte son nom, par exemple "Harmonisation de forest_tmf_2010".

Une seule exécution travaille à la fois : pendant ce temps, les autres icônes **Harmoniser** sont indisponibles. Quand toutes les lignes sont "prêt", le bouton **Harmoniser N en attente** disparaît.

Pour harmoniser à nouveau une couche "prêt", retirez sa couche harmonisée (voir `Retirer une couche harmonisée <risk-harmonization-remove_>`_) : sa ligne repasse à "en attente".

.. note::

    Relancez l'harmonisation chaque fois que vous ajoutez ou modifiez une variable source. Seules les couches nouvelles ou modifiées sont traitées.

.. _risk-harmonization-details:

La boîte de dialogue Détails
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Sélectionnez l'icône **Détails** d'une ligne pour ouvrir une boîte de dialogue en lecture seule, intitulée d'après le nom et l'année de la couche. Fermez-la avec **Fermer**.

.. shot: harmonization-details | The details dialog of the harmonized forest_tmf 2010 row of the demo project, titled "Layer details — forest_tmf (2010)", with Source layer, the catalogue parameters, Visualization parameters, Target CRS = EPSG:5490, Resolution = 30.0, Resampling method = nearest, Matches the current reference grid = Yes, Processing steps = reprojected_matched and File path.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/harmonization-details.png
    :alt: La boîte de dialogue des détails d'une couche harmonisée

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Champ
        -   Contenu
    *   -   **Couche source**
        -   La variable source dont la couche est issue.
    *   -   Paramètres
        -   Pour une variable prédéfinie, un champ par paramètre avec lequel elle a été ajoutée.
    *   -   **Paramètres de visualisation**
        -   Pour une variable prédéfinie : **Par défaut du catalogue** ou **Personnalisé**.
    *   -   **SCR cible** et **Résolution**
        -   Le SCR et la taille de pixel de la couche harmonisée.
    *   -   **Méthode de rééchantillonnage**
        -   La méthode avec laquelle la couche a été rééchantillonnée. Avant l'harmonisation de la couche, la méthode qui sera utilisée, par exemple "Plus proche voisin (par défaut pour catégoriel)". Vide ("—") pour un vecteur, qui est rastérisé et non rééchantillonné.
    *   -   **Correspond à la grille de référence actuelle**
        -   **Oui** quand la couche est sur la grille actuelle, **Non** quand la référence a changé depuis, ou la raison pour laquelle la couche est obsolète : "Obsolète : le type de raster a changé depuis son harmonisation" ou "Obsolète : ses catégories manquent (harmonisée par une version antérieure)".
    *   -   **Étapes de traitement**
        -   "Reprojection sur la grille de référence" pour un raster, "Rastérisation" pour un vecteur.
    *   -   **Chemin du fichier**
        -   Le fichier harmonisé sur le disque.

Un champ qui n'a rien à afficher indique "—", ce qui est le cas de la plupart d'entre eux avant l'harmonisation de la variable.

.. _risk-harmonization-remove:

Retirer une couche harmonisée
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Sélectionnez l'icône **Supprimer** d'une ligne "prêt". La boîte de dialogue **Retirer la variable harmonisée ?** s'ouvre.
2.  Pour supprimer aussi le raster, sélectionnez la case à cocher **Supprimer aussi le fichier du disque (…)**, qui en indique la taille (**Supprimer aussi les N fichiers du disque (…)** quand la couche a plusieurs fichiers). Les fichiers concernés sont listés sous le message. Sans cette case, le fichier reste sur le disque et est écrasé à la prochaine harmonisation de la variable.
3.  Sélectionnez **Retirer**, ou **Annuler** pour conserver la couche.

La couche quitte le projet, la carte et la légende, et sa ligne repasse à "en attente". La variable source n'est pas touchée. Tout jeu de données, échantillon ou modèle qui utilise la couche doit être reconstruit.

Quand le fichier ne peut pas être supprimé, la boîte de dialogue n'a pas de case à cocher et en donne la raison : "Le fichier est aussi utilisé par « … » et sera conservé." (une autre variable ou la référence pointe vers le même fichier) ou "Le fichier se trouve hors du dossier de ce projet (…) et sera conservé : seuls les fichiers créés par l'application sont supprimés."

Ce qui est écrit sur le disque
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Tous les fichiers sont des GeoTIFF dans le dossier du projet (voir `Projet <risk-project_>`_) :

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Couche
        -   Fichier
    *   -   Raster de référence
        -   ``data/<name>_reprojected_<year>.tif``
    *   -   Raster harmonisé
        -   ``data/<name>_reprojected_matched_<year>.tif``
    *   -   Vecteur rastérisé
        -   ``data_raw/<name>_<year>.tif``

Une couche sans année n'a pas de partie ``_<year>``. Le fichier du projet enregistre chaque couche harmonisée avec sa grille, et il est sauvegardé après chaque couche.

Messages courants
^^^^^^^^^^^^^^^^^

"Ajoutez d'abord des variables à l'étape Variables."
    Le projet n'a aucune variable source. Ajoutez-en au moins une dans `Variables <risk-variables_>`_.

"Choisissez un raster de référence."
    Le formulaire a été soumis, ou l'icône de mire sélectionnée, sans **Raster de référence**. Choisissez-en un.

"Saisissez un code EPSG pour la grille d'analyse."
    Le champ **EPSG** est vide. Saisissez un code, ou sélectionnez l'icône de mire pour obtenir la zone UTM.

"… n'est pas un système de coordonnées que nous pouvons résoudre. Saisissez un code EPSG tel que 32618."
    Le champ **EPSG** ne contient pas un code connu. Corrigez-le.

"La taille de pixel doit être un nombre supérieur à zéro."
    Corrigez le champ **Résolution (m)**.

"Téléchargez la couche à l'étape Variables avant de calculer automatiquement l'UTM."
    Le raster choisi n'a pas encore de fichier à lire. Téléchargez-le dans `Variables <risk-variables_>`_, puis sélectionnez de nouveau l'icône de mire.

"Échec de l'UTM automatique : …"
    Le raster n'a pas pu être lu pour trouver sa zone UTM. Le message se termine par la cause. Vous pouvez toujours saisir le code EPSG à la main.

"Une grille de référence est déjà en cours de définition — attendez la fin, puis réessayez."
    Le formulaire a été soumis alors qu'une référence précédente était encore en cours de reprojection. Attendez que le bouton **RÉFÉRENCE** affiche la nouvelle grille, puis rouvrez le formulaire.

"Impossible de définir le raster de référence : …"
    Le raster n'a pas pu être reprojeté ; le message se termine par la cause. La référence précédente, s'il y en a une, est conservée. Vérifiez que le raster est téléchargé (sa ligne indique **local**) et que son fichier existe toujours.

"Échec de l'harmonisation : …"
    L'exécution s'est arrêtée sur une couche ; le message se termine par la cause. Les couches terminées avant elle restent "prêt". Deux causes viennent de l'application elle-même :

    -   "Cannot rasterize with mode='unique': … features found, but unique mode only supports up to 255 unique values." Modifiez la variable vectorielle dans `Variables <risk-variables_>`_ et réglez sa **Méthode de rastérisation** sur binary, ou réduisez le fichier à 255 entités au plus.
    -   "Reprojection of '…' produced an all-nodata raster (…) from a valid input (…). The output was not registered; re-run the processing step." La couche harmonisée est sortie vide et n'a pas été ajoutée au projet. Harmonisez la variable à nouveau.

"Certaines couches catégorielles ont été harmonisées avant que l'application n'enregistre leurs catégories, désormais nécessaires à l'entraînement des modèles : …. Harmonisez-les à nouveau."
    Affiché sous la liste dans un projet créé avec une version antérieure. Les couches citées sont "en attente" : sélectionnez **Harmoniser N en attente**.

"Le raster de référence a été réinitialisé car sa couche source '…' a changé — redéfinissez-le à l'étape Harmonisation."
    La variable source dont dépend la référence a été modifiée dans `Variables <risk-variables_>`_. Définissez de nouveau la référence, puis harmonisez.

"Impossible de supprimer les fichiers : …"
    La couche a été retirée du projet, mais son fichier n'a pas pu être supprimé. Le message se termine par la cause.

"Impossible d'afficher '…' sur la carte : …"
    La couche n'a pas pu être ajoutée à la carte ; le message se termine par la cause. Vérifiez que son fichier existe toujours, ou harmonisez la variable à nouveau.

.. _risk-derived:

Couches dérivées
----------------

Certaines des couches dont un modèle de risque a besoin ne sont pas des données sources : elles sont calculées à partir d'autres couches. L'étape **Couches dérivées** les construit à partir des variables harmonisées. Elle propose quatre opérations : deux *détections de changements*, qui comparent une couche à deux années (par exemple, la forêt perdue entre 2001 et 2010, la cible habituelle d'un modèle de déforestation), et deux *transformations de distance*, qui mesurent la distance à un élément (par exemple, la distance à la lisière forestière ou à la route la plus proche). Les couches dérivées sont sur la grille de référence et peuvent être utilisées dans un `jeu de données <risk-dataset_>`_ comme n'importe quelle variable harmonisée.

Ouvrez l'étape **Couches dérivées** du panneau **Flux de travail**. Elle reste verrouillée tant qu'aucune variable n'est harmonisée : "Harmonisez d'abord les variables" (voir `Harmonisation <risk-harmonization_>`_). L'étape indique ensuite le nombre de ses couches, par exemple "2 sorties".

L'étape contient une ligne d'aide avec une icône d'information, qui ouvre **À propos des opérations de couches dérivées**, le bouton **Nouvelle couche dérivée** et la liste **Variables dérivées**.

.. shot: derived-list | The Derived layers step of the demo project: the New derived layer button and the Derived variables (7) list with loss_forest_tmf_2001_2010 and loss_forest_tmf_2010_2020 (no year), forest_tmf_edge (2001), forest_tmf_edge (2010), roads_dist, rivers_dist and towns_dist (2010), all "ready" with their map, details and delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/derived-list.png
    :alt: L'étape Couches dérivées avec quatre couches prêtes et une en cours

.. _risk-derived-operations:

Les quatre opérations
^^^^^^^^^^^^^^^^^^^^^

.. list-table::
    :header-rows: 1
    :widths: 28 36 36

    *   -   Opération
        -   Objectif
        -   Entrées
    *   -   **Perte — détection de changements**
        -   Marque les endroits où ce qui était présent à l'année de début a disparu à l'année de fin, par exemple la déforestation entre deux années de couvert forestier.
        -   Deux couches portant une année : le début et la fin.
    *   -   **Gain — détection de changements**
        -   Marque les endroits où ce qui était absent à l'année de début est présent à l'année de fin, par exemple la repousse.
        -   Deux couches portant une année : le début et la fin.
    *   -   **Lisière — distance au bord du masque**
        -   Pour chaque pixel à l'intérieur d'un masque, la distance au bord du masque. Sur un masque de forêt, c'est la distance à la lisière forestière.
        -   Une couche harmonisée ou dérivée.
    *   -   **Distance — distance au masque**
        -   Pour chaque pixel à l'extérieur d'un masque, la distance au pixel du masque le plus proche. Sur des routes, des cours d'eau ou des villes, c'est la distance à la route, au cours d'eau ou à la ville la plus proche.
        -   Une couche harmonisée ou dérivée.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/derived.gif
    :alt: Un rectangle de forêt en 2001 perd un coin et gagne une bande en 2010 ; la couche de perte a des données à l'intérieur de la forêt de 2001 et marque le coin perdu, la couche de gain a des données à l'extérieur et marque la bande qui a repoussé ; la transformation de lisière mesure vers l'intérieur depuis la lisière, celle de distance vers l'extérieur depuis les routes et les villes

Les quatre attendent des *masques de présence* : des couches où 1 signifie présent et 0 absent. L'application ne vérifie pas les valeurs des entrées : il vous revient de choisir des couches adaptées.

Détection de changements : perte et gain
""""""""""""""""""""""""""""""""""""""""

Les deux entrées doivent être des masques de présence du même phénomène à deux années différentes, issus de la même source ou de deux sources. La sortie est une couche catégorielle à trois valeurs :

.. list-table::
    :header-rows: 1
    :widths: 16 42 42

    *   -   Valeur
        -   Perte
        -   Gain
    *   -   1 (événement)
        -   Présent au début, absent à la fin.
        -   Absent au début, présent à la fin.
    *   -   0 (stable)
        -   Présent aux deux années.
        -   Absent aux deux années.
    *   -   255 (sans données)
        -   Tout le reste : absent au début, ou sans données dans l'une des deux couches.
        -   Tout le reste : présent au début, ou sans données dans l'une des deux couches.

La sortie est nommée d'après l'opération, l'entrée et les deux années : ``loss_forest_tmf_2001_2010``. Avec des entrées de noms différents, les deux sont conservés : ``loss_<start>_<start year>_<end>_<end year>``. Une couche de changement ne porte pas d'année propre.

Transformations de distance : lisière et distance
"""""""""""""""""""""""""""""""""""""""""""""""""

L'entrée est un seul masque de présence. La sortie est une couche continue de distances en nombres entiers, mesurées dans les unités du SCR de référence (des mètres avec un SCR projeté) :

-   **Lisière — distance au bord du masque** donne, à l'intérieur du masque (valeur 1), la distance au pixel de valeur 0 le plus proche. Les pixels de valeur 0 reçoivent 0.
-   **Distance — distance au masque** donne, à l'extérieur du masque, la distance au pixel de valeur 1 le plus proche. Les pixels de valeur 1 reçoivent 0.

La sortie est nommée d'après son entrée et l'opération, ``forest_tmf_edge`` ou ``roads_dist``, et conserve l'année de son entrée : la liste affiche "forest_tmf_edge (2001)".

.. _risk-derived-create:

Créer une couche dérivée
^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: derived-dialog-loss | The "New derived layer" dialog of the demo project with Operation = Loss — change detection and its hint, Start layer = forest_tmf_2001, End layer = forest_tmf_2010, the italic help text under them, the line "Will be created as 'loss_forest_tmf_2001_2010'." and the Cancel and Add buttons.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/derived-dialog-loss.png
    :alt: La boîte de dialogue Nouvelle couche dérivée réglée pour une perte de forêt entre 2001 et 2010

1.  Sélectionnez **Nouvelle couche dérivée**. La boîte de dialogue du même nom s'ouvre.
2.  Choisissez l'**Opération**. Les champs situés en dessous changent selon l'opération.
3.  Choisissez la ou les couches d'entrée.
4.  Vérifiez le nom sur la dernière ligne : "Sera créée sous '…'." Le nom est construit à partir des entrées et ne peut pas être modifié.
5.  Sélectionnez **Ajouter**. La boîte de dialogue se ferme et la couche apparaît aussitôt dans la liste avec le statut "en cours".

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Option
        -   Rôle
    *   -   **Opération**
        -   L'une des `quatre opérations <risk-derived-operations_>`_. **Perte — détection de changements** par défaut. Une indication sous le champ résume l'opération choisie.
    *   -   **Couche de début**
        -   Perte et gain uniquement. Le masque à l'année la plus ancienne. La liste contient les couches raster harmonisées et dérivées qui portent une année, par ordre alphabétique, nommées avec leur année (par exemple ``forest_tmf_2001``). Pas de valeur par défaut.
    *   -   **Couche de fin**
        -   Perte et gain uniquement. Le masque à l'année la plus récente, pris dans la même liste. Ce doit être une autre couche, et son année doit être postérieure à celle de la couche de début. Pas de valeur par défaut.
    *   -   **Variable harmonisée**
        -   Lisière et distance uniquement. Le masque à partir duquel mesurer. La liste contient toutes les couches harmonisées et dérivées du projet. Pas de valeur par défaut.

.. shot: derived-dialog-dist | The "New derived layer" dialog with Operation = Distance — distance to mask and its hint, Harmonized variable = roads with its hint "Input — a binary (0/1) mask, e.g. forest cover or roads.", and the line "Will be created as 'roads_dist'."

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/derived-dialog-dist.png
    :alt: La boîte de dialogue Nouvelle couche dérivée réglée pour une distance aux routes

Tant que les entrées sont incomplètes ou non valides, la dernière ligne affiche "Sélectionnez des entrées valides pour voir le nom de sortie.", et **Ajouter** affiche le même message en rouge au lieu de créer la couche. Pour une perte ou un gain, c'est le cas quand les deux couches sont identiques ou quand l'année de début n'est pas antérieure à l'année de fin.

La boîte de dialogue se ferme avec **Annuler** ou la touche Échap ; une sélection en dehors d'elle ne la ferme pas. Chaque ouverture repart d'un formulaire vide.

Plusieurs couches dérivées peuvent être calculées en même temps : rouvrez la boîte de dialogue pendant que d'autres sont en cours. Seule la même couche ne peut pas être lancée deux fois ("'…' est déjà en cours de création.").

Créer une couche à nouveau
""""""""""""""""""""""""""

Une couche dérivée n'est pas recalculée quand ses entrées changent. Après une nouvelle harmonisation d'une entrée, ou après un changement de la grille de référence, la couche garde le statut "prêt" avec son ancien contenu. Pour la mettre à jour, créez-la à nouveau avec la même opération et les mêmes entrées : le nom est identique, la nouvelle couche remplace donc l'ancienne.

-   Pour une perte ou un gain qui existe déjà, l'application demande d'abord confirmation, car la couche est souvent la cible d'un modèle : **Remplacer l'existant ?**, "'…' existe déjà et sera remplacé. Continuer ?". Sélectionnez **Remplacer** pour la recalculer, ou **Annuler**.
-   Une couche de lisière ou de distance est remplacée sans question.

Les deux entrées d'une perte ou d'un gain doivent être sur la même grille : quand l'une d'elles est encore sur une grille de référence antérieure, l'exécution échoue et le signale (voir `Messages courants <risk-derived-messages_>`_).

.. _risk-derived-list:

La liste des couches dérivées
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

La liste **Variables dérivées** affiche les couches dérivées du projet, puis les couches en cours de calcul dans cette session. Quand elle est vide, elle indique "Aucune variable dérivée pour l'instant."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Partie de la ligne
        -   Description
    *   -   **Nom**
        -   Le nom de la couche, avec son année entre parenthèses quand elle en a une, et en dessous la variable source dont elle provient (pour une perte ou un gain, qui n'a pas d'année, la première couche de la variable de début : ``forest_tmf_2001`` pour ``loss_forest_tmf_2001_2010`` comme pour ``loss_forest_tmf_2010_2020``), ou **inconnue** quand aucune variable source ne correspond.
    *   -   **Année**
        -   L'année héritée de l'entrée d'une couche de lisière ou de distance. Vide pour une perte ou un gain.
    *   -   **Statut**
        -   "en cours" pendant le calcul de la couche, "prêt" une fois qu'elle fait partie du projet, "échec" quand l'exécution s'est arrêtée sur une erreur.
    *   -   **Afficher sur la carte** / **Retirer de la carte**
        -   Ajoute la couche à la carte avec sa légende, ou l'en retire. La couche est nommée avec le préfixe ``[D]`` dans la liste des couches de la carte. L'icône est un sablier pendant le chargement de la couche.
    *   -   **Détails**
        -   Ouvre les détails de la couche (voir ci-dessous).
    *   -   **Supprimer**
        -   Retire la couche (voir `Supprimer une couche dérivée <risk-derived-delete_>`_).
    *   -   **Ignorer**
        -   Sur une ligne "échec" uniquement : efface la ligne.

Une ligne "en cours" n'a pas d'actions : une exécution ne peut pas être annulée. Une ligne "échec" affiche l'erreur en rouge en dessous, coupée à deux lignes ; sélectionnez **détails** pour la lire en entier. Les lignes en cours et en échec appartiennent à la session : elles disparaissent au rechargement de l'application, alors que les couches "prêt" sont enregistrées dans le projet.

Chaque exécution a aussi sa propre tâche, "Génération de la couche de changement loss", "Génération de la couche de changement gain" ou "Application de edge à '…'" (voir `La fenêtre de l'application <risk-window_>`_).

Les détails d'une couche dérivée
""""""""""""""""""""""""""""""""

Sélectionnez l'icône **Détails** d'une ligne "prêt". La boîte de dialogue en lecture seule est intitulée d'après le nom de la couche ; fermez-la avec **Fermer**.

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Champ
        -   Contenu
    *   -   **Opération**
        -   L'opération dont la couche est issue.
    *   -   **Couches d'entrée**
        -   Les deux couches d'une perte ou d'un gain, chacune avec son année, ou la variable source d'une couche de lisière ou de distance.
    *   -   **Années**
        -   Les deux années d'une perte ou d'un gain, ou l'année d'une couche de lisière ou de distance.
    *   -   **Étapes de traitement**
        -   Les étapes par lesquelles le fichier est passé, par exemple "Reprojection sur la grille de référence, Lisière — distance au bord du masque". Vide ("—") pour une perte ou un gain.
    *   -   **Chemin du fichier**
        -   Le fichier de la couche sur le disque.

.. _risk-derived-delete:

Supprimer une couche dérivée
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Sélectionnez l'icône **Supprimer** de la ligne. La boîte de dialogue **Retirer la couche dérivée ?** s'ouvre.
2.  Pour supprimer aussi le raster, sélectionnez la case à cocher **Supprimer aussi le fichier du disque (…)**. Sans cette case, le fichier reste sur le disque et est écrasé quand la couche est créée à nouveau.
3.  Sélectionnez **Retirer**, ou **Annuler** pour conserver la couche.

La couche quitte le projet, la carte et la légende. Tout jeu de données, échantillon ou modèle qui l'utilise doit être reconstruit. Comme dans `Harmonisation <risk-harmonization-remove_>`_, la boîte de dialogue n'a pas de case à cocher et en donne la raison quand le fichier est partagé avec une autre couche ou se trouve hors du dossier du projet.

Ce qui est écrit sur le disque
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Chaque couche dérivée est un GeoTIFF dans le dossier ``data`` du projet (voir `Projet <risk-project_>`_) :

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Couche
        -   Fichier
    *   -   Perte ou gain
        -   ``<layer name>.tif``, par exemple ``loss_forest_tmf_2001_2010.tif``
    *   -   Lisière ou distance
        -   Le nom de l'entrée, ses étapes de traitement, l'opération et l'année : ``forest_tmf_reprojected_matched_edge_2001.tif``, ou ``<name>_rasterized_dist.tif`` pour une entrée vectorielle sans année

Le fichier du projet est sauvegardé chaque fois qu'une couche est prête.

.. _risk-derived-messages:

Messages courants
^^^^^^^^^^^^^^^^^

"Exécutez d'abord l'étape Harmonisation."
    Le projet n'a aucune variable harmonisée. Harmonisez-en au moins une dans `Harmonisation <risk-harmonization_>`_.

"Sélectionnez des entrées valides pour voir le nom de sortie."
    Le formulaire est incomplet, ou les deux couches d'une perte ou d'un gain ne conviennent pas. Choisissez deux couches différentes, la couche de début ayant l'année la plus ancienne.

"'…' est déjà en cours de création."
    La même couche est encore en cours. Attendez que sa ligne indique "prêt" avant de la créer à nouveau.

"Échec de la détection de changements : …"
    L'exécution de la perte ou du gain s'est arrêtée ; le message se termine par la cause et reste sous la ligne "échec". Quand il indique "'…' and '…' are not on the same grid — re-run Process so both layers are aligned to the base raster.", l'une des deux entrées est sur une grille de référence antérieure : harmonisez les deux dans `Harmonisation <risk-harmonization_>`_, puis créez la couche à nouveau.

"Échec de la création de la couche dérivée : …"
    L'exécution de la lisière ou de la distance s'est arrêtée ; le message se termine par la cause et reste sous la ligne "échec". Sélectionnez **Ignorer** pour effacer la ligne, puis créez la couche à nouveau.

"Impossible de supprimer les fichiers : …"
    La couche a été retirée du projet, mais son fichier n'a pas pu être supprimé. Le message se termine par la cause.

"Impossible d'afficher '…' sur la carte : …"
    La couche n'a pas pu être ajoutée à la carte ; le message se termine par la cause. Vérifiez que son fichier existe toujours, ou créez la couche à nouveau.

.. _risk-dataset:

Jeu de données
--------------

Un *jeu de données* est une sélection nommée de couches sur laquelle un modèle s'entraîne et prédit. Il contient :

-   une *cible*, la couche que le modèle apprend à prédire ; et
-   une ou plusieurs *variables explicatives*, les couches qui expliquent la cible (par exemple l'altitude, la pente, ou la distance aux routes, aux cours d'eau, aux villes ou à la lisière forestière).

Un jeu de données ne stocke aucune donnée en propre. Il ne fait que nommer des couches du projet, chacune avec son année quand la couche existe pour plusieurs années. Les valeurs sont lues dans ces couches plus tard, quand un modèle est entraîné (voir `Entraîner <risk-train_>`_) ou qu'une carte de risque est prédite (voir `Inférence <risk-inference_>`_).

Ouvrez l'étape **Jeu de données** du flux de travail. Elle se déverrouille dès que le projet a une couche harmonisée ; d'ici là, elle est grisée avec le motif "Harmonisez d'abord les variables" (voir `Harmonisation <risk-harmonization_>`_). La ligne en haut de l'étape indique "Regroupez les couches dont le modèle apprend : une cible (ce qu'il faut prédire) et les variables explicatives (les prédicteurs)." Le bouton d'information situé à côté ouvre l'aide **À propos des cibles et des variables explicatives**.

.. shot: dataset-list | The Dataset step of the demo project martinique with two datasets in the Datasets list: calibration (subtitle "loss_forest_tmf_2001_2010 · 9 features", Feats 9, Year 2001, green "ready") and validation (subtitle "loss_forest_tmf_2010_2020 · 9 features", Year 2010), each with its Details, Edit, Duplicate and Delete icons; the New dataset button above the list. Crop to the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/dataset-list.png
    :alt: L'étape Jeu de données avec deux jeux de données dans la liste

La cible
^^^^^^^^

La cible est une couche binaire dans laquelle 1 marque l'événement et 0 l'absence d'événement. L'événement peut être tout changement cartographié de cette façon : déforestation, dégradation forestière, exploitation forestière sélective ou surface brûlée, issu du `catalogue <risk-variables-catalogue_>`_ ou de vos propres données (voir `Événements autres que la déforestation <risk-background-events_>`_). Pour un projet sur le risque de déforestation, l'événement est la déforestation : utilisez une couche de perte de forêt créée dans `Couches dérivées <risk-derived_>`_ à partir de deux années de couvert forestier, dans laquelle 1 est un pixel qui a perdu sa forêt entre les deux années et 0 un pixel qui l'a conservée.

.. important::

    L'application lit 1 comme l'événement : dans les modèles et dans les points d'échantillonnage dessinés sur la carte. Une couche codée à l'inverse (1 = forêt qui subsiste) donne une carte du contraire du risque.

Périodes et années
^^^^^^^^^^^^^^^^^^

L'application n'a pas de réglage distinct pour une période de calibration ou de validation. Une période s'exprime par les couches et les années que nomme un jeu de données :

-   Une couche qui existe pour deux années ou plus est *temporelle*. Elle est listée une fois par année, par exemple "forest_tmf (2010)", et choisir une entrée revient à choisir la couche de cette année.
-   Une couche sans année, ou avec une seule année, est *statique* et n'est listée que par son nom (par exemple "altitude").
-   Chaque couche temporelle d'un jeu de données a sa propre année : la cible et les variables explicatives n'ont pas à partager la même.

Pour entraîner sur une période et vérifier le résultat sur une autre, créez un jeu de données par période, comme le suggère l'aide de l'étape : par exemple, un jeu de données dont la cible est la perte de forêt de la première période, avec les variables explicatives telles qu'elles étaient au début de cette période, et un second jeu de données construit de la même façon pour la seconde période. Entraînez ensuite un modèle sur le premier jeu de données, puis prédisez et évaluez sur le second (voir `Inférence <risk-inference_>`_ et `Évaluation <risk-evaluation_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/dataset.gif
    :alt: Une étagère des couches du projet par année ; un premier jeu de données désigne la perte de forêt de 2001–2010 comme cible et la forêt de 2001, la lisière de 2001, l'altitude et la distance aux routes comme variables explicatives ; un second jeu désigne la perte de 2010–2020 et les couches de 2010 ; un modèle entraîné sur le premier et appliqué au second donne la carte de risque de 2010

.. tip::

    Nommez chaque jeu de données d'après sa période, par exemple ``calibration`` et ``validation``. C'est le nom du jeu de données que listent les étapes **Entraîner** et **Inférence**.

La liste des jeux de données
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

La liste **Jeux de données** comporte une ligne par jeu de données. Son en-tête affiche le nombre de jeux de données, et la flèche située à côté replie ou déplie la liste. Une liste vide indique "Aucun jeu de données enregistré."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Colonne
        -   Description
    *   -   **Nom**
        -   Le nom du jeu de données. La ligne en dessous donne la cible et le nombre de variables explicatives, par exemple "forest_loss · 6 variables".
    *   -   **Vars**
        -   Le nombre de variables explicatives.
    *   -   **Année**
        -   L'année du jeu de données : l'année de la cible quand la cible est temporelle ; sinon l'année des variables explicatives temporelles quand elles utilisent toutes la même. La cellule est vide quand aucune couche temporelle n'est utilisée, ou quand la cible est statique et que les variables explicatives utilisent des années différentes.
    *   -   **Statut**
        -   Toujours "prêt" : un jeu de données est utilisable dès qu'il est enregistré.
    *   -   **Actions**
        -   De gauche à droite : **Détails**, **Modifier**, **Dupliquer** et **Supprimer**. Survolez une icône pour voir son nom.

.. _risk-dataset-create:

Créer un jeu de données
^^^^^^^^^^^^^^^^^^^^^^^

.. shot: dataset-form | The "New dataset" dialog of the demo project: Target variable = loss_forest_tmf_2001_2010 with its hint, Feature variables showing the nine chips of the calibration dataset (forest_tmf (2001), forest_tmf_edge (2001), subj, altitude, slope, roads_dist, rivers_dist, towns_dist, protected_area) with the menu open so that a temporal layer shows one entry per year and the other years of an already chosen layer are greyed out, Dataset name = calibration with the line "Will be saved as 'calibration'.", and the Cancel and Add buttons. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/dataset-form.png
    :alt: La boîte de dialogue Nouveau jeu de données avec une cible, neuf variables explicatives et un nom

1.  Sélectionnez **Nouveau jeu de données**. La boîte de dialogue **Nouveau jeu de données** s'ouvre.
2.  Choisissez la **Variable cible**.
3.  Choisissez une ou plusieurs **Variables explicatives**. Chaque choix devient une puce ; sélectionnez la croix d'une puce pour la retirer.
4.  Vérifiez le **Nom du jeu de données**, ou saisissez le vôtre.
5.  Sélectionnez **Ajouter**. Le jeu de données est aussitôt enregistré dans le projet et apparaît dans la liste.

Sélectionnez **Annuler** ou appuyez sur la touche Échap pour fermer la boîte de dialogue sans rien créer. Une sélection en dehors de la boîte de dialogue ne la ferme pas.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Champ
        -   Rôle
        -   Valeur par défaut et limites
    *   -   **Variable cible**
        -   La couche que le modèle prédit : "Ce que le modèle prédit — un masque binaire où 1 = événement (p. ex. déforestation)." Le menu liste toutes les couches harmonisées et dérivées du projet, une couche temporelle une fois par année, de la plus récente à la plus ancienne.
        -   Vide. Obligatoire. Une seule couche.
    *   -   **Variables explicatives**
        -   Les couches prédictives : "Couches prédictives que le modèle utilise pour expliquer la cible." Le menu liste les mêmes couches, sans la couche choisie comme cible (quelle qu'en soit l'année).
        -   Vide. Au moins une. Une couche n'est utilisée qu'une fois : après le choix d'une année d'une couche temporelle, ses autres années sont grisées. Pour changer d'année, retirez d'abord la puce.
    *   -   **Nom du jeu de données**
        -   Le nom sous lequel le jeu de données est enregistré et listé. La ligne sous le champ l'affiche : "Sera enregistré sous 'dataset_1'."
        -   Proposé sous la forme ``dataset_1``, ``dataset_2``… (le premier numéro libre). Obligatoire. Un nom déjà utilisé est autorisé, après confirmation (voir ci-dessous).

L'application vérifie le formulaire quand **Ajouter** est sélectionné. Un problème est affiché en rouge au bas de la boîte de dialogue, qui reste ouverte pour les corrections (voir `Messages courants <risk-dataset-messages_>`_). L'application vérifie ensuite que le fichier de chaque couche choisie existe dans le dossier du projet. Elle ne compare pas les grilles des couches : utilisez des couches issues des étapes **Harmonisation** et **Couches dérivées**, qui partagent la grille du projet.

Quand le nom est déjà utilisé par un autre jeu de données, la ligne sous **Nom du jeu de données** avertit "'calibration' existe déjà — la création le remplacera." Sélectionner **Ajouter** ouvre alors la boîte de dialogue **Remplacer l'existant ?** : sélectionnez **Remplacer** pour écraser le jeu de données existant, ou **Annuler** pour revenir au formulaire et changer le nom.

Variables catégorielles
"""""""""""""""""""""""

Le formulaire n'a pas d'option pour les couches catégorielles. Qu'une couche soit continue ou catégorielle est une propriété de la couche elle-même, définie quand la variable est ajoutée ou harmonisée (voir `Variables <risk-variables_>`_). La boîte de dialogue **Détails** du jeu de données liste celles de ses variables explicatives qui sont catégorielles.

Consulter les détails
^^^^^^^^^^^^^^^^^^^^^

.. shot: dataset-details | The "Dataset details — calibration" dialog of the demo project with its four read-only fields: Target variable (the loss layer with its year), Feature variables (the nine features, comma-separated), Year = 2001, Categorical features = the forest layer, subj and protected_area; the Close button. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/dataset-details.png
    :alt: La boîte de dialogue des détails d'un jeu de données avec sa cible, ses variables explicatives, son année et ses variables catégorielles

Sélectionnez **Détails** (l'icône d'information) dans une ligne pour ouvrir une vue en lecture seule du jeu de données :

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Champ
        -   Contenu
    *   -   **Variable cible**
        -   La cible, suivie de son année entre parenthèses quand la couche en a une.
    *   -   **Variables explicatives**
        -   Les variables explicatives, séparées par des virgules, chacune suivie de son année quand elle en a une.
    *   -   **Année**
        -   L'année du jeu de données, comme dans la liste, ou "—" quand il n'en a pas.
    *   -   **Variables catégorielles**
        -   Les variables explicatives de type catégoriel, ou "—" quand il n'y en a pas.

Sélectionnez **Fermer** pour quitter la boîte de dialogue.

Modifier un jeu de données
^^^^^^^^^^^^^^^^^^^^^^^^^^

Un jeu de données peut être modifié à tout moment.

1.  Sélectionnez **Modifier** (l'icône de crayon) dans la ligne du jeu de données. Le formulaire s'ouvre avec la cible et les variables explicatives du jeu de données.
2.  Changez la **Variable cible** ou les **Variables explicatives**.
3.  Sélectionnez **Enregistrer**.

Le **Nom du jeu de données** ne peut pas être changé : les modèles et les prédictions du projet désignent un jeu de données par son nom. Pour obtenir les mêmes couches sous un autre nom, dupliquez le jeu de données.

.. note::

    Une cible ou une variable explicative retirée du projet entre-temps n'est pas affichée dans le formulaire et est écartée à l'enregistrement du jeu de données. Quand la cible a disparu, le formulaire indique "Sélectionnez une variable cible." jusqu'à ce qu'une nouvelle soit choisie.

.. attention::

    Modifier un jeu de données ne réentraîne pas les modèles qui ont été entraînés dessus. Entraînez-les à nouveau pour utiliser les nouvelles couches (voir `Entraîner <risk-train_>`_).

Dupliquer un jeu de données
^^^^^^^^^^^^^^^^^^^^^^^^^^^

La duplication est le moyen rapide de construire le jeu de données d'une autre période ou d'essayer un autre ensemble de variables explicatives.

1.  Sélectionnez **Dupliquer** (l'icône de copie) dans la ligne du jeu de données. Le formulaire s'ouvre comme un nouveau jeu de données avec la même cible et les mêmes variables explicatives, et le nom de l'original suivi de ``_copy`` (par exemple ``calibration_copy`` ; puis ``_copy_2``, ``_copy_3``… quand ce nom est pris).
2.  Changez la cible, les variables explicatives ou le nom.
3.  Sélectionnez **Ajouter**.

Rien n'est créé tant que **Ajouter** n'est pas sélectionné.

Supprimer un jeu de données
^^^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Sélectionnez **Supprimer** (l'icône de corbeille) dans la ligne du jeu de données. La boîte de dialogue **Retirer le jeu de données ?** demande "Retirer le jeu de données 'calibration' de ce projet ? Cette action est irréversible."
2.  Sélectionnez **Retirer** pour confirmer, ou **Annuler** pour conserver le jeu de données.

Seul le jeu de données est retiré du projet. Ses couches restent dans le projet, et aucun fichier n'est supprimé. Les modèles entraînés dessus et les prédictions faites avec lui restent dans leurs listes, mais ils désignent toujours le jeu de données par son nom : ne retirez pas un jeu de données dont un modèle ou une prédiction a encore besoin.

.. _risk-dataset-messages:

Messages courants
^^^^^^^^^^^^^^^^^

"Exécutez d'abord l'étape Harmonisation."
    Le projet n'a pas encore de couche harmonisée. Harmonisez les variables dans `Harmonisation <risk-harmonization_>`_, puis revenez à cette étape.

"Le nom du jeu de données est requis."
    Le champ **Nom du jeu de données** est vide. Saisissez un nom.

"Sélectionnez une variable cible."
    Aucune cible n'est choisie, ou la cible du jeu de données modifié a été retirée du projet. Choisissez une couche dans **Variable cible**.

"Sélectionnez au moins une variable explicative."
    Aucune variable explicative n'est choisie. Une variable explicative qui vient d'être choisie comme cible est retirée des variables explicatives : choisissez au moins une autre couche dans **Variables explicatives**.

"'…' existe déjà — la création le remplacera."
    Un autre jeu de données porte ce nom. Changez le nom pour conserver les deux, ou sélectionnez **Ajouter** puis **Remplacer** pour écraser l'existant.

"Variable '…' has no valid file path: …"
    Affiché comme notification après la fermeture de la boîte de dialogue : le fichier de cette couche n'est pas dans le dossier du projet, et le jeu de données n'est pas enregistré. Produisez la couche à nouveau à l'étape dont elle provient (`Harmonisation <risk-harmonization_>`_ ou `Couches dérivées <risk-derived_>`_), puis créez le jeu de données à nouveau.

"Aucun projet actif."
    Aucun projet n'est ouvert. Ouvrez-en un ou créez-en un (voir `Projet <risk-project_>`_).

.. _risk-sampling:

Échantillonnage
---------------

Un *plan d'échantillonnage* (ou *échantillon*) est un ensemble enregistré de positions de points tirées parmi les pixels d'une couche raster. Il ne stocke que l'emplacement des points. Les valeurs de la cible et des variables explicatives sont lues en ces points plus tard, quand un modèle est entraîné avec l'échantillon et un jeu de données (voir `Entraîner <risk-train_>`_).

Trois des cinq modèles sont ajustés sur des points d'échantillonnage et ont besoin d'un plan d'échantillonnage : **GLM (Régression logistique)**, **Forêt aléatoire** et **iCAR (modèle spatial bayésien)**. **Référence (JNR)** et **Fenêtre glissante** utilisent tous les pixels et n'en ont pas besoin ; cette étape peut donc être ignorée pour eux (voir `Les modèles <risk-models_>`_).

Ouvrez l'étape **Échantillonnage** du flux de travail. Elle se déverrouille dès que le projet a une couche raster harmonisée ; d'ici là, elle est grisée avec le motif "Harmonisez d'abord au moins une variable raster" (voir `Harmonisation <risk-harmonization_>`_). La ligne en haut de l'étape indique "Tirez un échantillon nommé et persistant à partir d'une variable raster. Les échantillons sont sélectionnables à l'étape Entraîner et peuvent être ajoutés à la carte." Le bouton d'information situé à côté ouvre l'aide **À propos des types d'échantillon**.

.. shot: sampling-list | The Sampling step of the demo project with its one row in the Sample designs list: sample_2001_2010 (subtitle "stratified / deforisk", Points "20000 (0:10000, 1:10000)", green "ready", shown on the map so its map icon is highlighted); the New sampling design button above the list. Crop to the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/sampling-list.png
    :alt: L'étape Échantillonnage avec deux plans d'échantillonnage terminés et un en cours de génération

La liste des échantillons
^^^^^^^^^^^^^^^^^^^^^^^^^

La liste **Plans d'échantillonnage** comporte une ligne par échantillon du projet, suivie des échantillons en cours de génération ou qui ont échoué dans cette session. Son en-tête affiche le nombre de lignes, et la flèche située à côté replie ou déplie la liste. Une liste vide indique "Aucun plan d'échantillonnage généré."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Colonne
        -   Description
    *   -   **Nom**
        -   Le nom de l'échantillon. La ligne en dessous donne le plan et, pour un échantillon stratifié, la répartition, par exemple "stratified / deforisk".
    *   -   **Points**
        -   Le nombre de points tirés. Un échantillon stratifié ajoute le décompte par classe, par exemple "20000 (0:10000, 1:10000)" ; dix classes au plus sont listées, et les autres sont résumées par "+3 autres". La cellule affiche "…" jusqu'au tirage des points, et "—" pour un échantillon qui a échoué avant.
    *   -   **Statut**
        -   L'état de la ligne (voir le tableau suivant).
    *   -   **Actions**
        -   Pour un échantillon terminé, de gauche à droite : **Afficher sur la carte** ou **Retirer de la carte**, **Détails** et **Supprimer**. Pour une ligne en échec ou annulée : **Ignorer**. Une ligne encore en cours de génération n'a pas d'action.

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Statut
        -   Signification
    *   -   "en cours"
        -   Les points sont en cours de tirage, ou l'échantillon attend qu'un autre ait fini de lire son raster : l'application tire un échantillon à la fois.
    *   -   "tuilage"
        -   Les points sont tirés et enregistrés, et leur nombre est affiché. L'application construit le fichier qui sert à les dessiner sur la carte.
    *   -   "prêt"
        -   L'échantillon est enregistré dans le projet et peut être utilisé dans **Entraîner**.
    *   -   "échec"
        -   L'échantillon n'a pas pu être généré. La raison est affichée en rouge sous la ligne ; sélectionnez "détails" pour la lire en entier. Sélectionnez **Ignorer** (la croix) pour retirer la ligne. Rien n'a été ajouté au projet.
    *   -   "annulé"
        -   Le projet a été fermé avant le démarrage de l'échantillon. Sélectionnez **Ignorer** pour retirer la ligne.

.. _risk-sampling-create:

Créer un plan d'échantillonnage
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: sampling-form-stratified | The "New sampling design" dialog of the demo project with Sampling design = stratified and its hint, Strata raster = loss_forest_tmf_2001_2010, Mask variable (optional) = forest_tmf (2001), Allocation = deforisk with its hint, the Adapt allocation to observed deforestation rate switch off, Number of samples = 10000 with the deforisk hint, Sample name = sample_2001_2010 with "Will be saved as 'sample_2001_2010'.", and the Advanced panel open on Random seed = 1234. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/sampling-form-stratified.png
    :alt: La boîte de dialogue Nouveau plan d'échantillonnage réglée pour un échantillon stratifié avec la répartition deforisk

1.  Sélectionnez **Nouveau plan d'échantillonnage**. La boîte de dialogue **Nouveau plan d'échantillonnage** s'ouvre.
2.  Choisissez le **Plan d'échantillonnage** : ``random``, ``stratified`` ou ``systematic``.
3.  Choisissez le raster dans lequel les points sont tirés (**Raster de surface** ou, pour un échantillon stratifié, **Raster de strates**) et, si nécessaire, une **Variable de masque (facultatif)**.
4.  Réglez les options du plan (voir les tableaux ci-dessous).
5.  Vérifiez le **Nom de l'échantillon**, ou saisissez le vôtre.
6.  Sélectionnez **Ajouter**. La boîte de dialogue se ferme et l'échantillon apparaît dans la liste avec le statut "en cours".

Les champs affichés dépendent du plan :

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Champ
        -   Rôle
        -   Valeur par défaut et limites
    *   -   **Plan d'échantillonnage**
        -   La façon dont les points sont placés :

            -   ``random`` : "Tirage aléatoire uniforme sur les pixels valides."
            -   ``stratified`` : "Tirages par classe d'après les valeurs du raster (strates)."
            -   ``systematic`` : "Grille régulière — par nombre total ou par espacement des points."
        -   ``random``.
    *   -   **Raster de surface** (``random`` et ``systematic``) ou **Raster de strates** (``stratified``)
        -   La couche raster dans laquelle les points sont tirés. Ses pixels qui contiennent des données sont les *pixels valides* ; ses pixels sans données ne sont jamais échantillonnés. Pour un échantillon stratifié, chaque valeur distincte du raster est une classe (strate). Le menu liste les couches raster du projet, avec leur année.
        -   La première couche raster par ordre alphabétique. Obligatoire.
    *   -   **Variable de masque (facultatif)**
        -   Un second raster qui restreint les pixels valides : "Seuls les pixels où ce masque est non nul sont échantillonnés (p. ex. la forêt au début)." Les pixels où le masque vaut 0 ou est sans données sont écartés.
        -   Vide (pas de masque). Le masque doit être sur la même grille que le raster ci-dessus, ce qui est le cas des couches qui partagent la grille du projet.
    *   -   **Répartition**
        -   Uniquement pour ``stratified``. La façon dont les points sont partagés entre les classes (voir le tableau suivant).
        -   ``equal``.
    *   -   **Adapter la répartition au taux de déforestation observé**
        -   Uniquement pour ``stratified`` avec la répartition ``deforisk``. Quand l'option est activée, le nombre de points par classe est calculé à partir de la surface échantillonnée au lieu d'être lu dans **Nombre d'échantillons** : "Remplace le nombre : 1000 points par Mha de surface échantillonnée, borné entre 10 000 et 50 000." La surface échantillonnée est la surface de tous les pixels valides, en millions d'hectares (Mha).
        -   Désactivée. **Nombre d'échantillons** reste dans le formulaire et doit toujours contenir un nombre positif, mais sa valeur n'est pas utilisée.
    *   -   **Définir la grille par**
        -   Uniquement pour ``systematic``. Définit la grille par **Nombre d'échantillons** ou par **Distance entre les points (m)**.
        -   **Nombre d'échantillons**.
    *   -   **Nombre d'échantillons**
        -   Le nombre de points à tirer : "Nombre total de points à tirer." Avec la répartition ``deforisk``, c'est le nombre de points par classe. Non affiché pour un échantillon systématique défini par la distance.
        -   10000. Un nombre entier supérieur à 0. Le formulaire n'impose pas de limite supérieure. Quand le nombre atteint ou dépasse le nombre de pixels valides, chaque pixel valide devient un point.
    *   -   **Distance entre les points (m)**
        -   Uniquement pour ``systematic`` défini par la distance : "Espacement de la grille en mètres entre points voisins."
        -   1000. Supérieure à 0 ; une valeur décimale est arrondie à un nombre entier de mètres.
    *   -   **Nom de l'échantillon**
        -   Le nom sous lequel l'échantillon est enregistré et listé, et le nom de ses fichiers. La ligne sous le champ l'affiche : "Sera enregistré sous 'random_1'."
        -   Proposé d'après le plan : ``random_1``, ``stratified_1``, ``systematic_1``… (le premier numéro libre). Il suit le plan jusqu'à ce que vous saisissiez le vôtre. Obligatoire.
    *   -   **Graine aléatoire** (dans **Avancé**)
        -   Le point de départ du tirage aléatoire : "La même graine et les mêmes entrées reproduisent les mêmes points." Sélectionnez **Avancé** au bas du formulaire pour l'afficher.
        -   1234. Un nombre entier. Avec un champ vide, chaque exécution tire des points différents. Un échantillon systématique ne tire rien au hasard et n'utilise pas la graine.

Les trois répartitions d'un échantillon stratifié :

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Répartition
        -   Partage des points
    *   -   ``equal``
        -   "Total réparti uniformément entre les classes." Chaque classe reçoit le nombre d'échantillons divisé par le nombre de classes, arrondi à l'entier inférieur.
    *   -   ``proportional``
        -   "Total réparti proportionnellement au nombre de pixels de chaque classe." Une classe qui couvre 90 % des pixels valides reçoit 90 % des points.
    *   -   ``deforisk``
        -   "Tire le nombre demandé dans CHAQUE classe (façon forestatrisk)." Le total est le nombre d'échantillons multiplié par le nombre de classes : avec 10000 échantillons et une couche de perte à deux classes (0 et 1), l'échantillon contient 20000 points. C'est l'échantillonnage du plugin deforisk et du paquet forestatrisk (voir `Méthode et contexte <risk-background_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/sampling.gif
    :alt: Sur la même couche de perte, un échantillon aléatoire place peu de points sur les pixels déboisés, un échantillon stratifié avec l'allocation deforisk en place autant sur les pixels déboisés que sur la forêt stable, et une grille systématique ne garde que les points qui tombent sur des pixels valides

Dans chaque répartition, une classe qui a moins de pixels valides que sa part donne tous ses pixels, et les points manquants ne sont pas reportés sur les autres classes : le total peut être inférieur au nombre demandé.

.. tip::

    Pour un modèle de risque de déforestation, le plan habituel est ``stratified`` avec la répartition ``deforisk``, la couche de perte de forêt de la période de calibration comme **Raster de strates**, et le couvert forestier au début de la période comme masque. L'échantillon contient alors autant de points déboisés (classe 1) que de points de forêt restée en place (classe 0). Pour un autre événement, utilisez sa cible comme **Raster de strates** et une couche de la zone où il peut se produire comme masque.

.. attention::

    Choisissez une couche catégorielle comme **Raster de strates**. Quand une couche continue est choisie, le formulaire avertit que "L'échantillonnage stratifié crée une classe par valeur de pixel distincte, un raster continu produit donc des centaines de strates." L'avertissement ne bloque pas **Ajouter**. Avec la répartition ``deforisk``, le nombre d'échantillons est tiré dans chacune de ces classes, et l'échantillon peut donc devenir très volumineux.

Comment la grille systématique est construite :

-   Par **Nombre d'échantillons** : l'application prend un pixel toutes les *k* lignes et toutes les *k* colonnes du raster, où *k* est la racine carrée du nombre de pixels valides divisé par le nombre d'échantillons, arrondie à un nombre entier. Le nombre de points obtenu est donc proche du nombre demandé, sans lui être égal.
-   Par **Distance entre les points (m)** : la distance est convertie en un nombre entier de pixels, au moins un, le long des lignes et le long des colonnes.

Dans les deux cas, la grille commence à la première ligne et à la première colonne du raster, et seuls ses points qui tombent sur des pixels valides sont conservés.

Quand le nom est déjà utilisé par un échantillon du projet, la ligne sous **Nom de l'échantillon** avertit "'random_1' existe déjà — la création le remplacera." Sélectionner **Ajouter** ouvre alors la boîte de dialogue **Remplacer l'existant ?**, avec le message "Un échantillon nommé 'random_1' existe déjà. La création le supprimera et en générera un nouveau." Sélectionnez **Remplacer** pour supprimer l'échantillon existant et ses fichiers et générer le nouveau, ou **Annuler** pour revenir au formulaire. Le nom d'un échantillon encore en cours de génération ne peut pas être réutilisé.

Ce que fait l'exécution
"""""""""""""""""""""""

Après la sélection de **Ajouter**, l'application travaille en arrière-plan, et les autres étapes restent utilisables :

1.  Elle lit le raster (et le masque) pour trouver les pixels valides et, pour un échantillon stratifié, les classes.
2.  Elle tire les points et les enregistre. Le statut passe à "tuilage" et la cellule **Points** affiche les décomptes.
3.  Elle construit le fichier qui sert à dessiner les points sur la carte, enregistre l'échantillon dans le projet et passe le statut à "prêt".

L'exécution apparaît aussi parmi les notifications de l'application, sous la forme "Génération de l'échantillon 'random_1'". Un échec y est signalé, ainsi que dans la liste.

Un seul échantillon lit son raster à la fois. Un échantillon lancé pendant qu'un autre est en cours de tirage attend son tour avec le statut "en cours".

L'exécution n'enregistre que la position de chaque point et la valeur du raster échantillonné à cet endroit. La cible et les variables explicatives d'un jeu de données sont lues aux points quand un modèle est entraîné ; les points qui tombent sur un pixel sans données de l'une des couches du jeu de données sont alors écartés de l'entraînement.

Fichiers de sortie
""""""""""""""""""

Chaque échantillon écrit deux fichiers dans le dossier ``samples`` du dossier du projet, nommés d'après l'échantillon : ::

    samples/
        stratified_1.gpkg
        stratified_1.pmtiles

-   Le GeoPackage (``.gpkg``) contient un point par position d'échantillonnage, au centre de son pixel, dans le système de coordonnées de référence du raster échantillonné. Il a trois colonnes : ``strata`` (la valeur du raster échantillonné au point), ``row`` et ``col`` (la position du pixel dans le raster).
-   Le fichier ``.pmtiles`` est une copie des points préparée pour l'affichage sur la carte. Quand il ne peut pas être construit, l'échantillon est tout de même enregistré et utilisable, et la carte dessine alors les points à partir du GeoPackage.

.. _risk-sampling-map:

Afficher un échantillon sur la carte
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: sampling-map | The map of the demo project zoomed on a deforestation front of Martinique with the sample sample_2001_2010 shown: red points on deforested pixels and green points on remaining forest, over the basemap; in the Sample designs list beside it the map icon of sample_2001_2010 is highlighted. Capture the map and the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/sampling-map.png
    :alt: Un échantillon stratifié sur la carte, avec des points rouges sur les pixels déboisés et des points verts sur la forêt

Sélectionnez **Afficher sur la carte** (l'icône de carte avec un signe plus) dans la ligne d'un échantillon terminé. L'icône devient un sablier pendant l'ajout de la couche, puis **Retirer de la carte** (l'icône de carte avec un signe moins), mise en évidence. Sélectionnez-la de nouveau pour retirer les points de la carte. Plusieurs échantillons peuvent être affichés ensemble.

Les points sont colorés selon la valeur du raster échantillonné à leur emplacement :

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Couleur
        -   Points
    *   -   Rouge
        -   Les points dont la valeur est 1 : l'événement, quand le raster échantillonné est une couche de perte de forêt.
    *   -   Vert
        -   Les points de toute autre valeur.

Les points n'ont pas d'entrée dans la légende de la carte. Les couleurs ont un sens quand le raster échantillonné est une couche binaire dans laquelle 1 est l'événement. Pour un échantillon aléatoire ou systématique tiré dans un autre type de raster, elles ne font que distinguer les pixels de valeur 1 des autres.

.. note::

    Un échantillon qui n'a pas encore de fichier pour la carte (par exemple un échantillon créé dans une version antérieure de l'application) le reçoit la première fois qu'il est affiché, ce qui prend plus de temps.

Consulter les détails
^^^^^^^^^^^^^^^^^^^^^

Sélectionnez **Détails** (l'icône d'information) dans la ligne d'un échantillon terminé pour ouvrir une copie en lecture seule du formulaire avec lequel l'échantillon a été créé : **Plan d'échantillonnage**, **Raster de surface** ou **Raster de strates**, **Variable de masque (facultatif)**, **Répartition** et **Adapter la répartition au taux de déforestation observé** pour un échantillon stratifié, **Nombre d'échantillons** ou **Distance entre les points (m)**, **Nom de l'échantillon** et, sous **Avancé**, la **Graine aléatoire**. Une option qui n'a pas été définie affiche "—". Le nombre de points obtenu n'est pas répété ici : lisez-le dans la colonne **Points** de la liste.

Sélectionnez **Fermer** pour quitter la boîte de dialogue.

Un échantillon ne peut pas être modifié. Pour changer un plan, créez un nouvel échantillon, sous le même nom pour remplacer le premier ou sous un autre nom pour conserver les deux.

Supprimer un échantillon
^^^^^^^^^^^^^^^^^^^^^^^^

1.  Sélectionnez **Supprimer** (l'icône de corbeille) dans la ligne de l'échantillon. La boîte de dialogue **Supprimer l'échantillon ?** demande "Supprimer l'échantillon 'random_1' ? Cela le retire du projet et supprime ses fichiers. Cette action est irréversible."
2.  Sélectionnez **Supprimer** pour confirmer, ou **Annuler** pour conserver l'échantillon.

L'échantillon est retiré de la carte et du projet, et ses deux fichiers sont supprimés. Les modèles déjà entraînés avec lui restent dans la liste **Entraîner**.

.. _risk-sampling-messages:

Messages courants
^^^^^^^^^^^^^^^^^

"Créez d'abord des variables raster (étape Harmonisation)."
    Le projet n'a aucune couche raster harmonisée. Harmonisez au moins une variable raster dans `Harmonisation <risk-harmonization_>`_.

"Donnez un nom à l'échantillon."
    Le champ **Nom de l'échantillon** est vide. Saisissez un nom.

"Un échantillon nommé '…' est en cours de génération — choisissez un autre nom."
    Un échantillon portant ce nom est encore "en cours" ou "tuilage". Saisissez un autre nom, ou attendez que cet échantillon soit "prêt".

"Sélectionnez une variable raster valide." ou "Sélectionnez une variable de masque valide."
    La couche choisie n'est plus dans le projet. Choisissez une autre couche dans le champ.

"Saisissez un nombre d'échantillons positif."
    **Nombre d'échantillons** est vide, nul ou négatif. Saisissez un nombre entier supérieur à 0. Cela vaut aussi quand **Adapter la répartition au taux de déforestation observé** est activé.

"Saisissez une distance positive entre les points (m)."
    **Distance entre les points (m)** est vide, nulle ou négative. Saisissez une distance supérieure à 0.

"'…' est une variable continue. L'échantillonnage stratifié crée une classe par valeur de pixel distincte, un raster continu produit donc des centaines de strates. Préférez une variable catégorielle, ou utilisez un échantillonnage aléatoire/systématique."
    Le **Raster de strates** est une couche continue. Choisissez une couche catégorielle, ou réglez le **Plan d'échantillonnage** sur ``random`` ou ``systematic``.

"Mask shape (…) != raster shape (…); raster and mask must be co-registered."
    Affiché sous une ligne "échec" : le masque n'a pas le même nombre de lignes et de colonnes que le raster échantillonné. Choisissez un masque qui est sur la même grille que le raster, puis créez l'échantillon à nouveau.

"Variable '…' not found or has no path."
    Affiché sous une ligne "échec" : le raster ou le masque a été retiré du projet, ou n'a pas de fichier, au démarrage de l'exécution. Choisissez une couche listée comme harmonisée, puis créez l'échantillon à nouveau.

"Impossible d'afficher l'échantillon sur la carte : …"
    Les points n'ont pas pu être ajoutés à la carte ou en être retirés ; la fin du message en donne la raison. L'échantillon lui-même n'est pas affecté. Sélectionnez de nouveau l'icône de carte.

"Erreur inconnue."
    Affiché sous une ligne "échec" quand l'exécution s'est arrêtée sans donner de raison. Sélectionnez **Ignorer**, puis créez l'échantillon à nouveau.

.. _risk-train:

Entraîner
---------

L'étape **Entraîner** ajuste les modèles de risque du projet. Un *modèle* est une famille de modèles (par exemple une forêt aléatoire) ajustée à un `jeu de données <risk-dataset_>`_ et, pour les familles qui apprennent à partir de points, à un `échantillon <risk-sampling_>`_. Un projet peut contenir autant de modèles que souhaité : plusieurs familles sur le même jeu de données pour les comparer, ou la même famille avec des paramètres différents. Un modèle entraîné ne produit pas de carte par lui-même : les cartes sont produites à l'étape `Inférence <risk-inference_>`_. **GLM (Régression logistique)**, **Forêt aléatoire** et **iCAR (modèle spatial bayésien)** apprennent n'importe quelle cible binaire. **Référence (JNR)** et **Fenêtre glissante** sont des modèles de changement forestier : ils ont besoin d'une couche de forêt, de sa distance à la lisière forestière et d'une cible dont le nom contient une année de début et une année de fin (voir `Événements autres que la déforestation <risk-background-events_>`_).

Ouvrez l'étape **Entraîner** du panneau **Flux de travail**. Elle reste verrouillée tant que le projet n'a pas de jeu de données ("Créez d'abord un jeu de données"). L'étape affiche le bouton **Nouveau modèle** et la liste **Modèles**.

.. shot: train-list | The Train step of the demo project martinique with its five trained models (jnr_v1, mw_v1, glm_v1, rf_v1, icar_v1), each with its "dataset · sample" line ("calibration · —" for jnr_v1 and mw_v1, "calibration · sample_2001_2010" for the others), its Type chip (JNR, MW, GLM, RF, iCAR), the green "ready" status and the Details and Delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/train-list.png
    :alt: L'étape Entraîner avec le bouton Nouveau modèle et la liste des modèles entraînés

La liste des modèles
^^^^^^^^^^^^^^^^^^^^

Chaque ligne de **Modèles** est un modèle entraîné, ou un entraînement en cours ou en échec. Une liste vide indique "Aucun modèle pour l'instant — configurez-en un et entraînez-le ci-dessus."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Partie de la ligne
        -   Description
    *   -   **Nom**
        -   Le nom sous lequel le modèle est enregistré : la clé de la famille, un tiret bas et le nom saisi dans le formulaire (par exemple ``glm_v1``). La ligne en dessous donne le jeu de données et l'échantillon sur lesquels le modèle a été entraîné, séparés par "·" ; une famille qui n'utilise pas d'échantillon affiche "—" à la place. Une ligne en cours ou en échec affiche le nom tel qu'il a été saisi (``v1``).
    *   -   **Type**
        -   La famille de modèles, sous forme d'étiquette courte : **JNR**, **MW**, **GLM**, **RF** ou **iCAR**.
    *   -   **Statut**
        -   "prêt" (point vert) : le modèle est entraîné et enregistré dans le projet. "en cours" (sablier) : l'entraînement est en cours. "échec" (point rouge) : l'entraînement s'est arrêté sur une erreur ; l'erreur est affichée en rouge sous la ligne, et **détails** en ouvre le texte complet.
    *   -   **Détails** (icône d'information)
        -   Ouvre les détails du modèle : sa configuration et ses statistiques d'entraînement (voir `Détails et statistiques du modèle <risk-train-details_>`_). Uniquement sur une ligne "prêt".
    *   -   **Supprimer** (icône de corbeille)
        -   Supprime le modèle (voir `Supprimer un modèle <risk-train-delete_>`_). Uniquement sur une ligne "prêt".
    *   -   **Ignorer** (icône de croix)
        -   Retire une ligne "échec" de la liste. Cela ne change rien dans le projet.

Une ligne "en cours" n'a pas d'action : un entraînement ne peut pas être arrêté une fois lancé. Les lignes "en cours" et "échec" appartiennent à la session en cours : elles disparaissent au redémarrage de l'application, alors que les modèles entraînés restent dans le projet.

.. _risk-train-new:

Entraîner un modèle
^^^^^^^^^^^^^^^^^^^

.. shot: train-form-glm | The "New model" dialog with Model = GLM (Logistic Regression), Dataset = calibration (target loss_forest_tmf_2001_2010), Sample = sample_2001_2010, Model name = v1 with the line "Will be saved as 'glm_v1'." and the Advanced parameters panel open, showing the Model formula without C(forest_tmf), Solver = lbfgs, Max iterations = 1000 and Random seed = 1234. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/train-form-glm.png
    :alt: La boîte de dialogue Nouveau modèle remplie pour un GLM, avec les paramètres avancés ouverts

1.  Sélectionnez **Nouveau modèle**. La boîte de dialogue **Nouveau modèle** s'ouvre.
2.  Choisissez la famille dans **Modèle**. L'icône d'information à l'intérieur du champ ouvre une courte description de la famille sélectionnée : son approche, les données d'entraînement dont elle a besoin et ce qu'elle produit.
3.  Choisissez le **Jeu de données**. Il fournit la cible et les couches de variables explicatives sur lesquelles le modèle est entraîné.
4.  Pour **GLM (Régression logistique)**, **Forêt aléatoire** et **iCAR (modèle spatial bayésien)**, choisissez l'**Échantillon** : les points où les données d'entraînement sont lues dans les couches du jeu de données.
5.  Pour **Référence (JNR)** et **Fenêtre glissante**, remplissez les champs sous **Variables** : chacun désigne la couche du jeu de données qui joue un rôle donné (voir `Les modèles <risk-models_>`_).
6.  Vérifiez le **Nom du modèle**. L'application propose ``v1``, puis ``v2`` et ainsi de suite pour chaque famille.
7.  Si vous le souhaitez, ouvrez **Paramètres avancés** pour changer la formule ou les paramètres de la famille. Chaque paramètre a une valeur par défaut, cette étape peut donc être ignorée.
8.  Sélectionnez **Ajouter**. L'application vérifie le formulaire. S'il manque quelque chose, la raison est affichée en rouge au bas de la boîte de dialogue, qui reste ouverte pour les corrections. Sinon, la boîte de dialogue se ferme et l'entraînement démarre (voir `Déroulement de l'entraînement <risk-train-run_>`_).

**Annuler** ferme la boîte de dialogue sans entraîner. La boîte de dialogue conserve la famille, le jeu de données et les valeurs des paramètres pour le prochain modèle de la session ; le nom et la formule sont réinitialisés.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Champ
        -   Description, valeur par défaut et limites
    *   -   **Modèle**
        -   La famille de modèles : **Référence (JNR)**, **Fenêtre glissante**, **GLM (Régression logistique)**, **Forêt aléatoire** ou **iCAR (modèle spatial bayésien)**. Commence sur **Référence (JNR)**.
    *   -   **Jeu de données**
        -   L'un des jeux de données du projet, listés par ordre alphabétique. Commence sur le premier. Pour **Référence (JNR)** et **Fenêtre glissante**, le nom de la cible du jeu de données doit contenir une année de début et une année de fin (par exemple ``loss_forest_tmf_2001_2010``) : la durée de la période en est déduite.
    *   -   **Échantillon**
        -   L'un des échantillons du projet. Uniquement pour les trois familles qui apprennent à partir de points. Quand le projet n'en a aucun, la liste indique "Aucun échantillon. Générez-en un à l'étape Échantillonnage."
    *   -   **Variables**
        -   Uniquement pour **Référence (JNR)** et **Fenêtre glissante** : un menu déroulant par couche dont la famille a besoin. Chacun liste les variables explicatives du jeu de données sélectionné et sa cible. Chaque champ est obligatoire et commence vide.
    *   -   **Nom du modèle**
        -   Obligatoire. Les lettres, les chiffres, "-" et "_" sont conservés ; tout autre caractère devient un tiret bas. La ligne sous le champ affiche le nom sous lequel le modèle est enregistré, par exemple "Sera enregistré sous 'glm_v1'.", ou signale qu'un modèle de ce nom existe : "'glm_v1' existe déjà — la création le remplacera."
    *   -   **Paramètres avancés**
        -   Un panneau, fermé par défaut, avec la **Formule du modèle** (pour les trois familles qui apprennent à partir de points) et les paramètres de la famille. Un paramètre numérique laissé vide fait échouer l'entraînement, sauf **Graine aléatoire**.

.. _risk-train-formula:

La formule du modèle
""""""""""""""""""""

**GLM (Régression logistique)**, **Forêt aléatoire** et **iCAR (modèle spatial bayésien)** décrivent ce qu'ils apprennent avec une *formule*, écrite dans la syntaxe de la bibliothèque Patsy. L'application l'écrit à partir du jeu de données sélectionné ("Génération de la formule depuis le jeu de données sélectionné…"), sous cette forme : ::

    I(loss_forest_tmf_2001_2010) + trial ~ scale(altitude) + scale(roads_dist) + C(protected_area)

-   Le membre de gauche contient la cible du jeu de données et ``trial``, une colonne que l'application ajoute à la table d'entraînement.
-   Le membre de droite contient un terme par variable explicative du jeu de données. Une couche continue est enveloppée dans ``scale()``, qui la centre et la réduit. Une couche catégorielle est enveloppée dans ``C()``, qui donne à chaque catégorie son propre terme.

La formule peut être modifiée, par exemple pour retirer une variable explicative ou ajouter une interaction. L'application la vérifie quand **Ajouter** est sélectionné :

-   elle a exactement un ``~``, avec des termes des deux côtés ;
-   le membre de gauche contient la cible du jeu de données, et rien d'autre que la cible et ``trial`` ;
-   le membre de droite n'utilise que des variables explicatives du jeu de données sélectionné, et ni la cible, ni ``trial``, ni ``cell`` (iCAR ajoute ``cell`` de lui-même).

.. note::

    Une formule modifiée est abandonnée quand un autre jeu de données est choisi et quand la boîte de dialogue est fermée. Retirer une variable explicative de la formule n'allège pas la prédiction : toutes les couches de variables explicatives du jeu de données sont tout de même lues au moment de la prédiction.

Les catégories d'une couche catégorielle sont enregistrées quand la couche est harmonisée, et l'application les ajoute aux termes ``C()`` au démarrage de l'entraînement. Une prédiction peut ainsi rencontrer une catégorie qu'aucun point d'échantillonnage ne porte.

.. _risk-train-run:

Déroulement de l'entraînement
"""""""""""""""""""""""""""""

L'entraînement s'exécute en arrière-plan : la boîte de dialogue se ferme, une ligne "en cours" apparaît dans **Modèles** et une notification de tâche intitulée "Entraînement du modèle 'v1'" suit le travail. Il n'y a pas de pourcentage : la ligne reste "en cours" jusqu'à la fin de l'entraînement. Le reste de l'application peut être utilisé entre-temps.

Plusieurs entraînements peuvent s'exécuter en même temps : chaque **Ajouter** lance aussitôt son propre entraînement, sans file d'attente. Un entraînement ne peut pas être annulé.

Quand l'entraînement se termine, le modèle est enregistré dans le projet et sa ligne passe à "prêt" ; il est alors proposé à l'étape `Inférence <risk-inference_>`_. Si l'entraînement échoue, la ligne passe à "échec" avec l'erreur en dessous, et rien n'est ajouté au projet.

Le temps nécessaire dépend de la famille. **Référence (JNR)** et **Fenêtre glissante** lisent des rasters entiers. **GLM (Régression logistique)** et **Forêt aléatoire** lisent d'abord les couches du jeu de données en chaque point d'échantillonnage, puis s'ajustent rapidement. **iCAR (modèle spatial bayésien)** est le plus lent (voir `iCAR <risk-train-icar_>`_).

.. _risk-models:

Les modèles
^^^^^^^^^^^

L'application propose cinq familles, dans cet ordre dans le menu déroulant **Modèle**. Les deux premières viennent de la méthode de cartographie du risque Jurisdictional and Nested REDD+ (JNR) et n'ont pas besoin d'échantillon ; les trois autres sont des modèles statistiques ajustés sur un échantillon. Voir `Méthode et contexte <risk-background_>`_ pour la méthode et `Références <risk-references_>`_ pour les sources.

.. list-table::
    :header-rows: 1
    :widths: 24 16 16 16 28

    *   -   Famille
        -   Échantillon
        -   **Variables**
        -   **Formule du modèle**
        -   Statistiques affichées
    *   -   **Référence (JNR)**
        -   Non
        -   Quatre couches
        -   Non
        -   Seuil de distance, courbe de distance
    *   -   **Fenêtre glissante**
        -   Non
        -   Trois couches
        -   Non
        -   Seuil de distance, courbe de distance
    *   -   **GLM (Régression logistique)**
        -   Oui
        -   Non
        -   Oui
        -   Coefficients, rapports de cotes
    *   -   **Forêt aléatoire**
        -   Oui
        -   Non
        -   Oui
        -   Importance des variables
    *   -   **iCAR (modèle spatial bayésien)**
        -   Oui
        -   Non
        -   Oui
        -   Coefficients avec intervalles, effet spatial, diagnostics d'échantillonnage

L'application ne vérifie pas la plage de valeurs d'un paramètre. Une valeur que la méthode ne peut pas utiliser fait échouer l'entraînement, avec l'erreur sous la ligne.

.. _risk-train-jnr:

Référence (JNR)
"""""""""""""""

.. shot: train-form-jnr | The "New model" dialog with Model = Benchmark (JNR), Dataset = calibration, the four Variables fields filled in (Forest-loss variable = loss_forest_tmf_2001_2010, Forest-edge variable = forest_tmf_edge, Forest variable = forest_tmf, Subjurisdiction variable = subj), each with its hint, and Model name = v1. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/train-form-jnr.png
    :alt: La boîte de dialogue Nouveau modèle pour la référence JNR, avec ses quatre champs de variables

Le modèle de référence suppose que le risque de déforestation ne dépend que de la distance à la lisière forestière et de la sous-juridiction. Il suit le modèle de référence de la méthode de cartographie du risque JNR, avec la bibliothèque ``riskmapjnr``. Il n'utilise ni couches de variables explicatives ni échantillon, et c'est la base à laquelle les autres modèles sont comparés.

L'entraînement trouve le *seuil de distance* : la distance à la lisière forestière en deçà de laquelle s'est produite la part choisie de la déforestation de la période (99,5 % par défaut). La forêt située entre la lisière et le seuil est ensuite découpée en classes de distance qui s'élargissent avec la distance. La carte des classes par sous-juridiction, et le taux de déforestation de chaque classe, sont calculés à l'étape `Inférence <risk-inference_>`_.

**Variables** (toutes obligatoires) :

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Champ
        -   Couche à choisir
    *   -   **Variable de perte forestière**
        -   La couche de perte de forêt de la période : 1 là où la forêt a été perdue, 0 ailleurs. En général la cible du jeu de données. La couche ne doit contenir que des 0 et des 1, et au moins un pixel à 1.
    *   -   **Variable de lisière forestière**
        -   La distance à la lisière forestière, en mètres, au début de la période (voir `Couches dérivées <risk-derived_>`_).
    *   -   **Variable de forêt**
        -   Le masque de forêt au début de la période (1 = forêt).
    *   -   **Variable de sous-juridiction**
        -   La couche des zones de sous-juridiction pour lesquelles les taux sont calculés.

**Paramètres avancés** :

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Paramètre
        -   Valeur par défaut
        -   Rôle
    *   -   **Lignes par bloc**
        -   128
        -   Le nombre de lignes du raster lues à la fois. Une valeur plus grande utilise plus de mémoire et moins de lectures. Elle ne change pas le résultat.
    *   -   **Seuil de déforestation (%)**
        -   99.5
        -   La part cumulée de la déforestation qui définit le seuil de distance. L'application cherche le seuil jusqu'à 5000 m de la lisière forestière, par pas de 30 m : quand la part n'est pas atteinte dans cette distance, l'entraînement échoue (voir `Messages courants <risk-train-messages_>`_). Utilisez une valeur inférieure à 100.

.. _risk-train-mw:

Fenêtre glissante
"""""""""""""""""

Le modèle à fenêtre glissante attribue à chaque pixel de forêt le taux de déforestation observé autour de lui : la part de la forêt d'une fenêtre carrée, centrée sur le pixel, qui a été perdue pendant la période, convertie en taux annuel. C'est une règle spatiale, sans apprentissage automatique et sans échantillon, calculée avec la méthode de la bibliothèque ``riskmapjnr``. Un modèle contient plusieurs tailles de fenêtre, et chaque taille donne sa propre carte de risque : une petite fenêtre conserve le détail local, une grande montre une tendance plus large.

L'entraînement trouve le même seuil de distance que le modèle de référence, puis écrit un raster de taux local par taille de fenêtre. La durée de la période est lue dans les années du nom de la cible.

**Variables** (toutes obligatoires) : **Variable de perte forestière**, **Variable de lisière forestière** et **Variable de forêt**, comme pour `Référence (JNR) <risk-train-jnr_>`_. Les couches de perte de forêt et de forêt doivent être sur la même grille, ce qui est le cas des couches harmonisées.

**Paramètres avancés** :

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Paramètre
        -   Valeur par défaut
        -   Rôle
    *   -   **Tailles de fenêtre (px, séparées par des virgules)**
        -   5, 11, 21
        -   Les côtés des fenêtres, en pixels, séparés par des virgules. Chaque taille doit être un nombre entier impair, pas plus grand que **Lignes par bloc**.
    *   -   **Lignes par bloc**
        -   256
        -   Le nombre de lignes du raster lues à la fois. Une valeur plus grande utilise plus de mémoire et moins de lectures.
    *   -   **Seuil de déforestation (%)**
        -   99.5
        -   Comme pour le modèle de référence : la part cumulée de la déforestation qui définit le seuil de distance, cherché jusqu'à 5000 m de la lisière forestière.

.. _risk-train-glm:

GLM (Régression logistique)
"""""""""""""""""""""""""""

Le modèle linéaire généralisé (GLM) est une régression logistique : il estime la probabilité de déforestation à partir d'une somme pondérée des variables explicatives. Il est rapide à entraîner et facile à lire, car chaque variable explicative reçoit un coefficient qui indique dans quel sens, et avec quelle force, elle fait varier le risque. L'application l'ajuste avec ``LogisticRegression`` de la bibliothèque scikit-learn, avec les réglages par défaut de cette bibliothèque hormis les trois paramètres ci-dessous.

Données d'entraînement : un échantillon, ainsi que la cible et les variables explicatives du jeu de données lues aux points d'échantillonnage. Les points ayant une valeur manquante dans l'une des couches sont écartés. Sortie : une carte de probabilité de déforestation à l'étape `Inférence <risk-inference_>`_, et les coefficients dans les statistiques du modèle.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Paramètre
        -   Valeur par défaut
        -   Rôle
    *   -   **Formule du modèle**
        -   D'après le jeu de données
        -   Voir `La formule du modèle <risk-train-formula_>`_.
    *   -   **Solveur**
        -   lbfgs
        -   L'algorithme qui ajuste les coefficients : lbfgs, liblinear, newton-cg, sag ou saga. lbfgs convient à la plupart des cas.
    *   -   **Itérations maximales**
        -   1000
        -   Le nombre maximal d'itérations du solveur. Augmentez-le quand les statistiques montrent que le solveur les a toutes utilisées (voir `Statistiques du GLM <risk-train-stats-glm_>`_).
    *   -   **Graine aléatoire**
        -   1234
        -   Rend l'ajustement reproductible.

.. _risk-train-rf:

Forêt aléatoire
"""""""""""""""

Une forêt aléatoire est un ensemble d'arbres de décision, chacun construit sur une partie aléatoire des points d'entraînement et des variables explicatives. Chaque arbre vote pour dire si un pixel est à risque, et la moyenne des votes donne une probabilité. Le modèle capte les effets non linéaires et les interactions entre variables explicatives sans qu'il faille les écrire dans la formule. L'application l'ajuste avec ``RandomForestClassifier`` de la bibliothèque scikit-learn.

Les données d'entraînement et la sortie sont celles du GLM, avec des scores d'importance des variables explicatives à la place des coefficients.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Paramètre
        -   Valeur par défaut
        -   Rôle
    *   -   **Formule du modèle**
        -   D'après le jeu de données
        -   Voir `La formule du modèle <risk-train-formula_>`_.
    *   -   **Nombre d'arbres**
        -   100
        -   Le nombre d'arbres. Davantage d'arbres donnent un modèle plus stable et un entraînement plus lent ; 100 à 500 est courant.
    *   -   **Profondeur maximale**
        -   15
        -   La profondeur maximale qu'un arbre peut atteindre. Une valeur plus faible protège du surapprentissage.
    *   -   **Points minimum par feuille**
        -   2
        -   Le nombre minimal de points d'entraînement qu'une feuille peut contenir. Une valeur plus élevée lisse les prédictions.
    *   -   **Graine aléatoire**
        -   1234
        -   Rend les arbres reproductibles.

.. _risk-train-icar:

iCAR (modèle spatial bayésien)
""""""""""""""""""""""""""""""

Le modèle autorégressif conditionnel intrinsèque (iCAR) est une régression logistique avec un terme de plus : un *effet aléatoire spatial*, appelé rho, estimé pour chaque cellule d'une grille grossière posée sur la zone. Rho capte ce que les variables explicatives n'expliquent pas et que partagent les cellules voisines, par exemple une région où la déforestation est plus forte que ne le laissent attendre ses routes et ses pentes. Le modèle est bayésien : il est ajusté par échantillonnage de Monte-Carlo par chaînes de Markov (MCMC) avec la bibliothèque ``forestatrisk``. C'est la famille la plus lente à entraîner.

Données d'entraînement : comme pour le GLM. Sortie : une carte de probabilité de déforestation à l'étape `Inférence <risk-inference_>`_, les coefficients avec leurs intervalles de crédibilité, et un raster de rho interpolé sur une grille fine.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Paramètre
        -   Valeur par défaut
        -   Rôle
    *   -   **Formule du modèle**
        -   D'après le jeu de données
        -   Voir `La formule du modèle <risk-train-formula_>`_. Le terme spatial ``cell`` est ajouté par l'application.
    *   -   **Taille de cellule (km)**
        -   10
        -   Le côté des cellules carrées de la grille spatiale. Chaque cellule reçoit son propre rho, lié à ses voisines.
    *   -   **Itérations MCMC**
        -   4000
        -   Les itérations d'échantillonnage conservées après le rodage. Davantage d'itérations améliorent les estimations et prennent plus de temps.
    *   -   **Itérations de rodage**
        -   4000
        -   Les premières itérations, écartées pour que l'échantillonnage se stabilise avant d'être enregistré. Le temps d'entraînement croît avec la somme des deux.
    *   -   **Facteur d'éclaircissement**
        -   1
        -   Conserve une itération sur tant. 1 les conserve toutes.
    *   -   **Variance a priori (rho)**
        -   -1
        -   La variance a priori de l'effet spatial. -1 utilise un a priori uniforme.
    *   -   **Valeur initiale bêta**
        -   -99
        -   La valeur de départ des coefficients. -99 les fait partir des estimations d'une régression logistique ; toute autre valeur les fait tous partir de cette valeur.
    *   -   **Graine aléatoire**
        -   1234
        -   Rend l'échantillonnage reproductible.
    *   -   **Taille de cellule d'interpolation**
        -   0.1
        -   La taille de cellule, en kilomètres, à laquelle le rho ajusté est interpolé pour son raster de sortie.

.. shot: train-form-icar-warning | The "New model" dialog with Model = iCAR (Bayesian Spatial), Dataset = calibration and Sample = sample_2001_2010, showing the orange warning "Training this iCAR model could take about 12 min, mostly because of subj (34 categories; about 11× faster without it). …" between the Sample field and the Model name. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/train-form-icar-warning.png
    :alt: La boîte de dialogue Nouveau modèle pour iCAR avec l'avertissement sur un entraînement long

.. attention::

    Chaque catégorie d'une couche catégorielle ajoute un coefficient, et le temps d'entraînement d'iCAR croît avec le carré du nombre de coefficients. Quand l'application estime que l'entraînement prendrait plus de dix minutes, et qu'écarter une couche catégorielle le réduirait au moins de moitié, la boîte de dialogue affiche un avertissement tel que "L'entraînement de ce modèle iCAR pourrait prendre environ 3 h, surtout à cause de subj (106 catégories ; environ 40× plus rapide sans elle). …". L'entraînement n'est pas bloqué. Pour le raccourcir, dupliquez le jeu de données à l'étape `Jeu de données <risk-dataset_>`_ et retirez cette couche, ou supprimez son terme ``C()`` de la formule sous **Paramètres avancés**. L'estimation utilise le nombre de points d'échantillonnage, la formule et les deux nombres d'itérations ; elle est approximative.

.. _risk-train-details:

Détails et statistiques du modèle
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Sélectionnez l'icône d'information (**Détails**) d'une ligne "prêt". La boîte de dialogue, intitulée d'après le nom du modèle, a deux onglets. **Fermer** la ferme.

.. shot: train-details-config | The details dialog of glm_v1 on the Configuration tab: Model, Dataset, Sample and Model name shown as read-only fields, and the Advanced parameters panel open with the Model formula, Solver, Max iterations and Random seed. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/train-details-config.png
    :alt: L'onglet Configuration des détails d'un modèle

**Configuration** affiche, en lecture seule, ce avec quoi le modèle a été entraîné, selon la disposition du formulaire **Nouveau modèle** : **Modèle**, **Jeu de données**, **Échantillon**, les **Variables**, **Nom du modèle** et, sous **Paramètres avancés**, la formule et les paramètres. Rien ne peut être modifié : pour changer un réglage, entraînez un autre modèle.

**Statistiques** affiche ce que l'entraînement a mesuré. L'onglet commence par une rangée de vignettes, suivie d'un tableau ou d'un graphique qui dépend de la famille.

.. attention::

    Toutes les statistiques décrivent l'ajustement aux données d'entraînement, comme le rappelle la note au bas de l'onglet : "* Ajustement d'entraînement — mesuré sur les échantillons mêmes qui ont servi à ajuster le modèle. Pour la précision de la carte, lancez une évaluation." Elles ne disent pas quelle est la précision de la carte : c'est l'objet de l'étape `Évaluation <risk-evaluation_>`_.

Les vignettes :

.. list-table::
    :header-rows: 1
    :widths: 28 18 54

    *   -   Vignette
        -   Familles
        -   Signification
    *   -   **Échantillons**
        -   GLM, RF, iCAR
        -   Le nombre de points d'échantillonnage utilisés, une fois écartés les points ayant une valeur manquante.
    *   -   **Événements**
        -   GLM, RF, iCAR
        -   Le nombre de ces points où la cible vaut 1 (la forêt a été perdue), suivi entre parenthèses du plan d'échantillonnage : sa stratégie, sa répartition quand il en a une, et son nom. Dans un échantillon équilibré, cette part est fixée par le plan : ce n'est pas la part de la déforestation dans le paysage.
    *   -   **Déviance**
        -   GLM, RF, iCAR
        -   L'écart entre les probabilités ajustées et les 0 et 1 observés aux points d'entraînement (deux fois la somme de la perte logarithmique) : plus elle est faible, meilleur est l'ajustement. Ne la comparez qu'entre des modèles entraînés sur le même jeu de données et le même échantillon. Pour iCAR, l'intervalle de crédibilité à 95 % suit entre parenthèses.
    *   -   **Déviance expliquée vs modèle nul**
        -   iCAR
        -   La part de la déviance d'un modèle sans aucune variable explicative (qui prédit la même probabilité partout) que le modèle supprime.
    *   -   **Seuil de distance (m)**
        -   JNR, MW
        -   La distance à la lisière forestière trouvée par l'entraînement.
    *   -   **Déforestation en deçà du seuil (%)**
        -   JNR, MW
        -   La part de la déforestation de la période située en deçà de cette distance. C'est la première valeur au-dessus du paramètre **Seuil de déforestation (%)**.
    *   -   **Total déboisé (ha)**
        -   JNR, MW
        -   La surface de forêt perdue pendant la période, d'après la couche de perte de forêt.
    *   -   **Classes de vulnérabilité**
        -   JNR
        -   Le nombre de classes de distance entre la lisière forestière et le seuil.
    *   -   **Vrho**
        -   iCAR
        -   La variance de l'effet spatial, avec son intervalle de crédibilité à 95 % entre parenthèses. Plus elle est grande, plus rho peut différer d'une cellule à la suivante.
    *   -   **Rho minimum (par cellule)**, **Rho maximum (par cellule)**, **Rho ET (par cellule)**
        -   iCAR
        -   La valeur la plus basse, la valeur la plus haute et l'écart type de rho sur les cellules de la grille spatiale (et non sur le raster interpolé). Une dispersion proche de zéro signifie que l'effet spatial ajoute peu aux variables explicatives.
    *   -   **Entraîné le**
        -   Toutes
        -   La date et l'heure de fin de l'entraînement.

Une vignette n'est affichée que si sa valeur existe. Les nombres sont écrits avec une virgule entre les milliers (par exemple "12,345").

.. _risk-train-stats-glm:

Statistiques du GLM
"""""""""""""""""""

.. shot: train-stats-glm | The details dialog of glm_v1 on the Statistics tab: the Samples, Events, Deviance and Trained at cards, the Coefficients table (Predictor, Estimate, Odds ratio, Effect with red and green bars), the "Show categorical levels separately" switch with its information icon, the two Intercept lines, the "Solver iterations" line and the training-fit note. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/train-stats-glm.png
    :alt: L'onglet Statistiques d'un GLM avec son tableau des coefficients

Le tableau **Coefficients** comporte une ligne par terme de la formule :

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Colonne
        -   Comment la lire
    *   -   **Prédicteur**
        -   Le terme, tel qu'il est écrit dans la formule (par exemple ``scale(altitude)``).
    *   -   **Estimation**
        -   Le coefficient, sur l'échelle des log-cotes. Positif : le risque augmente avec la variable explicative. Négatif : le risque diminue. Comme les variables explicatives continues sont centrées et réduites par ``scale()``, une estimation est l'effet d'un écart type de la variable explicative, et les estimations peuvent être comparées entre elles.
    *   -   **Rapport de cotes**
        -   L'exponentielle de l'estimation : le facteur par lequel la cote de la déforestation est multipliée. Au-dessus de 1, la variable explicative augmente le risque ; en dessous de 1, elle le réduit.
    *   -   **Effet**
        -   Une barre tracée à partir d'une ligne centrale : vers la droite en rouge pour une estimation positive, vers la gauche en vert pour une estimation négative. Sa longueur est relative à la plus grande estimation du tableau : les barres comparent donc les termes d'un même modèle, et non deux modèles.

Une couche catégorielle a un coefficient par catégorie, chacun comparé à une catégorie de *référence*. Le tableau affiche d'abord une telle couche sur une seule ligne, nommée avec la catégorie qu'elle représente (par exemple ``subj (= 9)``) : son contraste le plus fort. **Afficher les niveaux catégoriels séparément** liste chaque catégorie sur sa propre ligne (``subj = 9``). L'icône d'information à côté de l'interrupteur (**Lire les coefficients**) explique la règle et nomme la catégorie de référence de chaque couche.

Sous le tableau :

-   "Ordonnée à l'origine (terme de la matrice de conception) : …" et "Ordonnée à l'origine (ajustée) : …" sont deux nombres distincts : le terme constant de la formule et l'ordonnée à l'origine ajustée par le solveur.
-   "Itérations du solveur : 85 / 1000 (en dessous de la limite, cela suggère une convergence — heuristique, pas une garantie)" donne les itérations utilisées sur les **Itérations maximales**. Quand les deux nombres sont égaux, le solveur a été arrêté par la limite : entraînez à nouveau avec davantage d'itérations.

Le GLM ne donne pas d'intervalles : la taille d'une estimation ne dit pas à elle seule si l'effet est certain.

.. _risk-train-stats-rf:

Statistiques de la forêt aléatoire
""""""""""""""""""""""""""""""""""

.. shot: train-stats-rf | The details dialog of rf_v1 on the Statistics tab: the Samples, Events, Deviance and Trained at cards, the "Variable importance" header with its "exploratory" chip, the horizontal bar chart with the features sorted from the most to the least important, and the "OOB accuracy (training sample)" line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/train-stats-rf.png
    :alt: L'onglet Statistiques d'une forêt aléatoire avec son graphique d'importance des variables

**Importance des variables** est un graphique à barres où les variables explicatives sont triées de la plus importante à la moins importante, limité aux 15 premières. Une barre mesure à quel point les arbres se sont appuyés sur la variable explicative pour séparer la forêt perdue de la forêt conservée ; les barres de tous les termes totalisent 1. Pointez une barre pour lire sa valeur.

La puce **exploratoire** rappelle qu'il faut lire le graphique avec prudence. Ce type d'importance favorise les couches continues et les couches à nombreuses catégories, et il ne dit pas si une variable explicative augmente ou réduit le risque, ni qu'elle cause la déforestation.

Une couche catégorielle est affichée sous la forme d'une seule barre, la somme de ses catégories. **Afficher les niveaux catégoriels séparément** donne à chaque catégorie sa propre barre.

"Exactitude OOB (échantillon d'entraînement) : …" est l'exactitude hors sac (out-of-bag, OOB) : chaque arbre est testé sur les points d'entraînement qu'il n'a pas vus. Elle est mesurée sur l'échantillon d'entraînement et ne remplace pas une évaluation.

.. _risk-train-stats-icar:

Statistiques d'iCAR
"""""""""""""""""""

.. shot: train-stats-icar | The details dialog of icar_v1 on the Statistics tab: the Samples, Events, Deviance (with interval), Deviance explained vs. null, Vrho, Rho min, Rho max, Rho SD and Trained at cards, the Coefficients table (Predictor, Estimate, SD, CI 2.5%, CI 97.5%, Effect), the note "Posterior mean with 95% credible interval. Intervals crossing zero are muted." and the MCMC diagnostics panel open with its two lines. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/train-stats-icar.png
    :alt: L'onglet Statistiques d'un modèle iCAR avec les coefficients, les intervalles de crédibilité et les diagnostics d'échantillonnage

Le tableau **Coefficients** se lit comme celui du GLM, avec l'incertitude de chaque coefficient :

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Colonne
        -   Comment la lire
    *   -   **Prédicteur**
        -   Le terme de la formule.
    *   -   **Estimation**
        -   La moyenne des valeurs échantillonnées du coefficient, sur l'échelle des log-cotes.
    *   -   **ET**
        -   Leur écart type.
    *   -   **IC 2.5%** et **IC 97.5%**
        -   Les deux bornes de l'intervalle de crédibilité à 95 %. Quand les deux ont le même signe, le sens de l'effet est étayé par les données. Quand l'intervalle franchit zéro, il ne l'est pas.
    *   -   **Effet**
        -   La même barre que pour le GLM. Elle est grise quand l'intervalle franchit zéro.

Les couches catégorielles sont affichées comme pour le GLM. La ligne unique représente alors la plus grande estimation parmi les catégories dont l'intervalle ne franchit pas zéro, ou la plus grande de toutes quand aucune ne remplit cette condition.

L'effet spatial n'est pas dans le tableau : lisez-le dans les vignettes **Vrho** et rho.

**Diagnostics MCMC** est un panneau situé sous le tableau. Il indique si l'on peut se fier à l'échantillonnage, avec deux nombres expliqués par son icône d'information (**À propos des diagnostics MCMC**) :

-   *R-hat* compare la première et la seconde moitié de l'échantillonnage enregistré. Il est proche de 1 quand l'échantillonnage était stable ; au-dessus de 1,1, les deux moitiés diffèrent nettement.
-   L'*échantillon effectif* est le nombre de valeurs indépendantes que valent les itérations enregistrées. En dessous de 100, les bornes des intervalles sont imprécises.

Le panneau a jusqu'à deux lignes :

-   "Mélange des coefficients — pire R-hat …, plus petit échantillon effectif …." donne le pire cas sur l'ensemble des coefficients. Quand il dépasse l'une des deux limites, le panneau est ouvert avec une icône d'alerte orange et ajoute "Les chaînes des coefficients n'ont peut-être pas convergé ; interprétez les estimations ci-dessus avec prudence. Envisagez davantage d'itérations MCMC." : entraînez à nouveau avec davantage d'**Itérations MCMC**.
-   "Effet spatial (Vrho) — R-hat …, échantillon effectif …." donne la même chose pour Vrho. Vrho se mélange souvent lentement ; la ligne indique alors "L'effet spatial (Vrho) s'est mélangé lentement (…) ; son intervalle est moins fiable qu'affiché. Davantage d'itérations l'affineraient." Cela ne remet pas en cause les coefficients à lui seul.

L'application conserve ces nombres, et non les valeurs échantillonnées elles-mêmes : il n'y a pas de tracés des chaînes.

.. _risk-train-stats-rmj:

Statistiques de Référence et Fenêtre glissante
""""""""""""""""""""""""""""""""""""""""""""""

.. shot: train-stats-jnr | The details dialog of jnr_v1 on the Statistics tab: the Distance threshold (m) (330), Deforestation within (%) (99.54), Total deforested (ha), Vulnerability classes and Trained at cards, and the chart "Cumulative deforestation by distance to forest edge" with its dashed vertical line labelled with the threshold in metres. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/train-stats-jnr.png
    :alt: L'onglet Statistiques d'un modèle de référence JNR avec la courbe de déforestation cumulée

**Déforestation cumulée selon la distance à la lisière de la forêt** est une courbe : l'axe horizontal est la distance à la lisière forestière en mètres, l'axe vertical la part de la déforestation de la période située en deçà de cette distance. La ligne verticale en tirets, étiquetée avec sa valeur en mètres, est le seuil de distance. Une courbe qui monte vite signifie que la déforestation reste proche de la lisière forestière.

La courbe est lue dans le tableau des distances écrit par l'entraînement (``tab_dist.csv``). La même courbe est enregistrée sous forme d'image à côté de lui.

Réentraîner un modèle
^^^^^^^^^^^^^^^^^^^^^

Un modèle ne peut pas être modifié ni relancé depuis sa ligne. Pour entraîner avec d'autres réglages, sélectionnez **Nouveau modèle** et donnez un nouveau nom au modèle : le modèle précédent reste dans la liste, ce qui permet de comparer les deux.

Sélectionner **Ajouter** avec le nom d'un modèle existant ouvre la confirmation **Remplacer l'existant ?** ("Un modèle nommé 'glm_v1' existe déjà. L'entraînement le remplacera et supprimera ses fichiers. Cette action est irréversible."). **Remplacer** lance l'entraînement ; le modèle précédent est retiré quand le nouvel entraînement réussit, et conservé quand il échoue.

.. attention::

    Le remplacement supprime les fichiers du modèle précédent à la fin du nouvel entraînement. La table d'entraînement d'un GLM, d'une forêt aléatoire ou d'un modèle iCAR, ainsi que les rasters et le tableau des distances d'un modèle Fenêtre glissante ou JNR entraîné sur le même jeu de données, sont nommés d'après le modèle et le jeu de données, et non d'après la date : le nouvel entraînement les écrit sous les mêmes noms, et ils sont supprimés avec le modèle précédent. Pour réutiliser un nom, supprimez d'abord le modèle précédent (voir `Supprimer un modèle <risk-train-delete_>`_), puis entraînez le nouveau.

Le nom d'un modèle dont l'entraînement est encore en cours ne peut pas être réutilisé avant sa fin.

.. _risk-train-delete:

Supprimer un modèle
^^^^^^^^^^^^^^^^^^^

Sélectionnez l'icône de corbeille (**Supprimer**) du modèle. La confirmation **Supprimer le modèle ?** indique "Supprimer le modèle 'glm_v1' ? Cela le retire du projet et supprime ses fichiers. Cette action est irréversible." Sélectionnez **Supprimer** pour confirmer.

Le modèle est retiré du projet et ses fichiers sont supprimés. Les prédictions déjà faites avec lui restent dans le projet, avec leurs cartes : supprimez-les à l'étape `Inférence <risk-inference_>`_ si elles ne sont plus nécessaires. Le jeu de données et l'échantillon ne sont pas modifiés.

Fichiers écrits
^^^^^^^^^^^^^^^

Les modèles sont enregistrés dans le dossier du projet, ``module_results/spatial_risk_module/<project>/``, à raison d'un dossier par famille :

.. list-table::
    :header-rows: 1
    :widths: 24 76

    *   -   Famille
        -   Fichiers
    *   -   **Référence (JNR)**
        -   ``rmj_bm/<dataset>/tab_dist.csv`` (la déforestation cumulée par distance) et ``perc_dist_<dataset>.png`` (sa courbe).
    *   -   **Fenêtre glissante**
        -   ``rmj_mw/<dataset>/tab_dist.csv``, ``perc_dist_<dataset>.png`` et un ``ldefrate_mw_<size>.tif`` par taille de fenêtre (le taux de déforestation local).
    *   -   **GLM (Régression logistique)**
        -   ``far_glm/glm_<name>_<date>_<time>.pickle`` (le modèle ajusté) et ``samples_glm_<name>.csv`` (la table d'entraînement : les couches du jeu de données lues aux points d'échantillonnage).
    *   -   **Forêt aléatoire**
        -   ``far_rf/rf_<name>_<date>_<time>.pickle`` et ``samples_rf_<name>.csv``.
    *   -   **iCAR (modèle spatial bayésien)**
        -   ``far_icar/icar_<name>_<date>_<time>.pickle``, ``samples_icar_<name>.csv`` et ``rho_<name>_<date>_<time>.tif`` (l'effet spatial interpolé).

.. attention::

    Les fichiers d'un modèle Fenêtre glissante ou JNR sont dans un dossier nommé d'après le jeu de données, et non d'après le modèle. Deux modèles Fenêtre glissante (ou deux modèles JNR) entraînés sur le même jeu de données partagent ce dossier : le second entraînement écrase le tableau des distances et les rasters des tailles de fenêtre qu'ils ont en commun, et supprimer l'un des deux modèles supprime les fichiers des deux. Conservez un seul modèle Fenêtre glissante et un seul modèle JNR par jeu de données, avec toutes les tailles de fenêtre nécessaires.

.. _risk-train-messages:

Messages courants
^^^^^^^^^^^^^^^^^

Affichés en rouge dans la boîte de dialogue **Nouveau modèle** :

"Saisissez un nom de modèle (lettres, chiffres, - ou _)."
    Le **Nom du modèle** est vide, ou ne contient aucun des caractères autorisés.

"Un modèle nommé 'v1' est en cours d'entraînement — attendez la fin ou choisissez un autre nom."
    Un entraînement de cette famille et de ce nom est encore en cours. Attendez que sa ligne passe à "prêt", ou changez le nom.

"Sélectionnez un jeu de données valide." ou "Sélectionnez un échantillon valide."
    Rien n'est choisi dans **Jeu de données** ou **Échantillon**, ou l'élément choisi n'est plus dans le projet. Pour un échantillon, créez-en d'abord un à l'étape `Échantillonnage <risk-sampling_>`_.

"Les modèles MW et JNR ont besoin comme cible d'une couche de changement avec une année de début et de fin dans son nom (p. ex. forest_loss_2015_2020) ; '…' n'en a pas. Utilisez GLM, RF ou iCAR pour ce jeu de données."
    Le nom de la cible du jeu de données ne contient pas deux années. Choisissez un jeu de données dont la cible est une couche de changement entre deux années, ou une autre famille.

"Sélectionnez une couche pour 'Variable de forêt'."
    Un champ sous **Variables** est vide. Tous sont obligatoires.

"'Variable de forêt' = '…' n'est pas une variable explicative du jeu de données '…'."
    La couche choisie sous **Variables** appartient à un autre jeu de données : le jeu de données a été changé après le choix de la couche. Choisissez la couche à nouveau.

"La formule du modèle est encore en cours de génération — patientez un instant et réessayez."
    L'application est encore en train d'écrire la formule du jeu de données sélectionné. Sélectionnez de nouveau **Ajouter** après un instant.

"La formule doit avoir la forme '<termes cibles> ~ <termes prédicteurs>' avec exactement un '~'."
    La formule est vide, n'a pas de ``~`` ou en a plusieurs, ou n'a rien d'un côté.

"La formule n'a pas pu être analysée : …"
    La formule n'est pas une syntaxe Patsy valide, par exemple une parenthèse non fermée. La fin du message nomme le problème.

"Le membre de gauche doit inclure la cible du jeu de données '…'." ou "Seuls la cible et 'trial' sont autorisés dans le membre de gauche ; retirez : …"
    Rétablissez le membre de gauche écrit par l'application : ``I(<target>) + trial``.

"Non autorisé dans le membre de droite : … ('trial' et la cible vont à gauche ; 'cell' est ajouté automatiquement par iCAR)."
    Retirez du membre de droite les termes cités.

"Variables inconnues pour ce jeu de données : …"
    La formule nomme une couche qui n'est pas une variable explicative du jeu de données sélectionné. Corrigez le nom, ou ajoutez la couche au jeu de données à l'étape `Jeu de données <risk-dataset_>`_.

Affichés en rouge sous une ligne "échec" (sélectionnez **détails** pour le texte complet) :

"The forest-loss layer '…' is not binary: its values range from … to …, but only 0 and 1 are allowed (1 = deforested, 0 = not). …"
    La couche choisie comme **Variable de perte forestière** n'est pas une couche 0/1 : par exemple une couche avec une valeur par période, un pourcentage, ou une valeur de remplissage qui n'est pas déclarée comme nodata du raster. Choisissez une couche binaire de perte de forêt.

"The forest-loss layer '…' has no deforested pixels: no pixel holds the value 1, so there is nothing to train on. …"
    Vérifiez que la bonne couche et la bonne période ont été choisies.

"Increase maximal distance defined in argument 'dist_bins'."
    Pour un modèle JNR ou Fenêtre glissante : le **Seuil de déforestation (%)** n'est pas atteint à moins de 5000 m de la lisière forestière, la plus grande distance que l'application explore. Entraînez à nouveau avec un seuil plus bas, et vérifiez que la **Variable de lisière forestière** est bien la distance à la lisière forestière au début de la période.

"'win_size' must be an odd number." ou "'win_size' must be lower or equal to 'blk_rows'."
    Une valeur de **Tailles de fenêtre (px, séparées par des virgules)** est paire, ou plus grande que **Lignes par bloc**. Corrigez la liste, ou augmentez **Lignes par bloc**.

"Layer '…' was harmonized before the app stored the categories of categorical layers. Harmonize it again in the Harmonization step."
    Une variable explicative catégorielle du jeu de données n'a pas de catégories enregistrées. Harmonisez la couche à nouveau à l'étape `Harmonisation <risk-harmonization_>`_, puis entraînez à nouveau.

"Erreur inconnue"
    L'entraînement a échoué sans texte d'erreur. Entraînez à nouveau ; si l'échec se répète, vérifiez les couches du jeu de données dans les étapes précédentes.

Affichés dans l'onglet **Statistiques** :

"Lecture des statistiques dans le fichier du modèle enregistré…"
    Le modèle a été entraîné avant que l'application n'enregistre de statistiques : l'application lit ce qu'elle peut dans les fichiers du modèle. Rien n'est modifié dans le projet.

"Aucune statistique enregistrée pour ce modèle. Il a été entraîné avant que les statistiques ne soient consignées et rien de récupérable n'a été trouvé sur le disque."
    Entraînez le modèle à nouveau pour obtenir ses statistiques. Pour un modèle iCAR, l'onglet ajoute "Les intervalles de crédibilité nécessitent les tirages de la loi a posteriori, qui n'ont pas été conservés — réentraînez le modèle pour les calculer."

"Le tableau des distances (tab_dist.csv) n'est plus sur le disque — réentraînez le modèle pour le régénérer."
    Le fichier dont dépend la courbe de distance d'un modèle JNR ou Fenêtre glissante a été supprimé, par exemple avec un autre modèle entraîné sur le même jeu de données. Entraînez le modèle à nouveau pour retrouver la courbe.

.. _risk-inference:

Inférence
---------

Un modèle entraîné est un ensemble de règles ; une *prédiction* est la carte que ces règles donnent pour une date. L'étape **Inférence** applique un modèle de l'étape `Entraîner <risk-train_>`_ aux couches d'un `jeu de données <risk-dataset_>`_ et écrit une *carte de risque* : un raster dont chaque pixel porte un risque relatif de l'événement de la cible du jeu de données (la déforestation, par exemple), à partir de 1 (le plus faible). Le jeu de données fixe la date : appliquez le modèle au jeu de données de la période de calibration pour le vérifier, à celui d'une période ultérieure pour le valider, ou aux couches les plus récentes pour établir une prévision.

L'étape importe aussi une carte de risque produite en dehors de l'application, afin de l'afficher sur la carte et de la noter dans `Évaluation <risk-evaluation_>`_ à côté des prédictions de l'application.

L'étape reste verrouillée tant que le projet n'a pas de modèle. D'ici là, son onglet indique "Entraînez d'abord un modèle".

.. shot: inference-list | The Inference step of the demo project martinique: the description line, the New prediction button and the Predictions (8) table (jnr_v1__calibration, mw_v1__calibration, which holds the two windows, then the calibration and validation predictions of glm_v1, rf_v1 and icar_v1), each row with its dataset under the name, its model chip, the "ready" status and the map / Details / Delete icons; one row shown on the map. Crop to the step panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/inference-list.png
    :alt: L'étape Inférence avec trois prédictions

La liste des prédictions
^^^^^^^^^^^^^^^^^^^^^^^^

Sous le bouton **Nouvelle prédiction**, le tableau **Prédictions** compte une ligne par prédiction. Une exécution de fenêtre glissante qui a écrit plusieurs cartes (une par taille de fenêtre) occupe une seule ligne. Une liste vide indique "Aucune prédiction pour l'instant — lancez un modèle ci-dessus."

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Élément de la ligne
        -   Description
    *   -   **Nom**
        -   Le nom de la prédiction et, en dessous, le jeu de données sur lequel elle a été calculée. Un raster importé affiche "imported" à la place du jeu de données.
    *   -   **Modèle**
        -   Le modèle qui a produit la carte. Pour un raster importé, le nom sous lequel il a été importé.
    *   -   **Statut**
        -   "en cours" pendant le calcul ou l'import de la carte, "prêt" une fois qu'elle est enregistrée dans le projet, ou "échec". Une ligne en échec affiche son erreur en rouge en dessous ; lorsque le texte est tronqué, sélectionnez **détails** pour le lire en entier.
    *   -   **Afficher sur la carte** / **Retirer de la carte**
        -   Ajoute la prédiction à la carte, ou l'en retire (voir `Afficher une prédiction sur la carte <risk-inference-map_>`_). Pendant la préparation de la couche, l'icône est un sablier.
    *   -   **Détails**
        -   Ouvre un résumé en lecture seule de la façon dont la prédiction a été produite (voir `Détails d'une prédiction <risk-inference-details_>`_).
    *   -   **Supprimer**
        -   Supprime la prédiction (voir `Supprimer une prédiction <risk-inference-delete_>`_).
    *   -   **Modifier**
        -   Uniquement sur une ligne en échec : rouvre le formulaire avec les valeurs de l'exécution qui a échoué. L'ajouter à nouveau lance une nouvelle exécution et retire la ligne en échec.
    *   -   **Ignorer**
        -   Uniquement sur une ligne en échec : retire la ligne de la liste. Rien n'est supprimé du projet.

Une ligne en cours n'a aucune action : une exécution ne peut pas être arrêtée une fois lancée. Chaque exécution apparaît aussi sous forme de notification de tâche, intitulée "Prédiction : … sur …" pour l'exécution d'un modèle ou "Importation de la prédiction '…'" pour un import.

.. _risk-inference-new:

Créer une prédiction
^^^^^^^^^^^^^^^^^^^^

.. shot: inference-form-model | The "New prediction" dialog with Source = Run a model, Trained model = glm_v1, Dataset = validation, Mask layer = forest_tmf (2010), and the Prediction name glm_v1__validation__forest_tmf_2010 suggested from them with its "Will be saved as '…'." line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/inference-form-model.png
    :alt: La boîte de dialogue Nouvelle prédiction réglée pour lancer un modèle GLM

1.  Sélectionnez **Nouvelle prédiction**.
2.  Laissez **Source** sur **Lancer un modèle**.
3.  Choisissez le **Modèle entraîné**, puis le **Jeu de données** auquel l'appliquer.
4.  Renseignez les champs qui dépendent du modèle (voir le tableau ci-dessous) : **Couche de masque** pour un modèle GLM, Forêt aléatoire ou iCAR, **Tailles de fenêtre** pour un modèle de fenêtre glissante.
5.  Vérifiez le **Nom de la prédiction**, puis sélectionnez **Ajouter**.

La boîte de dialogue se ferme et la nouvelle ligne apparaît dans la liste avec le statut "en cours". Plusieurs prédictions peuvent s'exécuter en même temps.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Champ
        -   Rôle
        -   Valeur par défaut et limites
    *   -   **Source**
        -   **Lancer un modèle** calcule une carte avec un modèle du projet. **Importer un raster** récupère une carte produite ailleurs (voir `Importer une carte de risque <risk-inference-import_>`_).
        -   **Lancer un modèle**.
    *   -   **Modèle entraîné**
        -   Le modèle qui calcule la carte de risque.
        -   Obligatoire. Liste les modèles de l'étape `Entraîner <risk-train_>`_.
    *   -   **Jeu de données**
        -   Le jeu de données aux couches duquel le modèle est appliqué. Il fixe la date de la carte : le modèle lit les variables explicatives du jeu de données, et les modèles de référence (JNR) et de fenêtre glissante lisent aussi sa cible.
        -   Obligatoire. Le jeu de données doit avoir une cible et contenir toutes les variables que le modèle utilise, sous les mêmes noms qu'à l'entraînement.
    *   -   **Tailles de fenêtre**
        -   Uniquement pour un modèle de fenêtre glissante : les tailles de fenêtre entraînées à exécuter, affichées sous forme de pastilles telles que "5×5". Chaque fenêtre sélectionnée écrit sa propre carte de risque.
        -   Toutes les fenêtres du modèle. Au moins une.
    *   -   **Couche de masque**
        -   Uniquement pour un modèle GLM, Forêt aléatoire ou iCAR : un raster harmonisé qui limite la zone où le modèle prédit. Les pixels où ce raster vaut 0 ou est sans données ne reçoivent aucune valeur de risque. Le choix habituel est le couvert forestier au début de la période, afin que seule la forêt reçoive un risque. **Aucun masque (prédire partout)** prédit sur tous les pixels où toutes les variables explicatives ont des données.
        -   Obligatoire : choisissez une couche ou **Aucun masque (prédire partout)**. Lorsque le projet compte exactement une couche de couvert forestier Hansen, elle est présélectionnée ; sinon, le champ est vide au départ. Tous les rasters harmonisés sont proposés, sauf les cibles de déforestation qui couvrent un intervalle d'années.
    *   -   **Nom de la prédiction**
        -   Le nom de la prédiction dans les listes et dans ses fichiers.
        -   Proposé à partir du modèle, du jeu de données et (pour un modèle avec masque) du masque, reliés par deux tirets bas ; une exécution sans masque se termine par ``nomask``. Les lettres, les chiffres, ``-`` et ``_`` sont conservés ; tout autre caractère devient ``_``. La ligne sous le champ indique le nom sous lequel la prédiction est enregistrée.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/mask.gif
    :alt: Un modèle appliqué sans masque donne un risque à chaque pixel où ses variables explicatives ont des données, y compris les terres déjà déboisées et la ville ; avec la forêt au début de la période comme masque, seuls les pixels de forêt reçoivent un risque et les autres aucun

Pour un modèle de fenêtre glissante, la prédiction est enregistrée une fois par fenêtre, avec ``_w`` et la taille de la fenêtre ajoutés au nom (par exemple ``mw_v1__validation_w5`` et ``mw_v1__validation_w11``) ; la ligne sous le nom les énumère toutes.

Lorsque le nom est déjà utilisé, la ligne sous le champ prévient que la création le remplacera, et **Ajouter** demande une confirmation (**Remplacer l'existant ?**) avant d'écraser le raster existant. Un nom utilisé par une prédiction encore en cours est refusé. Pour conserver les deux cartes, saisissez un autre nom.

Ce que chaque modèle attend du jeu de données
"""""""""""""""""""""""""""""""""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Modèle
        -   Ce que l'exécution lit
    *   -   GLM, Forêt aléatoire
        -   Les variables explicatives du jeu de données citées dans la formule du modèle. La cible du jeu de données ne fournit que la grille de la sortie.
    *   -   iCAR
        -   Les mêmes, plus le raster des effets aléatoires spatiaux (rho) écrit à l'entraînement. Ce raster est plus grossier que la grille du projet : à la prédiction, il est rééchantillonné sur chaque pixel par interpolation bilinéaire et ajouté au prédicteur linéaire du modèle.
    *   -   Référence (JNR)
        -   La cible du jeu de données (la déforestation pendant la période du jeu de données) et les trois couches choisies à l'entraînement : la forêt au début de la période, la distance à la lisière forestière et les sous-juridictions. Le jeu de données doit contenir des couches portant ces noms.
    *   -   Fenêtre glissante
        -   La cible du jeu de données, les couches de forêt et de distance à la lisière forestière choisies à l'entraînement, ainsi que les taux de déforestation locaux calculés à l'entraînement pour chaque fenêtre.

Les modèles de référence (JNR) et de fenêtre glissante calculent une table des taux de déforestation sur la période du jeu de données ; ils ont donc besoin de la durée de cette période. L'application la lit dans le nom de la cible du jeu de données, comme la différence entre les deux premières années à quatre chiffres qu'il contient (``…_2010_2020`` donne dix ans). La cible doit être une couche binaire : 1 pour déforesté, 0 pour non déforesté.

.. _risk-inference-output:

Ce qu'une exécution écrit
^^^^^^^^^^^^^^^^^^^^^^^^^

Chaque prédiction est un GeoTIFF mono-bande de nombres entiers de 1 à 65535 sur la grille du projet, avec 0 comme valeur sans données. Plus la valeur est élevée, plus le risque est grand. L'application n'écrit pas de raster de probabilité séparé : les valeurs ci-dessous sont la seule sortie.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Modèle
        -   Valeurs de la carte de risque
        -   Fichiers, dans le dossier du projet
    *   -   GLM, Forêt aléatoire, iCAR
        -   La probabilité de déforestation prédite, étirée linéairement de 0–1 à 1–65535 (une probabilité d'un sur un million ou moins donne 1, une probabilité de 1 donne 65535). 0 là où une variable explicative n'a pas de données ou là où le masque exclut le pixel.
        -   ``far_glm``, ``far_rf`` ou ``far_icar``, puis un dossier au nom de la prédiction, puis ``<dataset>.tif``.
    *   -   Référence (JNR)
        -   Des classes de vulnérabilité par sous-juridiction : le numéro de la classe multiplié par 1000, plus le numéro de la sous-juridiction, de 1001 à 30999. Les classes suivent la distance à la lisière forestière (intervalles fixés à l'entraînement). 0 en dehors de la forêt au début de la période.
        -   ``rmj_bm``, puis un dossier au nom de la prédiction, puis ``prob_bm_<dataset>.tif`` et ``defrate_cat_bm_<dataset>.csv``.
    *   -   Fenêtre glissante
        -   Le taux de déforestation local calculé à l'entraînement pour cette fenêtre, en classes de 1 à 65535. Les pixels plus éloignés de la lisière forestière que le seuil de distance trouvé à l'entraînement reçoivent la classe 1, la plus basse. 0 en dehors de la forêt au début de la période.
        -   ``rmj_mw``, puis un dossier au nom de la prédiction, puis un dossier au nom du jeu de données, puis ``prob_mw_<window>_<dataset>.tif`` et ``defrate_cat_mw_<window>_<dataset>.csv`` pour chaque fenêtre.

Les exécutions des modèles de référence (JNR) et de fenêtre glissante écrivent aussi une *table des taux de déforestation* à côté de chaque carte (``defrate_cat_*.csv``), avec une ligne par classe de la carte. C'est elle que lit l'`Allocation de la déforestation <risk-allocation_>`_ pour convertir la carte en hectares. Ses colonnes :

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Colonne
        -   Contenu
    *   -   ``cat``
        -   La classe (la valeur de pixel de la carte de risque).
    *   -   ``nfor``
        -   Les pixels de la classe qui étaient de la forêt au début de la période du jeu de données.
    *   -   ``ndefor``
        -   Les pixels de la classe déforestés pendant la période.
    *   -   ``rate_obs``
        -   Le taux annuel de déforestation observé de la classe : 1 − (1 − ``ndefor``/``nfor``) élevé à la puissance 1/années.
    *   -   ``rate_mod``
        -   Le taux relatif donné par le modèle. Fenêtre glissante : le numéro de la classe ramené linéairement à un taux compris entre un sur un million et 1, et 0 pour la classe 1. Référence (JNR) : ``ndefor``/``nfor``.
    *   -   ``rate_abs``
        -   ``rate_mod`` multiplié par un facteur de correction unique pour toute la carte, choisi de sorte que les taux appliqués à la forêt de chaque classe redonnent la déforestation totale observée pendant la période.
    *   -   ``time_interval``, ``pixel_area``
        -   La durée de la période en années, et la surface d'un pixel en hectares.
    *   -   ``defor_dens``
        -   La déforestation attendue par pixel et par an, en hectares : ``rate_abs`` × ``pixel_area`` / ``time_interval``.

La table du modèle de référence (JNR) ne liste que les classes qui contiennent de la forêt. Une exécution GLM, Forêt aléatoire ou iCAR n'écrit pas de table de ce type ; l'`Évaluation <risk-evaluation_>`_ en calcule une pour chaque carte qu'elle note.

.. _risk-inference-import:

Importer une carte de risque
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: inference-form-import | The "New prediction" dialog with Source = Import a raster, a GeoTIFF picked in Select raster file, Value scale = Probability 0..1 (rescaled to 1..65535), the "What the import expects" list, and the Prediction name suggested from the file name with its "Will be saved as '…'." line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/inference-form-import.png
    :alt: La boîte de dialogue Nouvelle prédiction réglée pour importer un raster

Une carte de risque produite en dehors de l'application (par exemple avec le plugin deforisk dans QGIS) devient une prédiction du projet. Le projet doit d'abord avoir son raster de référence, défini à l'étape `Harmonisation <risk-harmonization_>`_ : l'import est placé sur cette grille.

1.  Sélectionnez **Nouvelle prédiction**, puis choisissez **Importer un raster** dans **Source**.
2.  Dans **Sélectionner le fichier raster**, choisissez le fichier dans votre dossier SEPAL.
3.  Choisissez l'**Échelle des valeurs** du fichier.
4.  Vérifiez le **Nom de la prédiction**, puis sélectionnez **Ajouter**.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Champ
        -   Rôle
        -   Valeur par défaut et limites
    *   -   **Sélectionner le fichier raster**
        -   La carte de risque à importer.
        -   Un GeoTIFF (``.tif`` ou ``.tiff``) avec exactement une bande numérique et un système de coordonnées de référence. Projection et taille de pixel quelconques : le fichier est reprojeté sur la grille du projet avec un rééchantillonnage au plus proche voisin.
    *   -   **Échelle des valeurs**
        -   La façon dont les valeurs du fichier sont lues. **Probabilité 0..1 (remise à l'échelle 1..65535)** : les valeurs sont des probabilités et sont étirées vers l'échelle de l'application, comme la sortie d'un GLM. **Échelle de risque 1..65535 (utilisée telle quelle)** : les valeurs sont déjà sur l'échelle de l'application ; elles sont arrondies à des nombres entiers et conservées.
        -   Obligatoire, sans valeur par défaut. Les valeurs du fichier doivent correspondre à l'échelle choisie (voir `Messages courants <risk-inference-messages_>`_).
    *   -   **Nom de la prédiction**
        -   Le nom de la carte importée dans les listes.
        -   Proposé à partir du nom du fichier. Les espaces deviennent des traits d'union ; les caractères autres que les lettres, les chiffres, ``.``, ``-`` et ``_`` sont supprimés. Un import ne remplace jamais une prédiction : lorsque le nom est pris, ``-2``, ``-3`` et ainsi de suite est ajouté, et la ligne sous le champ indique le nom que reçoit l'import.

Lecture des valeurs :

-   Les pixels qui portent la valeur sans données du fichier, et les pixels hors de l'emprise du fichier, sont exclus de la carte.
-   Sur l'échelle de risque, 0 signifie sans données.
-   Sur l'échelle de probabilité, 0 est une valeur réelle, la probabilité la plus faible, et elle est conservée (elle devient 1).
-   Une valeur plus élevée doit signifier un risque plus élevé.

Le fichier est contrôlé en deux temps. Lorsque **Ajouter** est sélectionné, la boîte de dialogue vérifie qu'il s'ouvre, qu'il a une seule bande et un système de coordonnées de référence ; un problème s'affiche en rouge dans la boîte de dialogue, qui reste ouverte. La plage de valeurs est contrôlée ensuite, par la ligne en cours, car il faut lire tout le fichier : un fichier qui ne correspond pas à l'échelle choisie donne une ligne en "échec" avec le motif. Utilisez **Modifier** sur cette ligne pour changer l'échelle ou le fichier.

La carte importée est écrite dans le dossier ``imported_predictions`` du projet, sous la forme d'un raster de même nature que les prédictions de l'application. Le fichier d'origine n'est pas modifié.

.. _risk-inference-map:

Afficher une prédiction sur la carte
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: inference-map | The map of the demo project with a GLM prediction shown: the green-orange-red-black risk ramp over Martinique and the legend "Deforestation risk" with its "Lower risk" and "Higher risk" ends. Include the Predictions row with its map icon on. Crop to the map and the row.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/inference-map.png
    :alt: Une prédiction affichée sur la carte avec sa légende

Sélectionnez **Afficher sur la carte** sur une ligne "prêt". La première fois, l'application peut construire une copie à résolution réduite du raster pour le dessiner rapidement, ce qui prend un moment sur une grande zone : l'icône est un sablier jusqu'à ce que la couche soit sur la carte. Sélectionnez **Retirer de la carte** pour l'enlever. Une ligne de fenêtre glissante ajoute ou retire toutes ses cartes ensemble. La vue de la carte ne bouge pas : zoomez vous-même sur la zone d'intérêt.

Les couleurs sont fixes pour chaque type de modèle, afin que deux cartes du même type se comparent directement. Toutes les rampes vont du vert au noir en passant par l'orange et le rouge ; elles diffèrent par les valeurs où les couleurs changent :

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Prédiction
        -   Rampe de couleurs
    *   -   GLM, Forêt aléatoire, iCAR, raster importé
        -   Vert à 1, orange à 39322, rouge à 52429, noir à 65535 (probabilités d'environ 0 ; 0,6 ; 0,8 et 1).
    *   -   Référence (JNR)
        -   Vert foncé à 1001, vert à 2000, orange à 10000, rouge à 20000, noir à 30999 : la couleur suit la classe de vulnérabilité.
    *   -   Fenêtre glissante
        -   Vert foncé à 1, vert à 2, orange à 200, rouge à 2000, noir à 65535 : l'essentiel de la rampe est consacré aux classes basses, où se trouvent la plupart des pixels.

Les pixels sans valeur (0) sont transparents.

La légende de la carte s'intitule **Risque de déforestation** et montre la rampe entre **Risque plus faible** et **Risque plus élevé**. Elle ne porte aucun nombre, car les valeurs de pixel sont relatives. Lorsque plusieurs couches sont sur la carte, la légende liste la prédiction sous son nom ; les cartes d'une ligne de fenêtre glissante sont listées une par une.

.. _risk-inference-details:

Détails d'une prédiction
^^^^^^^^^^^^^^^^^^^^^^^^

Sélectionnez **Détails** sur une ligne "prêt" pour ouvrir une boîte de dialogue en lecture seule, intitulée du nom de la prédiction, qui indique comment la carte a été produite. Les valeurs ont été enregistrées avec la prédiction au moment de son écriture : elles restent les mêmes si le modèle est ensuite réentraîné, renommé ou supprimé.

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Élément
        -   Contenu
    *   -   **Source** et **Créée le**
        -   **Lancer un modèle** ou **Importer un raster**, et la date et l'heure de l'exécution.
    *   -   **Modèle**
        -   Le type de modèle (**Modèle entraîné**), son **Nom du modèle** et les choix faits dans le formulaire : **Couche de masque** pour une exécution GLM, Forêt aléatoire ou iCAR, **Tailles de fenêtre** pour une exécution de fenêtre glissante. **Paramètres avancés** déplie la **Formule du modèle** et les paramètres avec lesquels le modèle a été entraîné.
    *   -   **Jeu de données**
        -   Le **Jeu de données** auquel le modèle a été appliqué, sa **Cible** et ses **Variables explicatives**.
    *   -   **Sortie**
        -   Le chemin du raster (**Raster de sortie**), ou une ligne par fenêtre (par exemple **Fenêtre 5**) pour une exécution de fenêtre glissante.

Pour un raster importé, la boîte de dialogue indique "Ce raster a été importé ; il n'a pas été produit par un modèle de ce projet." et affiche l'**Échelle des valeurs** choisie, le **Fichier source**, son **SCR source**, sa **Résolution source**, son **Type de données source** et sa **Plage de valeurs source**, puis le **Raster de sortie**.

Sélectionnez **Fermer** pour quitter la boîte de dialogue.

.. _risk-inference-delete:

Supprimer une prédiction
^^^^^^^^^^^^^^^^^^^^^^^^

Sélectionnez **Supprimer** sur la ligne, puis confirmez dans la boîte de dialogue **Supprimer les prédictions ?**. La prédiction est retirée du projet et son raster est supprimé du disque ; une ligne de fenêtre glissante supprime les cartes de toutes ses fenêtres, et la boîte de dialogue indique combien de rasters disparaissent. Une prédiction affichée sur la carte en est d'abord retirée. Cette action est irréversible.

Les évaluations déjà enregistrées conservent leurs tableaux et leurs graphiques. Les tables des taux de déforestation écrites à côté d'une carte de référence (JNR) ou de fenêtre glissante restent sur le disque.

.. _risk-inference-messages:

Messages courants
^^^^^^^^^^^^^^^^^

"Sélectionnez un modèle entraîné valide." ou "Sélectionnez un jeu de données valide."
    Choisissez une valeur dans **Modèle entraîné** et dans **Jeu de données**.

"Attribuez une couche de masque, ou choisissez « Aucun masque »."
    Une exécution GLM, Forêt aléatoire ou iCAR exige une décision sur le masque. Choisissez une couche dans **Couche de masque**, ou **Aucun masque (prédire partout)**.

"Sélectionnez au moins une taille de fenêtre."
    Conservez au moins une pastille dans **Tailles de fenêtre**.

"Saisissez un nom de prédiction (lettres, chiffres, - ou _)."
    Le nom est vide, ou ne contient ni lettre ni chiffre.

"Une prédiction nommée '…' est en cours de génération — attendez la fin ou choisissez un autre nom."
    Une ligne en cours utilise déjà ce nom. Attendez qu'elle se termine, ou saisissez un autre nom.

"Le jeu de données « … » ne contient pas la ou les variables utilisées par le modèle « … » : …. Ajoutez-les au jeu de données avec les mêmes noms qu'à l'entraînement, ou choisissez un autre jeu de données."
    Il manque au jeu de données une variable de la formule du modèle. Ajoutez les variables citées au jeu de données à l'étape `Jeu de données <risk-dataset_>`_, sous les noms utilisés à l'entraînement, ou choisissez un jeu de données qui les contient.

"Dataset '…' has no target set."
    Donnez une cible au jeu de données à l'étape `Jeu de données <risk-dataset_>`_.

"Cannot derive time_interval from target '…'."
    Une exécution du modèle de référence (JNR) ou de fenêtre glissante lit la durée de la période dans le nom de la cible du jeu de données, qui doit contenir deux années à quatre chiffres (le début et la fin de la période). Choisissez un jeu de données dont la cible est nommée ainsi.

"The forest-loss layer '…' is not binary: its values range from … to …, but only 0 and 1 are allowed (1 = deforested, 0 = not)."
    La cible du jeu de données n'est pas une couche de déforestation 0/1. Le message énumère les causes habituelles : une couche avec une classe par période, une couche en pourcentage ou continue, ou une valeur de remplissage telle que 255 qui n'est pas déclarée comme valeur sans données.

"The forest-loss layer '…' has no deforested pixels: …"
    Aucun pixel de la cible ne porte la valeur 1. Vérifiez que la bonne couche et la bonne période ont été choisies.

"JNRBenchmarkModel requires feature '…' but it was not found in the dataset features."
    Il manque au jeu de données l'une des couches avec lesquelles le modèle de référence (JNR) a été entraîné (forêt, distance à la lisière forestière ou sous-juridictions). Le message énumère les couches que le jeu de données contient. Ajoutez la couche manquante au jeu de données sous le même nom.

"Définissez le raster de référence à l'étape d'Harmonisation avant d'importer une prédiction : l'import est reprojeté sur cette grille."
    Le projet n'a pas encore de raster de référence. Définissez-le à l'étape `Harmonisation <risk-harmonization_>`_, puis importez.

"Sélectionnez un fichier raster à importer.", "Saisissez un nom pour la prédiction importée." ou "Choisissez l'échelle des valeurs du raster."
    Renseignez le champ désigné par le message.

"The raster has … bands; a prediction must have exactly one."
    Exportez la bande de risque seule dans un GeoTIFF et importez ce fichier.

"The raster has no coordinate reference system, so it cannot be placed on the project grid. Assign a CRS to the file first."
    Attribuez le système de coordonnées de référence dans un SIG, puis relancez l'import.

"Values range from … to …, but the raster was declared as probabilities 0..1. Either pick the 1..65535 risk scale or rescale the file."
    Le fichier contient des valeurs supérieures à 1. Utilisez **Modifier** sur la ligne en échec et choisissez **Échelle de risque 1..65535 (utilisée telle quelle)**, ou ramenez le fichier à l'échelle 0–1.

"Values range from … to …, at or below 1, but the raster was declared on the 1..65535 risk scale — that is a probability raster. Pick the probability 0..1 scale instead."
    Utilisez **Modifier** sur la ligne en échec et choisissez **Probabilité 0..1 (remise à l'échelle 1..65535)**.

"Values range from … to …, above the 1..65535 risk scale. Rescale the file first."
    Remettez le fichier à l'échelle pour que sa valeur la plus élevée soit inférieure ou égale à 65535.

"The raster holds negative values (range … to …); a risk map cannot. Check that fill values are declared as the raster's nodata."
    Une valeur de remplissage telle que -9999 est lue comme une donnée. Déclarez-la comme valeur sans données du fichier, puis relancez l'import.

"The raster is constant (range … to …, every pixel is the same value); it carries no risk information."
    Vérifiez que le bon fichier et la bonne bande ont été exportés.

"Impossible d'afficher la prédiction sur la carte : …"
    La couche n'a pas pu être ajoutée ou retirée. Le texte après les deux-points donne la cause, par exemple un fichier raster qui n'est plus sur le disque.

.. _risk-evaluation:

Évaluation
----------

L'étape **Évaluation** mesure dans quelle mesure les cartes de risque correspondent à ce qui s'est passé. Elle pose une grille grossière de cellules carrées sur la zone et compare, cellule par cellule, la surface de l'événement (la déforestation, par exemple) qu'une carte prédit avec la surface observée sur une période, comme dans la validation de l'outil de cartographie du risque Jurisdictional and Nested REDD+ (JNR). Les champs et les graphiques parlent de déforestation et de forêt quel que soit l'événement (voir `Événements autres que la déforestation <risk-background-events_>`_). Toutes les cartes d'une même évaluation sont notées par rapport à la même couche observée, la *référence*, de sorte que des cartes issues de modèles et de jeux de données différents se comparent sur un pied d'égalité.

L'étape reste verrouillée tant que le projet n'a pas de prédiction. D'ici là, son onglet indique "Lancez l'inférence pour créer des prédictions".

.. shot: evaluation-list | The Evaluation step of the demo project: the description line with its information icon, the New evaluation button and the Saved evaluations (1) table with its one row (truth loss_forest_tmf_2010_2020 with "… minutes ago" under it, 9 maps, the "ready" status, the Details and Delete icons). Crop to the step panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/evaluation-list.png
    :alt: L'étape Évaluation avec deux évaluations enregistrées

La liste des évaluations
^^^^^^^^^^^^^^^^^^^^^^^^

L'icône d'information à côté de la description ouvre **À propos de l'évaluation des cartes**, un bref rappel des entrées et des quatre indices.

Sous le bouton **Nouvelle évaluation**, le tableau **Évaluations enregistrées** compte une ligne par exécution, la plus ancienne en premier. Les exécutions sont enregistrées avec le projet. Une liste vide indique "Aucune évaluation enregistrée — lancez-en une ci-dessus."

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Élément de la ligne
        -   Description
    *   -   **Référence**
        -   Le nom de la couche de référence, suivi de son année lorsqu'elle en a une. En dessous, le moment où l'exécution a été lancée : "à l'instant", "il y a 12 minutes", "il y a 3 heures", "il y a 5 jours", ou la date au-delà de 30 jours.
    *   -   **Cartes**
        -   Le nombre de cartes que l'exécution devait noter.
    *   -   **Statut**
        -   "en cours", "prêt" une fois les résultats enregistrés, ou "échec" avec l'erreur en rouge sous la ligne.
    *   -   **Détails**
        -   Ouvre les résultats (voir `Lire les résultats <risk-evaluation-results_>`_).
    *   -   **Supprimer**
        -   Supprime l'exécution (voir `Supprimer une évaluation <risk-evaluation-delete_>`_).
    *   -   **Ignorer**
        -   Uniquement sur une ligne en échec : retire la ligne de la liste.

La même référence peut être évaluée plusieurs fois : chaque exécution a sa propre ligne et conserve ses propres fichiers. Une exécution ne peut pas être arrêtée une fois lancée ; elle apparaît aussi sous forme de notification de tâche intitulée "Évaluation des prédictions (…)".

.. _risk-evaluation-new:

Créer une évaluation
^^^^^^^^^^^^^^^^^^^^

.. shot: evaluation-form | The "New evaluation" dialog of the demo project with Truth — observed deforestation = loss_forest_tmf_2010_2020, Forest at period start = forest_tmf (2010), Interval (years) = 10 with its hint, Maps to evaluate (empty = all) left empty, Cell size(s) = "50, 100", the four metrics as chips and Recompute defrate on. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/evaluation-form.png
    :alt: La boîte de dialogue Nouvelle évaluation renseignée pour la période 2010 à 2020

1.  Sélectionnez **Nouvelle évaluation**.
2.  Dans **Référence — déforestation observée**, choisissez la couche de la déforestation observée pendant la période par rapport à laquelle valider.
3.  Vérifiez **Forêt au début de la période** et **Intervalle (années)**, que l'application renseigne à partir de la référence lorsqu'elle le peut.
4.  Dans **Cartes à évaluer (vide = toutes)**, choisissez les prédictions à noter, ou laissez le champ vide pour les noter toutes.
5.  Réglez les tailles de cellule et les autres options, puis sélectionnez **Ajouter**.

L'exécution apparaît dans la liste avec le statut "en cours". Un problème dans le formulaire s'affiche en rouge dans la boîte de dialogue, qui reste ouverte.

.. list-table::
    :header-rows: 1
    :widths: 24 46 30

    *   -   Champ
        -   Rôle
        -   Valeur par défaut et limites
    *   -   **Référence — déforestation observée**
        -   Le raster de la déforestation survenue pendant la période de validation : 1 là où la forêt a été perdue, toute autre valeur ailleurs.
        -   Obligatoire. Liste toutes les couches harmonisées du projet, avec leur année lorsqu'elles en ont une.
    *   -   **Forêt au début de la période**
        -   Le couvert forestier au début de cette période : 1 pour la forêt. Il définit la forêt qui pouvait être perdue ; seule cette forêt (et les pixels perdus dans la référence) est donc prise en compte.
        -   Obligatoire, et différente de la référence. Démarre sur la première couche de couvert forestier Hansen du projet. Lorsqu'une cible de déforestation prédéfinie est choisie comme référence, le champ bascule sur la couche de forêt qui lui correspond (même définition de la forêt, année de début de la cible) si le projet la contient.
    *   -   **Intervalle (années)**
        -   La durée de la période de validation.
        -   Lu dans le nom de la référence comme la différence entre ses deux premières années à quatre chiffres ; modifiable. Un nombre entier supérieur à zéro.
    *   -   **Cartes à évaluer (vide = toutes)**
        -   Les prédictions à noter. Chaque entrée se lit ainsi : le type de modèle (avec la taille de fenêtre pour une carte de fenêtre glissante), le nom de la prédiction, puis son jeu de données.
        -   Vide, ce qui signifie toutes les prédictions du projet.
    *   -   **Taille(s) de cellule — grille grossière (pixels)**
        -   Le côté des cellules carrées de la grille, en pixels de la grille du projet. Indiquez plusieurs tailles, séparées par des virgules ou des espaces, pour voir comment les scores évoluent avec l'échelle : chaque taille ajoute une ligne par carte aux résultats.
        -   ``300``. Des nombres entiers supérieurs à zéro ; une taille saisie deux fois est utilisée une fois.
    *   -   **Métriques à afficher**
        -   Les indices affichés dans le tableau et les graphiques des résultats : MedAE, R², RMSE et wRMSE. Les quatre sont toujours calculés et enregistrés dans les fichiers ; ce champ choisit seulement ce que les résultats affichent.
        -   Les quatre. Au moins une.
    *   -   **Recalculer le taux de déforestation**
        -   Lorsque l'option est activée, la table des taux de déforestation de chaque carte est recalculée à partir de la référence. Lorsqu'elle est désactivée, une table déjà calculée pour la même carte et la même référence par une exécution antérieure est réutilisée, ce qui fait gagner du temps sur une grande zone.
        -   Activée.

Lorsque la référence est une cible de déforestation prédéfinie et que sa couche de forêt n'est pas dans le projet, une ligne sous **Forêt au début de la période** indique la couche et l'année à ajouter et à harmoniser dans `Variables <risk-variables_>`_ ("Cette cible se compare à … (…) comme forêt au début de la période : ajoutez-la et traitez-la dans Variables pour évaluer."). L'évaluation peut tout de même s'exécuter avec une autre couche de forêt, mais la forêt qu'elle compte ne correspondrait alors pas à la référence.

.. tip::

    Une cellule de 300 pixels sur une grille de 30 m mesure 9 km de côté, soit 8100 ha. De petites cellules demandent à la carte de placer la déforestation avec précision ; de grandes cellules lui demandent seulement de restituer la tendance générale. Comparez les cartes à taille de cellule égale.

.. _risk-evaluation-method:

Ce qui est calculé
^^^^^^^^^^^^^^^^^^

Pour chaque carte, l'exécution suit ces étapes :

1.  *Taux par classe.* Les pixels de la carte sont regroupés par valeur (leur classe de risque). Pour chaque classe, l'application compte les pixels qui étaient de la forêt au début de la période et ceux qui sont déforestés dans la référence. Chaque classe reçoit un taux relatif qui croît linéairement avec sa valeur, de 0 pour la valeur 1 à 1 pour la valeur 65535. Tous les taux sont ensuite multipliés par un même facteur de correction, de sorte que, appliqués à la forêt de chaque classe, ils redonnent la déforestation totale observée. La carte décide donc seulement *où* la déforestation est prédite, jamais *combien*.
2.  *Prédit et observé par cellule.* La zone est découpée en cellules carrées de la taille choisie (les cellules de la dernière ligne et de la dernière colonne peuvent être plus petites). Dans chaque cellule, la déforestation prédite est la somme, sur ses pixels, du taux corrigé de leur classe multiplié par la surface du pixel ; la déforestation observée est la surface perdue dans la référence. Les deux sont en hectares, sur toute la période. Les cellules sans forêt au début de la période sont exclues.
3.  *Indices.* Les valeurs prédites et observées des cellules restantes sont comparées à l'aide des quatre indices ci-dessous, chacun arrondi à deux décimales.

.. list-table::
    :header-rows: 1
    :widths: 14 46 40

    *   -   Indice
        -   Définition
        -   Comment le lire
    *   -   MedAE
        -   Erreur absolue médiane : la médiane, sur les cellules, de la différence absolue entre la déforestation prédite et la déforestation observée, en hectares.
        -   L'erreur d'une cellule typique. Plus il est bas, mieux c'est. Il ignore les quelques cellules aux erreurs très grandes.
    *   -   R²
        -   Le carré du coefficient de corrélation entre la déforestation prédite et la déforestation observée sur les cellules. Sans unité, de 0 à 1.
        -   La part de la variation d'une cellule à l'autre que la carte restitue. Plus il est élevé, mieux c'est. Il récompense une carte qui classe bien les cellules, même lorsque ses valeurs sont trop hautes ou trop basses.
    *   -   RMSE
        -   Racine de l'erreur quadratique moyenne : la racine carrée de la moyenne des différences au carré, en hectares.
        -   Plus il est bas, mieux c'est. Les grandes erreurs pèsent bien plus que dans le MedAE ; quelques points chauds mal prédits suffisent donc à le faire monter.
    *   -   wRMSE
        -   Le même, chaque cellule étant pondérée par sa part de la forêt au début de la période.
        -   Plus il est bas, mieux c'est. Les cellules avec peu de forêt (en bordure de la zone, ou en grande partie défrichées) comptent moins.

Du fait de la correction de l'étape 1, le total prédit sur la forêt est égal au total observé pour chaque carte. Une différence d'indices entre deux cartes est donc une différence dans l'endroit où elles placent la déforestation. Ne comparez les indices qu'entre des lignes de même taille de cellule : les erreurs en hectares augmentent avec la taille des cellules.

.. note::

    Les taux de l'étape 1 sont calculés de la même façon pour tous les types de carte, y compris les cartes de référence (JNR) et les rasters importés : la valeur du pixel est lue comme un risque relatif. Une carte dont les valeurs élevées ne signifient pas un risque élevé obtient de mauvais scores.

Une carte qui ne peut pas être notée (par exemple parce que son raster n'est plus sur le disque) est exclue des résultats sans arrêter l'exécution : vérifiez que le tableau a une ligne pour chaque carte que vous avez choisie.

.. _risk-evaluation-results:

Lire les résultats
^^^^^^^^^^^^^^^^^^

Sélectionnez **Détails** sur une ligne "prêt". Les résultats s'ouvrent dans une large boîte de dialogue, intitulée du nom de la référence, avec trois onglets : **Tableau**, **Graphiques** et **Préd. vs obs.** Sélectionnez **Fermer** pour la quitter. Une exécution dans laquelle aucune carte n'a pu être notée indique "Aucun indice enregistré pour cette exécution."

Tableau
"""""""

.. shot: evaluation-table | The results dialog of the demo evaluation on the Table tab: one line per map and cell size (nine maps, cell sizes 50 and 100, 18 lines) with the columns prediction, model, period, truth, csize_coarse_grid, csize_coarse_grid_ha, ncell, MedAE, R2, RMSE, wRMSE. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/evaluation-table.png
    :alt: L'onglet Tableau des résultats de l'évaluation

Le tableau compte une ligne par carte et par taille de cellule, triées par taille de cellule, puis par jeu de données, puis par modèle.

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Colonne
        -   Contenu
    *   -   ``prediction``
        -   L'identifiant de la carte : le modèle, le jeu de données, ``y`` suivi de l'année du jeu de données propre au modèle et, pour une carte de fenêtre glissante, la fenêtre (par exemple ``glm_v1__validation_y2001`` pour une carte du jeu de données ``validation`` produite par un modèle entraîné sur des données de 2001). La colonne ``model`` donne le nom complet de la prédiction.
    *   -   ``model``
        -   Le libellé de la carte : le type de modèle (GLM, RF, ICAR, MW avec sa fenêtre, JNR) suivi du nom de la prédiction.
    *   -   ``period``
        -   Le jeu de données sur lequel la carte a été calculée ("imported" pour un raster importé).
    *   -   ``truth``
        -   La couche de référence de l'exécution.
    *   -   ``csize_coarse_grid``, ``csize_coarse_grid_ha``
        -   Le côté des cellules en pixels, et la surface d'une cellule entière en hectares.
    *   -   ``ncell``
        -   Le nombre de cellules comparées (celles qui ont de la forêt au début de la période).
    *   -   ``MedAE``, ``R2``, ``RMSE``, ``wRMSE``
        -   Les indices choisis dans **Métriques à afficher**.

Graphiques
""""""""""

.. shot: evaluation-charts | The results dialog of the demo evaluation on the Charts tab: four bar charts, two per row, titled "MedAE (ha) ↓", "R² ↑", "RMSE (ha) ↓" and "wRMSE (ha) ↓", each with one group of bars per map (nine groups) and one bar per cell size (legend "csize 50 px", "csize 100 px"). Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/evaluation-charts.png
    :alt: L'onglet Graphiques comparant les cartes sur chaque indice

L'onglet **Graphiques** compare les cartes, avec un diagramme en barres par indice affiché, deux par rangée : "MedAE (ha) ↓", "R² ↑", "RMSE (ha) ↓" et "wRMSE (ha) ↓". La flèche donne le sens d'un meilleur score : vers le bas pour les erreurs, vers le haut pour le R².

Dans chaque graphique, l'axe horizontal énumère les cartes (le libellé de la carte, puis son jeu de données) et chaque carte a une barre par taille de cellule, dans des teintes allant du clair au foncé à mesure que les cellules grandissent. Avec plusieurs tailles de cellule, une légende les nomme ("csize 300 px") ; sélectionnez une entrée pour masquer ou afficher ses barres. Survolez une barre pour lire la carte, la valeur et la taille de cellule.

Prédit par rapport à l'observé
""""""""""""""""""""""""""""""

.. shot: evaluation-pred-obs | The results dialog of the demo evaluation on the "Pred. vs obs." tab with Cell size (pixels) = 50: the cards of the nine maps side by side, each with the model chip, the prediction name, the "dataset · target" line, the scatter titled "Grid cells of … ha" with the red dashed line and the "MedAE = … ha / R2 = … / n = 588" block, and the Download plot link; the tooltip of one point open. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/evaluation-pred-obs.png
    :alt: Les graphiques du prédit par rapport à l'observé des neuf cartes

L'onglet **Préd. vs obs.** affiche une fiche par carte, côte à côte, pour une taille de cellule. Lorsque l'exécution a plusieurs tailles de cellule, choisissez-en une dans **Taille de cellule (pixels)** ; l'onglet s'ouvre sur la plus petite.

Chaque fiche a pour en-tête le type de modèle, le nom de la prédiction et, en dessous, son jeu de données et la cible de ce jeu de données. Le graphique a un point par cellule de la grille :

-   L'axe horizontal est la déforestation observée de la cellule et l'axe vertical la déforestation prédite, toutes deux en hectares et sur la même plage.
-   La ligne rouge en tirets est la ligne d'accord parfait. Un point au-dessus est une cellule où la carte prédit plus de déforestation que ce qui a été observé ; un point en dessous, moins. Plus le nuage est resserré autour de la ligne, meilleure est la carte.
-   Le titre donne la surface d'une cellule ("Cellules de grille de … ha"), et le bloc du coin supérieur gauche rappelle le MedAE, le R² et le nombre de cellules (n) de la carte à cette taille de cellule.
-   Survolez une cellule pour lire son numéro, sa déforestation observée et prédite, sa surface de forêt au début de la période et son résidu (prédit moins observé), le tout en hectares.
-   Zoomez avec la molette de la souris ; les deux axes zooment ensemble, de sorte que la ligne garde sa pente.

Une carte de plus de 10000 cellules est allégée pour l'affichage : la zone du graphique est divisée en une grille fine de 200 par 200 carrés et un point est conservé dans chaque carré qui en contient. La forme du nuage et tous les points isolés demeurent, et les points conservés montrent leurs vraies valeurs. Une ligne sous le graphique indique alors, par exemple, "8,412 points affichés sur 25,300". Les indices et les fichiers utilisent toujours toutes les cellules.

**Télécharger le graphique**, sous chaque fiche, enregistre le graphique au format PNG, avec tous les points, le titre, la ligne 1:1 et les indices : utilisez-le dans vos rapports.

Fichiers de sortie
^^^^^^^^^^^^^^^^^^

Chaque exécution écrit ses fichiers dans son propre dossier à l'intérieur du dossier du projet : ``evaluation``, puis un dossier au nom de la référence, puis un dossier au nom de l'exécution.

.. list-table::
    :header-rows: 1
    :widths: 42 58

    *   -   Fichier
        -   Contenu
    *   -   ``indices_all.csv``
        -   Le tableau des résultats : une ligne par carte et par taille de cellule, avec les quatre indices.
    *   -   ``defrate_cat_<map>_<dataset>.csv``
        -   La table des taux de déforestation d'une carte par rapport à la référence, avec les colonnes décrites dans `Ce qu'une exécution écrit <risk-inference-output_>`_.
    *   -   ``pred_obs_<map>_<dataset>_<cell size>.csv``
        -   Une ligne par cellule : ``cell``, ``nfor_obs`` et ``ndefor_obs`` (pixels de forêt au début et de déforestation), ``nfor_obs_ha``, ``ndefor_obs_ha`` et ``ndefor_pred_ha`` (les mêmes et la prédiction, en hectares).
    *   -   ``pred_obs_<map>_<dataset>_<cell size>.png``
        -   Le graphique du prédit par rapport à l'observé.
    *   -   ``indices_<map>_<dataset>_<cell size>.csv``
        -   Les indices d'une carte à une taille de cellule.

Ici, ``<map>`` est le libellé de la colonne ``model``. La dernière exécution sur une référence copie aussi ses fichiers dans le dossier de la référence, un niveau au-dessus.

.. _risk-evaluation-delete:

Supprimer une évaluation
^^^^^^^^^^^^^^^^^^^^^^^^

Sélectionnez **Supprimer** sur la ligne, puis confirmez dans la boîte de dialogue **Supprimer l'évaluation ?**. L'exécution est retirée du projet et son propre dossier est supprimé. Les copies dans le dossier de la référence restent. Les prédictions ne sont pas modifiées. Cette action est irréversible.

Messages courants
^^^^^^^^^^^^^^^^^

"Aucune variable harmonisée — terminez d'abord les étapes précédentes."
    Le projet n'a aucune couche harmonisée à utiliser comme référence. Ajoutez et harmonisez la déforestation observée et le couvert forestier de la période de validation dans `Variables <risk-variables_>`_ et `Harmonisation <risk-harmonization_>`_.

"Aucune prédiction disponible — lancez d'abord l'inférence."
    **Nouvelle évaluation** est désactivé parce que le projet n'a plus aucune prédiction. Créez-en une dans `Inférence <risk-inference_>`_.

"Select a truth (deforestation) variable." ou "Select a forest-at-start variable."
    Renseignez **Référence — déforestation observée** et **Forêt au début de la période**.

"The forest-at-start layer must be a forest map, not the truth layer itself."
    La même couche est choisie dans les deux champs. Choisissez le couvert forestier au début de la période dans **Forêt au début de la période**.

"The interval (years) could not be read from the truth variable's name: enter the number of years it covers."
    Le nom de la référence ne contient pas deux années. Saisissez la durée de la période dans **Intervalle (années)**.

"Interval (years) must be a whole number." ou "Interval (years) must be a positive number."
    Saisissez le nombre d'années sous la forme d'un nombre entier supérieur à zéro.

"Enter at least one cell size (pixels).", "Cell size(s) must be whole numbers." ou "Cell size(s) must be positive."
    Saisissez les tailles de cellule sous la forme de nombres entiers supérieurs à zéro, séparés par des virgules ou des espaces, par exemple ``100, 300, 1000``.

"Sélectionnez au moins une métrique à afficher."
    Conservez au moins une pastille dans **Métriques à afficher**.

"Selected variable no longer exists in the project."
    Une couche choisie dans le formulaire a été retirée pendant que la boîte de dialogue était ouverte. Fermez la boîte de dialogue et recommencez.

"Aucun indice enregistré pour cette exécution."
    Aucune des cartes n'a pu être notée. Vérifiez que les rasters des prédictions existent encore (affichez-les sur la carte dans `Inférence <risk-inference_>`_) et que les couches de référence et de forêt sont les bonnes, puis relancez l'évaluation.

"Graphique interactif indisponible — affichage de l'image enregistrée à la place."
    La table des cellules à l'origine d'un graphique n'est plus sur le disque ; la fiche affiche donc le PNG enregistré. Relancez l'évaluation pour retrouver le graphique interactif.

"Fichier de figure introuvable : …"
    Ni la table des cellules ni l'image de cette carte ne sont sur le disque, par exemple parce que les fichiers ont été déplacés ou supprimés à la main. Relancez l'évaluation.

.. _risk-tools:

Outils
------

Le panneau **Outils** regroupe les outils qui se situent en dehors du flux de travail principal. Ils exploitent les résultats des étapes du flux de travail, sans les modifier. Pour l'instant, le panneau compte un seul outil, **Allocation de la déforestation**.

Pour ouvrir le panneau, sélectionnez **Outils** sur le côté gauche de la fenêtre de l'application (voir `La fenêtre de l'application <risk-window_>`_). Le panneau s'ouvre sous forme de boîte de dialogue au-dessus de la carte :

-   sur son côté gauche, une colonne étroite présente une icône par outil. Survolez une icône pour voir le nom de l'outil, et sélectionnez-la pour ouvrir l'outil ;
-   en haut, le nom de l'outil, une description d'une ligne et un bouton d'information qui ouvre un résumé de la méthode et de ses références ; et
-   en dessous, l'outil lui-même.

Le panneau n'est jamais verrouillé, mais un outil a besoin des résultats qu'il exploite : **Allocation de la déforestation** exige au moins une prédiction.

.. shot: tools-panel | The Tools dialog of the demo project with the Deforestation allocation tool: the icon column on the left, the title with its information button and description, the New allocation button and the list with its one run, allocation_1, "ready", with its map icon. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/tools-panel.png
    :alt: La boîte de dialogue Outils avec l'outil Allocation de la déforestation et deux exécutions d'allocation

.. _risk-allocation:

Allocation de la déforestation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Une carte de risque classe les pixels de forêt d'une juridiction, mais elle ne dit pas combien d'hectares une zone donnée devrait perdre. **Allocation de la déforestation** répond à cette question pour une *zone de projet* à l'intérieur de la juridiction : l'outil prend la déforestation attendue dans toute la juridiction sur une période de prévision et la répartit entre les pixels selon leur classe de risque. La somme sur les pixels de la zone de projet est la déforestation allouée au projet.

Chaque *exécution d'allocation* a besoin de :

-   une carte de risque : l'une des prédictions du projet (voir `Inférence <risk-inference_>`_) ;
-   la *table des taux de déforestation* de cette carte de risque : une ligne par classe de risque, avec le nombre de pixels de forêt et le taux de déforestation de la classe ;
-   les limites de la zone de projet ;
-   la déforestation attendue dans la juridiction, en hectares ; et
-   la durée de la période de prévision, en années.

Une exécution renvoie deux chiffres, la déforestation annuelle et la déforestation sur la période entière de la zone de projet, et, en option, une carte de la densité de déforestation.

L'outil reprend l'étape d'allocation du plugin QGIS deforisk (voir `Méthode et contexte <risk-background_>`_).

La liste des exécutions
"""""""""""""""""""""""

Sous **Nouvelle allocation**, la liste **Allocation de la déforestation** présente les exécutions enregistrées du projet et les exécutions en cours. Tant que le projet n'en a aucune, la liste indique "Aucune allocation pour le moment."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Colonne
        -   Description
    *   -   **Nom de l'exécution**
        -   Le nom de l'exécution. La ligne en dessous donne la prédiction utilisée (modèle, exécution et jeu de données), la période de prévision, la date de l'exécution et la déforestation allouée sur la période entière (par exemple "GLM · glm_v1 — calibration · 4 ans · 2026-11-26 · 1,249.6 ha").
    *   -   **Annuel**
        -   La déforestation allouée à la zone de projet par an (par exemple "312.4 ha/an"). Une exécution en cours affiche un tiret.
    *   -   **Statut**
        -   "prêt" pour une exécution enregistrée, "en cours" pendant le calcul de l'exécution et "échec" lorsqu'elle s'est arrêtée sur une erreur.

Les icônes à droite d'une ligne dépendent de son état. Survolez une icône pour voir son nom.

.. list-table::
    :header-rows: 1
    :widths: 22 18 60

    *   -   Action
        -   Affichée sur
        -   Rôle
    *   -   **Afficher sur la carte** / **Retirer de la carte**
        -   Une exécution enregistrée qui a écrit une carte de densité
        -   Ajoute la carte de densité de l'exécution à la carte, ou l'en retire. L'icône se change en sablier pendant la préparation de la couche.
    *   -   **Détails**
        -   Une exécution enregistrée
        -   Ouvre les entrées et les résultats de l'exécution (voir `La boîte de dialogue Détails <risk-allocation-details_>`_).
    *   -   **Supprimer**
        -   Une exécution enregistrée
        -   Supprime l'exécution et ses fichiers (voir `Supprimer une exécution <risk-allocation-delete_>`_).
    *   -   **Modifier**
        -   Une exécution en échec
        -   Rouvre le formulaire avec les valeurs de l'exécution en échec, pour les corriger et relancer.
    *   -   **Ignorer**
        -   Une exécution en échec
        -   Retire la ligne en échec de la liste. Rien n'est supprimé : une exécution en échec n'a pas de fichiers.

Une exécution en échec affiche son erreur en rouge sous la ligne. Sélectionnez "détails" à la fin de la ligne pour lire le message en entier. Une exécution enregistrée peut aussi afficher une ligne en rouge : c'est un avertissement sur le résultat (voir `Messages courants <risk-allocation-messages_>`_).

La carte de densité est dessinée du vert (densité la plus faible) au rouge (densité la plus élevée) en passant par le jaune, étirée entre la valeur la plus basse et la valeur la plus haute de la carte. Sa légende, **Densité de déforestation (ha/pixel/an)**, affiche ces deux valeurs.

.. note::

    Les lignes des exécutions en échec ne sont conservées que pour la session. Elles disparaissent lorsqu'un autre projet est ouvert ou que l'application est redémarrée.

.. _risk-allocation-create:

Créer une exécution d'allocation
""""""""""""""""""""""""""""""""

.. shot: tools-allocation-form | The Deforestation allocation form of the demo project, filled in: Run name "allocation_1", Risk map = "RF · rf_v1__validation__forest_tmf_2010 — validation", Deforestation-rate table = "Automatic — resolved from the prediction" with the hint "No saved table. Computed on run from the forest layer below and the period's deforestation map.", Forest at period start (rate table) = forest_tmf_2010, Project borders = District with Martinique, La Trinite and Gros-Morne selected and the hint "Boundary 116079 will be downloaded when the run starts.", Forest mask = forest_tmf_2020, Expected jurisdictional deforestation (ha) = 4000, Forecast period (years) = 10, Deforestation-density map = "Project borders only". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/tools-allocation-form.png
    :alt: Le formulaire Allocation de la déforestation avec tous les champs renseignés

Pour créer une exécution :

1.  Sélectionnez **Nouvelle allocation**.
2.  Vérifiez le **Nom de l'exécution**.
3.  Sélectionnez la **Carte de risque**.
4.  Vérifiez la ligne sous **Table des taux de déforestation** : elle nomme la table que l'exécution utilisera. Lorsque la table doit être calculée, sélectionnez la couche **Forêt au début de la période (table des taux)**.
5.  Sélectionnez les **Limites du projet**.
6.  Sélectionnez éventuellement un **Masque forestier**.
7.  Saisissez la **Déforestation juridictionnelle attendue (ha)** et la **Période de prévision (années)**.
8.  Choisissez éventuellement une **Carte de densité de déforestation**.
9.  Sélectionnez **Ajouter**.

Le formulaire est contrôlé lorsque **Ajouter** est sélectionné. Lorsqu'une valeur manque ou est incorrecte, un message rouge en bas du formulaire indique laquelle, et l'exécution ne démarre pas. Sinon, la boîte de dialogue se ferme, l'exécution apparaît dans la liste avec le statut "en cours", et une notification de tâche indique "Allocation de la déforestation pour (nom de l'exécution)". Lorsque l'exécution se termine, sa ligne passe à "prêt" et affiche ses chiffres.

**Annuler** ferme le formulaire sans rien exécuter.

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Option
        -   Rôle
    *   -   **Nom de l'exécution**
        -   Le nom de l'exécution dans la liste. Le formulaire propose ``allocation_1``, ``allocation_2`` et ainsi de suite. Obligatoire. Deux exécutions enregistrées peuvent porter le même nom : une exécution n'en remplace jamais une autre. Seul le nom d'une exécution encore "en cours" est refusé.
    *   -   **Carte de risque**
        -   La prédiction à utiliser pour l'allocation. La liste contient toutes les prédictions du projet, présentées sous la forme modèle, exécution et jeu de données, y compris les cartes de risque importées avec **Importer une prédiction** à l'étape `Inférence <risk-inference_>`_. Obligatoire. Tant que le projet n'a aucune prédiction, le formulaire indique "Aucune prédiction dans ce projet — lancez d'abord l'inférence (les cartes de risque externes s'importent là-bas)."
    *   -   **Table des taux de déforestation**
        -   L'origine de la table des taux : **Automatique — résolue à partir de la prédiction** (par défaut) ou **Fichier de table personnalisé…** (voir `La table des taux de déforestation <risk-allocation-table_>`_). L'icône d'information à l'intérieur du champ explique les choix.
    *   -   **Utiliser une autre table…**
        -   Affiché uniquement avec **Fichier de table personnalisé…**. Sélectionne un fichier .csv dans votre dossier SEPAL. Obligatoire dans ce cas.
    *   -   **Forêt au début de la période (table des taux)**
        -   Affiché uniquement lorsque la table sera calculée par l'exécution. L'un des rasters harmonisés ou dérivés du projet : le couvert forestier au début de la période du jeu de données de la prédiction. Obligatoire dans ce cas. Le formulaire le renseigne avec, dans cet ordre : la **Couche de masque** avec laquelle la prédiction a été produite, la variable de forêt d'un modèle de référence (JNR) ou de fenêtre glissante, ou la première couche de forêt Hansen parmi les variables explicatives du jeu de données. Tant qu'il est vide, l'indication affiche "Choisissez une couche pour calculer la table des taux."
    *   -   **Limites du projet**
        -   La façon dont la zone de projet est fournie (voir le tableau suivant). La valeur par défaut est **Fichier vectoriel**. Obligatoire. La ligne sous le champ nomme ce que l'exécution utilisera, ou indique "Rien de sélectionné pour l'instant — l'exécution a besoin d'une zone de projet."
    *   -   **Masque forestier**
        -   Facultatif. L'un des rasters harmonisés ou dérivés du projet. Seuls les pixels où ce raster vaut 1 reçoivent de la déforestation. Laissez-le vide lorsque la carte de risque ne couvre déjà que la forêt, comme le dit l'indication : "La carte de risque est déjà masquée par la forêt". Lorsque le projet n'a aucun raster de ce type, le champ est remplacé par "Ce projet n'a pas encore de variables raster traitées."
    *   -   **Déforestation juridictionnelle attendue (ha)**
        -   La déforestation attendue sur toute la zone couverte par la carte de risque pendant toute la période de prévision, en hectares. Obligatoire, zéro ou plus. L'application n'estime pas ce chiffre : il provient de votre niveau de référence juridictionnel.
    *   -   **Période de prévision (années)**
        -   La durée de la période de prévision. La valeur par défaut est 4. Elle doit être supérieure à zéro et peut comporter des décimales.
    *   -   **Carte de densité de déforestation**
        -   **Ne pas générer** (par défaut) n'écrit aucune carte. **Limites du projet uniquement** écrit la carte de densité sur la zone de projet. **Toute la zone d'intérêt** l'écrit sur toute la carte de risque, ce qui donne un fichier volumineux pour une grande zone à résolution fine.

Les limites du projet peuvent être fournies de cinq façons :

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   **Limites du projet**
        -   Ce qu'il faut sélectionner
    *   -   **Pays**
        -   Un pays. Sa limite est téléchargée au démarrage de l'exécution, et l'indication affiche "La limite (code) sera téléchargée au démarrage de l'exécution."
    *   -   **Région**
        -   Un pays, puis une unité administrative de premier niveau.
    *   -   **District**
        -   Un pays, une unité de premier niveau, puis une unité de deuxième niveau.
    *   -   **Fichier vectoriel**
        -   Un fichier de votre dossier SEPAL, sélectionné dans **Fichier vectoriel des limites** : .gpkg, .shp, .geojson ou .json.
    *   -   **Ressource Earth Engine**
        -   Une ressource de type table de Google Earth Engine (GEE). Toute la ressource est utilisée, ou seulement les entités qui ont une valeur donnée dans une colonne donnée : dans ce cas, la colonne et la valeur sont toutes deux obligatoires. La ressource est téléchargée au démarrage de l'exécution.

Quelle que soit la méthode, les limites doivent être des polygones dotés d'un système de coordonnées de référence (SCR), et elles doivent recouvrir la carte de risque. Elles peuvent être dans n'importe quel SCR : l'exécution les reprojette sur la carte de risque. Changer de méthode efface ce qui avait été sélectionné avec la précédente.

.. important::

    La carte de risque doit être dans un SCR projeté en mètres, car les pixels sont convertis en hectares. Une carte de risque en degrés est refusée. La grille du projet est définie à l'étape `Harmonisation <risk-harmonization_>`_.

.. _risk-allocation-table:

La table des taux de déforestation
""""""""""""""""""""""""""""""""""

La table des taux est un fichier de valeurs séparées par des virgules (CSV) avec une ligne par classe de risque. L'allocation lit quatre colonnes :

::

    cat         risk class, a whole number above zero, one row per class
    nfor        number of forest pixels of the class at the start of the period
    rate_mod    relative deforestation rate of the class
    pixel_area  area of one pixel in hectares, the same on every row

Les tables écrites par l'application ont d'autres colonnes (``ndefor``, ``rate_obs``, ``rate_abs``, ``time_interval`` et ``defor_dens``), que l'allocation ne lit pas.

Avec **Automatique — résolue à partir de la prédiction**, l'application cherche la table dans cet ordre et prend la première qu'elle trouve :

1.  pour une carte de risque importée, la table de l'exécution la plus récente de l'étape `Évaluation <risk-evaluation_>`_ qui l'incluait ;
2.  la table enregistrée avec la prédiction, pour une prédiction de référence (JNR) ou de fenêtre glissante ;
3.  la table à côté du raster d'une prédiction de fenêtre glissante ;
4.  pour les autres modèles, la table calculée par une exécution d'allocation antérieure sur la même prédiction ; et
5.  à défaut, la table est calculée au démarrage de l'exécution.

La ligne sous le champ affiche le résultat dès qu'une carte de risque est sélectionnée :

.. list-table::
    :header-rows: 1
    :widths: 40 60

    *   -   Sous le champ
        -   Signification
    *   -   **table issue de l'exécution du modèle** et un nom de fichier
        -   La table enregistrée avec une prédiction de référence (JNR) ou de fenêtre glissante. Pour une prédiction de référence (JNR), un avertissement ajoute : "This table's rates are the deforestation observed in the prediction's own period (the app applies the JNR benchmark without a model-period rate table). Override it if you have a calibration/historical table."
    *   -   **table à côté du raster** et un nom de fichier
        -   La table trouvée à côté d'un raster de fenêtre glissante.
    *   -   **table issue de l'évaluation** et un nom de fichier
        -   La table d'une carte de risque importée. Une ligne en dessous nomme l'évaluation dont elle provient : "Rates from the evaluation against (truth) (date)."
    *   -   **table que vous avez choisie** et un nom de fichier
        -   Le fichier sélectionné avec **Fichier de table personnalisé…**.
    *   -   Un nom de fichier seul
        -   Une table calculée par une exécution antérieure, réutilisée.
    *   -   "Aucune table enregistrée. Calculée au lancement à partir de la couche forestière ci-dessous et de la carte de déforestation de la période."
        -   L'exécution calcule la table. Le champ **Forêt au début de la période (table des taux)** apparaît.
    *   -   Un avertissement seul
        -   Aucune table ne peut être trouvée ni calculée. L'avertissement en donne la raison (voir `Messages courants <risk-allocation-messages_>`_).

Une table calculée est construite à partir de trois rasters : la carte de risque, la cible du jeu de données de la prédiction (la déforestation de la période) et la couche de forêt au début de la période. La durée de la période est lue dans le nom de la cible, qui doit contenir deux années à quatre chiffres (par exemple ``loss_forest_tmf_2001_2010``). La table est enregistrée à côté du raster de la prédiction sous le nom ``defrate_cat_<model>_<dataset>.csv``, et les exécutions ultérieures sur la même prédiction la réutilisent.

Utilisez **Fichier de table personnalisé…** pour allouer avec une table issue d'une autre exécution ou d'un autre outil, par exemple une table de la période de calibration pour une carte de référence (JNR). La table doit appartenir à la carte de risque : mêmes classes et même taille de pixel.

.. _risk-allocation-compute:

Comment les chiffres sont calculés
""""""""""""""""""""""""""""""""""

L'exécution suit ces étapes :

1.  Les limites sont reprojetées sur la carte de risque et la carte de risque est découpée selon ces limites. Un pixel que les limites touchent est conservé.
2.  Les pixels de la zone de projet sont comptés par classe de risque. Les pixels de valeur 0 (sans données) sont exclus. Avec un **Masque forestier**, les pixels où le masque ne vaut pas 1 sont exclus eux aussi.
3.  Les taux de la table sont mis à l'échelle de sorte que, sur tous les pixels de forêt de la table, leur somme soit égale à la déforestation juridictionnelle attendue. Chaque classe reçoit ainsi une *densité de déforestation* : les hectares qu'un pixel de cette classe devrait perdre par an.
4.  Le chiffre annuel est la somme, sur les classes, du nombre de pixels du projet multiplié par la densité de la classe. Le chiffre de la période entière est le chiffre annuel multiplié par la période de prévision.

Avec D la déforestation juridictionnelle attendue (ha), Y la période de prévision (années), A la surface de pixel de la table (ha) et i une classe de risque :

::

    rho           = D / (A * sum_i(nfor_i * rate_mod_i))
    rate_abs_i    = rate_mod_i * rho
    defor_dens_i  = rate_abs_i * A / Y            (ha per pixel per year)

    annual  (ha/yr) = sum_i(count_i * defor_dens_i)
    entire  (ha)    = annual * Y

où ``count_i`` est le nombre de pixels du projet de la classe i. Une classe de la zone de projet absente de la table reçoit une densité nulle, et l'exécution le signale par un avertissement.

Lorsque l'application calcule la table, les colonnes proviennent des comptages par classe sur la période de T années :

::

    nfor_i      = pixels of class i that are forest at the start of the period
    ndefor_i    = pixels of class i deforested during the period
    rate_obs_i  = 1 - (1 - ndefor_i / nfor_i) ^ (1 / T)
    rate_mod_i  = ((i - 2) * 999999 / 65533 + 1) * 0.000001    (0 for class 1)

Un pixel compte comme forêt au début lorsqu'il vaut 1 dans la couche de forêt ou 1 dans la couche de déforestation. ``rate_mod`` augmente en ligne droite de 0,000001 pour la classe 2 à 1 pour la classe 65535. Dans la table d'une prédiction de référence (JNR), ``rate_mod`` est la part des pixels de forêt de la classe déforestés pendant la période, ``ndefor / nfor``.

La carte de densité contient, pour chaque pixel, la densité de sa classe en ha par pixel et par an. Les pixels exclus du comptage sont sans données (-9999).

.. _risk-allocation-details:

La boîte de dialogue Détails
""""""""""""""""""""""""""""

.. shot: tools-allocation-details | The details dialog of the run allocation_1 of the demo project: the Inputs section (Risk map rf_v1__validation__forest_tmf_2010, Deforestation-rate table "computed from the dataset (forest at period start: forest_tmf_2010)", Project borders "District — …", Forest mask forest_tmf_2020, Expected jurisdictional deforestation (ha) 4000, Forecast period (years) 10) and the Results section (Annual 16.8 ha/yr, Entire period 168.5 ha, Output table, Created). Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/tools-allocation-details.png
    :alt: La boîte de dialogue des détails d'une exécution d'allocation avec ses entrées et ses résultats

Sélectionnez **Détails** sur une exécution enregistrée pour lire ce qu'elle a utilisé et ce qu'elle a trouvé. Rien ne peut y être modifié. **Fermer** ferme la boîte de dialogue.

.. list-table::
    :header-rows: 1
    :widths: 32 68

    *   -   Champ
        -   Contenu
    *   -   **Entrées**
        -
    *   -   **Carte de risque**
        -   Le nom de la prédiction, suivi de "(prédiction)". Il reste affiché même si la prédiction est supprimée par la suite.
    *   -   **Table des taux de déforestation**
        -   L'origine de la table : **table issue de l'exécution du modèle**, **table à côté du raster**, **table issue de l'évaluation**, **table que vous avez choisie** (avec le nom du fichier) ou **calculée à partir du jeu de données** (avec la couche de forêt utilisée, lorsque cette exécution a calculé la table).
    *   -   **Limites du projet**
        -   La méthode (**Pays**, **Région**, **District**, **Fichier vectoriel** ou **Ressource Earth Engine**) et ce qui a été sélectionné : le code de l'unité administrative, le nom du fichier ou la ressource.
    *   -   **Masque forestier**
        -   Le nom du fichier du masque, ou "La carte de risque est déjà masquée par la forêt" lorsque l'exécution n'en avait pas.
    *   -   **Déforestation juridictionnelle attendue (ha)**
        -   Telle que saisie.
    *   -   **Période de prévision (années)**
        -   Telle que saisie.
    *   -   **Résultats**
        -
    *   -   **Annuel**
        -   La déforestation allouée à la zone de projet par an, en ha/an.
    *   -   **Période entière**
        -   Le chiffre annuel multiplié par la période de prévision, en ha.
    *   -   **Table de sortie**
        -   Le chemin de la table de résultats de l'exécution.
    *   -   **Créé le**
        -   La date de l'exécution.

Les avertissements de l'exécution, s'il y en a, sont listés en rouge en bas.

Fichiers de sortie
""""""""""""""""""

Chaque exécution a son propre dossier dans le dossier du projet, ``allocation/<run name>_<run id>/``. L'identifiant de l'exécution est ajouté par l'application ; deux exécutions de même nom ne partagent donc jamais un dossier. Les caractères du nom autres que les lettres, les chiffres, les traits d'union et les tirets bas sont remplacés par des tirets bas.

.. list-table::
    :header-rows: 1
    :widths: 38 62

    *   -   Fichier
        -   Contenu
    *   -   ``defor_project.csv``
        -   Le résultat : deux lignes, annuel et période entière.
    *   -   ``defrate_cat_forecast.csv``
        -   La table des taux de l'exécution, avec ``rate_abs`` et ``defor_dens`` calculés pour la prévision.
    *   -   ``project_borders.gpkg``
        -   Les limites du projet telles que l'exécution les a utilisées, quelle que soit la méthode.
    *   -   ``project_borders_repro.gpkg``
        -   Les mêmes limites dans le SCR de la carte de risque.
    *   -   ``project_riskmap.tif``
        -   La carte de risque découpée selon les limites du projet.
    *   -   ``project_mask.tif``
        -   Le masque forestier sur la grille de la carte de risque découpée. Écrit uniquement avec un **Masque forestier**.
    *   -   ``deforestation_density_map.tif``
        -   La carte de densité, en ha par pixel et par an. Écrite uniquement lorsqu'une **Carte de densité de déforestation** a été demandée.

``defor_project.csv`` a trois colonnes :

::

    period,length (yr),deforestation (ha)
    annual,1,312.4
    entire,4,1249.6

Comme l'exécution conserve sa propre copie des limites, ses résultats restent lisibles lorsque le fichier ou la ressource d'origine change.

.. _risk-allocation-delete:

Supprimer une exécution
"""""""""""""""""""""""

Pour supprimer une exécution enregistrée :

1.  Sélectionnez **Supprimer** sur sa ligne.
2.  Dans la boîte de dialogue **Supprimer l'allocation**, confirmez.

L'exécution quitte le projet et son dossier est supprimé, avec la table de résultats et la carte de densité. Si la carte de densité est sur la carte, elle en est retirée. Cette action est irréversible.

La table des taux calculée à côté du raster d'une prédiction n'est pas supprimée avec l'exécution : l'exécution suivante sur cette prédiction la réutilise.

.. _risk-allocation-messages:

Messages courants
"""""""""""""""""

Dans le formulaire
##################

"Give the allocation run a name."
    Saisissez un **Nom de l'exécution**.

"Une allocation nommée (nom) est en cours d'exécution — attendez la fin ou choisissez un autre nom."
    Une exécution portant ce nom n'est pas encore terminée. Attendez, ou changez le **Nom de l'exécution**.

"Choose a risk map from the project's predictions."
    Sélectionnez une **Carte de risque**.

"Choose the rate-table file, or switch back to automatic resolution."
    **Fichier de table personnalisé…** est sélectionné et aucun fichier n'est choisi. Sélectionnez le fichier dans **Utiliser une autre table…**, ou sélectionnez **Automatique — résolue à partir de la prédiction**.

"The forecast period must be at least one year."
    La **Période de prévision (années)** est vide, nulle ou négative. Saisissez une valeur supérieure à zéro.

"Expected jurisdictional deforestation cannot be negative (hectares)."
    La **Déforestation juridictionnelle attendue (ha)** est vide ou négative. Saisissez zéro ou plus.

"Choose the project borders." / "Choose the project borders vector file." / "Choose the administrative area for the project borders." / "Choose the Earth Engine asset for the project borders."
    Les **Limites du projet** sont incomplètes : terminez la sélection de la méthode choisie.

"Choose a value for the (column) filter on the borders asset."
    Une colonne de la ressource est sélectionnée sans valeur. Sélectionnez la valeur, ou utilisez toute la ressource.

"The selected (rate table, mask, forest-at-start or project borders) file does not exist: (path)"
    Le fichier a été déplacé ou supprimé. Sélectionnez-en un autre.

"Choose the forest layer at the start of the prediction's period: the rate table will be computed from it."
    Sélectionnez la couche **Forêt au début de la période (table des taux)**.

"The rate table cannot be computed: the dataset's target (name) has no start and end year in its name (e.g. 'forest_loss_2015_2020'), so the period length is unknown. Select a rate table manually."
    La durée de la période est lue dans le nom de la cible. Sélectionnez **Fichier de table personnalisé…** et choisissez une table.

"No rate table for moving-window prediction (name): expected (file) beside the raster. Re-run inference or select a table manually." ou "No rate table recorded for JNR prediction (name). Re-run inference or select a table manually."
    La table écrite avec la prédiction est manquante. Relancez la prédiction à l'étape `Inférence <risk-inference_>`_, ou sélectionnez **Fichier de table personnalisé…**.

"Evaluate this imported map first (it has no dataset to compute a rate table from), or select a rate table manually."
    Une carte de risque importée obtient sa table à l'étape `Évaluation <risk-evaluation_>`_. Évaluez-y la carte, ou sélectionnez **Fichier de table personnalisé…**.

Sur une exécution en échec
##########################

"Rate table is missing required column(s): …"
    La table doit avoir les colonnes ``cat``, ``nfor``, ``rate_mod`` et ``pixel_area``. Les autres messages qui commencent par "Rate table" nomment la colonne à corriger : ``cat`` contient des nombres entiers supérieurs à zéro sans doublon ; les autres colonnes ne contiennent aucune valeur négative ou manquante ; et ``pixel_area`` est identique sur toutes les lignes.

"Rate table denominator sum(nfor * rate_mod) is zero: the table carries no deforestation risk, so no deforestation can be allocated."
    Toutes les classes de la table ont un taux nul ou n'ont pas de forêt. Utilisez une autre table.

"Risk-map pixel area (…) does not match the rate table's pixel_area (…): the table belongs to a different raster."
    Les deux surfaces diffèrent de plus de 1 %. Utilisez la table produite pour cette carte de risque.

"None of the project's risk classes appear in the rate table: the table does not belong to this risk map."
    Utilisez la table produite pour cette carte de risque.

"The risk map must use a projected, metre-based CRS: allocation converts pixel counts to hectares. Reproject it (e.g. to the local UTM zone) first."
    La carte de risque est en degrés. Utilisez une prédiction produite sur une grille en mètres.

"Could not crop the risk map to the project borders: they do not intersect the risk map." ou "No eligible risk-map pixels inside the project borders: the borders do not intersect the risk map (or the mask removes every pixel)."
    La zone de projet est en dehors de la carte de risque, ou le **Masque forestier** n'a aucun pixel égal à 1 à l'intérieur. Vérifiez les limites et le masque.

"The selected project borders contain no features." / "The selected project borders have no CRS, so they cannot be reprojected onto the risk map." / "The selected project borders have no usable geometry: every feature is null or empty." / "The selected project borders mix real geometry with (n) null or empty feature(s). Fix the source data before running."
    Corrigez le fichier ou la ressource, puis sélectionnez **Modifier** sur la ligne en échec et relancez.

"The project borders must be polygons; got (types). A points or lines layer cannot crop a risk map."
    Sélectionnez une couche de polygones.

"Could not fetch the boundary for administrative area (code)." ou "The Earth Engine borders export produced no file."
    La limite n'a pas pu être téléchargée. Sélectionnez **Modifier** sur la ligne en échec et relancez.

Sur une exécution enregistrée
#############################

"(n) project pixel(s) (share) carry risk classes absent from the rate table (…); they were allocated zero deforestation."
    Certaines classes de la zone de projet ne sont pas dans la table ; les chiffres sont donc inférieurs à ce qu'ils devraient être. Vérifiez que la table appartient à la carte de risque. Pour une prédiction de référence (JNR), une classe qui n'avait pas de forêt pendant la période de la table n'a pas de ligne.

"Impossible d'afficher la carte de densité de (nom) : (erreur)"
    La carte de densité n'a pas pu être ajoutée à la carte ni en être retirée. Le message en donne la cause.

.. _risk-background:

Méthode et contexte
---------------------

Ce chapitre explique les idées qui sous-tendent les étapes de l'application. Lisez-le une fois : les chapitres des étapes y renvoient.

Qu'est-ce qu'une carte de risque de déforestation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Une *carte de risque de déforestation* attribue à chaque pixel de forêt d'une zone une valeur qui classe sa probabilité d'être déforesté : plus la valeur est élevée, plus le risque est grand. La carte dit *où* la déforestation est la plus probable, pas *combien* il y en aura. La quantité vient d'ailleurs : de la déforestation observée sur une période passée (voir `Validation sur une grille grossière <risk-background-validation_>`_) ou d'un chiffre fourni par l'utilisateur (voir `Allocation <risk-background-allocation_>`_).

Les cartes de risque servent, dans la Réduction des émissions dues à la déforestation et à la dégradation des forêts (REDD+), à répartir la déforestation attendue dans une juridiction entre les zones qui la composent. Le Verified Carbon Standard (VCS) de Verra décrit cet usage dans son cadre Jurisdictional and Nested REDD+ (JNR), dans le *JNR Risk Mapping Tool* et dans l'outil *VT0007 Unplanned Deforestation Allocation (UDef-A)*.

Une carte se construit en reliant la déforestation passée à ce qui peut l'expliquer : la distance à la lisière forestière, aux routes, aux cours d'eau et aux villes, l'altitude, la pente, les aires protégées, etc. Chaque modèle de l'application apprend cette relation sur une période passée et l'applique à la forêt d'une date ultérieure. La même approche cartographie le risque d'autres événements (voir `Événements autres que la déforestation <risk-background-events_>`_).

Périodes et années
^^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/periods.gif
    :alt: Trois forêts en 2001, 2010 et 2020. Les pertes de 2001–2010 entraînent un modèle dont la carte de risque de 2010 est confrontée aux pertes de 2010–2020. Les pertes des deux périodes entraînent ensuite un modèle dont la carte de risque de 2020 sert à l'allocation

La méthode repose sur trois années, t1, t2 et t3, et quatre périodes :

.. list-table::
    :header-rows: 1
    :widths: 18 18 64

    *   -   Période
        -   Années
        -   Usage
    *   -   Calibration
        -   t1 à t2
        -   Un modèle est entraîné sur la déforestation de cette période.
    *   -   Validation
        -   t2 à t3
        -   Le modèle entraîné sur la période de calibration prédit le risque à t2, et la carte est comparée à la déforestation observée pendant cette période.
    *   -   Historique
        -   t1 à t3
        -   Un modèle est réentraîné sur toute la période, pour utiliser toutes les données.
    *   -   Prévision
        -   à partir de t3
        -   Le modèle de la période historique prédit le risque à t3. C'est cette carte qui sert à allouer la déforestation future.

L'application n'a pas de champ pour t1, t2 et t3. Les années sont celles choisies pour les couches, et une période est un *jeu de données* :

1.  À l'étape `Variables <risk-variables_>`_, ajoutez le couvert forestier pour chacune des trois années (2001, 2010 et 2020 dans le projet de démonstration). Ajoutez les variables qui changent dans le temps pour les années nécessaires.
2.  À l'étape `Couches dérivées <risk-derived_>`_, construisez une couche de perte forestière par période à partir de deux années de forêt (par exemple ``loss_forest_tmf_2001_2010``), ainsi que les distances à la lisière forestière au début de chaque période. Les couches de déforestation du catalogue de variables donnent le même résultat en une seule étape.
3.  À l'étape `Jeu de données <risk-dataset_>`_, créez un jeu de données par période : sa cible est la couche de perte de la période, et ses variables explicatives sont les couches au début de la période. Un jeu de données destiné à prédire à une date ultérieure contient les mêmes variables explicatives à cette date.
4.  À l'étape `Entraîner <risk-train_>`_, entraînez un modèle sur le jeu de données de la période de calibration. À l'étape `Inférence <risk-inference_>`_, appliquez-le au jeu de données dont les variables explicatives sont à t2. À l'étape `Évaluation <risk-evaluation_>`_, comparez la carte à la perte de la période de validation.
5.  Réentraînez sur la période historique, prédisez à t3 et utilisez cette carte dans `Allocation de la déforestation <risk-allocation_>`_.

.. note::

    La durée d'une période est lue dans les deux années du nom de sa couche de perte. Conservez les deux années dans le nom d'une cible.

Les modèles
^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/models.gif
    :alt: À gauche, le modèle de référence découpe la forêt en bandes selon la distance à la lisière, chacune deux fois plus large que la précédente, jusqu'à un seuil, et colore chaque bande selon son taux d'événements. À droite, une fenêtre glisse sur la forêt et colore chaque pixel selon la part d'événements autour de lui ; une fenêtre plus grande donne une carte plus lisse

L'application propose cinq modèles, en deux groupes (voir `Les modèles <risk-models_>`_ pour leurs options).

Le premier groupe suit l'approche de cartographie du risque du *JNR Risk Mapping Tool*, telle qu'elle est mise en œuvre dans le paquet Python riskmapjnr. Ces modèles n'utilisent que les couches du jeu de données, sans échantillon de points :

-   **Référence (JNR)** suppose que le risque diminue avec la distance à la lisière forestière. Un seuil de distance est la distance en deçà de laquelle une part choisie de la déforestation de la période a eu lieu (99,5 % par défaut). La forêt en deçà du seuil est découpée en classes de distance dont les limites suivent une suite géométrique, et chaque classe est encore découpée par sous-juridiction. Chacune de ces classes reçoit le taux de déforestation qui y a été observé. Cette carte est la référence à laquelle les autres modèles sont comparés.
-   **Fenêtre glissante** attribue à chaque pixel le taux de déforestation observé autour de lui, dans une fenêtre carrée d'une taille choisie. Chaque taille de fenêtre donne sa propre carte (5, 11 et 21 pixels par défaut). Au-delà du seuil de distance, le risque est fixé à la classe la plus basse.

Le second groupe est celui des modèles statistiques, qui suivent l'approche du paquet Python forestatrisk : un échantillon de points est tiré à l'étape `Échantillonnage <risk-sampling_>`_, le modèle relie la cible aux variables explicatives en ces points, et le modèle ajusté prédit une probabilité de déforestation pour chaque pixel :

-   **GLM (Régression logistique)** est une régression logistique : chaque variable explicative a un coefficient, ce qui rend le modèle facile à lire ;
-   **Forêt aléatoire** est un ensemble d'arbres de décision, qui gère les effets non linéaires et les interactions entre variables explicatives ; et
-   **iCAR (modèle spatial bayésien)** est une régression logistique avec un terme de plus, un effet spatial estimé sur des cellules carrées, qui rend compte de ce que les variables explicatives n'expliquent pas dans chaque partie de la zone. Il est ajusté avec forestatrisk et c'est le plus lent des trois.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/statistical.gif
    :alt: Les points d'échantillon lisent leur distance à la lisière et tombent sur un graphique comme événement ou non-événement ; une courbe ajustée sur eux colore chaque pixel de forêt selon sa distance ; Random Forest ajuste des paliers au lieu d'une courbe ; iCAR ajoute un effet spatial par cellule carrée, qui relève le risque là où il y a plus d'événements que la distance n'en explique

Classes de risque
^^^^^^^^^^^^^^^^^

Quel que soit le modèle, une carte de risque est un raster de nombres entiers de 1 à 65535, où 0 signifie sans données :

-   un modèle statistique prédit une probabilité, qui est remise à l'échelle en classes de 1 à 65535 ;
-   une carte de fenêtre glissante contient le taux local remis à l'échelle en classes de 2 à 65535, et la classe 1 pour les pixels sans risque ;
-   une carte de référence (JNR) contient une classe par classe de distance et par sous-juridiction ; et
-   une carte de risque importée est ramenée sur la même échelle au moment de son import.

Une classe ne dit rien par elle-même. Elle prend son sens grâce à la *table des taux de déforestation* de la carte, qui donne pour chaque classe le nombre de pixels de forêt et un taux de déforestation (voir `La table des taux de déforestation <risk-allocation-table_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/classes.gif
    :alt: Pour chaque classe d'une carte de risque, les pixels de forêt et les pixels déboisés de la période sont comptés dans une ligne de la table des taux, et leur rapport donne à la classe son taux de déforestation ; les taux colorent ensuite la carte, du plus bas au plus haut

.. _risk-background-validation:

Validation sur une grille grossière
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/validation.gif
    :alt: Une grille grossière posée sur la carte de risque donne à chaque cellule une quantité prédite et une quantité observée, et chaque cellule devient un point d'un graphique du prédit par rapport à l'observé autour de la droite 1:1

Une carte de risque ne peut pas être vérifiée pixel par pixel : un pixel est déforesté ou ne l'est pas, alors que la carte donne un risque. L'étape `Évaluation <risk-evaluation_>`_ compare donc des surfaces :

1.  La zone est découpée en cellules carrées d'une taille choisie en pixels (300 par défaut). Plusieurs tailles peuvent être demandées à la fois.
2.  La table des taux de la carte est calculée sur la période de validation, de sorte que la carte prédise la même déforestation totale que celle observée. Chaque classe a alors une densité, en ha par pixel.
3.  Dans chaque cellule, la déforestation prédite est la somme des densités de ses pixels, et la déforestation observée est la surface de ses pixels déforestés. Les cellules sans forêt au début de la période sont exclues.
4.  Les deux séries sont comparées à l'aide de quatre indices.

.. list-table::
    :header-rows: 1
    :widths: 18 82

    *   -   Indice
        -   Signification
    *   -   R²
        -   Le carré de la corrélation entre la déforestation prédite et la déforestation observée. Plus il est proche de 1, mieux c'est.
    *   -   MedAE
        -   L'erreur absolue médiane, en ha. Plus elle est basse, mieux c'est.
    *   -   RMSE
        -   La racine de l'erreur quadratique moyenne, en ha. Plus elle est basse, mieux c'est.
    *   -   wRMSE
        -   Le RMSE avec chaque cellule pondérée par sa surface de forêt, en ha. Plus il est bas, mieux c'est.

Comme les totaux sont d'abord rendus égaux, ces indices mesurent la qualité avec laquelle la carte place la déforestation, pas la quantité qu'elle prédit. Comparez les cartes sur la même référence et à la même taille de cellule.

.. _risk-background-allocation:

Allocation
^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/allocation.gif
    :alt: Une quantité totale est répartie entre les classes de risque proportionnellement au taux multiplié par le nombre de pixels, puis étalée sur la carte ; la part située à l'intérieur d'un polygone de projet est ensuite comptée

L'allocation est le même calcul tourné vers l'avenir. Les taux de la table sont mis à l'échelle de sorte que leur somme soit égale à la déforestation attendue dans la juridiction sur la période de prévision, que l'utilisateur fournit. Chaque classe a alors une densité en ha par pixel et par an, et la déforestation de n'importe quelle zone à l'intérieur de la juridiction est la somme des densités de ses pixels (voir `Comment les chiffres sont calculés <risk-allocation-compute_>`_). C'est l'ajustement des quantités décrit dans *VT0007 Unplanned Deforestation Allocation (UDef-A)*, utilisé avec le module VMD0055.

.. _risk-background-events:

Événements autres que la déforestation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

L'application cartographie le risque de tout événement fourni sous forme de couche binaire : 1 là où l'événement s'est produit pendant une période, 0 là où il aurait pu se produire et ne s'est pas produit. La déforestation est l'événement pour lequel la méthode a été conçue et celui des exemples, mais le même flux de travail cartographie le risque de dégradation forestière, d'exploitation forestière sélective ou de feu.

Le `catalogue de variables <risk-variables-catalogue_>`_ propose ces cibles en plus des couches de déforestation :

.. list-table::
    :header-rows: 1
    :widths: 18 44 38

    *   -   Événement
        -   Couche cible
        -   Période dans le nom
    *   -   Dégradation forestière
        -   **Dégradation forestière (JRC TMF)**
        -   Oui : une **Année de début** et une **Année de fin**.
    *   -   Exploitation forestière sélective
        -   **Exploitation forestière sélective (MapBiomas Brésil)**, pour une AOI située au Brésil
        -   Oui avec **Sur une période** ; non avec **Par année**.
    *   -   Feu
        -   **Surface brûlée (MODIS / VIIRS)**, **Surface brûlée (MapBiomas)** ou **Feux actifs (MODIS / VIIRS / FIRMS)** avec la mesure **Toute détection (0/1)**
        -   Non : la couche couvre une année ou un mois.

Une couche à vous convient aussi, ajoutée comme raster catégoriel avec 1 pour l'événement (voir `Ajouter votre propre variable <risk-variables-custom_>`_). **Perte — détection de changements** et **Gain — détection de changements** fabriquent aussi une cible à partir de deux masques de présence quelconques d'une même chose, par exemple un masque d'occupation du sol MapBiomas à deux années (voir `Couches dérivées <risk-derived_>`_). **Historique des feux (MODIS)** et **Historique des feux (MapBiomas)** sont des couches continues qui remontent avant la période : ce sont des variables explicatives, pas des cibles.

Ce qui s'applique à une telle cible :

-   **GLM (Régression logistique)**, **Forêt aléatoire** et **iCAR (modèle spatial bayésien)** apprennent n'importe quelle cible binaire à partir de n'importe quelles variables explicatives.
-   **Référence (JNR)** et **Fenêtre glissante** sont des modèles de changement forestier. Ils ont besoin d'une couche de forêt au début de la période, de sa distance à la lisière forestière et d'une cible dont le nom contient une année de début et une année de fin. L'application accepte une cible d'intervalle telle que **Dégradation forestière (JRC TMF)**, avec la forêt TMF de l'année de début comme couche de forêt. Elle refuse une cible d'une seule année, comme une surface brûlée (voir `Messages courants <risk-train-messages_>`_).
-   `Évaluation <risk-evaluation_>`_ note une carte de n'importe quel événement. Dans **Forêt au début de la période**, choisissez une couche 0/1 de la zone où l'événement pouvait se produire ; pour **Dégradation forestière (JRC TMF)**, l'application propose la forêt TMF non perturbée de l'année de début quand le projet la contient. **Intervalle (années)** n'est lu dans le nom de la référence que lorsqu'il contient deux années : sinon, saisissez-le. Les noms des champs, les graphiques et les légendes parlent de déforestation et de forêt quel que soit l'événement, et une carte de risque s'affiche avec la légende **Risque de déforestation**.
-   **Allocation de la déforestation** ne s'applique pas : elle répartit une surface de déforestation attendue entre les pixels de forêt de chaque classe de risque.

Pour cartographier le risque d'un autre événement :

1.  Dans `Variables <risk-variables_>`_, ajoutez la cible de chaque période (par exemple **Surface brûlée (MODIS / VIIRS)** pour deux années), les variables explicatives telles qu'elles étaient au début de chaque période, et une couche 0/1 de la zone où l'événement peut se produire (par exemple un couvert forestier ou un masque d'occupation du sol).
2.  Dans `Harmonisation <risk-harmonization_>`_, placez toutes les couches sur une même grille.
3.  Dans `Jeu de données <risk-dataset_>`_, créez un jeu de données par période, avec l'événement de la période comme cible.
4.  Dans `Échantillonnage <risk-sampling_>`_, tirez un échantillon stratifié sur la cible de la première période, masqué sur la zone à risque.
5.  Dans `Entraîner <risk-train_>`_, entraînez **GLM (Régression logistique)**, **Forêt aléatoire** ou **iCAR (modèle spatial bayésien)** sur le premier jeu de données.
6.  Dans `Inférence <risk-inference_>`_, appliquez le modèle au jeu de données de la période ultérieure, avec la zone à risque comme **Couche de masque**, et notez la carte dans `Évaluation <risk-evaluation_>`_ par rapport à l'événement de cette période.

Si vous venez du plugin QGIS deforisk
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Spatial Risk est le successeur du plugin QGIS deforisk. Les étapes sont les mêmes, à d'autres endroits :

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Dans le plugin
        -   Dans Spatial Risk
    *   -   Get variables
        -   `Zone d'intérêt <risk-aoi_>`_, `Variables <risk-variables_>`_, `Harmonisation <risk-harmonization_>`_ et `Couches dérivées <risk-derived_>`_
    *   -   Choix des années
        -   Les années des couches de forêt dans `Variables <risk-variables_>`_, puis un `jeu de données <risk-dataset_>`_ par période
    *   -   Benchmark
        -   `Entraîner <risk-train_>`_ avec **Référence (JNR)**, puis `Inférence <risk-inference_>`_
    *   -   FAR models : échantillonner les observations
        -   `Échantillonnage <risk-sampling_>`_
    *   -   FAR models : ajuster le modèle
        -   `Entraîner <risk-train_>`_ avec **GLM (Régression logistique)**, **Forêt aléatoire** ou **iCAR (modèle spatial bayésien)**
    *   -   FAR models : prédire
        -   `Inférence <risk-inference_>`_
    *   -   MW models
        -   `Entraîner <risk-train_>`_ avec **Fenêtre glissante**, puis `Inférence <risk-inference_>`_
    *   -   Validation
        -   `Évaluation <risk-evaluation_>`_
    *   -   Allocation (un encadré de l'onglet Validation)
        -   `Outils <risk-tools_>`_, **Allocation de la déforestation**

Ce qui diffère :

-   Les données proviennent de GEE via SEPAL, et l'application s'exécute dans votre session SEPAL.
-   Les variables proviennent d'un catalogue de couches prédéfinies, chacune avec ses propres options, et de vos propres données : un raster local, un fichier vectoriel local ou une ressource image GEE. Outre le couvert forestier, l'altitude, la pente, les aires protégées, les cours d'eau, les routes, les villes et les sous-juridictions, le catalogue propose des couches de climat, de feux, d'eaux de surface et d'occupation du sol.
-   La cible peut être un autre événement que la déforestation, comme la dégradation forestière ou le feu (voir `Événements autres que la déforestation <risk-background-events_>`_).
-   Les trois années ne sont pas fixées une fois pour toutes pour le projet. Un projet peut contenir plusieurs jeux de données, plans d'échantillonnage, modèles, prédictions et évaluations ; les périodes et les modèles peuvent ainsi être comparés côte à côte.
-   La régression logistique et la forêt aléatoire sont ajustées avec la bibliothèque scikit-learn. Le modèle iCAR est ajusté avec forestatrisk.
-   Une carte de risque produite en dehors de l'application peut être importée à l'étape `Inférence <risk-inference_>`_, puis évaluée et utilisée pour l'allocation comme les autres.
-   Une évaluation compare plusieurs cartes à une référence choisie par l'utilisateur, de sorte que des cartes de jeux de données différents sont comparées sur un pied d'égalité.
-   Certaines valeurs par défaut diffèrent. Les tailles de fenêtre glissante sont de 5, 11 et 21 pixels, la cellule de la grille de validation est de 300 pixels et la cellule iCAR est de 10 km. Vérifiez chaque valeur par défaut au regard de votre propre protocole.
-   La table des taux d'une prédiction de référence (JNR) contient les taux observés pendant la période du jeu de données de cette prédiction. Pour allouer avec les taux d'une autre période, fournissez cette table avec **Fichier de table personnalisé…**.
-   Dans l'allocation, les limites du projet peuvent être une limite administrative ou une ressource GEE aussi bien qu'un fichier vectoriel, et la carte de densité peut être limitée à la zone de projet.

.. _risk-use-case:

Cas d'usage
-----------

Ce cas d'usage suit un analyste d'un programme REDD+ juridictionnel (réduction des émissions dues à la déforestation et à la dégradation des forêts), d'une application vide jusqu'à une carte de risque de déforestation validée et une allocation à un projet. La juridiction est la Martinique, une île des Petites Antilles. Les données forestières sont celles de JRC Tropical Moist Forest (TMF), lues à trois dates : 2001, 2010 et 2020. L'exemple suit le tutoriel "Get started" du plugin QGIS deforisk, afin que les utilisateurs du plugin puissent comparer les résultats des deux outils.

L'analyste :

-   calibre cinq modèles sur la déforestation de 2001 à 2010 : le modèle de référence (JNR), un modèle de fenêtre glissante et les trois modèles statistiques ;
-   valide leurs cartes de risque par rapport à la déforestation de 2010 à 2020 ; et
-   alloue une déforestation juridictionnelle attendue à une zone de projet avec la carte qui a obtenu les meilleurs scores.

.. note::

    Une couche de forêt d'une année donnée représente la forêt au 1er janvier de cette année. La période 2001 à 2010 contient donc les pertes des années civiles 2001 à 2009, et la période 2010 à 2020 celles de 2010 à 2019. Le tutoriel du plugin commence en 2000, mais la couche de forêt TMF de l'application commence en 2001 : la période de calibration est plus courte d'un an.

.. note::

    Les valeurs que l'analyste saisit (noms, seuils, hectares, années) sont des exemples. Elles montrent comment l'application s'utilise ; elles ne constituent pas une évaluation officielle de la Martinique.

    Les chiffres cités dans ce cas d'usage (tailles, durées, scores et hectares) proviennent d'une exécution de l'application le 27 novembre 2026. Ils différeront légèrement lorsque les sources de données seront mises à jour.

Configurer le projet
^^^^^^^^^^^^^^^^^^^^

1.  **Projet** : sélectionnez **Nouveau projet**, saisissez ``martinique`` dans **Nom du projet** et sélectionnez **Créer** (voir `Projet <risk-project_>`_).
2.  **Zone d'intérêt** : à l'étape `Zone d'intérêt <risk-aoi_>`_, choisissez la méthode **Pays/Province**, puis la Martinique, et confirmez la sélection. Toutes les étapes suivantes sont découpées selon cette limite. L'île est petite, environ 1100 km² ; les téléchargements et les exécutions de modèles sont donc courts.

Tant qu'aucune zone n'est sélectionnée, l'étape suivante est verrouillée avec "Sélectionnez d'abord une zone d'intérêt".

Ajouter les variables
^^^^^^^^^^^^^^^^^^^^^

À l'étape `Variables <risk-variables_>`_, l'analyste ajoute dix couches prédéfinies. Pour chacune :

1.  Sélectionnez **Nouvelle variable**.
2.  Laissez **Source** sur **Prédéfinie** et choisissez la couche dans **Variable**.
3.  Réglez les paramètres du tableau ci-dessous et sélectionnez **Ajouter**.

.. list-table::
    :header-rows: 1

    *   -   Variable
        -   Paramètres
        -   Nom dans le projet
        -   Usage
    *   -   **Couvert forestier (JRC TMF)**
        -   **Année** 2001, **Définition de la forêt** **Forêt non perturbée uniquement** (valeur par défaut)
        -   ``forest_tmf`` (2001)
        -   Forêt au début de la période de calibration
    *   -   **Couvert forestier (JRC TMF)**
        -   **Année** 2010, même définition
        -   ``forest_tmf`` (2010)
        -   Forêt à la fin de la calibration et au début de la validation
    *   -   **Couvert forestier (JRC TMF)**
        -   **Année** 2020, même définition
        -   ``forest_tmf`` (2020)
        -   Forêt à la fin de la période de validation
    *   -   **Sous-juridiction (FAO GAUL)**
        -   Valeurs par défaut (districts)
        -   ``subj``
        -   Stratification du modèle de référence (JNR)
    *   -   **Altitude (MNT)**
        -   Valeurs par défaut
        -   ``altitude``
        -   Prédicteur des modèles statistiques
    *   -   **Pente (MNT)**
        -   Valeurs par défaut
        -   ``slope``
        -   Prédicteur
    *   -   **Routes (OSM / GRIP4)**
        -   Valeurs par défaut
        -   ``roads``
        -   Source de la distance aux routes
    *   -   **Cours d'eau (OSM)**
        -   Valeurs par défaut
        -   ``rivers``
        -   Source de la distance aux cours d'eau
    *   -   **Villes / zones urbaines (JRC GHSL)**
        -   **Année** 2010, la date entre les deux périodes ; autres paramètres par défaut
        -   ``towns`` (2010)
        -   Source de la distance aux villes
    *   -   **Aires protégées (WDPA)**
        -   Valeurs par défaut
        -   ``protected_area``
        -   Prédicteur

Les trois couches de forêt doivent partager la même définition de la forêt : une définition autre que celle par défaut fait partie du nom de la variable, et les modèles recherchent les couches par leur nom.

Avec **Forêt non perturbée uniquement**, la forêt qui se dégrade n'est plus de la forêt ; les couches de perte construites plus bas comptent donc la dégradation en plus du défrichement. Pour ne compter que le défrichement, choisissez **Forêt non perturbée + dégradée** pour les trois années : les couches s'appellent alors ``forest_tmf_degraded``.

Ces couches sont des couches Earth Engine ; chaque ligne commence donc comme une couche à télécharger. L'analyste sélectionne **Télécharger 10 en attente** et attend que chaque ligne ait son fichier.

Dans cet exemple, les dix téléchargements prennent environ une minute.

.. shot: use-case-variables | The Variables step of the martinique project after the downloads: the source-variables list with the ten rows (forest_tmf for 2001, 2010 and 2020, subj, altitude, slope, roads, rivers, towns, protected_area), all downloaded, and forest_tmf (2010) shown on the map over Martinique with its legend. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/use-case-variables.png
    :alt: Les dix variables sources du projet, téléchargées, avec le couvert forestier de 2010 sur la carte

.. tip::

    **Déforestation (JRC TMF)**, dans la même liste, télécharge la déforestation d'une période en une seule couche. Contrairement à la couche de perte que ce cas d'usage construit à partir de deux couches de forêt à l'étape Couches dérivées, elle ne compte pas la dégradation seule comme une perte. Les couches de forêt sont nécessaires dans les deux cas.

Harmoniser sur une même grille
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

L'étape `Harmonisation <risk-harmonization_>`_ est verrouillée avec "Ajoutez d'abord au moins une variable" tant qu'aucune variable n'existe. Elle ramène toutes les couches sur une même grille :

1.  Sélectionnez le bandeau **RÉFÉRENCE**, qui indique "Non définie — choisissez un raster et un CRS". La boîte de dialogue **Référence et projection** s'ouvre.
2.  Dans **Raster de référence**, choisissez ``forest_tmf_2001`` : la couche de forêt est celle dont le détail spatial compte le plus.
3.  Dans **EPSG**, saisissez ``EPSG:5490`` (RGAF09 / UTM zone 20N), la projection du tutoriel du plugin. L'icône ⌖ proposerait ``EPSG:32620``, la zone UTM WGS 84 de la Martinique, qui convient également.
4.  Conservez la valeur que l'application renseigne dans **Résolution (m)**, la taille de pixel de la couche TMF (30 m).
5.  Sélectionnez **Définir la référence**.
6.  Sélectionnez **Harmoniser 10 en attente** et attendez que chaque ligne indique "prêt".

Dans cet exemple, la grille mesure 1797 sur 1524 pixels (environ 54 sur 46 km), et l'harmonisation des dix couches prend moins d'une minute.

.. shot: use-case-reference | The Reference & projection dialog of the Harmonization step, filled: Reference raster forest_tmf_2001, EPSG EPSG:5490, Resolution (m) 30, the Set reference button. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/use-case-reference.png
    :alt: Le raster de référence, la projection et la résolution de la grille d'analyse

Dériver les entrées des modèles
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Les modèles ont besoin de trois types de couches qu'aucune source ne fournit directement : la déforestation de chaque période, la distance à la lisière forestière et les distances aux routes, aux cours d'eau et aux villes. L'étape `Couches dérivées <risk-derived_>`_ les construit à partir des couches harmonisées. Elle est verrouillée avec "Harmonisez d'abord les variables" jusque-là.

Pour chaque ligne du tableau, l'analyste sélectionne **Nouvelle couche dérivée**, choisit l'**Opération** et ses entrées, vérifie le nom que la boîte de dialogue annonce et sélectionne **Ajouter**.

.. list-table::
    :header-rows: 1

    *   -   Opération
        -   Entrées
        -   Couche créée
    *   -   **Perte — détection de changements**
        -   **Couche de début** ``forest_tmf_2001``, **Couche de fin** ``forest_tmf_2010``
        -   ``loss_forest_tmf_2001_2010``
    *   -   **Perte — détection de changements**
        -   **Couche de début** ``forest_tmf_2010``, **Couche de fin** ``forest_tmf_2020``
        -   ``loss_forest_tmf_2010_2020``
    *   -   **Lisière — distance au bord du masque**
        -   **Variable harmonisée** ``forest_tmf_2001``
        -   ``forest_tmf_edge`` (2001)
    *   -   **Lisière — distance au bord du masque**
        -   **Variable harmonisée** ``forest_tmf_2010``
        -   ``forest_tmf_edge`` (2010)
    *   -   **Distance — distance au masque**
        -   **Variable harmonisée** ``roads``
        -   ``roads_dist``
    *   -   **Distance — distance au masque**
        -   **Variable harmonisée** ``rivers``
        -   ``rivers_dist``
    *   -   **Distance — distance au masque**
        -   **Variable harmonisée** ``towns_2010``
        -   ``towns_dist`` (2010)

Chaque couche est listée dès qu'elle est soumise, avec le statut "en cours", puis "prêt". Plusieurs peuvent s'exécuter en même temps.

Dans une couche de perte, 1 est la forêt du début qui a disparu à la fin, 0 est la forêt qui s'est maintenue, et les pixels qui n'étaient pas de la forêt au début sont sans données. Les deux années de son nom sont ce qui permet au modèle de référence (JNR) et au modèle de fenêtre glissante, puis à l'évaluation, de connaître la durée de la période.

.. shot: use-case-derived | The Derived layers step with its seven rows ready (the two loss layers, forest_tmf_edge for 2001 and 2010, roads_dist, rivers_dist, towns_dist) and loss_forest_tmf_2001_2010 shown on the map, zoomed on a deforestation front so that stable forest and Forest loss are both visible, with the legend. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/use-case-derived.png
    :alt: Les sept couches dérivées et la perte forestière de 2001 à 2010 sur la carte

Construire les deux jeux de données
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Un jeu de données désigne une cible et les variables explicatives qui l'expliquent. À l'étape `Jeu de données <risk-dataset_>`_, l'analyste en crée un par période.

Calibration
"""""""""""

1.  Sélectionnez **Nouveau jeu de données**.
2.  Dans **Variable cible**, choisissez ``loss_forest_tmf_2001_2010``.
3.  Dans **Variables explicatives**, choisissez ``forest_tmf (2001)``, ``forest_tmf_edge (2001)``, ``subj``, ``altitude``, ``slope``, ``roads_dist``, ``rivers_dist``, ``towns_dist`` et ``protected_area``.
4.  Saisissez ``calibration`` dans **Nom du jeu de données** et sélectionnez **Ajouter**.

Une couche qui existe pour plusieurs années est listée une fois par année. Choisir une année d'une couche grise ses autres années : un jeu de données contient une seule année par variable. ``towns_dist`` n'existe que pour une année ; il est donc listé sous son seul nom.

La couche de forêt, la distance à la lisière forestière et les sous-juridictions doivent figurer parmi les variables explicatives : le modèle de référence (JNR) et le modèle de fenêtre glissante choisissent leurs entrées parmi les couches du jeu de données. Les masques bruts ``roads``, ``rivers`` et ``towns`` sont laissés de côté, car leurs couches de distance portent l'information.

.. shot: use-case-dataset | The New dataset dialog filled for the calibration dataset: Target variable loss_forest_tmf_2001_2010, Feature variables with the nine chips (forest_tmf (2001), forest_tmf_edge (2001), subj, altitude, slope, roads_dist, rivers_dist, towns_dist, protected_area), Dataset name calibration. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/use-case-dataset.png
    :alt: Le jeu de données de calibration : une cible et neuf variables explicatives

Validation
""""""""""

1.  Sur la ligne ``calibration``, sélectionnez **Dupliquer**. La boîte de dialogue s'ouvre avec les mêmes choix.
2.  Remplacez la **Variable cible** par ``loss_forest_tmf_2010_2020``.
3.  Dans **Variables explicatives**, retirez ``forest_tmf (2001)`` et ``forest_tmf_edge (2001)``, et choisissez les deux mêmes couches pour 2010.
4.  Saisissez ``validation`` dans **Nom du jeu de données** et sélectionnez **Ajouter**.

Les deux jeux de données contiennent maintenant des variables explicatives de mêmes noms, prises au début de leur propre période. C'est ce qui permet d'appliquer à l'un un modèle entraîné sur l'autre.

Tirer l'échantillon d'entraînement
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Les modèles statistiques apprennent à partir de points, et non de tous les pixels. À l'étape `Échantillonnage <risk-sampling_>`_, l'analyste les tire à l'intérieur de la forêt de 2001, avec autant de points déforestés que de points stables :

1.  Sélectionnez **Nouveau plan d'échantillonnage**.
2.  Dans **Plan d'échantillonnage**, choisissez "stratified".
3.  Dans **Raster de strates**, choisissez ``loss_forest_tmf_2001_2010`` : ses deux valeurs, 0 et 1, sont les deux classes.
4.  Dans **Variable de masque (facultatif)**, choisissez ``forest_tmf (2001)``.
5.  Dans **Répartition**, choisissez "deforisk", qui tire le nombre de points demandé dans chaque classe.
6.  Conservez 10000 dans **Nombre d'échantillons** et 1234 dans **Graine aléatoire** (dans **Avancé**), les valeurs du tutoriel du plugin : l'échantillon contient 10000 points par classe.
7.  Saisissez ``sample_2001_2010`` dans **Nom de l'échantillon** et sélectionnez **Ajouter**.

Le modèle de référence (JNR) et le modèle de fenêtre glissante lisent des couches entières et n'ont pas besoin d'échantillon.

Entraîner cinq modèles
^^^^^^^^^^^^^^^^^^^^^^

L'étape `Entraîner <risk-train_>`_ est verrouillée avec "Créez d'abord un jeu de données" tant qu'aucun jeu de données n'existe. La Martinique est petite ; l'analyste entraîne donc les cinq familles sur le jeu de données ``calibration``. `Les modèles <risk-models_>`_ explique chaque famille.

Le modèle de référence (JNR)
""""""""""""""""""""""""""""

1.  Sélectionnez **Nouveau modèle** et choisissez **Référence (JNR)** dans **Modèle**.
2.  Dans **Jeu de données**, choisissez ``calibration``.
3.  Sous **Variables**, choisissez :

    -   **Variable de perte forestière** : ``loss_forest_tmf_2001_2010`` ;
    -   **Variable de lisière forestière** : ``forest_tmf_edge`` ;
    -   **Variable de forêt** : ``forest_tmf`` ; et
    -   **Variable de sous-juridiction** : ``subj``.

4.  Conservez ``v1`` dans **Nom du modèle** et sélectionnez **Ajouter**. Le modèle est enregistré sous le nom ``jnr_v1``.

.. shot: use-case-train-jnr | The New model dialog filled for the benchmark: Model Benchmark (JNR), Dataset calibration, the Variables section with Forest-loss variable loss_forest_tmf_2001_2010, Forest-edge variable forest_tmf_edge, Forest variable forest_tmf, Subjurisdiction variable subj, Model name v1 with its "Saved as" line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/use-case-train-jnr.png
    :alt: Le formulaire du modèle de référence (JNR) avec ses quatre couches choisies

La fenêtre glissante
""""""""""""""""""""

L'analyste répète la procédure avec **Fenêtre glissante** et les trois mêmes couches (ce modèle n'a pas de sous-juridiction). Sous **Paramètres avancés**, **Tailles de fenêtre (px, séparées par des virgules)** passe de sa valeur par défaut à ``11, 21`` : le modèle, ``mw_v1``, produira une carte de risque par fenêtre.

Les modèles statistiques
""""""""""""""""""""""""

L'application propose trois modèles statistiques, et l'analyste les entraîne tous avec leurs paramètres par défaut. La procédure est la même pour chacun :

1.  Sélectionnez **Nouveau modèle** et choisissez **GLM (Régression logistique)**, **Forêt aléatoire** ou **iCAR (modèle spatial bayésien)**.
2.  Dans **Jeu de données**, choisissez ``calibration`` ; dans **Échantillon**, choisissez ``sample_2001_2010``.
3.  Ouvrez **Paramètres avancés**. **Formule du modèle** est renseignée avec la cible et toutes les variables explicatives du jeu de données. Supprimez le terme ``C(forest_tmf)`` et le ``+`` qui le précède : l'échantillon a été tiré à l'intérieur de la forêt ; cette couche a donc la même valeur en chaque point et n'explique rien.
4.  Conservez ``v1`` dans **Nom du modèle** et sélectionnez **Ajouter**. Les modèles sont enregistrés sous les noms ``glm_v1``, ``rf_v1`` et ``icar_v1``.

**iCAR (modèle spatial bayésien)** est ajusté par échantillonnage, avec 4000 itérations de rodage (burn-in) et 4000 itérations conservées par défaut, et c'est le plus lent des cinq. Chaque catégorie d'une variable explicative catégorielle telle que ``subj`` allonge son temps d'entraînement ; la boîte de dialogue prévient lorsqu'elle s'attend à un entraînement lent.

Chaque modèle apparaît dans la liste avec le statut "en cours", puis "prêt". **Détails** sur une ligne ouvre ce que le modèle a appris, dans son onglet **Statistiques** : pour le modèle de référence (JNR), la distance à la lisière forestière en deçà de laquelle l'essentiel de la déforestation a eu lieu ; pour le GLM, le coefficient de chaque prédicteur ; pour la forêt aléatoire, l'importance de chaque variable explicative. Ces chiffres décrivent l'ajustement sur les données de calibration, pas l'exactitude de la carte.

Dans cet exemple, le modèle de référence, le modèle de fenêtre glissante, le GLM et la forêt aléatoire s'entraînent chacun en quelques secondes. Le modèle iCAR conserve ses itérations par défaut ; la boîte de dialogue prévient que l'entraînement pourrait prendre environ 12 min, surtout à cause des 34 catégories de ``subj``, et il prend environ 14 minutes.

Dans l'onglet **Statistiques**, le **Seuil de distance (m)** du modèle de référence vaut 330 : 99,54 % de la déforestation de 2001 à 2010 se trouve à moins de 330 m de la lisière forestière (le tutoriel du plugin trouve 240 m). Le coefficient le plus fort du GLM est celui de ``forest_tmf_edge``, environ −4,8, suivi de ``altitude`` (environ −0,6) et de ``slope`` (environ −0,4). Les trois sont négatifs : le risque diminue avec la distance à la lisière forestière, avec l'altitude et avec la pente. La forêt aléatoire place elle aussi ``forest_tmf_edge`` en tête dans son **Importance des variables**.

Prédire les cartes de risque
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

L'étape `Inférence <risk-inference_>`_ applique un modèle entraîné à un jeu de données. Elle est verrouillée avec "Entraînez d'abord un modèle" jusque-là. L'analyste lance huit exécutions avec **Nouvelle prédiction**, une par modèle et par jeu de données du tableau :

.. list-table::
    :header-rows: 1

    *   -   **Modèle entraîné**
        -   **Jeu de données**
        -   Autres champs
        -   Cartes créées
    *   -   ``jnr_v1``
        -   ``calibration``
        -   Aucun
        -   ``jnr_v1__calibration``
    *   -   ``mw_v1``
        -   ``calibration``
        -   **Tailles de fenêtre** : les deux fenêtres, toutes deux sélectionnées
        -   ``mw_v1__calibration_w11`` et ``_w21``
    *   -   ``glm_v1``, ``rf_v1`` et ``icar_v1``
        -   ``calibration``
        -   **Couche de masque** : ``forest_tmf (2001)``
        -   ``glm_v1__calibration__forest_tmf_2001``, et de même pour ``rf_v1`` et ``icar_v1``
    *   -   ``glm_v1``, ``rf_v1`` et ``icar_v1``
        -   ``validation``
        -   **Couche de masque** : ``forest_tmf (2010)``
        -   ``glm_v1__validation__forest_tmf_2010``, et de même pour ``rf_v1`` et ``icar_v1``

Pour chaque exécution, l'analyste conserve le **Nom de la prédiction** proposé et sélectionne **Ajouter**. Les modèles statistiques demandent un masque parce qu'ils peuvent prédire sur tous les pixels : la forêt au début de la période restreint la carte aux pixels qui peuvent encore être déforestés. **Couche de masque** est vide au départ, car l'application ne présélectionne qu'une couche de forêt Hansen.

.. note::

    Un modèle de référence (JNR) ou de fenêtre glissante recherche dans le jeu de données la couche choisie comme **Variable de perte forestière**, par son nom. Le jeu de données ``validation`` ne contient pas ``loss_forest_tmf_2001_2010`` ; une exécution de ``jnr_v1`` ou de ``mw_v1`` sur ce jeu échoue donc. Les modèles statistiques n'ont besoin que de leurs variables explicatives, qui portent les mêmes noms dans les deux jeux de données : ce sont eux qui sont appliqués aux deux.

**Afficher sur la carte** sur une ligne dessine la carte avec la légende **Risque de déforestation**, de **Risque plus faible** à **Risque plus élevé**. Les neuf cartes présentent la même structure générale : le risque est maximal à la lisière forestière, le long des routes et autour des zones déjà défrichées, et diminue vers l'intérieur de la forêt.

.. shot: use-case-risk-map | The Inference step with the eight prediction rows ready (mw_v1__calibration holds the two windows) and glm_v1__validation__forest_tmf_2010 shown on the map over the whole island, with the Deforestation risk legend (Lower risk to Higher risk). No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/use-case-risk-map.png
    :alt: Les neuf cartes de risque du projet, dont l'une affichée sur la carte de la Martinique

Valider et choisir un modèle
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

L'étape `Évaluation <risk-evaluation_>`_ note toutes les cartes par rapport à la même déforestation observée. L'analyste utilise la période de validation, qu'aucun modèle n'a vue pendant l'entraînement :

1.  Sélectionnez **Nouvelle évaluation**.
2.  Dans **Référence — déforestation observée**, choisissez ``loss_forest_tmf_2010_2020``. **Intervalle (années)** se renseigne avec 10, lu dans les deux années du nom.
3.  Dans **Forêt au début de la période**, choisissez ``forest_tmf (2010)``.
4.  Laissez **Cartes à évaluer (vide = toutes)** vide : les neuf cartes sont notées.
5.  Saisissez ``50, 100`` dans **Taille(s) de cellule — grille grossière (pixels)**, les petites cellules qui conviennent à une île. Sur une grille de 30 m, les cellules mesurent 1,5 km et 3 km de côté.
6.  Sélectionnez **Ajouter**.

L'exécution est listée avec sa référence et son nombre de cartes. **Détails** sur sa ligne ouvre les résultats dans trois onglets.

**Tableau** compte une ligne par carte et par taille de cellule, avec quatre indices. MedAE, RMSE et wRMSE sont des erreurs, en hectares de déforestation par cellule : plus ils sont bas, mieux c'est. R² est le carré de la corrélation entre les valeurs prédites et observées sur les cellules : plus il est élevé, mieux c'est. L'analyste classe les cartes selon le wRMSE, qui pondère chaque cellule par sa surface de forêt, et utilise le R² pour confirmer l'ordre.

Dans cet exemple, la grille compte 588 cellules de 50 pixels (225 ha) et 169 cellules de 100 pixels (900 ha). Le tableau ci-dessous donne les indices des neuf cartes aux deux tailles de cellule, en hectares sauf le R², du wRMSE le plus bas au plus élevé :

.. list-table::
    :header-rows: 1

    *   -   Carte
        -   wRMSE (50 / 100 px)
        -   R² (50 / 100 px)
        -   RMSE (50 / 100 px)
        -   MedAE (50 / 100 px)
    *   -   ``rf_v1__validation__forest_tmf_2010``
        -   7.99 / 22.79
        -   0.65 / 0.78
        -   6.97 / 19.16
        -   2.9 / 7.43
    *   -   ``glm_v1__validation__forest_tmf_2010``
        -   8.28 / 23.53
        -   0.63 / 0.76
        -   7.24 / 19.93
        -   2.85 / 7.46
    *   -   ``icar_v1__validation__forest_tmf_2010``
        -   8.43 / 24.53
        -   0.62 / 0.75
        -   7.35 / 20.6
        -   2.59 / 8.02
    *   -   ``jnr_v1__calibration``
        -   11.0 / 37.66
        -   0.72 / 0.83
        -   9.67 / 31.53
        -   5.32 / 15.82
    *   -   ``glm_v1__calibration__forest_tmf_2001``
        -   11.88 / 42.41
        -   0.64 / 0.73
        -   11.7 / 39.44
        -   5.7 / 16.34
    *   -   ``rf_v1__calibration__forest_tmf_2001``
        -   11.94 / 42.51
        -   0.64 / 0.74
        -   11.72 / 39.49
        -   5.59 / 17.63
    *   -   ``icar_v1__calibration__forest_tmf_2001``
        -   12.12 / 43.42
        -   0.63 / 0.72
        -   11.91 / 40.22
        -   5.96 / 17.19
    *   -   ``mw_v1__calibration_w21``
        -   20.27 / 73.94
        -   0.21 / 0.35
        -   26.35 / 83.69
        -   8.25 / 25.29
    *   -   ``mw_v1__calibration_w11``
        -   28.23 / 105.6
        -   0.12 / 0.25
        -   40.19 / 127.56
        -   12.23 / 40.56

Les trois cartes ``validation`` ont le wRMSE le plus bas aux deux tailles de cellule, et ``rf_v1__validation__forest_tmf_2010`` arrive en tête. Le modèle de référence (JNR) a le R² le plus élevé aux deux tailles. Les deux cartes de fenêtre glissante obtiennent les moins bons scores, la fenêtre de 21 pixels devant celle de 11 pixels. Le tutoriel du plugin trouve iCAR meilleur (R² de 0,65 à 50 px) ; ici, les trois modèles statistiques sont proches les uns des autres.

**Graphiques** dessine un graphique par indice, avec une barre par carte, ce qui rend le classement visible d'un coup d'œil.

.. shot: use-case-evaluation | The evaluation dialog of the run whose truth is loss_forest_tmf_2010_2020, on the Table tab: the nine maps with MedAE, R², RMSE and wRMSE at cell sizes 50 and 100. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/use-case-evaluation.png
    :alt: Les indices d'exactitude des neuf cartes de risque par rapport à la déforestation de 2010 à 2020

**Préd. vs obs.** trace, pour une carte, la déforestation prédite dans chaque cellule par rapport à la déforestation qui y a été observée. Avec une bonne carte, les points s'alignent le long de la diagonale. Les points très au-dessus sont des cellules où la carte attendait plus de déforestation qu'il n'y en a eu ; les points très en dessous sont des cellules où s'est ouvert un nouveau front que la carte n'avait pas prévu.

.. shot: use-case-pred-obs | The same evaluation dialog on the Pred. vs obs. tab, Cell size (pixels) 50, with the chart of the best-ranked map, rf_v1__validation__forest_tmf_2010: Observed deforestation (ha) on the horizontal axis, Predicted deforestation (ha) on the vertical axis, one point per grid cell. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/use-case-pred-obs.png
    :alt: Déforestation prédite par rapport à la déforestation observée par cellule de la grille pour la meilleure carte

En lisant la comparaison, l'analyste garde trois choses à l'esprit :

-   Le modèle de référence (JNR) est le point de comparaison. Un modèle ne justifie son travail supplémentaire que s'il bat nettement ``jnr_v1__calibration``.
-   Les deux cartes de fenêtre glissante ne diffèrent que par leur fenêtre : la meilleure indique quelle taille de voisinage convient à l'île.
-   Chaque modèle statistique a deux cartes, qui répondent à des questions différentes. Les cartes ``calibration`` ont été dessinées avec la forêt de 2001, comme les cartes de référence (JNR) et de fenêtre glissante ; ce sont donc elles qu'il faut leur comparer. Les cartes ``validation`` utilisent la forêt de 2010 et montrent ce que les modèles donnent avec des couches à jour.

.. tip::

    Une seconde évaluation avec ``loss_forest_tmf_2001_2010``, ``forest_tmf (2001)`` et les cartes du jeu de données ``calibration`` montre comment chaque modèle s'ajuste à la période sur laquelle il a été entraîné. Un modèle qui fait beaucoup mieux là que sur la période de validation a appris le passé de trop près.

Dans cet exemple, l'analyste retient ``rf_v1__validation__forest_tmf_2010``, la carte au wRMSE le plus bas : 7,99 ha contre 11,0 ha pour le modèle de référence à 50 px, et 22,79 ha contre 37,66 ha à 100 px. Le modèle de référence conserve le R² le plus élevé (0,72 et 0,83, contre 0,65 et 0,78). Une partie de l'avance de la forêt aléatoire vient de ses couches à jour : avec la forêt de 2001, le modèle de référence bat les trois cartes ``calibration`` des modèles statistiques sur tous les indices.

Allouer la déforestation à un projet
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Le programme attend 4000 ha de déforestation sur l'île au cours des dix prochaines années (le chiffre d'exemple du tutoriel du plugin). Un projet situé sur l'île a besoin de sa part. L'outil `Allocation de la déforestation <risk-allocation_>`_, dans **Outils**, répartit le chiffre juridictionnel sur la carte de risque et additionne ce qui tombe à l'intérieur du projet :

1.  Ouvrez **Outils**, puis **Allocation de la déforestation**, et sélectionnez **Nouvelle allocation**.
2.  Dans **Carte de risque**, choisissez la carte retenue lors de l'évaluation, ici ``rf_v1__validation__forest_tmf_2010``.
3.  Laissez **Table des taux de déforestation** sur **Automatique — résolue à partir de la prédiction**. Pour une carte de référence (JNR) ou de fenêtre glissante, la table enregistrée avec la carte est utilisée. Pour une carte GLM, Forêt aléatoire ou iCAR, la table est calculée au démarrage de l'exécution, et **Forêt au début de la période (table des taux)** apparaît, renseignée avec le masque utilisé pour la prédiction : conservez-la.
4.  Dans **Limites du projet**, choisissez **District**, puis la Martinique, son unité de premier niveau La Trinite et le district Gros-Morne, qui tient lieu de zone de projet. Un projet réel utiliserait **Fichier vectoriel** avec sa propre limite.
5.  Dans **Masque forestier**, choisissez ``forest_tmf (2020)``, afin que seule la forêt encore sur pied à la date la plus récente soit prise en compte.
6.  Saisissez 4000 dans **Déforestation juridictionnelle attendue (ha)** et 10 dans **Période de prévision (années)**.
7.  Dans **Carte de densité de déforestation**, choisissez **Limites du projet uniquement**.
8.  Conservez le **Nom de l'exécution** proposé et sélectionnez **Ajouter**.

Lorsque l'exécution est prête, sa ligne affiche le chiffre **Annuel**, en ha/an. **Détails** ajoute le chiffre **Période entière**, en ha : la déforestation attendue à l'intérieur du projet sur les dix années. **Afficher la carte de densité** dessine la carte de densité, en hectares par pixel et par an, qui montre où la déforestation est attendue dans le projet.

Dans cet exemple, ``allocation_1`` alloue 16,8 ha/an à Gros-Morne, soit 168,5 ha sur les dix années : environ 4 % des 4000 ha attendus sur l'île (le tutoriel du plugin alloue 10,7 ha/an).

.. shot: use-case-allocation | The Deforestation allocation tool after the run: the allocation_1 row with its Annual figure, 16.8 ha/yr, and the density map of Gros-Morne shown on the map with its legend "Deforestation density (ha/pixel/year)". No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/fr/img/use-case-allocation.png
    :alt: L'exécution d'allocation et la carte de densité de déforestation de la zone de projet

.. important::

    L'allocation répartit le chiffre que l'analyste a saisi : elle ne prévoit pas la quantité de forêt que l'île perdra. Elle ne vaut que ce que valent ce chiffre et la carte de risque ; c'est pourquoi la carte est validée d'abord.

Étapes suivantes
^^^^^^^^^^^^^^^^

À partir de là, l'analyste peut :

-   ajouter des prédicteurs (feux, climat) dans `Variables <risk-variables_>`_, dupliquer les jeux de données avec les nouvelles variables explicatives et réentraîner les modèles statistiques, pour voir si les indices s'améliorent ;
-   suivre les périodes historique et de prévision de `Méthode et contexte <risk-background_>`_ pour produire la carte qu'utiliserait une allocation réelle ;
-   évaluer avec davantage de tailles de cellule (par exemple 50, 100, 300) pour vérifier que le classement tient à d'autres échelles ; et
-   sélectionner **Enregistrer** avant de fermer l'application, puis rouvrir le projet plus tard depuis `Projet <risk-project_>`_ pour continuer.

.. _risk-references:

Références
----------

Méthode et logiciels :

-   Vieilledent G. 2021. forestatrisk: a Python package for modelling and forecasting deforestation in the tropics. Journal of Open Source Software 6(59): 2975. https://doi.org/10.21105/joss.02975
-   Vieilledent G. et al. 2023. Spatial scenario of tropical deforestation and carbon emissions for the 21st century. bioRxiv 485306. https://doi.org/10.1101/2022.03.22.485306
-   Paquet Python forestatrisk : https://ecology.ghislainv.fr/forestatrisk
-   Paquet Python riskmapjnr : https://ecology.ghislainv.fr/riskmapjnr
-   Plugin QGIS deforisk : https://deforisk-qgis-plugin.org/ (code source : https://github.com/ghislainv/deforisk-qgis-plugin; https://doi.org/10.5281/zenodo.12593893)
-   Verra. 2021. JNR Risk Mapping Tool, v0.1 (draft).
-   Verra. 2024. VT0007 Unplanned Deforestation Allocation (UDef-A), v1.0.
-   Verra. VMD0055.

Sources de données du catalogue de variables :

-   Couvert forestier et déforestation : Hansen M.C. et al. 2013. High-resolution global maps of 21st-century forest cover change. Science 342(6160): 850-853. https://doi.org/10.1126/science.1244693. Hansen Global Forest Change : https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2025_v1_13
-   Couvert forestier, déforestation et dégradation : Vancutsem C. et al. 2021. Long-term (1990-2019) monitoring of forest cover changes in the humid tropics. Science Advances 7(10): eabe1603. https://doi.org/10.1126/sciadv.abe1603. JRC Tropical Moist Forest : https://developers.google.com/earth-engine/datasets/catalog/projects_JRC_TMF_v1_2024_AnnualChanges
-   Altitude et pente : NASA SRTM 30 m, https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003; Copernicus GLO-30, https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30 (© DLR e.V. 2010-2014 et © Airbus Defence and Space GmbH 2014-2018, fourni dans le cadre de COPERNICUS par l'Union européenne et l'ESA) ; NASADEM, https://developers.google.com/earth-engine/datasets/catalog/NASA_NASADEM_HGT_001
-   Aires protégées : UNEP-WCMC et UICN, Protected Planet. World Database on Protected Areas (WDPA), https://developers.google.com/earth-engine/datasets/catalog/WCMC_WDPA_current_polygons; WD-OECM, https://developers.google.com/earth-engine/datasets/catalog/WCMC_WDOECM_current_polygons
-   Cours d'eau : OSM Water Layer, https://gee-community-catalog.org/projects/osm_water/
-   Routes : OpenStreetMap, https://www.openstreetmap.org/; Meijer J.R. et al. 2018. Global patterns of current and future road infrastructure (GRIP4). Environmental Research Letters 13: 064006. https://doi.org/10.1088/1748-9326/aabd42 (PBL/GLOBIO, CC BY 4.0), https://gee-community-catalog.org/projects/grip/
-   Villes : JRC Global Human Settlement Layer (GHSL), surface bâtie, https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_BUILT_S; modèle de peuplement (SMOD), https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_SMOD
-   Sous-juridictions : FAO Global Administrative Unit Layers (GAUL), https://developers.google.com/earth-engine/datasets/catalog/FAO_GAUL_2015_level2
-   Précipitations, température et épisodes secs : Copernicus Climate Change Service, ERA5-Land Monthly Aggregates, https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR, et Daily Aggregates, https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR; Climate Hazards Center UCSB, CHIRPS Daily, https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY
-   Surfaces brûlées et historique des feux : NASA LP DAAC, MODIS MCD64A1, https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MCD64A1; VIIRS VNP64A1, https://developers.google.com/earth-engine/datasets/catalog/NASA_VIIRS_002_VNP64A1
-   Feux actifs : NASA LP DAAC, MODIS MOD14A1 et MYD14A1, https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD14A1; VIIRS VNP14A1, https://developers.google.com/earth-engine/datasets/catalog/NASA_VIIRS_002_VNP14A1; NASA FIRMS, https://developers.google.com/earth-engine/datasets/catalog/FIRMS
-   Eaux de surface : Pekel J.-F. et al. 2016. Nature 540: 418-422. JRC Global Surface Water v1.4, https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater
-   Occupation du sol, déforestation, feux, exploitation forestière et eau en Amérique du Sud : MapBiomas, CC-BY-SA 4.0, https://mapbiomas.org

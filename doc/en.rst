Spatial Risk
============
*Map where an event such as deforestation, forest degradation or fire is most likely to happen next, from past events and their drivers*

.. labels-ok: Apps; Map; Source Code; Documentation; Report Bug; Logger

**Spatial Risk** is a SEPAL app for mapping the risk of an event in an area of interest (AOI). The event is any change given as a map of where it happened: deforestation most often, but also forest degradation, selective logging or fire. The app:

-   collects the layers that explain the event (forest cover at several dates, burned area, elevation, roads, protected areas and others) from Google Earth Engine (GEE) or from your own files;
-   aligns them on one grid and derives forest change and distance layers from them;
-   draws sample points and trains statistical and machine-learning models on past events;
-   predicts a risk map for the whole AOI with each model; and
-   scores the risk maps against the events observed in a later period, so that models can be compared.

A separate tool allocates an expected amount of deforestation to a project area from a risk map. The rasters, sample points, models, risk maps and evaluation tables are saved as files in your SEPAL home.

This article is for forest-monitoring and REDD+ (reducing emissions from deforestation and forest degradation) analysts, and for anyone who maps the risk of a land event, who use SEPAL. It describes each part of the app, in the order of use. Most examples are about deforestation, the event the method was designed for; `Events other than deforestation <risk-background-events_>`_ explains what changes for the others.

The app is the successor of the `deforisk QGIS plugin <https://deforisk-qgis-plugin.org/>`_, and brings the same approach to SEPAL, where the data preparation and the models run in your SEPAL session.

.. _risk-workflow:

Workflow at a glance
--------------------

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/workflow.gif
    :alt: Nine steps unlock in turn as each one passes its output to the next; Sampling feeds Train only for the statistical models; Inference also unlocks the allocation tool; an arc returns to the Variables step

The **Workflow** panel holds nine steps, used from top to bottom. A step stays locked until the step before it has produced what it needs. The other parts of the app open from the left rail (see `The app window <risk-window_>`_).

.. list-table::
    :header-rows: 1
    :widths: 22 46 32

    *   -   Part
        -   Purpose
        -   Available when
    *   -   `Project <risk-project_>`_
        -   Create, save, open, rename or delete a project, the folder that holds all your work.
        -   Always
    *   -   1. `Area of Interest <risk-aoi_>`_
        -   Select the area to analyse. Every later step is cut to it.
        -   Always
    *   -   2. `Variables <risk-variables_>`_
        -   Add the input layers of the risk models.
        -   An AOI is selected
    *   -   3. `Harmonization <risk-harmonization_>`_
        -   Set the reference raster and projection, then align every variable on that grid.
        -   The project has at least one variable
    *   -   4. `Derived layers <risk-derived_>`_
        -   Build new layers from the harmonized ones: change between two years (for example forest loss), and edge and distance layers.
        -   At least one variable is harmonized
    *   -   5. `Dataset <risk-dataset_>`_
        -   Group the layers a model learns from: one target, the event, and its features.
        -   At least one variable is harmonized
    *   -   6. `Sampling <risk-sampling_>`_
        -   Draw named sets of sample points from a raster.
        -   At least one raster variable is harmonized
    *   -   7. `Train <risk-train_>`_
        -   Choose a model, set its parameters and train it.
        -   The project has a dataset
    *   -   8. `Inference <risk-inference_>`_
        -   Run a trained model on a dataset to produce a risk map, or import a risk map.
        -   The project has a model
    *   -   9. `Evaluation <risk-evaluation_>`_
        -   Score risk maps against one layer of observed events.
        -   The project has a prediction
    *   -   `Project Summary <risk-summary_>`_
        -   Read-only lists of everything the open project holds.
        -   A project is open
    *   -   `Tools <risk-tools_>`_
        -   Tools outside the main workflow: `Deforestation allocation <risk-allocation_>`_.
        -   A project is open

The steps are workspaces, not a one-way wizard: go back to any unlocked step at any time to add a variable, a dataset or a model.

.. _risk-setup:

Set up
------

Requirements:

-   a SEPAL account; and
-   a GEE account connected to SEPAL. The app uses it to look up administrative boundaries and to download layers.

To start the app, open the SEPAL **Apps** menu, search for the app and select it. The app runs in your SEPAL session and keeps your projects in your SEPAL home, under ``module_results/spatial_risk_module/``.

.. note::

    The launching process can take several minutes.

.. _risk-window:

The app window
^^^^^^^^^^^^^^

.. shot: intro-window | The whole app window with the demo project martinique open and the Project dialog closed: the collapsed rail on the left, the map framed on Martinique with one harmonized layer and its legend at the bottom centre, the Workflow panel on the right on step 3 / 9 Harmonization, and the task log button in the lower-right corner. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/intro-window.png
    :alt: The app window: the rail on the left, the map in the centre and the Workflow panel on the right

The map fills the window. A narrow rail of icons runs down the left side, and the **Workflow** panel is on the right side. When the app starts, the `Project <risk-project_>`_ dialog opens over the map.

The left rail
"""""""""""""

To use the rail:

-   Hover over an icon to view its name.
-   Select the arrow on the edge of the rail to expand it and show the names. The expanded rail shows the app name at the top, followed by a dot ("Spatial Risk ●") while the open project has unsaved changes.
-   Select the pin at the top of the expanded rail to keep it expanded. An expanded rail that is not pinned folds back when you select a place on the map.

From top to bottom, the rail holds:

-   **Map**: shows the map with no dialog over it;
-   **Project**: opens the `Project <risk-project_>`_ dialog;
-   **Project Summary**: opens the `Project summary <risk-summary_>`_ dialog; and
-   **Tools**: opens the `Tools <risk-tools_>`_ dialog.

Each dialog closes with the cross in its upper-right corner.

.. note::

    While one of these dialogs is open, the rail does not respond. Close the dialog first.

At the bottom of the rail are three links to the app's GitHub repository (**Source Code**, **Documentation** and **Report Bug**), then two buttons:

-   The theme button switches, at each selection, between the dark theme (moon icon), the light theme (sun icon) and an automatic theme that follows your system's setting. The browser remembers the theme for the next session.
-   The language selector changes the language of the app: English, Spanish, French or Portuguese. The labels change at once, including the legends already on the map.

In a browser window narrower than 960 pixels, the rail becomes a bar across the top of the window, the **Workflow** panel docks at the bottom, and the task indicator described under `Messages and tasks <risk-window-feedback_>`_ is hidden.

The Workflow panel
""""""""""""""""""

.. shot: intro-workflow-header | The top of the Workflow panel for the demo project on the Harmonization step: the strip of nine segments (all nine filled, the third with a ring), then the row with the left arrow, the badge "3 / 9", the name Harmonization, the count chip "17 rasters", the caret and the right arrow. Crop to the header.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/intro-workflow-header.png
    :alt: The header of the Workflow panel, with the strip of step segments and the title row

The **Workflow** panel shows one step at a time. Close it with the cross in its header, and open it again with the tab on the right edge of the window.

The header of the panel has two rows.

The first row is a strip of nine segments, one per step:

-   a filled segment is a step that already has outputs;
-   a plain grey segment is a step that is unlocked but still empty;
-   a striped segment is a locked step; and
-   a ring marks the step on screen.

Hover over a segment to read the step's name and what it holds (for example "Variables · 4 variables"), or, for a locked step, what is missing. Select a segment to open its step. A locked segment does nothing.

The second row shows:

-   a badge with the position of the step (for example "3 / 9");
-   the name of the step;
-   a chip with what the step holds: the name of the AOI for **Area of Interest**, a count for the other steps (for example "4 variables", "5 rasters", "2 outputs", "1 dataset", "2 sample designs", "3 models", "3 predictions", "1 evaluation"), or "nothing yet"; and
-   an arrow on each side, to go to the step before or after. The arrows skip locked steps.

Select the name to open the list of the nine steps. Each unlocked step shows its number and what it holds. A locked step shows a padlock and the reason, and cannot be selected:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Step
        -   Reason shown while it is locked
    *   -   **Variables**
        -   "Select an area of interest first"
    *   -   **Harmonization**
        -   "Add at least one variable first"
    *   -   **Derived layers**
        -   "Harmonize variables first"
    *   -   **Dataset**
        -   "Harmonize variables first"
    *   -   **Sampling**
        -   "Harmonize at least one raster variable first"
    *   -   **Train**
        -   "Create a dataset first"
    *   -   **Inference**
        -   "Train a model first"
    *   -   **Evaluation**
        -   "Run inference to create predictions first"

The map
"""""""

The map shows the AOI of the open project and every layer you add from a step: variables, harmonized and derived layers, sample points, risk maps and deforestation-density maps. Opening or creating another project removes the layers of the previous one and frames the new AOI.

The map's layer control lists these layers and two basemaps: a light or dark CartoDB basemap, which follows the theme, and Google Satellite. After a change of theme, the basemap goes back to CartoDB.

A legend floats at the bottom centre of the map as soon as a layer with a legend is on it. When several such layers are on the map, the legend has a selector to choose the layer it describes. It shows the newest layer by default. Select the arrow of the legend to fold or unfold it.

.. _risk-window-feedback:

Messages and tasks
""""""""""""""""""

The app reports what it does in two places.

*Messages* appear in the upper-right corner:

-   A confirmation, an information or a caution message disappears after three seconds, or when you select it.
-   An error message stays until you select it, so that it can be read.
-   A message repeated several times in a row is shown once, with a counter (for example "(x2)").

*Tasks* are the long operations: downloads, harmonization, sampling, training, inference, evaluation and allocation. They run in the background, so the rest of the app stays usable. While a task runs, an indicator in the lower-right corner shows its title and its latest step. The task titles are:

.. list-table::
    :header-rows: 1
    :widths: 55 45

    *   -   Title
        -   Started from
    *   -   "Downloading GEE layers", "Downloading layer (i)/(n): '(name)'", "Downloading layer '(name)'"
        -   `Variables <risk-variables_>`_ and `Harmonization <risk-harmonization_>`_
    *   -   "Harmonizing variables", "Harmonizing (name)"
        -   `Harmonization <risk-harmonization_>`_
    *   -   "Generating (operation) change layer", "Applying (operation) to '(name)'"
        -   `Derived layers <risk-derived_>`_
    *   -   "Generating sample '(name)'"
        -   `Sampling <risk-sampling_>`_
    *   -   "Training model '(name)'"
        -   `Train <risk-train_>`_
    *   -   "Predicting: (model) on (dataset)", "Importing prediction '(name)'"
        -   `Inference <risk-inference_>`_
    *   -   "Evaluating predictions ((truth))"
        -   `Evaluation <risk-evaluation_>`_
    *   -   "Allocating deforestation for '(name)'"
        -   `Deforestation allocation <risk-allocation_>`_

During a download, the indicator alternates between the layer and its tiles (for example "'(name)' — tile 3/12"), or reads "'(name)' — queued, waiting for another download to finish".

.. shot: intro-task-log | The lower-right corner of the window with the Logger panel open during a harmonization of the demo project: the header "Logger" with its cross, and timestamped lines START Harmonizing variables, several STEP lines and one DONE line. Crop to the panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/intro-task-log.png
    :alt: The Logger panel with the lines of a harmonization task

To read the history of the session, select the clock button next to the indicator. The **Logger** panel lists every task with the time of each line:

-   "START": the task began;
-   "STEP": a step of the task;
-   "DONE": the task ended;
-   "FAIL": the task failed, with the error; and
-   "CNCL": the task was cancelled.

Before the first task, the panel reads "No activity yet." Close it with its cross.

A failed task also shows an error message, and its row in the step's list gets the status "failed" with the details.

.. _risk-project:

Project
-------

All work happens inside a *project*: one AOI, its variables, datasets, sample designs, models, predictions and evaluations. A project is a folder in your SEPAL home.

Use the **Project** dialog to create, save, open, rename and delete projects. It opens by itself when the app starts. Afterwards, select **Project** in the left rail.

.. important::

    The app does not save the project by itself after every change. A background task writes the project file when it ends, but the settings you change in between are only kept once you select **Save**. Save before closing the browser tab or opening another project.

When no project is open
^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-continue | The Project dialog right after the app starts, with saved projects and none open: the tinted card "Continue where you left off" with the name martinique, the Continue button and "modified 2 hr ago", then the buttons New project and "Manage projects… (1)". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/intro-project-continue.png
    :alt: The Project dialog with no project open, offering to continue the last project

With saved projects, the dialog offers the one changed last in a card titled **Continue where you left off**, with its name and when it was changed (for example "modified 2 hr ago"). Select **Continue** to open it.

With no saved project, the dialog reads **No project open** and "Create a project, then set its area of interest in the Area of Interest tab — or open a saved one."

Below are two buttons:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Button
        -   Description
    *   -   **New project**
        -   Asks for a name and creates an empty project (see `Create a project <risk-project-create_>`_).
    *   -   **Manage projects… (3)**
        -   Lists the saved projects, to open, rename or delete one (see `Open, rename and delete projects <risk-project-manage_>`_). The label gives their number. With no saved project, the button reads **No saved projects yet** and is disabled.

.. tip::

    Creating a project first is not required. Go straight to the `Area of Interest <risk-aoi_>`_ step and select an area: the app creates a project named after the area and today's date (for example ``Martinique_20261126``). If that name is taken, it adds ``_2``, ``_3`` and so on.

When a project is open
^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-open | The Project dialog with the demo project open and saved: the tinted card with martinique in bold, the "saved" chip and the pencil icon, the line "10 raw · 17 harmonized · 5 models", the line "saved 5 min ago", then the buttons New, Manage and Save. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/intro-project-open.png
    :alt: The Project dialog with a project open

The dialog shows a card with:

-   the project's name;
-   a chip: **saved** when nothing changed since the last save or since the project was opened, or **unsaved**, in orange, as soon as something changes;
-   a pencil icon, to rename the project;
-   the number of variables and models (for example "9 raw · 12 harmonized · 3 models"); and
-   when the project was last saved (for example "saved 5 min ago"), or "never saved".

Below the card are three buttons: **New** creates another project, **Manage** opens the list of saved projects, and **Save** saves the open project.

The **unsaved** chip is also shown in the **Project Summary** dialog, and a dot follows the app name at the top of the expanded rail ("Spatial Risk ●").

.. _risk-project-create:

Create a project
^^^^^^^^^^^^^^^^

.. shot: intro-project-new | The "New Project" form open over the Project dialog, with martinique typed in the Project name field and the Create button enabled. Crop to the form.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/intro-project-new.png
    :alt: The New Project form with a project name typed

To create a project:

1.  Select **New project** (or **New** when a project is open).
2.  If the open project has unsaved changes, the **Discard unsaved changes?** dialog opens. Select **Cancel** to go back and save, or **Discard & New** to go on without saving.
3.  Enter a name in the **Project name** field of the **New Project** form.
4.  Select **Create** (or press Enter).

The name accepts letters, numbers, spaces, hyphens (``-``) and underscores (``_``) only. Spaces at the start and at the end are removed. The name must not be empty and must differ from every saved project. It is checked while you type:

-   "Use only letters, numbers, spaces, hyphens and underscores": remove the other characters.
-   "A project named '(name)' already exists.": choose another name, or select **Load it instead** to open **Manage projects** with that project selected.

The app confirms with "Project '(name)' created.", the dialog closes and the map is cleared. The new project is empty and marked **unsaved**: it is written to your SEPAL home the first time you select **Save**, or when its first task ends. Start with the `Area of Interest <risk-aoi_>`_ step.

.. _risk-project-save:

Save a project
^^^^^^^^^^^^^^

To save the open project, select **Project** in the left rail, then **Save**.

The app saves the project file together with the AOI, and confirms with "Saved to (path of the project file)". Two reminders can follow the path:

-   "(note: no variables yet)": the project has no variable; or
-   "(note: no reference raster set yet)": the project has variables but no reference raster (see `Harmonization <risk-harmonization_>`_).

The chip then reads **saved**.

When a project that was never saved in this session has the name of a project already in your SEPAL home, the **Overwrite existing project?** dialog asks "A saved project named '(name)' already exists. Overwrite it?". Select **Overwrite** to replace the saved project file, or **Cancel** to keep it.

.. _risk-project-manage:

Open, rename and delete projects
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-manage | The "Manage projects" dialog with the one saved project of the demo, martinique, selected and carrying the outlined "open" chip, its row showing the chips ("10 raw", "17 harmonized", "5 models", "9 predictions"), "modified 5 min ago", and on the right its size, a pencil and a red bin; the Search projects field empty; Cancel and Load at the bottom. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/intro-project-manage.png
    :alt: The Manage projects dialog with three saved projects

**Manage projects** lists every saved project, in alphabetical order, with:

-   an **open** chip on the project that is open now;
-   chips for its number of source variables ("9 raw"), harmonized and derived layers ("12 harmonized"), models ("3 models (2 trained)") and predictions ("3 predictions"). The model chip is coloured when at least one model is trained, and the prediction chip when there is at least one prediction;
-   when it was last changed (for example "modified 2 days ago");
-   its size on disk, measured when the dialog opens ("…" until it is known); and
-   a pencil icon and a red bin icon.

A project whose file cannot be read shows the reason, or "unreadable project file", in place of the chips. It cannot be opened, but it can be deleted.

With no saved project, the dialog reads "No saved projects found."

To open a project:

1.  Enter text in the **Search projects** field to keep only the projects whose name contains it, in upper or lower case. When none does, the list reads "No projects match '(text)'."
2.  Select a project.
3.  Select **Load** (or press Enter).

The app confirms with "Project '(name)' loaded.", closes the dialog, frames the AOI on the map and unlocks the steps the project has reached.

.. attention::

    Opening a project, with **Load** or **Continue**, replaces the open one without asking. Unsaved changes of the open project are lost: select **Save** first.

To rename a project:

1.  Select the pencil icon on its row, or next to the name of the open project.
2.  Enter the new name in the **Project name** field. It follows the same rules as a new project's name.
3.  Select **Rename** (or press Enter). The button stays disabled while the name is not valid or has not changed.

The app renames the project folder and its project file, and confirms with "Project '(old name)' renamed to '(new name)'." When the renamed project is the open one, the app opens it again from the saved files, which is why it has to be saved first.

To delete a project:

1.  Select the red bin icon on its row. The **Delete project?** dialog gives the size of the project folder.
2.  Enter the project's name in the confirmation field, exactly, with the same upper and lower case.
3.  Select **Delete** (or press Enter).

The app confirms with "Project '(name)' deleted." and **Manage projects** stays open.

.. attention::

    Deleting removes the whole project folder: rasters, samples, trained models and predictions. It cannot be undone.

    Deleting the open project closes it first, and its unsaved changes are lost. The dialog says so: "This project is currently open. It will be closed and unsaved changes will be lost."

Where the files are
^^^^^^^^^^^^^^^^^^^

Each project is a folder named after the project, under ``module_results/spatial_risk_module/`` in your SEPAL home:

.. list-table::
    :header-rows: 1
    :widths: 35 65

    *   -   Inside the project folder
        -   Content
    *   -   ``<project name>_project.json``
        -   The project file: the list of variables, datasets, sample designs, models, predictions and evaluations, and their settings. A folder without this file is not listed as a project.
    *   -   ``aoi.geojson``
        -   The outline of the AOI.
    *   -   ``data_raw/``
        -   The source layers downloaded or prepared in the `Variables <risk-variables_>`_ step.
    *   -   ``data/``
        -   The harmonized and derived rasters, all on the project's grid.
    *   -   ``samples/``
        -   The sample designs.
    *   -   ``allocation/``
        -   One folder per run of the `Deforestation allocation <risk-allocation_>`_ tool.

The other folders hold the models, the risk maps and the evaluation results. The chapter of each step says what it writes.

.. note::

    Do not move, rename or edit these files while the app is running. Use the pencil icon to rename a project: the project file stores the full path of every layer, and the app updates them all.

Common messages
^^^^^^^^^^^^^^^

"No project to save. Create or load a project first."
    **Save** was selected while no project was open. Create a project, or open one, first.

"Save the project before renaming it."
    The open project has unsaved changes or was never saved. Select **Save**, then select the pencil icon again.

"A background task is still writing to this project. Wait for it to finish before renaming."
    A download, a harmonization, a training or another task of this project is still running. Wait for it to end (follow it in the task indicator), then rename.

"A background task is still writing to this project. Wait for it to finish before deleting."
    The same, for a deletion. The confirmation field is hidden until the task ends: select **Cancel**, wait, then select the red bin icon again.

"A background task is still writing to this project. Wait for it to finish before loading it again."
    The project you are opening still has a task running, started before you left it. Wait for the task to end, then select **Load** again.

"Some cloud layers could not be rebuilt and are not listed: (names). They stay saved in the project; reload it once Earth Engine is reachable."
    The project opened, but the listed GEE layers that were not downloaded yet could not be prepared again. Check your GEE connection, then open the project again with **Manage** and **Load**. Nothing is lost.

.. _risk-summary:

Project summary
---------------

.. shot: intro-summary-models | The Project Summary dialog for the demo project on the Trained models tab: the header with martinique, the "saved" chip and the line "AOI: Martinique — years: 2001, 2010, 2020 — 10 raw · 17 processed · …", the seven tabs, and the table "Models (5)" with its line "5 model(s) · 5 trained" and the columns Name, Type, Year, Samples, Deviance, Params. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/intro-summary-models.png
    :alt: The Project Summary dialog on the Trained models tab

The **Project Summary** dialog gathers, in one place, everything the open project holds. It is read-only: nothing can be run, edited or deleted from it. Use it to check a project before training or reporting, and go to the matching step to change something.

To open it, select **Project Summary** in the left rail. With no project open, it reads "No project open. Create or load a project first."

The header shows:

-   the project's name and its **saved** or **unsaved** chip; and
-   one line with the name of the AOI, the years found in the project's layers, and the number of raw variables, processed layers, datasets, samples, models, predictions and evaluations.

Below are seven tabs. Each holds one table, with its title followed by the number of rows, a line of totals and, when empty, a short message. A value that is not set is shown as "—". Hover over a cell that is cut to read it in full.

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Tab
        -   Table
    *   -   **Raw variables**
        -   **Source variables**: the layers added in the `Variables <risk-variables_>`_ step. Totals: the number of layers, and how many are vector and raster. Columns:

            -   **Name**, with a **ref** chip on the reference raster;
            -   **Type**: vector or raster;
            -   **Raster type**; and
            -   **Year**.

            Empty: "No raw variables yet."
    *   -   **Harmonized variables**
        -   **Derived variables**: the layers on the project's grid, both those made in the `Harmonization <risk-harmonization_>`_ step and those made in the `Derived layers <risk-derived_>`_ step. Totals: as above. Columns:

            -   **Name**;
            -   **Derived from**: the source variable whose name the layer's name starts with, or "—";
            -   **Raster type**; and
            -   **Year**.

            Empty: "No harmonized variables yet."
    *   -   **Datasets**
        -   **Datasets**: the datasets of the `Dataset <risk-dataset_>`_ step. Totals: the number of datasets. Columns:

            -   **Name**;
            -   **Target**: the layer to predict;
            -   **Feats**: the number of features; and
            -   **Year**.

            Empty: "No datasets registered yet."
    *   -   **Samples**
        -   **Sample designs**: the sets of points of the `Sampling <risk-sampling_>`_ step. Totals: the number of designs and of points. Columns:

            -   **Name**;
            -   **Strategy**, followed by the allocation when the design has one;
            -   **Points (class counts)**: the number of points and, for a stratified design, the number per class (the first ten classes, then for example "+2 more"); and
            -   **Seed**.

            Empty: "No sample designs generated yet."
    *   -   **Trained models**
        -   **Models**: the models of the `Train <risk-train_>`_ step. Totals: the number of models, and how many are trained. Columns:

            -   **Name**, with a green check mark once the model is trained;
            -   **Type**;
            -   **Year**;
            -   **Samples**: the number of sample points used;
            -   **Deviance**, rounded to three decimals; and
            -   **Params**: the parameters of the model.

            Empty: "No models trained yet."
    *   -   **Predictions**
        -   **Predictions**: the risk maps of the `Inference <risk-inference_>`_ step. Totals: the number of predictions, and how many are active. Columns:

            -   **Model**;
            -   **Dataset**;
            -   **Year**;
            -   **Window**; and
            -   **Active**: a check mark, or "—".

            Empty: "No predictions generated yet."
    *   -   **Evaluations**
        -   **Evaluations**: the saved runs of the `Evaluation <risk-evaluation_>`_ step. Totals: the number of evaluations. Columns:

            -   **Name**;
            -   **# Pred**: the number of predictions compared;
            -   **Cell sizes**;
            -   **Metrics**: the chosen metrics, or "all"; and
            -   **Created**.

            Empty: "No evaluations saved yet."

The tables follow the project: a layer, a model or a prediction appears in its tab as soon as its step has created it.

.. _risk-aoi:

Area of interest
----------------

.. labels-ok: AOI selection method; Administrative definitions; Custom geometries; Country/Province; Admin level 1; Admin level 2; Vector file; Drawn shapes; Point file; GEE Asset name; Select an AOI name; Select an asset; Select AOI; Table file; column; value; id; latitude; longitude

The area of interest (AOI) is the area the project maps risk for. Every predefined variable is cut to it when it is fetched from Google Earth Engine (GEE), and every later step works inside it.

Open the **Area of Interest** step, the first step of the **Workflow** panel. The step is always available, even with no project open. Once an area is selected, the step's header shows the area's name.

.. shot: aoi-admin | The Area of Interest step with AOI selection method = Country/Province, Country/Province = Martinique, after Select AOI: the Martinique outline drawn on the map, zoomed to it. Crop to the Workflow panel plus the map.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/aoi-admin.png
    :alt: Martinique selected as an administrative area and drawn on the map

Select the area
^^^^^^^^^^^^^^^

To select the AOI:

1.  Choose a method in the **AOI selection method** dropdown menu.
2.  Fill out the fields of the method.
3.  Select **Select AOI** (or press the Enter key). The button stays disabled until the fields are complete.

The app confirms with "The AOI has been selected".

.. shot: aoi-methods | The Area of Interest step with the AOI selection method dropdown open, showing the two groups (Administrative definitions, Custom geometries) and the seven methods. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/aoi-methods.png
    :alt: The AOI selection methods, in two groups

The dropdown menu lists the methods in two groups, **Administrative definitions** and **Custom geometries**:

.. list-table::
    :header-rows: 1
    :widths: 20 45 35

    *   -   Method
        -   Fields
        -   Notes
    *   -   **Country/Province**
        -   **Country/Province**: a country.
        -   The boundaries are the 2024 edition of the Global Administrative Unit Layers (GAUL) of the Food and Agriculture Organization of the United Nations (FAO), read from GEE.
    *   -   **Admin level 1**
        -   **Country/Province**, then **Admin level 1**: a first-level unit (a region, state or department).
        -   Each list fills in once the level above is chosen.
    *   -   **Admin level 2**
        -   **Country/Province**, **Admin level 1**, then **Admin level 2**: a second-level unit (a province or district).
        -
    *   -   **Vector file**
        -   **Vector file**: a .shp, .geojson, .gpkg or .kml file in your SEPAL folder. **column** and **value**: optional filter.
        -   With **column** left on "All features", every feature of the file forms the AOI. Choose a column, then a value, to keep only the matching features.
    *   -   **Drawn shapes**
        -   Shapes drawn on the map with the drawing tools that appear, and an optional name in **Select an AOI name**.
        -   All the drawn shapes together form the AOI. Without a name, the AOI is called ``drawn_`` plus the date and time.
    *   -   **Point file**
        -   **Table file**: a .csv or .txt table. **id**, **latitude** and **longitude**: three different columns of the table.
        -   The coordinates are read as decimal degrees (WGS84).
    *   -   **GEE Asset name**
        -   **Select an asset**: a GEE table (feature collection) or image you can read, chosen from the list of your assets or entered as its full ID.
        -   For a table, "Column" and "Value" keep only the matching features, as for a vector file.

.. tip::

    Everything after this step (downloads, harmonization, sampling, inference) grows with the area. Start with a province or a district while learning the app.

What happens when an area is selected
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

When an area is selected:

-   The area is drawn on the map and the map zooms to it.
-   If no project is open, the app creates one, named after the area and today's date (for example ``Martinique_20261126``). If a project with that name already exists, the new one gets ``_2``, ``_3`` and so on. See `Project <risk-project_>`_.
-   The area is saved with the project. A drawn area and an area read from a vector or point file are also written to ``aoi.geojson`` (in WGS84) in the project folder. An administrative area and a GEE asset are saved as a reference only (the administrative code or the asset ID) and read from GEE again each time the project is opened.
-   The `Variables <risk-variables_>`_ step unlocks.

When a project is opened again, the step shows the method and the fields the area was selected with, and the area is drawn on the map. An area that came from a vector or point file is drawn from the copy saved in the project: the file is not read again.

Change the AOI
^^^^^^^^^^^^^^

To change the AOI, select another area in the same way. The new area replaces the project's AOI at once.

.. attention::

    Changing the AOI changes nothing else in the project. The variables already added keep the area they were added with, and the files already downloaded, harmonized, sampled or predicted stay cut to the old area. To work on another area, create a new project (see `Project <risk-project_>`_).

Common messages
^^^^^^^^^^^^^^^

"The AOI has been selected"
    The area is selected, drawn on the map and saved with the project.

"Please draw a shape in the map"
    **Drawn shapes** was chosen, but the map holds no shape. Draw at least one shape with the drawing tools, then select **Select AOI** again.

"No features found where (column) = (value)"
    No feature of the vector file has that value in that column. Choose another value, or set **column** back to "All features".

"Duplicate column selected — each column must be different"
    In **Point file**, the same column is chosen twice among **id**, **latitude** and **longitude**. Choose three different columns.

"It seems like you do not have access to the input asset or it does not exist."
    The GEE asset ID is wrong, or the asset is not shared with your GEE account. Check the ID and the asset's sharing settings in GEE.

.. _risk-variables:

Variables
---------

A *variable* is one input layer of the risk model: the forest cover of a given year, the elevation, the roads, the protected areas and so on. The **Variables** step collects the *source variables* of the project, the layers as they come from their source. The `Harmonization <risk-harmonization_>`_ step then brings them all onto one grid.

Open the **Variables** step of the **Workflow** panel. Until an AOI is selected, the step is locked and reads "Select an area of interest first".

A variable is either:

-   **Predefined**: a ready-made layer built in GEE from a published dataset and cut to your AOI (see `The predefined catalogue <risk-variables-catalogue_>`_); or
-   **User**: your own data, as a raster file, a vector file or a GEE image asset (see `Add your own variable <risk-variables-custom_>`_).

Three properties of a variable matter in the later steps:

-   Its *data type*: raster or vector. A vector variable is rasterized during harmonization.
-   Its *raster type*: **Continuous** for measured values (such as elevation) or **Categorical** for classes and 0/1 masks. It decides how the layer is resampled, drawn and used by the models.
-   Its *year*. A *static* variable has no year (elevation, rivers). A *temporal* variable describes one year and is added once per year you need (forest cover in 2001, 2010 and 2020 makes three variables).

Each variable is stored under a *key*: its name, followed by ``_`` and its year when it has one (for example ``forest_tmf_2010``). The key is also the name of the downloaded file. Two variables cannot share a key.

The variable list
^^^^^^^^^^^^^^^^^

.. shot: variables-list | The Variables step of the demo project before the download: the New variable button, the Source variables (10) table with forest_tmf for 2001, 2010 and 2020, subj, altitude, slope, roads, rivers, towns (2010) and protected_area, all with the status "pending", the subtitle "raster · cloud" and the Download icon, and under the table the Download 10 pending button. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/variables-list.png
    :alt: The Variables step with downloaded and pending source variables

From top to bottom, the step holds:

-   a one-line description with an information button, which opens **About variables & data sources**;
-   the **New variable** button;
-   the **Source variables** table, with the number of variables in brackets and an arrow to fold it; and
-   the bulk download button, shown only while some variables are not downloaded yet (see `Download the variables <risk-variables-download_>`_).

With no variable yet, the table reads "No variables added yet."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Column
        -   Description
    *   -   **Name**
        -   The variable's name. Under it, a line gives the data type and where the data are now: "raster · cloud" for a GEE layer that is not downloaded yet, "raster · local" or "vector · local" for a file in your SEPAL folder. A **ref** chip marks the variable the project's reference raster is built from (see `Harmonization <risk-harmonization_>`_).
    *   -   **Year**
        -   The year of a temporal variable. Empty for a static one.
    *   -   **Status**
        -   "pending": a GEE layer waiting to be downloaded; "running": its download is in progress; or "ready": the variable is a local file.
    *   -   **Actions**
        -   The row's buttons (see below). Hover over a button to see its name.

The row actions, from left to right:

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Action
        -   Description
    *   -   **Download**
        -   Downloads this variable from GEE. Shown on "pending" rows only. While the download runs, the button is an hourglass.
    *   -   **Show on map** / **Remove from map**
        -   Draws the layer on the map, or takes it off (see `Show a variable on the map <risk-variables-map_>`_). A GEE asset entered as an ID that starts with neither ``users/`` nor ``projects/`` has no map button until it is downloaded.
    *   -   **Edit**
        -   Opens the **Edit Variable** dialog (see `Edit a variable <risk-variables-edit_>`_).
    *   -   **Delete**
        -   Removes the variable from the project (see `Remove a variable <risk-variables-remove_>`_).

**Edit** and **Delete** are disabled on a row while it is downloading.

Add a predefined variable
^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-add-predefined | The Add Variable dialog with Source = Predefined, Variable = Forest cover (Hansen GFC), the read-only Variable type (Google Earth Engine asset), Tree cover threshold (%) = 30, Year = 2020 with its hint "Forest cover on 1 January 2020, i.e. the state at the end of 2019.", the read-only Raster type (Categorical), the collapsed Visualization parameters panel and the line "Will be saved as 'forest_gfc_tc30_2020'.". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/variables-add-predefined.png
    :alt: The Add Variable dialog filled out for a predefined forest cover layer

To add a predefined variable:

1.  Select **New variable**. The **Add Variable** dialog opens.
2.  Leave **Source** on **Predefined**.
3.  Choose a layer in **Variable**. The list is grouped by theme. Once a layer is chosen, the information icon on the right side of the field opens a description of the layer: how it is built and where the data come from.
4.  Fill out the layer's own fields: its parameters, and its **Year** or its **Start year** and **End year** (see `The predefined catalogue <risk-variables-catalogue_>`_).
5.  Optional: open **Advanced parameters** or **Visualization parameters** to change them (see below).
6.  Select **Add** (or press the Enter key).

The dialog closes and the variable joins the list with the status "pending". Nothing is downloaded yet (see `Download the variables <risk-variables-download_>`_).

To leave the dialog without adding anything, select **Cancel** or press the Esc key. Selecting a point outside the dialog does not close it.

The fields of the form:

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Field
        -   What it does
    *   -   **Source**
        -   **Predefined** or **User**. Default: **Predefined**.
    *   -   **Variable**
        -   The catalogue layer.
    *   -   **Variable type**
        -   Read-only: every predefined layer is a **Google Earth Engine asset**.
    *   -   The layer's parameters
        -   Fields that depend on the layer, each with a hint under it. They start on the catalogue defaults. A **MapBiomas region** is pre-selected from the country of the AOI.
    *   -   **Year**
        -   For a temporal layer: the year, chosen from the years the source covers, newest first. It starts on the newest year. For the forest cover layers, the hint spells out the date, for example "Forest cover on 1 January 2020, i.e. the state at the end of 2019."
    *   -   **Start year** and **End year**
        -   For a layer that maps a change over a period, in place of **Year**. Both are empty at first and must be chosen. The end year must be later than the start year. Forest is taken on 1 January of the start year, and events up to 31 December of the year before the end year count.
    *   -   **Period**
        -   For most change layers, above the two years: **Over a period** (default) asks for **Start year** and **End year**; **One year** asks for a single **Year** and maps the changes of that calendar year. For several climate and fire layers, a field with the same name sits under **Year** and chooses **Whole year** (default) or one month, **January** to **December**.
    *   -   **Raster type**
        -   Read-only: **Continuous** or **Categorical**. For some layers it follows a parameter (for example the **Measure** of the active fires).
    *   -   **Advanced parameters**
        -   A folded panel with the parameters most users leave alone, shown for the layers that have some. Its title counts the values that differ from the defaults, for example "(2 changed)". **Reset to defaults** puts them all back.
    *   -   **Visualization parameters**
        -   A folded panel with the layer's colours on the map (see `Visualization parameters <risk-variables-vis_>`_).

Under the fields, a line shows the key the variable will get, for example "Will be saved as 'forest_gfc_tc30_2020'.". The parameters are part of the name: a non-default value adds a short code to it (``roads_grip``, ``slope_pct``, ``precipitation_sep``), and a few parameters are always written (``forest_gfc_tc30``, ``temperature_2m_median``). The same layer can therefore be added several times with different settings, each as its own variable.

If the key is already used in the project, the line reads "'forest_gfc_tc30_2020' already exists — creating will replace it." and **Add** asks for confirmation in the **Replace variable?** dialog. Replacing a variable that was already downloaded sets it back to "pending": it must be downloaded again.

A year, month or source for which the dataset has no data is refused in red inside the dialog, before anything is sent to GEE.

.. _risk-variables-catalogue:

The predefined catalogue
^^^^^^^^^^^^^^^^^^^^^^^^

The catalogue holds 26 layers in eight groups. In the tables below, *advanced* marks a parameter found in the **Advanced parameters** panel, and the first value listed for a parameter is its default unless stated otherwise. All layers are rasters cut to the AOI. Binary layers hold 1 where the feature is present and 0 elsewhere.

Terrain
"""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Data
        -   What it gives
        -   Parameters
    *   -   **Altitude (DEM)**
        -   A digital elevation model (DEM): NASA SRTM 30 m by default.
        -   Elevation in metres. Continuous, static.
        -   **Elevation source** (advanced): **SRTM (NASA)**, **Copernicus GLO-30** or **NASADEM**.
    *   -   **Slope (DEM)**
        -   The same elevation models.
        -   Terrain slope. Continuous, static.
        -   **Elevation source** (advanced), as for altitude. **Slope unit** (advanced): **Degrees** or **Percent** (45° = 100 %).

Infrastructure
""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Data
        -   What it gives
        -   Parameters
    *   -   **Protected areas (WDPA)**
        -   The World Database on Protected Areas (WDPA), and optionally the database of other effective area-based conservation measures (OECMs).
        -   Binary mask, 1 = inside a protected area. Static with **Current**, one variable per year with **By year**.
        -   **Period**: **Current** (every site in the database today) or **By year** (the sites designated by 31 December of the chosen **Year**, from 2000 on; boundaries are today's). Advanced: **Status** (default: **Designated**, **Inscribed**, **Established** and **Proposed**; **Adopted** can be added), **Site types** (**Protected areas**, default, and **OECMs**), **IUCN categories** (four groups of International Union for Conservation of Nature categories, all selected), **Designation type** (**National**, **International**, **Regional**, all selected) and **Marine areas** (**Include marine areas** or **Exclude marine areas**).
    *   -   **Roads (OSM / GRIP4)**
        -   OpenStreetMap (OSM) by default, or the Global Roads Inventory Project (GRIP4), a snapshot from about 2018.
        -   Binary mask, 1 = road. Static.
        -   **Road source** (advanced): **OpenStreetMap** or **GRIP4 (~2018)**. With GRIP4, **Road types** (advanced): **Highways**, **Primary roads**, **Secondary roads**, **Tertiary roads** and **Local roads**, all selected by default. A road type absent from the AOI gives an all-zero layer.
    *   -   **Towns / urban areas (JRC GHSL)**
        -   The Global Human Settlement Layer (GHSL) of the Joint Research Centre (JRC).
        -   Binary mask, 1 = urban, for the five-year epoch nearest to the chosen year. Temporal.
        -   **Year**: from 1975. **Urban definition** (advanced): **Population + built-up thresholds** (default), with **Population threshold** (1 to 999, default 15 people per 100 m cell) and **Built-up threshold (m²)** (1 to 999, default 90); or **Settlement model (SMOD) classes**, with **Settlement classes** (seven classes at 1 km; the four urban ones are selected by default).

Water
"""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Data
        -   What it gives
        -   Parameters
    *   -   **Rivers (OSM)**
        -   The OSM Water Layer.
        -   Binary mask, 1 = water. Static.
        -   **Water classes** (advanced): **Large lake or river**, **Major river**, **Canal** and **Small stream** are selected; **Ocean** can be added.
    *   -   **Surface water (JRC GSW)**
        -   JRC Global Surface Water, version 1.4 (1984 to 2021, 30 m).
        -   Binary mask, 1 = water. Static. Changes after 2021 are missing.
        -   **Minimum water occurrence (%)** (advanced): 1 to 100, default 1. **Water types** (advanced): **Permanent** and **Seasonal** are selected; **Ephemeral** can be added.
    *   -   **Surface water (MapBiomas)**
        -   MapBiomas Water for Brazil, Bolivia and Peru.
        -   Binary mask, 1 = water in the year or in the chosen month. Temporal.
        -   **MapBiomas region**: **Brazil**, **Bolivia** or **Peru**. **Year**: from 1985. **Period**: **Whole year** or one month (Peru has annual maps only).

Forest
""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Data
        -   What it gives
        -   Parameters
    *   -   **Forest cover (Hansen GFC)**
        -   Hansen Global Forest Change (GFC).
        -   Binary mask, 1 = forest on 1 January of the chosen year: the pixels above the tree-cover threshold in 2000, minus the loss of every earlier year. Temporal.
        -   **Tree cover threshold (%)**: 1 to 100, default 30. **Year**: from 2001.
    *   -   **Forest cover (JRC TMF)**
        -   JRC Tropical Moist Forest (TMF), annual changes.
        -   Binary mask, 1 = forest on 1 January of the chosen year. Temporal.
        -   **Year**: from 2001. **Forest definition** (advanced): **Undisturbed forest only**, **Undisturbed + degraded forest** or **Undisturbed + degraded + regrowth**.
    *   -   **Land cover (MapBiomas)**
        -   The MapBiomas annual land cover of the chosen region.
        -   A 0/1 mask of the selected land-cover groups, a 0/1 mask of one class, or a map with one class per group. Temporal.
        -   **MapBiomas region**: **Brazil**, **Pan-Amazon**, **Bolivia**, **Colombia**, **Ecuador**, **Paraguay**, **Peru** or **Venezuela**. **Output**: **Mask of selected groups**, **Mask of one class** or **One class per group**. With the mask, **Groups shown as 1**: **Forest** (default), **Other natural vegetation**, **Farming**, **Non-vegetated**, **Water**. With one class, **Class shown as 1**: a class of the region's MapBiomas legend, for example **Oil palm**, **Mining** or **Urban infrastructure**; a class that has sub-classes includes them. **Year**: from 1985; the last year depends on the region.

Forest change
"""""""""""""

These layers are ready-made *targets*: the event the model learns to predict. They hold 1 where forest present at the start changed during the period, 0 where it remained, and no data where there was no forest at the start. All take a **Start year** and an **End year**.

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Data
        -   What it gives
        -   Parameters
    *   -   **Deforestation (Hansen GFC)**
        -   Hansen GFC.
        -   1 = forest on 1 January of the start year that is lost before 1 January of the end year.
        -   **Tree cover threshold (%)**: 1 to 100, default 30. **Period**, then the years, from 2001.
    *   -   **Deforestation (JRC TMF)**
        -   JRC TMF, annual changes.
        -   1 = forest at the start that is deforested land, regrowth or new water at the end. Degradation alone does not count.
        -   **Period**, then the years, from 2001. **Forest definition** (advanced), as for the TMF forest cover.
    *   -   **Deforestation (MapBiomas)**
        -   The MapBiomas deforestation and secondary-vegetation product.
        -   1 = vegetation at the start that is cleared before the end year.
        -   **MapBiomas region**: **Brazil**, **Bolivia**, **Paraguay** or **Peru**. **Period**, then the years; the first year depends on the region. **Vegetation counted** (advanced): **Primary vegetation** or **Primary and secondary vegetation**.
    *   -   **Forest degradation (JRC TMF)**
        -   JRC TMF, annual changes.
        -   1 = undisturbed forest at the start that is recorded as degraded in any year of the period; 0 = forest still undisturbed at the end.
        -   **Period**, then the years, from 2001.
    *   -   **Selective logging (MapBiomas Brazil)**
        -   The MapBiomas Brazil degradation collection (1988 to 2024). The AOI must lie inside Brazil.
        -   **By year**: 1 = logged in the year. **Over a period**: 1 = logged at least once in the period; pixels that were not native forest at the start are left out.
        -   **Period**: **By year** (default, with a **Year**) or **Over a period** (with a **Start year** and an **End year**).

Fire
""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Data
        -   What it gives
        -   Parameters
    *   -   **Burned area (MODIS / VIIRS)**
        -   The monthly burned-area products MODIS MCD64A1 (from November 2000) or VIIRS VNP64A1 (from March 2012), about 463 m.
        -   Binary mask, 1 = burned during the chosen year or month. Temporal.
        -   **Year**: from 2001. **Period**: **Whole year** or one month. **Sensor** (advanced): **MODIS (MCD64A1)** or **VIIRS (VNP64A1)**.
    *   -   **Burned area (MapBiomas)**
        -   MapBiomas Fire for Brazil, Colombia, Paraguay and Peru, 30 m.
        -   Binary mask, 1 = burned during the chosen year or month. Temporal.
        -   **MapBiomas region**. **Year**; the first year depends on the region. **Period**: **Whole year** or one month. **Burned-area source** (advanced): **MapBiomas Fire collection** or **Fire Monitor (Brazil, monthly)**, for recent months from January 2019.
    *   -   **Active fires (MODIS / VIIRS / FIRMS)**
        -   Active-fire detections, about 1 km.
        -   For the chosen year or month: a 0/1 mask of any detection, the number of fire days, or the maximum fire radiative power in megawatts (MW). Temporal. Categorical for the mask, continuous for the two other measures.
        -   **Measure**: **Any detection (0/1)**, **Fire days** or **Maximum radiative power (MW)**. **Year**: from 2001. **Period**. Advanced: **Detection confidence** (**Low and above**, **Nominal and above** by default, **High only**) and **Source** (**MODIS (MOD14A1 + MYD14A1)**, **VIIRS (VNP14A1)** or **NASA FIRMS**, which has no radiative power).
    *   -   **Fire history (MODIS)**
        -   MODIS burned area by default, or MODIS active fires.
        -   At the start of the chosen year or month, looking back a number of years: how many of those 12-month spans had fire, or the whole years since the last fire. The period itself is never included. Continuous, temporal.
        -   **Measure**: **Fire years** or **Years since last fire**. **Look-back (years)**: 1 to 20, default 10. **Year**. **Period**. **Fire data** (advanced): **Burned area** or **Active fires**.
    *   -   **Fire history (MapBiomas)**
        -   The annual MapBiomas Fire burned area, 30 m.
        -   On 1 January of the chosen year, looking back a number of years: how many of those years burned, or the whole years since the last fire. Continuous, temporal.
        -   **MapBiomas region**: **Brazil**, **Colombia**, **Paraguay** or **Peru**. **Measure** and **Look-back (years)**, as above. **Year**.

Climate
"""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Data
        -   What it gives
        -   Parameters
    *   -   **Precipitation (ERA5-Land / CHIRPS)**
        -   ERA5-Land monthly totals (about 11 km) or CHIRPS daily rainfall (about 5.5 km, between 50°S and 50°N only).
        -   Total precipitation in mm for the chosen year or month. Continuous, temporal.
        -   **Year**: from 2001. **Period**: **Whole year** or one month. **Rainfall data** (advanced): **ERA5-Land** or **CHIRPS**.
    *   -   **Temperature 2 m (ERA5-Land)**
        -   ERA5-Land, about 11 km.
        -   Air temperature at 2 m in °C for the chosen year or month. Continuous, temporal.
        -   **Aggregation metric**: **Mean**, **Max**, **Min** or **Median** (default). It combines the 12 monthly means for a whole year, or the daily means for a single month. **Year**: from 2001. **Period**.
    *   -   **Dry spell (CHIRPS / ERA5-Land)**
        -   Daily rainfall from CHIRPS (default) or ERA5-Land.
        -   Dryness at the start of the chosen year or month, measured over a look-back window. Continuous, temporal. The results depend strongly on the source and the threshold.
        -   **Measure**: **Days since rain**, **Dry days** or **Total rain (mm)**. **Rain threshold (mm/day)**: 1 to 50, default 1 (not asked for the total rain). **Look-back window (days)**: 7 to 999, default 365. **Year**: from 2001. **Period**. **Rainfall data** (advanced): **CHIRPS** (default) or **ERA5-Land**.

Administrative units
""""""""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Data
        -   What it gives
        -   Parameters
    *   -   **Subjurisdiction (FAO GAUL)**
        -   FAO GAUL, 2024 edition.
        -   A categorical raster in which each administrative unit of the AOI has its own value. Static. It is used to stratify the Jurisdictional and Nested REDD+ (JNR) models (see `The models <risk-models_>`_).
        -   **Administrative level** (advanced): **District (level 2)** (default) or **Province (level 1)**.

.. note::

    A MapBiomas layer needs an AOI that lies inside the chosen region. The check runs when the layer is downloaded, and the download of that layer stops if less than 95 % of the AOI is inside the region.

.. _risk-variables-custom:

Add your own variable
^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-add-custom | The Add Variable dialog with Source = User, Name = "concessions", Variable type = Local raster file, a GeoTIFF picked in Select file, Year (optional) empty, Raster type = Categorical, the Visualization parameters panel open with the two classes 0 Absent and 1 Present, the Palette button and the legend preview, and the line "Will be saved as 'concessions'.". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/variables-add-custom.png
    :alt: The Add Variable dialog filled out for a local raster file

To add your own layer:

1.  Select **New variable**.
2.  Set **Source** to **User**.
3.  Enter a **Name**.
4.  Choose the **Variable type**: **Local raster file**, **Google Earth Engine asset** or **Local vector file**.
5.  Fill out the fields of that type (see the table below).
6.  Select **Add** (or press the Enter key).

.. list-table::
    :header-rows: 1
    :widths: 25 20 55

    *   -   Field
        -   Shown for
        -   What it does
    *   -   **Name**
        -   All types
        -   The variable's name in the lists, the legends and the file names. Required. The line under the field shows the key the variable gets ("Will be saved as '…'.") or warns that the key already exists.
    *   -   **Variable type**
        -   All types
        -   Where the layer comes from. Default: **Local raster file**.
    *   -   **Select file**
        -   Raster and vector files
        -   A file in your SEPAL folder. A raster file is a .tif, .tiff, .vrt or .nc file. A vector file is a .geojson, .json, .gpkg or .shp file.
    *   -   **Select an asset**
        -   GEE asset
        -   A GEE image, chosen from the list of your image assets or entered as its full ID. Tables are not listed: a variable from a GEE asset is a raster.
    *   -   **Band**
        -   Raster file and GEE asset
        -   Shown only when the raster has two bands or more: a variable uses one band. The field starts on the first band. A raster with one band is used as it is.
    *   -   **Scale (m, optional)**
        -   GEE asset
        -   The pixel size, in metres, used when the asset is downloaded. Left empty, the asset is downloaded at 30 m.
    *   -   **Year (optional)**
        -   All types
        -   The year of a temporal layer, so that the same name can be added once per year. Leave empty for a static layer.
    *   -   **Raster type**
        -   Raster file and GEE asset
        -   **Continuous** for measured values or **Categorical** for classes and 0/1 masks. Default: **Categorical**.
    *   -   **Rasterization method**
        -   Vector file
        -   How the features become pixels during harmonization: ``binary`` gives 1 where a feature is present and 0 elsewhere; ``unique`` gives one value per feature. Default: ``binary``.
    *   -   **Visualization parameters**
        -   All types
        -   A folded panel with the layer's colours on the map (see `Visualization parameters <risk-variables-vis_>`_).

As soon as a raster is chosen, the app reads its bands ("Reading the bands…"). **Add** stays disabled while they are read, and if they cannot be read ("Could not read the bands: …").

A local file is used where it is: the app does not copy it into the project. A GEE asset is added with the status "pending" and is downloaded like a predefined layer, cut to the AOI.

.. tip::

    A variable does not need to be on the project's grid, extent or coordinate reference system. The `Harmonization <risk-harmonization_>`_ step aligns every layer.

.. _risk-variables-vis:

Visualization parameters
^^^^^^^^^^^^^^^^^^^^^^^^

The **Visualization parameters** panel sets how a layer is drawn on the map and in its legend. It never changes the data. Its fields depend on the raster type, and a preview of the legend closes the panel.

.. shot: variables-vis-continuous | The Add Variable dialog for a User variable of type Local raster file with Raster type = Continuous and the Visualization parameters panel open: Colour ramp (low to high) = Viridis with its colour bar, the Invert ramp switch, Min and Max filled in after Stretch to the layer's values (2–98 %), the hint under that button, and the gradient legend preview with its three ticks. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/variables-vis-continuous.png
    :alt: The visualization fields of a continuous layer

For a continuous layer:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Option
        -   What it does
    *   -   **Colour ramp (low to high)**
        -   The colours from the lowest to the highest value: **Grayscale** (default for your own layers), **Blues**, **Greens**, **Oranges**, **Cool to warm**, **Viridis**, **Terrain**, **Heat** or **Magma**. A predefined layer whose own ramp is none of these also offers it, first in the list, as **Default**.
    *   -   **Invert ramp**
        -   Reverses the ramp.
    *   -   **Min** and **Max**
        -   The values at the two ends of the ramp. Leave both empty to let the app stretch the ramp to the layer's own values. Fill out both or neither, with **Min** below **Max**.
    *   -   **Stretch to the layer's values (2–98 %)**
        -   Your own layers only. Reads the 2nd and 98th percentiles of the layer (of a GEE asset, over the AOI) and writes them in **Min** and **Max**.

For a categorical layer, the panel lists the classes, one row per value:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Option
        -   What it does
    *   -   **Find the classes in the layer**
        -   Your own layers only. Lists the values found in a sample of the layer (of a GEE asset, over the AOI). The classes already listed keep their colour, label and visibility. A rare value can be missed: add it by hand. For a vector file with the ``unique`` method, the button lists one class per feature, in file order, named from the file's first text column.
    *   -   Colour square
        -   Opens a colour picker for the class.
    *   -   **Label**
        -   The class's name in the legend.
    *   -   Eye icon
        -   Hides or shows the class. A hidden class is drawn transparent, and so is every value that is not listed. At least one class must stay visible.
    *   -   Cross icon
        -   Removes the class from the list.
    *   -   **Add a value**
        -   Adds a class for the whole number entered (select the plus icon or press the Enter key).
    *   -   **Palette**
        -   Recolours every class from one palette: **Set1**, **Set2**, **Tab10** or **Paired**.

A categorical layer holds at most 50 classes. A new layer of your own starts with two classes, 0 (**Absent**) and 1 (**Present**). For a vector file with the ``binary`` method, class 0 starts hidden, so that only the features are drawn over the basemap. A vector file with the ``unique`` method starts with no class and can be added without any: it is then drawn with automatic colours.

For a predefined layer, the panel starts on the catalogue's own colours. Once a field differs from them, the panel's title reads "Visualization parameters (changed)", and **Reset to default** restores the catalogue style. The **Subjurisdiction (FAO GAUL)** layer has no fields: "Colours are assigned at random, one per value."

.. _risk-variables-download:

Download the variables
^^^^^^^^^^^^^^^^^^^^^^

A GEE layer, predefined or your own asset, must be downloaded before it can be harmonized. To download:

-   one variable, select **Download** on its row; or
-   every variable that is not downloaded yet, select the button under the table, for example **Download 2 pending**.

The number on the button counts the "pending" variables whose download has not started. While downloads run, the button is outlined and shows an hourglass. It still starts the variables that are not downloading yet. When every pending variable is already downloading, it reads **Download** and does nothing. The button disappears once every variable is local.

.. shot: variables-download | The Variables step of the demo project while the bulk download of its ten variables runs: the rows being downloaded with the status "running" and an hourglass in place of their Download button, their Edit and Delete icons greyed, the outlined bulk button with its hourglass, and the task notification "Downloading layer …/10: '…'" with its tile count "'…' — tile …/…". Crop to the Workflow panel plus the notification.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/variables-download.png
    :alt: Two variables downloading, with their progress notification

What a download does:

-   GEE builds the layer and cuts it to the AOI. The app fetches it tile by tile and writes one GeoTIFF per variable in the ``data_raw`` folder of the project, named after the variable's key (for example ``forest_tmf_2010.tif``).
-   The file is in geographic coordinates (EPSG:4326). Its pixel size is 30 m, except for the layers whose source is coarser (for example about 463 m for the MODIS burned area and about 11 km for ERA5-Land) and for your own asset with a **Scale (m, optional)**.
-   Rasters are exported one at a time. A download started while another one runs waits for its turn.
-   Once its file is written, the variable becomes a local raster: its row reads "raster · local" and "ready". The project is saved.

A notification follows the work: "Downloading GEE layers" for a bulk download or "Downloading layer '(name)'" for one row, then for each layer "Downloading layer 1/3: '(name)'", its tiles ("'(name)' — tile 3/12") and, when it waits behind another download, "'(name)' — queued, waiting for another download to finish".

In a bulk download, a layer that fails does not stop the others: the layers downloaded before and after it are kept, and the notification ends with "Download failed: …" and the reason.

If a file with the variable's name is already in the project (for example after the variable was removed without deleting its file), the app asks first, in the **This layer is already downloaded** or **Some layers are already downloaded** dialog. The dialog lists each file with its size and date:

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Button
        -   What it does
    *   -   **Re-download**
        -   Downloads again and replaces the files.
    *   -   **Keep existing**
        -   Uses the files as they are and downloads only the other layers.
    *   -   **Cancel**
        -   Starts nothing.

.. _risk-variables-subj:

The subjurisdiction notice
""""""""""""""""""""""""""

The **Subjurisdiction (FAO GAUL)** layer gives each administrative unit a number, starting at 1. When it is downloaded, the app counts the units of the AOI:

-   Up to 254 units, the layer is saved as an 8-bit raster and nothing is shown.
-   From 255 units, the layer is saved as a 16-bit raster so that each unit keeps its own value, and a warning says so: "(name): (n) administrative units, saved as a 16-bit raster so that each unit keeps its own value."
-   Above 999 units, the warning adds that the JNR stratification separates at most 999 units: "use the province level or a smaller AOI for JNR models." To follow it, add the layer again with **Administrative level** set to **Province (level 1)**, or work on a smaller AOI.

.. _risk-variables-map:

Show a variable on the map
^^^^^^^^^^^^^^^^^^^^^^^^^^

Select **Show on map** on a row to draw the variable. The button shows an hourglass while the layer loads, then turns into **Remove from map**. Several variables can be on the map at once.

-   A "pending" GEE layer is drawn by GEE, before any download. This is the quickest way to check a layer and its parameters.
-   A local raster is drawn from its file.
-   A local vector file is drawn as outlines, in the colours of its classes.

A raster variable adds its legend to the map: one colour chip per class for a categorical layer, or a colour bar with its lowest and highest value for a continuous one, with the unit when the catalogue knows it (for example metres for the altitude). A layer drawn with random colours, such as the subjurisdictions, is marked "Categorical — colours assigned at random". A vector variable has no legend.

The colours are those of the variable's `Visualization parameters <risk-variables-vis_>`_. A layer of your own that has none is drawn in black and white (categorical) or in shades of grey stretched to its values (continuous).

Opening another project clears the map.

.. _risk-variables-edit:

Edit a variable
^^^^^^^^^^^^^^^

Select **Edit** on a row to open the **Edit Variable** dialog. It is the **Add Variable** dialog, filled out with the variable's settings, and its button reads **Save**. A downloaded predefined layer opens on its catalogue form, with its parameters.

What **Save** does depends on what changed:

.. list-table::
    :header-rows: 1
    :widths: 35 65

    *   -   Change
        -   Effect
    *   -   Nothing
        -   The dialog closes. The variable is untouched.
    *   -   Only the **Visualization parameters**
        -   The new colours are saved. The files and the harmonized copy are kept, and a layer that is on the map is redrawn.
    *   -   Anything else (the layer, a parameter, the year, the name, the file, the asset, the band, the scale, the raster type or the rasterization method)
        -   The variable is built again. A GEE layer goes back to "pending" and must be downloaded again. Its harmonized copy is dropped, so the variable must be harmonized again. Its layer is taken off the map.

.. attention::

    If the edited variable is the source of the reference raster, the reference raster is reset, and the app warns: "Reference raster was reset because its source layer '(name)' changed — re-set it in the Harmonization step."

The details of a variable (its parameters, whether it uses the catalogue colours, its grid and its file path) are shown by the **Details** button of the `Harmonization <risk-harmonization_>`_ step, not in this step.

.. _risk-variables-remove:

Remove a variable
^^^^^^^^^^^^^^^^^

.. shot: variables-remove | The "Remove variable?" dialog for the downloaded altitude variable: the message "Remove 'altitude' from this project? This cannot be undone.", the unticked checkbox "Also delete the file from disk (… MB)", the file path data_raw/altitude.tif under it, and the Cancel and Remove buttons. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/variables-remove.png
    :alt: The Remove variable dialog with its checkbox to delete the file

To remove a variable:

1.  Select **Delete** on its row. The **Remove variable?** dialog opens.
2.  Optional: tick "Also delete the file from disk (size)" to delete the variable's file too. The dialog lists the files concerned.
3.  Select **Remove**.

The variable leaves the list and the map, and the project is saved at once. This cannot be undone.

The checkbox is never ticked in advance, and it is offered only when ticking it would delete something:

-   For a downloaded layer, it deletes the GeoTIFF in the project's ``data_raw`` folder and the files that go with it. The app confirms: "Deleted 1 file(s) from disk (…)." Without the tick, the file stays, and the app finds it again if the same variable is added and downloaded later.
-   A file outside the project folder, such as a raster or vector file of your own, is never deleted. The dialog says so: "The file is outside this project's folder (…) and will be kept — only files the app created are deleted."
-   A file that another variable of the project also uses is kept: "The file is also used by '(name)' and will be kept."
-   A "pending" layer has no file, so the dialog shows no checkbox.

If the variable is the source of the reference raster, the dialog adds "It is the reference raster's source, so the reference raster will also be cleared.", and after the removal the reference raster must be set again in the `Harmonization <risk-harmonization_>`_ step.

Common messages
^^^^^^^^^^^^^^^

"Select a variable from the list."
    **Add** was selected with **Source** on **Predefined** and no layer chosen. Choose a layer in **Variable**.

"Year is required for this variable."
    The layer is temporal. Choose a **Year**.

"(field): choose a year from the list."
    A **Start year**, an **End year** or the **Year** is empty, or is not offered for the current settings. Choose it again from its list.

"The end year must be later than the start year."
    Choose an **End year** after the **Start year**.

"(field) must be a whole number between (min) and (max)."
    A numeric parameter is empty, not a whole number or out of range. Enter a value inside the range given.

"Select at least one option for (field)."
    A parameter with several choices has none selected. Select at least one.

"No data for (year): this layer needs (start) to (end), and the selected source covers (first) to (last). Pick another year, period or source."
    The dataset does not cover the period asked for. Choose another **Year**, another **Period**, or another source in **Advanced parameters**.

"NASA FIRMS has no fire radiative power. Choose MODIS or VIIRS as the source, or another measure."
    For the active fires, change the **Source** in **Advanced parameters**, or the **Measure**.

"MapBiomas (region) has this layer from (first) to (last)."
    The year is outside the collection of that region. Choose a year inside the range, or another **MapBiomas region**.

"Only (n)% of the AOI is inside MapBiomas (region) (at least 95% is needed). Choose the MapBiomas region that contains the AOI."
    Shown when a MapBiomas layer is downloaded. Edit the variable and choose the region that contains the AOI. If no region does, the layer cannot be used for this AOI.

"Variable name is required."
    Enter a **Name** for your own variable.

"Could not read the bands: (error)"
    The raster file or the GEE asset could not be opened. Check that the file is a valid raster, or that the asset exists and is shared with your GEE account, then choose it again.

"Min and Max must be numbers, Min below Max, or both empty."
    In **Visualization parameters**, fill out both **Min** and **Max**, or clear both.

"Find the classes or add a value."
    A categorical layer has no class listed. Select **Find the classes in the layer**, or enter a value in **Add a value**.

"Show at least one class."
    Every class is hidden. Select the eye icon of at least one class.

"Enter a whole number not already listed."
    The value entered in **Add a value** is not a whole number, or is already in the list.

"This layer has non-integer values: set its raster type to continuous."
    **Find the classes in the layer** found decimal values. Set **Raster type** to **Continuous**.

"More than 50 values: this layer looks continuous."
    **Find the classes in the layer** found more values than a categorical layer can list. Set **Raster type** to **Continuous**, or list by hand the values to draw.

"More than 50 features: the layer is drawn with automatic colours."
    A vector file with the ``unique`` method has more features than the class list holds. The variable can still be added.

"Only 0 and 1 were found: 0 starts hidden (transparent). Click its eye to draw it."
    Not an error. Select the eye icon of class 0 to draw it too.

"'(key)' already exists — creating will replace it."
    A variable with the same name and year is already in the project. Change the name, the year or a parameter to keep both, or confirm the replacement.

"Download failed: (error)"
    The download of a layer stopped. The reason follows the message. The layers downloaded before the failure are kept. Fix the cause when the message names one (for example a MapBiomas region), then select **Download** again.

"Reference raster was reset because its source layer '(name)' changed — re-set it in the Harmonization step."
    The variable the reference raster was built from was edited or replaced. Set the reference raster again in the `Harmonization <risk-harmonization_>`_ step.

"Reference raster was reset because its source layer '(name)' was removed — re-set it in the Harmonization step."
    The same, after the variable was removed.

"Could not toggle '(key)' on map: (error)"
    The layer could not be drawn. The reason follows the message.

"Could not delete the files: (error)"
    The variable was removed from the project, but its file could not be deleted. The reason follows the message.

"No active project — complete the AOI step first."
    No project is open. Select an area in the `Area of interest <risk-aoi_>`_ step, or open a project.

.. _risk-harmonization:

Harmonization
-------------

The source variables come from different places: each has its own coordinate reference system (CRS), pixel size and extent, and some are vector files. A model can only read layers that overlap pixel by pixel. The **Harmonization** step brings every source variable onto one grid, the *reference grid*: the same CRS, the same pixel size and the same extent. Rasters are reprojected and resampled onto it, and vector layers are rasterized onto it. The results are the *harmonized variables* that the next steps use.

Open the **Harmonization** step of the **Workflow** panel. It is locked until the project has a variable: "Add at least one variable first" (see `Variables <risk-variables_>`_). The step then counts the harmonized and derived rasters of the project, for example "3 rasters".

The step reads from top to bottom:

-   a line of help with an information icon, which opens **About harmonization**;
-   the **REFERENCE** button, which states the reference grid and opens its form;
-   the **Variables** list, with one row per source variable and its harmonization status; and
-   the **Harmonize N pending** button, shown while at least one layer still needs harmonizing.

.. shot: harmonization-list | The Harmonization step of the demo project martinique after the harmonization: the REFERENCE button reading "forest_tmf · EPSG:5490 · 30 m", the Variables (10) list with forest_tmf 2001 (with its "ref" chip), 2010 and 2020, subj, altitude, slope, roads, rivers, towns (2010) and protected_area, all "ready" with their map, details and delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/harmonization-list.png
    :alt: The Harmonization step with the reference grid set and most variables harmonized

.. _risk-harmonization-reference:

The reference grid
^^^^^^^^^^^^^^^^^^

The reference grid is defined by one raster of the project, the *reference raster*, warped to the CRS and pixel size of your choice. The warped copy fixes the three properties every harmonized layer then shares: the CRS, the pixel size and the extent.

Until a reference is set, the **REFERENCE** button is orange and reads "Not set — choose a raster and CRS", and nothing can be harmonized. Once set, it sums up the choice, for example "forest_tmf · EPSG:5490 · 30 m".

Set the reference
"""""""""""""""""

.. shot: harmonization-reference | The "Reference & projection" dialog of the demo project: Reference raster = forest_tmf_2001, EPSG = EPSG:32620 (filled by the crosshairs icon, with its tooltip "Suggest the UTM zone of the reference raster" visible), Resolution (m) = 30, and the Cancel and Set reference buttons.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/harmonization-reference.png
    :alt: The Reference and projection dialog with a raster, an EPSG code and a resolution

1.  Select the **REFERENCE** button. The **Reference & projection** dialog opens.
2.  Choose the **Reference raster**. Choose the layer whose spatial detail matters most, typically the forest-cover layer from which the deforestation target is derived.
3.  Enter the **EPSG** code of the analysis CRS, or select the crosshairs icon in the field to fill in the Universal Transverse Mercator (UTM) zone of the raster.
4.  Check the **Resolution (m)**.
5.  Select **Set reference**. The dialog closes and the button reads "Setting the reference grid…" while the raster is warped. The form cannot be opened and nothing can be harmonized until the warp ends.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Option
        -   What it does
    *   -   **Reference raster**
        -   The raster that defines the grid. The list holds every raster variable of the project, named as in the project (a layer with a year ends with it, for example ``forest_tmf_2010``). Vector variables are not listed. The raster must be on disk: a layer still in the cloud has to be downloaded in `Variables <risk-variables_>`_ first. No default.
    *   -   **EPSG**
        -   The CRS of the grid, as an EPSG code with or without its prefix (``5490`` or ``EPSG:5490``). Empty by default: choosing a raster never fills it in. The crosshairs icon ("Suggest the UTM zone of the reference raster") reads the raster and writes the code of its UTM zone, which you can still edit. Use a projected CRS in metres.
    *   -   **Resolution (m)**
        -   The pixel size of all harmonized layers. It must be a number greater than zero. 30 by default. When a raster is chosen, the field takes that layer's own pixel size, rounded to the metre; it stays editable.

With a geographic CRS (for example EPSG:4326), the form shows "… is a geographic system, so the pixel size is read in degrees, not metres. A projected system such as UTM is usually what you want here." This is advice only: the reference can still be set.

The reference raster is warped with the resampling method of its raster type (nearest neighbour for a categorical layer, bilinear for a continuous one). In the **Variables** list, its row carries the **ref** chip. The reference raster is a source variable like the others: its own row still has to be harmonized.

Change the reference
""""""""""""""""""""

To change the raster, the CRS or the pixel size, open the form again from the **REFERENCE** button: it shows the current choice. Select **Set reference** to apply the new one.

A new reference moves the grid, so the layers harmonized on the old one no longer fit:

-   Every row whose harmonized layer is not on the new grid goes back to "pending", and **Harmonize N pending** counts it again. The old files stay on disk until the layer is harmonized again, which overwrites them.
-   The harmonized layer of such a row can no longer be added to the map or removed until it is harmonized again.
-   The `derived layers <risk-derived_>`_ are not followed: they stay "ready" on the old grid. Create them again once their inputs are harmonized.
-   The datasets, samples and models built on the old grid are not updated either.

.. attention::

    Set the reference before harmonizing a large project, and change it only when needed: every layer has to be harmonized again, and every derived layer created again.

Editing the source variable behind the reference in `Variables <risk-variables_>`_ clears the reference: "Reference raster was reset because its source layer '…' changed — re-set it in the Harmonization step."

.. _risk-harmonization-list:

The list of variables
^^^^^^^^^^^^^^^^^^^^^

The **Variables** list has one row per source variable that the step processes: every raster, and every vector variable that is active.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Part of the row
        -   Description
    *   -   **Name**
        -   The variable's name, the **ref** chip on the reference raster, and under the name its type and origin: "raster" or "vector", then **local** (the file is on disk) or **cloud** (the layer is still in Google Earth Engine (GEE)).
    *   -   **Year**
        -   The year of a variable that carries one, otherwise empty.
    *   -   **Status**
        -   The harmonization status of the row (see below).
    *   -   **Harmonize**
        -   Harmonizes this variable only. Shown on every row that is not "ready"; available on "pending" and "to download" rows once a reference is set.
    *   -   **Show on map** / **Remove from map**
        -   Adds the harmonized layer to the map, or takes it off. The layer is named with the prefix ``[H]`` in the map's layer list, and its legend is added with it. Available on "ready" rows; on another row, only a layer already on the map can be taken off.
    *   -   **Details**
        -   Opens the details of the row (see `The Details dialog <risk-harmonization-details_>`_). Always available.
    *   -   **Delete**
        -   Removes the harmonized layer (see `Remove a harmonized layer <risk-harmonization-remove_>`_). Available on "ready" rows.

The status values:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Status
        -   Meaning
    *   -   "ready"
        -   The variable is harmonized on the current reference grid.
    *   -   "pending"
        -   The variable needs harmonizing: it was never harmonized, no reference is set, the reference changed, the variable was edited in `Variables <risk-variables_>`_, its raster type or rasterization method no longer matches the harmonized layer, or the layer is categorical and was harmonized by a version of the app that did not store its categories.
    *   -   "to download"
        -   The variable is still in the cloud. Harmonizing it downloads it first.
    *   -   "running"
        -   A run is working on the variable.
    *   -   "checking…"
        -   The app is reading the files to decide. This only happens in projects harmonized with an older version of the app; "Checking which layers need harmonizing…" shows under the list meanwhile.

How variables are harmonized
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/harmonization.gif
    :alt: One reference grid falls on a categorical raster, a continuous raster and vector lines; the categorical cells copy the nearest class, the continuous cells blend, and the cells the lines cross take one value; the three results stack, aligned cell for cell

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Variable
        -   Treatment
    *   -   Categorical raster
        -   Reprojected onto the reference grid with nearest-neighbour resampling, so that no new class value is invented. The distinct values of the result are then read and stored as the layer's categories, which model training needs.
    *   -   Continuous raster
        -   Reprojected onto the reference grid with bilinear resampling.
    *   -   Vector, **Rasterization method** binary
        -   Reprojected to the reference CRS and burned onto the grid: 1 where a feature is present, 0 elsewhere. The result is registered as a continuous layer.
    *   -   Vector, **Rasterization method** unique
        -   Reprojected to the reference CRS and burned onto the grid with one value per feature, numbered from 1 in the order of the file, and 0 elsewhere. The result is a categorical layer. The file can hold at most 255 features.

The raster type and the rasterization method are properties of the source variable, set in `Variables <risk-variables_>`_. A raster keeps its own data type. An inactive vector variable is not harmonized and has no row.

Harmonize the variables
^^^^^^^^^^^^^^^^^^^^^^^

To harmonize everything that needs it:

1.  Set the reference (see `The reference grid <risk-harmonization-reference_>`_).
2.  Select **Harmonize N pending** under the list. The number counts the rows that are "pending", "to download" or "checking…".
3.  Wait for the run. The button and the rows it works on show an hourglass, and the task "Harmonizing variables" reports the progress (see `The app window <risk-window_>`_). You can keep using the other steps.

The run first downloads every variable that is still in the cloud, then checks each layer on disk and processes only those that need it: the rasters first, then the vectors. A layer already on the reference grid is skipped. A source file that is newer than its harmonized layer (for example, downloaded again) is harmonized again, even if its row read "ready". Each layer is saved in the project as soon as it is done, so a run that fails keeps the layers finished before the failure.

To harmonize one variable, select the **Harmonize** icon of its row. Only that variable is downloaded, if needed, and harmonized; its task is named after it, for example "Harmonizing forest_tmf_2010".

One run works at a time: while it runs, the other **Harmonize** icons are unavailable. When every row is "ready", the **Harmonize N pending** button disappears.

To harmonize a "ready" layer again, remove its harmonized layer (see `Remove a harmonized layer <risk-harmonization-remove_>`_): its row goes back to "pending".

.. note::

    Harmonize again whenever you add or edit a source variable. Only the new or edited layers are processed.

.. _risk-harmonization-details:

The Details dialog
^^^^^^^^^^^^^^^^^^

Select the **Details** icon of a row to open a read-only dialog titled with the layer's name and year. Close it with **Close**.

.. shot: harmonization-details | The details dialog of the harmonized forest_tmf 2010 row of the demo project, titled "Layer details — forest_tmf (2010)", with Source layer, the catalogue parameters, Visualization parameters, Target CRS = EPSG:5490, Resolution = 30.0, Resampling method = nearest, Matches the current reference grid = Yes, Processing steps = reprojected_matched and File path.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/harmonization-details.png
    :alt: The details dialog of a harmonized layer

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Field
        -   Content
    *   -   **Source layer**
        -   The source variable the layer is made from.
    *   -   Parameters
        -   For a predefined variable, one field per parameter it was added with.
    *   -   **Visualization parameters**
        -   For a predefined variable: **Catalogue default** or **Customised**.
    *   -   **Target CRS** and **Resolution**
        -   The CRS and pixel size of the harmonized layer.
    *   -   **Resampling method**
        -   The method the layer was resampled with. Before the layer is harmonized, the method that will be used, for example "Nearest neighbour (default for categorical)". Empty ("—") for a vector, which is rasterized, not resampled.
    *   -   **Matches the current reference grid**
        -   **Yes** when the layer is on the current grid, **No** when the reference changed since, or the reason the layer is out of date: "Outdated: the raster type changed since it was harmonized" or "Outdated: its categories are missing (harmonized by an older version)".
    *   -   **Processing steps**
        -   "Reprojection onto the reference grid" for a raster, "Rasterization" for a vector.
    *   -   **File path**
        -   The harmonized file on disk.

A field with nothing to show reads "—", which is the case for most of them before the variable is harmonized.

.. _risk-harmonization-remove:

Remove a harmonized layer
^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Select the **Delete** icon of a "ready" row. The **Remove harmonized variable?** dialog opens.
2.  To delete the raster as well, select the checkbox **Also delete the file from disk (…)**, which states the size (**Also delete the N files from disk (…)** when the layer has several files). The files concerned are listed under the message. Without it, the file stays on disk and is overwritten the next time the variable is harmonized.
3.  Select **Remove**, or **Cancel** to keep the layer.

The layer leaves the project, the map and the legend, and its row goes back to "pending". The source variable is not touched. Any dataset, sample or model that uses the layer has to be built again.

When the file cannot be deleted, the dialog has no checkbox and says why: "The file is also used by '…' and will be kept." (another variable or the reference points at the same file) or "The file is outside this project's folder (…) and will be kept — only files the app created are deleted."

What is written to disk
^^^^^^^^^^^^^^^^^^^^^^^

All files are GeoTIFFs in the project folder (see `Project <risk-project_>`_):

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Layer
        -   File
    *   -   Reference raster
        -   ``data/<name>_reprojected_<year>.tif``
    *   -   Harmonized raster
        -   ``data/<name>_reprojected_matched_<year>.tif``
    *   -   Rasterized vector
        -   ``data_raw/<name>_<year>.tif``

A layer without a year has no ``_<year>`` part. The project file records each harmonized layer with its grid, and is saved after every layer.

Common messages
^^^^^^^^^^^^^^^

"Add variables in the Variables step first."
    The project has no source variable. Add at least one in `Variables <risk-variables_>`_.

"Pick a reference raster."
    The form was submitted, or the crosshairs icon selected, with no **Reference raster**. Choose one.

"Enter an EPSG code for the analysis grid."
    The **EPSG** field is empty. Enter a code, or select the crosshairs icon for the UTM zone.

"… is not a coordinate system we can resolve. Enter an EPSG code such as 32618."
    The **EPSG** field does not hold a known code. Correct it.

"Pixel size must be a number greater than zero."
    Correct the **Resolution (m)** field.

"Download the layer in the Variables step before auto-computing UTM."
    The chosen raster has no file to read yet. Download it in `Variables <risk-variables_>`_, then select the crosshairs icon again.

"Auto-UTM failed: …"
    The raster could not be read to find its UTM zone. The message ends with the cause. You can still enter the EPSG code by hand.

"A reference grid is already being set — wait for it to finish, then try again."
    The form was submitted while an earlier reference was still being warped. Wait until the **REFERENCE** button shows the new grid, then open the form again.

"Could not set reference raster: …"
    The raster could not be warped; the message ends with the cause. The previous reference, if any, is kept. Check that the raster is downloaded (its row reads **local**) and that its file still exists.

"Harmonization failed: …"
    The run stopped on a layer; the message ends with the cause. The layers finished before it stay "ready". Two causes come from the app itself:

    -   "Cannot rasterize with mode='unique': … features found, but unique mode only supports up to 255 unique values." Edit the vector variable in `Variables <risk-variables_>`_ and set its **Rasterization method** to binary, or reduce the file to at most 255 features.
    -   "Reprojection of '…' produced an all-nodata raster (…) from a valid input (…). The output was not registered; re-run the processing step." The harmonized layer came out empty and was not added to the project. Harmonize the variable again.

"Some categorical layers were harmonized before the app stored their categories, which model training now needs: …. Harmonize them again."
    Shown under the list in a project made with an older version. The layers it names are "pending": select **Harmonize N pending**.

"Reference raster was reset because its source layer '…' changed — re-set it in the Harmonization step."
    The source variable behind the reference was edited in `Variables <risk-variables_>`_. Set the reference again, then harmonize.

"Could not delete the files: …"
    The layer was removed from the project, but its file could not be deleted. The message ends with the cause.

"Could not toggle '…' on map: …"
    The layer could not be added to the map; the message ends with the cause. Check that its file still exists, or harmonize the variable again.

.. _risk-derived:

Derived layers
--------------

Some of the layers a risk model needs are not source data: they are computed from other layers. The **Derived layers** step builds them from the harmonized variables. It offers four operations: two *change detections*, which compare one layer at two years (for example, the forest lost between 2001 and 2010, the usual target of a deforestation model), and two *distance transforms*, which measure the distance to a feature (for example, the distance to the forest edge or to the nearest road). Derived layers sit on the reference grid and can be used in a `dataset <risk-dataset_>`_ like any harmonized variable.

Open the **Derived layers** step of the **Workflow** panel. It is locked until a variable is harmonized: "Harmonize variables first" (see `Harmonization <risk-harmonization_>`_). The step then counts its layers, for example "2 outputs".

The step holds a line of help with an information icon, which opens **About the derived-layer operations**, the **New derived layer** button, and the **Derived variables** list.

.. shot: derived-list | The Derived layers step of the demo project: the New derived layer button and the Derived variables (7) list with loss_forest_tmf_2001_2010 and loss_forest_tmf_2010_2020 (no year), forest_tmf_edge (2001), forest_tmf_edge (2010), roads_dist, rivers_dist and towns_dist (2010), all "ready" with their map, details and delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/derived-list.png
    :alt: The Derived layers step with four ready layers and one running

.. _risk-derived-operations:

The four operations
^^^^^^^^^^^^^^^^^^^

.. list-table::
    :header-rows: 1
    :widths: 28 36 36

    *   -   Operation
        -   Purpose
        -   Inputs
    *   -   **Loss — change detection**
        -   Marks where something present at the start year is gone at the end year, for example deforestation between two forest-cover years.
        -   Two layers with a year: the start and the end.
    *   -   **Gain — change detection**
        -   Marks where something absent at the start year is present at the end year, for example regrowth.
        -   Two layers with a year: the start and the end.
    *   -   **Edge — distance to mask edge**
        -   For each pixel inside a mask, the distance to the edge of the mask. On a forest mask, this is the distance to the forest edge.
        -   One harmonized or derived layer.
    *   -   **Distance — distance to mask**
        -   For each pixel outside a mask, the distance to the nearest pixel of the mask. On roads, rivers or towns, this is the distance to the nearest road, river or town.
        -   One harmonized or derived layer.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/derived.gif
    :alt: A rectangle of forest in 2001 loses a corner and gains a strip by 2010; the loss layer has data inside the 2001 forest and marks the lost corner, the gain layer has data outside it and marks the regrown strip; the edge transform measures inward from the forest edge, the distance transform outward from roads and towns

All four expect *presence masks*: layers where 1 means present and 0 means absent. The app does not check the values of the inputs: choosing suitable layers is up to you.

Change detection: loss and gain
"""""""""""""""""""""""""""""""

The two inputs must be presence masks of the same thing at two different years, from the same source or from two sources. The output is a categorical layer with three values:

.. list-table::
    :header-rows: 1
    :widths: 16 42 42

    *   -   Value
        -   Loss
        -   Gain
    *   -   1 (event)
        -   Present at the start, absent at the end.
        -   Absent at the start, present at the end.
    *   -   0 (stable)
        -   Present at both years.
        -   Absent at both years.
    *   -   255 (no data)
        -   Everything else: absent at the start, or no data in either layer.
        -   Everything else: present at the start, or no data in either layer.

The output is named after the operation, the input and the two years: ``loss_forest_tmf_2001_2010``. With inputs of two different names, both are kept: ``loss_<start>_<start year>_<end>_<end year>``. A change layer carries no year of its own.

Distance transforms: edge and distance
""""""""""""""""""""""""""""""""""""""

The input is one presence mask. The output is a continuous layer of whole-number distances, measured in the units of the reference CRS (metres with a projected CRS):

-   **Edge — distance to mask edge** gives, inside the mask (value 1), the distance to the nearest pixel of value 0. Pixels of value 0 get 0.
-   **Distance — distance to mask** gives, outside the mask, the distance to the nearest pixel of value 1. Pixels of value 1 get 0.

The output is named after its input and the operation, ``forest_tmf_edge`` or ``roads_dist``, and keeps the year of its input: the list shows "forest_tmf_edge (2001)".

.. _risk-derived-create:

Create a derived layer
^^^^^^^^^^^^^^^^^^^^^^

.. shot: derived-dialog-loss | The "New derived layer" dialog of the demo project with Operation = Loss — change detection and its hint, Start layer = forest_tmf_2001, End layer = forest_tmf_2010, the italic help text under them, the line "Will be created as 'loss_forest_tmf_2001_2010'." and the Cancel and Add buttons.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/derived-dialog-loss.png
    :alt: The New derived layer dialog set for a forest loss between 2001 and 2010

1.  Select **New derived layer**. The dialog of the same name opens.
2.  Choose the **Operation**. The fields under it change with the operation.
3.  Choose the input layer or layers.
4.  Check the name on the last line: "Will be created as '…'." The name is built from the inputs and cannot be edited.
5.  Select **Add**. The dialog closes and the layer appears in the list at once with the status "running".

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Option
        -   What it does
    *   -   **Operation**
        -   One of the `four operations <risk-derived-operations_>`_. **Loss — change detection** by default. A hint under the field sums up the chosen operation.
    *   -   **Start layer**
        -   Loss and gain only. The mask at the earlier year. The list holds the harmonized and derived raster layers that carry a year, in alphabetical order, named with their year (for example ``forest_tmf_2001``). No default.
    *   -   **End layer**
        -   Loss and gain only. The mask at the later year, from the same list. It must be another layer, and its year must be later than the start layer's. No default.
    *   -   **Harmonized variable**
        -   Edge and distance only. The mask to measure from. The list holds every harmonized and derived layer of the project. No default.

.. shot: derived-dialog-dist | The "New derived layer" dialog with Operation = Distance — distance to mask and its hint, Harmonized variable = roads with its hint "Input — a binary (0/1) mask, e.g. forest cover or roads.", and the line "Will be created as 'roads_dist'."

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/derived-dialog-dist.png
    :alt: The New derived layer dialog set for a distance to roads

While the inputs are incomplete or not valid, the last line reads "Select valid inputs to see the output name.", and **Add** shows the same message in red instead of creating the layer. For a loss or a gain, this is the case when the two layers are the same or when the start year is not earlier than the end year.

The dialog closes with **Cancel** or the Esc key; selecting outside it does not close it. Each opening starts from an empty form.

Several derived layers can be computed at the same time: open the dialog again while others are running. Only the same layer cannot be started twice ("'…' is already being created.").

Create a layer again
""""""""""""""""""""

A derived layer is not recomputed when its inputs change. After harmonizing an input again, or after changing the reference grid, the layer keeps the status "ready" with its old content. To update it, create it again with the same operation and inputs: the name is the same, so the new layer replaces the old one.

-   For a loss or a gain that already exists, the app asks first, because the layer is often a model's target: **Replace existing?**, "'…' already exists and will be replaced. Continue?". Select **Replace** to compute it again, or **Cancel**.
-   An edge or distance layer is replaced without a question.

The two inputs of a loss or a gain must be on the same grid: when one of them still sits on an earlier reference grid, the run fails and says so (see `Common messages <risk-derived-messages_>`_).

.. _risk-derived-list:

The list of derived layers
^^^^^^^^^^^^^^^^^^^^^^^^^^

The **Derived variables** list shows the derived layers of the project, then the layers being computed in this session. When it is empty, it reads "No derived variables yet."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Part of the row
        -   Description
    *   -   **Name**
        -   The layer's name, with its year in brackets when it has one, and under it the source variable it traces back to (for a loss or a gain, which has no year, the first layer of the start variable: ``forest_tmf_2001`` for both ``loss_forest_tmf_2001_2010`` and ``loss_forest_tmf_2010_2020``), or **unknown** when no source variable matches.
    *   -   **Year**
        -   The year inherited from the input of an edge or distance layer. Empty for a loss or a gain.
    *   -   **Status**
        -   "running" while the layer is computed, "ready" once it is part of the project, "failed" when the run stopped on an error.
    *   -   **Show on map** / **Remove from map**
        -   Adds the layer to the map with its legend, or takes it off. The layer is named with the prefix ``[D]`` in the map's layer list. The icon is an hourglass while the layer loads.
    *   -   **Details**
        -   Opens the details of the layer (see below).
    *   -   **Delete**
        -   Removes the layer (see `Delete a derived layer <risk-derived-delete_>`_).
    *   -   **Dismiss**
        -   On a "failed" row only: clears the row.

A "running" row has no actions: a run cannot be cancelled. A "failed" row shows the error in red under it, cut to two lines; select **details** to read it in full. The running and failed rows belong to the session: they are gone when the app is reloaded, while the "ready" layers are saved in the project.

Each run also has its own task, "Generating loss change layer", "Generating gain change layer" or "Applying edge to '…'" (see `The app window <risk-window_>`_).

The details of a derived layer
""""""""""""""""""""""""""""""

Select the **Details** icon of a "ready" row. The read-only dialog is titled with the layer's name; close it with **Close**.

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Field
        -   Content
    *   -   **Operation**
        -   The operation the layer comes from.
    *   -   **Input layers**
        -   The two layers of a loss or a gain, each with its year, or the source variable of an edge or distance layer.
    *   -   **Years**
        -   The two years of a loss or a gain, or the year of an edge or distance layer.
    *   -   **Processing steps**
        -   The steps the file went through, for example "Reprojection onto the reference grid, Edge — distance to mask edge". Empty ("—") for a loss or a gain.
    *   -   **File path**
        -   The layer's file on disk.

.. _risk-derived-delete:

Delete a derived layer
^^^^^^^^^^^^^^^^^^^^^^

1.  Select the **Delete** icon of the row. The **Remove derived layer?** dialog opens.
2.  To delete the raster as well, select the checkbox **Also delete the file from disk (…)**. Without it, the file stays on disk and is overwritten when the layer is created again.
3.  Select **Remove**, or **Cancel** to keep the layer.

The layer leaves the project, the map and the legend. Any dataset, sample or model that uses it has to be built again. As in `Harmonization <risk-harmonization-remove_>`_, the dialog has no checkbox and says why when the file is shared with another layer or sits outside the project folder.

What is written to disk
^^^^^^^^^^^^^^^^^^^^^^^

Each derived layer is one GeoTIFF in the ``data`` folder of the project (see `Project <risk-project_>`_):

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Layer
        -   File
    *   -   Loss or gain
        -   ``<layer name>.tif``, for example ``loss_forest_tmf_2001_2010.tif``
    *   -   Edge or distance
        -   The input's name, its processing steps, the operation and the year: ``forest_tmf_reprojected_matched_edge_2001.tif``, or ``<name>_rasterized_dist.tif`` for a vector input without a year

The project file is saved each time a layer is ready.

.. _risk-derived-messages:

Common messages
^^^^^^^^^^^^^^^

"Run the Harmonization step first."
    The project has no harmonized variable. Harmonize at least one in `Harmonization <risk-harmonization_>`_.

"Select valid inputs to see the output name."
    The form is incomplete, or the two layers of a loss or a gain do not fit. Choose two different layers, the start layer with the earlier year.

"'…' is already being created."
    The same layer is still running. Wait for its row to read "ready" before creating it again.

"Change detection failed: …"
    The loss or gain run stopped; the message ends with the cause and stays under the "failed" row. When it reads "'…' and '…' are not on the same grid — re-run Process so both layers are aligned to the base raster.", one of the two inputs is on an earlier reference grid: harmonize both in `Harmonization <risk-harmonization_>`_, then create the layer again.

"Creating the derived layer failed: …"
    The edge or distance run stopped; the message ends with the cause and stays under the "failed" row. Select **Dismiss** to clear the row, then create the layer again.

"Could not delete the files: …"
    The layer was removed from the project, but its file could not be deleted. The message ends with the cause.

"Could not toggle '…' on map: …"
    The layer could not be added to the map; the message ends with the cause. Check that its file still exists, or create the layer again.

.. _risk-dataset:

Dataset
-------

A *dataset* is a named choice of layers that a model trains and predicts on. It holds:

-   one *target*, the layer the model learns to predict; and
-   one or more *features*, the layers that explain the target (for example altitude, slope, or the distance to roads, rivers, towns or the forest edge).

A dataset stores no data of its own. It only names layers of the project, each with its year when the layer exists for several years. The values are read from those layers later, when a model is trained (see `Train <risk-train_>`_) or a risk map is predicted (see `Inference <risk-inference_>`_).

Open the **Dataset** step of the workflow. It unlocks once the project has a harmonized layer; until then it is greyed out with the reason "Harmonize variables first" (see `Harmonization <risk-harmonization_>`_). The line at the top of the step reads "Bundle the layers a model learns from: one target (what to predict) and the features (the predictors)." The information button next to it opens the **About targets & features** help.

.. shot: dataset-list | The Dataset step of the demo project martinique with two datasets in the Datasets list: calibration (subtitle "loss_forest_tmf_2001_2010 · 9 features", Feats 9, Year 2001, green "ready") and validation (subtitle "loss_forest_tmf_2010_2020 · 9 features", Year 2010), each with its Details, Edit, Duplicate and Delete icons; the New dataset button above the list. Crop to the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/dataset-list.png
    :alt: The Dataset step with two datasets in the list

The target
^^^^^^^^^^

The target is a binary layer in which 1 marks the event and 0 marks no event. The event can be any change mapped this way: deforestation, forest degradation, selective logging or a burned area, from the `catalogue <risk-variables-catalogue_>`_ or from your own data (see `Events other than deforestation <risk-background-events_>`_). For a deforestation-risk project, the event is deforestation: use a forest-loss layer made in `Derived layers <risk-derived_>`_ from two forest-cover years, in which 1 is a pixel that lost its forest between the two years and 0 a pixel that kept it.

.. important::

    The app reads 1 as the event: in the models and in the sample points drawn on the map. A layer coded the other way around (1 = forest that remains) gives a map of the opposite of the risk.

Periods and years
^^^^^^^^^^^^^^^^^

The app has no separate setting for a calibration or a validation period. A period is expressed by the layers and years that a dataset names:

-   A layer that exists for two or more years is *temporal*. It is listed once per year, for example "forest_tmf (2010)", and choosing an entry chooses that year's layer.
-   A layer with no year, or with a single year, is *static* and is listed by its name alone (for example "altitude").
-   Each temporal layer of a dataset has its own year: the target and the features do not have to share one.

To train on one period and check the result on another, create one dataset per period, as the step's help suggests: for example, one dataset whose target is the forest loss of the first period, with the features as they were at the start of that period, and a second dataset built the same way for the second period. Then train a model on the first dataset, and predict and evaluate on the second (see `Inference <risk-inference_>`_ and `Evaluation <risk-evaluation_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/dataset.gif
    :alt: A shelf of project layers by year; a first dataset names the 2001–2010 forest loss as its target and the 2001 forest, the 2001 forest edge, altitude and road distance as features; a second dataset names the 2010–2020 loss and the 2010 layers; a model trained on the first and applied to the second gives the risk map at 2010

.. tip::

    Name each dataset after its period, for example ``calibration`` and ``validation``. The dataset's name is what the **Train** and **Inference** steps list.

The dataset list
^^^^^^^^^^^^^^^^

The **Datasets** list has one row per dataset. Its header shows the number of datasets, and the arrow next to it folds or unfolds the list. An empty list reads "No datasets registered yet."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Column
        -   Description
    *   -   **Name**
        -   The dataset's name. The line under it gives the target and the number of features, for example "forest_loss · 6 features".
    *   -   **Feats**
        -   The number of features.
    *   -   **Year**
        -   The dataset's year: the year of the target when the target is temporal; otherwise the year of the temporal features when they all use the same one. The cell is empty when no temporal layer is used, or when the target is static and the features use different years.
    *   -   **Status**
        -   Always "ready": a dataset is usable as soon as it is saved.
    *   -   **Actions**
        -   From left to right: **Details**, **Edit**, **Duplicate** and **Delete**. Hover over an icon to see its name.

.. _risk-dataset-create:

Create a dataset
^^^^^^^^^^^^^^^^

.. shot: dataset-form | The "New dataset" dialog of the demo project: Target variable = loss_forest_tmf_2001_2010 with its hint, Feature variables showing the nine chips of the calibration dataset (forest_tmf (2001), forest_tmf_edge (2001), subj, altitude, slope, roads_dist, rivers_dist, towns_dist, protected_area) with the menu open so that a temporal layer shows one entry per year and the other years of an already chosen layer are greyed out, Dataset name = calibration with the line "Will be saved as 'calibration'.", and the Cancel and Add buttons. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/dataset-form.png
    :alt: The New dataset dialog with a target, nine features and a name

1.  Select **New dataset**. The **New dataset** dialog opens.
2.  Choose the **Target variable**.
3.  Choose one or more **Feature variables**. Each choice becomes a chip; select the cross of a chip to remove it.
4.  Check the **Dataset name**, or type your own.
5.  Select **Add**. The dataset is saved in the project at once and appears in the list.

Select **Cancel** or press the Escape key to close the dialog without creating anything. Selecting outside the dialog does not close it.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Field
        -   What it does
        -   Default and limits
    *   -   **Target variable**
        -   The layer the model predicts: "What the model predicts — a binary mask where 1 = event (e.g. deforestation)." The menu lists every harmonized and derived layer of the project, a temporal layer once per year, newest year first.
        -   Empty. Required. One layer only.
    *   -   **Feature variables**
        -   The predictor layers: "Predictor layers the model uses to explain the target." The menu lists the same layers, without the layer chosen as target (in any of its years).
        -   Empty. At least one. A layer is used once: after one year of a temporal layer is chosen, its other years are greyed out. To change the year, remove the chip first.
    *   -   **Dataset name**
        -   The name the dataset is saved and listed under. The line under the field shows it: "Will be saved as 'dataset_1'."
        -   Suggested as ``dataset_1``, ``dataset_2``… (the first free number). Required. A name already in use is allowed, after a confirmation (see below).

The app checks the form when **Add** is selected. A problem is shown in red at the bottom of the dialog, which stays open for corrections (see `Common messages <risk-dataset-messages_>`_). The app then checks that the file of every chosen layer exists in the project folder. It does not compare the grids of the layers: use layers that come out of the **Harmonization** and **Derived layers** steps, which share the project's grid.

When the name is already used by another dataset, the line under **Dataset name** warns "'calibration' already exists — creating will replace it." Selecting **Add** then opens the **Replace existing?** dialog: select **Replace** to overwrite the existing dataset, or **Cancel** to go back to the form and change the name.

Categorical features
""""""""""""""""""""

The form has no option for categorical layers. Whether a layer is continuous or categorical is a property of the layer itself, set when the variable is added or harmonized (see `Variables <risk-variables_>`_). The dataset's **Details** dialog lists which of its features are categorical.

View the details
^^^^^^^^^^^^^^^^

.. shot: dataset-details | The "Dataset details — calibration" dialog of the demo project with its four read-only fields: Target variable (the loss layer with its year), Feature variables (the nine features, comma-separated), Year = 2001, Categorical features = the forest layer, subj and protected_area; the Close button. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/dataset-details.png
    :alt: The details dialog of a dataset with its target, features, year and categorical features

Select **Details** (the information icon) in a row to open a read-only view of the dataset:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Field
        -   Content
    *   -   **Target variable**
        -   The target, followed by its year in brackets when the layer has one.
    *   -   **Feature variables**
        -   The features, separated by commas, each followed by its year when it has one.
    *   -   **Year**
        -   The dataset's year, as in the list, or "—" when it has none.
    *   -   **Categorical features**
        -   The features whose type is categorical, or "—" when there are none.

Select **Close** to leave the dialog.

Edit a dataset
^^^^^^^^^^^^^^

A dataset can be edited at any time.

1.  Select **Edit** (the pencil icon) in the dataset's row. The form opens with the dataset's target and features.
2.  Change the **Target variable** or the **Feature variables**.
3.  Select **Save**.

The **Dataset name** cannot be changed: the models and predictions of the project refer to a dataset by its name. To get the same layers under another name, duplicate the dataset.

.. note::

    A target or feature that has since been removed from the project is not shown in the form and is left out when the dataset is saved. When the target is gone, the form reads "Select a target variable." until a new one is chosen.

.. attention::

    Editing a dataset does not retrain the models that were trained on it. Train them again to use the new layers (see `Train <risk-train_>`_).

Duplicate a dataset
^^^^^^^^^^^^^^^^^^^

Duplicating is the quick way to build the dataset of another period or to try a different set of features.

1.  Select **Duplicate** (the copy icon) in the dataset's row. The form opens as a new dataset with the same target and features, and the name of the original followed by ``_copy`` (for example ``calibration_copy``; then ``_copy_2``, ``_copy_3``… when that name is taken).
2.  Change the target, the features or the name.
3.  Select **Add**.

Nothing is created until **Add** is selected.

Delete a dataset
^^^^^^^^^^^^^^^^

1.  Select **Delete** (the bin icon) in the dataset's row. The **Remove dataset?** dialog asks "Remove dataset 'calibration' from this project? This cannot be undone."
2.  Select **Remove** to confirm, or **Cancel** to keep the dataset.

Only the dataset is removed from the project. Its layers stay in the project, and no file is deleted. The models trained on it and the predictions made with it stay in their lists, but they still refer to the dataset by its name: do not remove a dataset that a model or a prediction still needs.

.. _risk-dataset-messages:

Common messages
^^^^^^^^^^^^^^^

"Run the Harmonization step first."
    The project has no harmonized layer yet. Harmonize the variables in `Harmonization <risk-harmonization_>`_, then come back to this step.

"Dataset name is required."
    The **Dataset name** field is empty. Type a name.

"Select a target variable."
    No target is chosen, or the target of the edited dataset has been removed from the project. Choose a layer in **Target variable**.

"Select at least one feature variable."
    No feature is chosen. A feature that has just been chosen as the target is dropped from the features: choose at least one other layer in **Feature variables**.

"'…' already exists — creating will replace it."
    Another dataset has this name. Change the name to keep both, or select **Add** and then **Replace** to overwrite the existing one.

"Variable '…' has no valid file path: …"
    Shown as a notification after the dialog closes: the file of that layer is not in the project folder, and the dataset is not saved. Produce the layer again in the step it comes from (`Harmonization <risk-harmonization_>`_ or `Derived layers <risk-derived_>`_), then create the dataset again.

"No active project."
    No project is open. Open or create one (see `Project <risk-project_>`_).

.. _risk-sampling:

Sampling
--------

A *sample design* (or *sample*) is a saved set of point locations drawn from the pixels of a raster layer. It stores only where the points are. The values of the target and of the features are read at these points later, when a model is trained with the sample and a dataset (see `Train <risk-train_>`_).

Three of the five models are fitted on sample points and need a sample design: **GLM (Logistic Regression)**, **Random Forest** and **iCAR (Bayesian Spatial)**. **Benchmark (JNR)** and **Moving Window** use every pixel and need none, so this step can be skipped for them (see `The models <risk-models_>`_).

Open the **Sampling** step of the workflow. It unlocks once the project has a harmonized raster layer; until then it is greyed out with the reason "Harmonize at least one raster variable first" (see `Harmonization <risk-harmonization_>`_). The line at the top of the step reads "Draw a persistent, named sample from a raster variable. Samples are selectable in the Train step and can be added to the map." The information button next to it opens the **About sample types** help.

.. shot: sampling-list | The Sampling step of the demo project with its one row in the Sample designs list: sample_2001_2010 (subtitle "stratified / deforisk", Points "20000 (0:10000, 1:10000)", green "ready", shown on the map so its map icon is highlighted); the New sampling design button above the list. Crop to the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/sampling-list.png
    :alt: The Sampling step with two finished sample designs and one being generated

The sample list
^^^^^^^^^^^^^^^

The **Sample designs** list has one row per sample of the project, followed by the samples that are being generated or that failed in this session. Its header shows the number of rows, and the arrow next to it folds or unfolds the list. An empty list reads "No sample designs generated yet."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Column
        -   Description
    *   -   **Name**
        -   The sample's name. The line under it gives the design and, for a stratified sample, the allocation, for example "stratified / deforisk".
    *   -   **Points**
        -   The number of points drawn. A stratified sample adds the count per class, for example "20000 (0:10000, 1:10000)"; at most ten classes are listed, and the others are summed up as "+3 more". The cell shows "…" until the points are drawn, and "—" for a sample that failed before that.
    *   -   **Status**
        -   The state of the row (see the next table).
    *   -   **Actions**
        -   For a finished sample, from left to right: **Show on map** or **Remove from map**, **Details** and **Delete**. For a failed or cancelled row: **Dismiss**. A row that is still being generated has no action.

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Status
        -   Meaning
    *   -   "running"
        -   The points are being drawn, or the sample waits for another one to finish reading its raster: the app draws one sample at a time.
    *   -   "tiling"
        -   The points are drawn and saved, and their number is shown. The app is building the file used to draw them on the map.
    *   -   "ready"
        -   The sample is saved in the project and can be used in **Train**.
    *   -   "failed"
        -   The sample could not be generated. The reason is shown in red under the row; select "details" to read it in full. Select **Dismiss** (the cross) to remove the row. Nothing was added to the project.
    *   -   "cancelled"
        -   The project was closed before the sample started. Select **Dismiss** to remove the row.

.. _risk-sampling-create:

Create a sample design
^^^^^^^^^^^^^^^^^^^^^^

.. shot: sampling-form-stratified | The "New sampling design" dialog of the demo project with Sampling design = stratified and its hint, Strata raster = loss_forest_tmf_2001_2010, Mask variable (optional) = forest_tmf (2001), Allocation = deforisk with its hint, the Adapt allocation to observed deforestation rate switch off, Number of samples = 10000 with the deforisk hint, Sample name = sample_2001_2010 with "Will be saved as 'sample_2001_2010'.", and the Advanced panel open on Random seed = 1234. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/sampling-form-stratified.png
    :alt: The New sampling design dialog set for a stratified sample with the deforisk allocation

1.  Select **New sampling design**. The **New sampling design** dialog opens.
2.  Choose the **Sampling design**: ``random``, ``stratified`` or ``systematic``.
3.  Choose the raster the points are drawn from (**Area raster** or, for a stratified sample, **Strata raster**) and, if needed, a **Mask variable (optional)**.
4.  Set the options of the design (see the tables below).
5.  Check the **Sample name**, or type your own.
6.  Select **Add**. The dialog closes and the sample appears in the list with the status "running".

The fields shown depend on the design:

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Field
        -   What it does
        -   Default and limits
    *   -   **Sampling design**
        -   How the points are placed:

            -   ``random``: "Uniform random draw over valid pixels."
            -   ``stratified``: "Per-class draws based on the raster's values (strata)."
            -   ``systematic``: "Regular grid — by total count or by point spacing."
        -   ``random``.
    *   -   **Area raster** (``random`` and ``systematic``) or **Strata raster** (``stratified``)
        -   The raster layer the points are drawn from. Its pixels that hold data are the *valid pixels*; its no-data pixels are never sampled. For a stratified sample, each distinct value of the raster is one class (stratum). The menu lists the raster layers of the project, with their year.
        -   The first raster layer in alphabetical order. Required.
    *   -   **Mask variable (optional)**
        -   A second raster that restricts the valid pixels: "Only pixels where this mask is non-zero are sampled (e.g. forest at start)." Pixels where the mask is 0 or no-data are left out.
        -   Empty (no mask). The mask must be on the same grid as the raster above, which is the case for the layers that share the project's grid.
    *   -   **Allocation**
        -   Only for ``stratified``. How the points are shared among the classes (see the next table).
        -   ``equal``.
    *   -   **Adapt allocation to observed deforestation rate**
        -   Only for ``stratified`` with the ``deforisk`` allocation. When on, the number of points per class is computed from the sampled area instead of read from **Number of samples**: "Overrides the count: 1000 points per Mha of sampled area, clipped to 10,000–50,000." The sampled area is the area of all valid pixels, in millions of hectares (Mha).
        -   Off. **Number of samples** stays in the form and must still hold a positive number, but its value is not used.
    *   -   **Define grid by**
        -   Only for ``systematic``. Sets the grid by **Number of samples** or by **Distance between points (m)**.
        -   **Number of samples**.
    *   -   **Number of samples**
        -   The number of points to draw: "Total number of points to draw." With the ``deforisk`` allocation, it is the number of points per class. Not shown for a systematic sample defined by distance.
        -   10000. A whole number above 0. There is no upper limit in the form. When the number is at least the number of valid pixels, every valid pixel becomes a point.
    *   -   **Distance between points (m)**
        -   Only for ``systematic`` defined by distance: "Grid spacing in metres between neighbouring points."
        -   1000. Above 0; a decimal value is rounded to a whole number of metres.
    *   -   **Sample name**
        -   The name the sample is saved and listed under, and the name of its files. The line under the field shows it: "Will be saved as 'random_1'."
        -   Suggested from the design: ``random_1``, ``stratified_1``, ``systematic_1``… (the first free number). It follows the design until you type your own. Required.
    *   -   **Random seed** (in **Advanced**)
        -   The starting point of the random draw: "Same seed and inputs reproduce the same points." Select **Advanced** at the bottom of the form to show it.
        -   1234. A whole number. With an empty field, each run draws different points. A systematic sample draws nothing at random and does not use the seed.

The three allocations of a stratified sample:

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Allocation
        -   How the points are shared
    *   -   ``equal``
        -   "Total split evenly across classes." Each class gets the number of samples divided by the number of classes, rounded down.
    *   -   ``proportional``
        -   "Total split proportionally to each class's pixel count." A class that covers 90 % of the valid pixels gets 90 % of the points.
    *   -   ``deforisk``
        -   "Draws the requested number from EACH class (forestatrisk-style)." The total is the number of samples multiplied by the number of classes: with 10000 samples and a loss layer of two classes (0 and 1), the sample holds 20000 points. This is the sampling of the deforisk plugin and of the forestatrisk package (see `Method and background <risk-background_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/sampling.gif
    :alt: On the same loss layer, a random sample puts few points on deforested pixels, a stratified sample with the deforisk allocation puts as many on deforested as on stable forest, and a systematic grid keeps only the points that fall on valid pixels

In every allocation, a class with fewer valid pixels than its share gives all its pixels, and the missing points are not moved to the other classes: the total can be lower than the number asked for.

.. tip::

    For a deforestation-risk model, the usual design is ``stratified`` with the ``deforisk`` allocation, the forest-loss layer of the calibration period as **Strata raster**, and the forest cover at the start of the period as mask. The sample then holds as many deforested points (class 1) as forest points that remained (class 0). For another event, use its target as **Strata raster** and a layer of the area where it can happen as mask.

.. attention::

    Choose a categorical layer as **Strata raster**. When a continuous layer is chosen, the form warns that "Stratified sampling creates one class per distinct pixel value, so a continuous raster produces hundreds of strata." The warning does not block **Add**. With the ``deforisk`` allocation, the number of samples is drawn from each of these classes, so the sample can become very large.

How the systematic grid is built:

-   By **Number of samples**: the app takes one pixel every *k* rows and every *k* columns of the raster, where *k* is the square root of the number of valid pixels divided by the number of samples, rounded to a whole number. The number of points obtained is therefore close to the number asked for, not equal to it.
-   By **Distance between points (m)**: the distance is converted into a whole number of pixels, at least one, along rows and along columns.

In both cases the grid starts at the first row and column of the raster, and only its points that fall on valid pixels are kept.

When the name is already used by a sample of the project, the line under **Sample name** warns "'random_1' already exists — creating will replace it." Selecting **Add** then opens the **Replace existing?** dialog, with the message "A sample named 'random_1' already exists. Creating will delete it and generate a new one." Select **Replace** to delete the existing sample and its files and generate the new one, or **Cancel** to go back to the form. The name of a sample that is still being generated cannot be reused.

What the run does
"""""""""""""""""

After **Add** is selected, the app works in the background, and the other steps stay usable:

1.  It reads the raster (and the mask) to find the valid pixels and, for a stratified sample, the classes.
2.  It draws the points and saves them. The status changes to "tiling" and the **Points** cell shows the counts.
3.  It builds the file used to draw the points on the map, saves the sample in the project and sets the status to "ready".

The run also appears among the app's notifications, as "Generating sample 'random_1'". A failure is reported there and in the list.

Only one sample reads its raster at a time. A sample started while another one is being drawn waits for its turn with the status "running".

The run records only the location of each point and the value of the sampled raster under it. The target and the features of a dataset are read at the points when a model is trained; points that fall on a no-data pixel of any of the dataset's layers are left out of the training at that moment.

Output files
""""""""""""

Each sample writes two files in the ``samples`` folder of the project folder, named after the sample::

    samples/
        stratified_1.gpkg
        stratified_1.pmtiles

-   The GeoPackage (``.gpkg``) holds one point per sample location, at the centre of its pixel, in the coordinate reference system of the sampled raster. It has three columns: ``strata`` (the value of the sampled raster at the point), ``row`` and ``col`` (the position of the pixel in the raster).
-   The ``.pmtiles`` file is a copy of the points prepared for display on the map. When it cannot be built, the sample is still saved and usable, and the map draws the points from the GeoPackage instead.

.. _risk-sampling-map:

Show a sample on the map
^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: sampling-map | The map of the demo project zoomed on a deforestation front of Martinique with the sample sample_2001_2010 shown: red points on deforested pixels and green points on remaining forest, over the basemap; in the Sample designs list beside it the map icon of sample_2001_2010 is highlighted. Capture the map and the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/sampling-map.png
    :alt: A stratified sample on the map, with red points on deforested pixels and green points on forest

Select **Show on map** (the map icon with a plus sign) in the row of a finished sample. The icon turns into an hourglass while the layer is added, then into **Remove from map** (the map icon with a minus sign), highlighted. Select it again to take the points off the map. Several samples can be shown together.

The points are coloured by the value of the sampled raster under them:

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Colour
        -   Points
    *   -   Red
        -   Points whose value is 1: the event, when the sampled raster is a forest-loss layer.
    *   -   Green
        -   Points with any other value.

The points have no entry in the map legend. The colours are meaningful when the sampled raster is a binary layer in which 1 is the event. For a random or systematic sample drawn from another kind of raster, they only tell the pixels of value 1 from the others.

.. note::

    A sample that has no map file yet (for example one made in an earlier version of the app) gets it the first time it is shown, which takes longer.

View the details
^^^^^^^^^^^^^^^^

Select **Details** (the information icon) in the row of a finished sample to open a read-only copy of the form the sample was created with: **Sampling design**, **Area raster** or **Strata raster**, **Mask variable (optional)**, **Allocation** and **Adapt allocation to observed deforestation rate** for a stratified sample, **Number of samples** or **Distance between points (m)**, **Sample name** and, under **Advanced**, the **Random seed**. An option that was not set shows "—". The number of points obtained is not repeated here: read it in the **Points** column of the list.

Select **Close** to leave the dialog.

A sample cannot be edited. To change a design, create a new sample, under the same name to replace the first one or under another name to keep both.

Delete a sample
^^^^^^^^^^^^^^^

1.  Select **Delete** (the bin icon) in the sample's row. The **Delete sample?** dialog asks "Delete sample 'random_1'? This removes it from the project and deletes its files. This cannot be undone."
2.  Select **Delete** to confirm, or **Cancel** to keep the sample.

The sample is taken off the map and out of the project, and its two files are deleted. The models already trained with it stay in the **Train** list.

.. _risk-sampling-messages:

Common messages
^^^^^^^^^^^^^^^

"Create raster variables first (the Harmonization step)."
    The project has no harmonized raster layer. Harmonize at least one raster variable in `Harmonization <risk-harmonization_>`_.

"Give the sample a name."
    The **Sample name** field is empty. Type a name.

"A sample named '…' is currently being generated — pick another name."
    A sample with this name is still "running" or "tiling". Type another name, or wait until that sample is "ready".

"Select a valid raster variable." or "Select a valid mask variable."
    The chosen layer is no longer in the project. Choose another layer in the field.

"Enter a positive number of samples."
    **Number of samples** is empty, 0 or negative. Type a whole number above 0. This also applies when **Adapt allocation to observed deforestation rate** is on.

"Enter a positive distance between points (m)."
    **Distance between points (m)** is empty, 0 or negative. Type a distance above 0.

"'…' is a continuous variable. Stratified sampling creates one class per distinct pixel value, so a continuous raster produces hundreds of strata. Prefer a categorical variable, or use random/systematic sampling."
    The **Strata raster** is a continuous layer. Choose a categorical layer, or change the **Sampling design** to ``random`` or ``systematic``.

"Mask shape (…) != raster shape (…); raster and mask must be co-registered."
    Shown under a "failed" row: the mask does not have the same number of rows and columns as the sampled raster. Choose a mask that is on the same grid as the raster, then create the sample again.

"Variable '…' not found or has no path."
    Shown under a "failed" row: the raster or the mask was removed from the project, or has no file, when the run started. Choose a layer that is listed as harmonized, then create the sample again.

"Could not toggle sample on map: …"
    The points could not be added to or removed from the map; the end of the message gives the reason. The sample itself is not affected. Select the map icon again.

"Unknown error."
    Shown under a "failed" row when the run stopped without giving a reason. Select **Dismiss**, then create the sample again.

.. _risk-train:

Train
-----

The **Train** step fits the risk models of the project. A *model* is one model family (for example a random forest) fitted to one `dataset <risk-dataset_>`_ and, for the families that learn from points, one `sample <risk-sampling_>`_. A project can hold any number of models: several families on the same dataset to compare them, or the same family with different parameters. A trained model produces no map by itself: the maps are made in the `Inference <risk-inference_>`_ step. **GLM (Logistic Regression)**, **Random Forest** and **iCAR (Bayesian Spatial)** learn any binary target. **Benchmark (JNR)** and **Moving Window** are forest-change models: they need a forest layer, its distance to the forest edge, and a target with a start and an end year in its name (see `Events other than deforestation <risk-background-events_>`_).

Open the **Train** step of the **Workflow** panel. It is locked until the project has a dataset ("Create a dataset first"). The step shows the **New model** button and the **Models** list.

.. shot: train-list | The Train step of the demo project martinique with its five trained models (jnr_v1, mw_v1, glm_v1, rf_v1, icar_v1), each with its "dataset · sample" line ("calibration · —" for jnr_v1 and mw_v1, "calibration · sample_2001_2010" for the others), its Type chip (JNR, MW, GLM, RF, iCAR), the green "ready" status and the Details and Delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/train-list.png
    :alt: The Train step with the New model button and the list of trained models

The model list
^^^^^^^^^^^^^^

Each row of **Models** is a trained model, or a training that is running or has failed. An empty list reads "No models yet — configure and train one above."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Part of the row
        -   Description
    *   -   **Name**
        -   The name the model is saved under: the family's key, an underscore and the name typed in the form (for example ``glm_v1``). The line under it gives the dataset and the sample the model was trained on, separated by "·"; a family that uses no sample shows "—" instead. A row that is running or has failed shows the name as typed (``v1``).
    *   -   **Type**
        -   The model family, as a short tag: **JNR**, **MW**, **GLM**, **RF** or **iCAR**.
    *   -   **Status**
        -   "ready" (green dot): the model is trained and saved in the project. "running" (hourglass): the training is in progress. "failed" (red dot): the training stopped on an error; the error is shown in red under the row, and **details** opens its full text.
    *   -   **Details** (information icon)
        -   Opens the model's details: its configuration and its training statistics (see `Model details and statistics <risk-train-details_>`_). Only on a "ready" row.
    *   -   **Delete** (bin icon)
        -   Deletes the model (see `Delete a model <risk-train-delete_>`_). Only on a "ready" row.
    *   -   **Dismiss** (cross icon)
        -   Removes a "failed" row from the list. It changes nothing in the project.

A "running" row has no action: a training cannot be stopped once it has started. The "running" and "failed" rows belong to the current session: they are gone when the app is restarted, while the trained models stay in the project.

.. _risk-train-new:

Train a model
^^^^^^^^^^^^^

.. shot: train-form-glm | The "New model" dialog with Model = GLM (Logistic Regression), Dataset = calibration (target loss_forest_tmf_2001_2010), Sample = sample_2001_2010, Model name = v1 with the line "Will be saved as 'glm_v1'." and the Advanced parameters panel open, showing the Model formula without C(forest_tmf), Solver = lbfgs, Max iterations = 1000 and Random seed = 1234. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/train-form-glm.png
    :alt: The New model dialog filled in for a GLM, with the advanced parameters open

1.  Select **New model**. The **New model** dialog opens.
2.  Choose the family in **Model**. The information icon inside the field opens a short description of the selected family: its approach, the training data it needs and what it outputs.
3.  Choose the **Dataset**. It provides the target and the feature layers the model is trained on.
4.  For **GLM (Logistic Regression)**, **Random Forest** and **iCAR (Bayesian Spatial)**, choose the **Sample**: the points where the training data are read from the dataset's layers.
5.  For **Benchmark (JNR)** and **Moving Window**, fill in the fields under **Variables**: each one names the layer of the dataset that plays a given role (see `The models <risk-models_>`_).
6.  Check the **Model name**. The app suggests ``v1``, then ``v2`` and so on for each family.
7.  Optionally, open **Advanced parameters** to change the formula or the parameters of the family. Every parameter has a default, so this step can be skipped.
8.  Select **Add**. The app checks the form. If something is missing, the reason is shown in red at the bottom of the dialog, which stays open for corrections. Otherwise the dialog closes and the training starts (see `How the training runs <risk-train-run_>`_).

**Cancel** closes the dialog without training. The dialog keeps the family, the dataset and the parameter values for the next model of the session; the name and the formula are reset.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Field
        -   Description, default and limits
    *   -   **Model**
        -   The model family: **Benchmark (JNR)**, **Moving Window**, **GLM (Logistic Regression)**, **Random Forest** or **iCAR (Bayesian Spatial)**. Starts on **Benchmark (JNR)**.
    *   -   **Dataset**
        -   One of the project's datasets, listed in alphabetical order. Starts on the first one. For **Benchmark (JNR)** and **Moving Window**, the name of the dataset's target must hold a start and an end year (for example ``loss_forest_tmf_2001_2010``): the length of the period is read from them.
    *   -   **Sample**
        -   One of the project's samples. Only for the three families that learn from points. When the project has none, the list reads "No samples. Generate one in the Sampling step."
    *   -   **Variables**
        -   Only for **Benchmark (JNR)** and **Moving Window**: one dropdown menu per layer the family needs. Each lists the features of the selected dataset and its target. Every field is required and starts empty.
    *   -   **Model name**
        -   Required. Letters, digits, "-" and "_" are kept; any other character becomes an underscore. The line under the field shows the name the model is saved under, for example "Will be saved as 'glm_v1'.", or tells that a model with this name exists: "'glm_v1' already exists — creating will replace it."
    *   -   **Advanced parameters**
        -   A panel, closed by default, with the **Model formula** (for the three families that learn from points) and the parameters of the family. A numeric parameter left empty makes the training fail, except **Random seed**.

.. _risk-train-formula:

The model formula
"""""""""""""""""

**GLM (Logistic Regression)**, **Random Forest** and **iCAR (Bayesian Spatial)** describe what they learn with a *formula*, written in the syntax of the Patsy library. The app writes it from the selected dataset ("Generating formula from the selected dataset…"), in this form::

    I(loss_forest_tmf_2001_2010) + trial ~ scale(altitude) + scale(roads_dist) + C(protected_area)

-   The left-hand side holds the dataset's target and ``trial``, a column the app adds to the training table.
-   The right-hand side holds one term per feature of the dataset. A continuous layer is wrapped in ``scale()``, which centres and standardizes it. A categorical layer is wrapped in ``C()``, which gives each category its own term.

The formula can be edited, for example to remove a feature or to add an interaction. The app checks it when **Add** is selected:

-   it has exactly one ``~``, with terms on both sides;
-   the left-hand side holds the dataset's target, and nothing else than the target and ``trial``;
-   the right-hand side uses only features of the selected dataset, and neither the target, ``trial`` nor ``cell`` (iCAR adds ``cell`` by itself).

.. note::

    An edited formula is discarded when another dataset is chosen and when the dialog is closed. Removing a feature from the formula does not make the prediction lighter: all the feature layers of the dataset are still read at prediction time.

The categories of a categorical layer are stored when the layer is harmonized, and the app adds them to the ``C()`` terms when the training starts. A prediction can then meet a category that no sample point holds.

.. _risk-train-run:

How the training runs
"""""""""""""""""""""

The training runs in the background: the dialog closes, a "running" row appears in **Models** and a task notification titled "Training model 'v1'" follows the work. There is no percentage: the row stays "running" until the training ends. The rest of the app can be used in the meantime.

Several trainings can run at the same time: each **Add** starts its own training at once, without a queue. A training cannot be cancelled.

When the training ends, the model is saved in the project and its row turns "ready"; it is then offered in the `Inference <risk-inference_>`_ step. If the training fails, the row turns "failed" with the error under it, and nothing is added to the project.

The time needed depends on the family. **Benchmark (JNR)** and **Moving Window** read whole rasters. **GLM (Logistic Regression)** and **Random Forest** first read the dataset's layers at every sample point, then fit in a short time. **iCAR (Bayesian Spatial)** is the slowest (see `iCAR <risk-train-icar_>`_).

.. _risk-models:

The models
^^^^^^^^^^

The app offers five families, in this order in the **Model** dropdown menu. The first two come from the Jurisdictional and Nested REDD+ (JNR) risk-mapping method and need no sample; the other three are statistical models fitted on a sample. See `Method and background <risk-background_>`_ for the method and `References <risk-references_>`_ for the sources.

.. list-table::
    :header-rows: 1
    :widths: 24 16 16 16 28

    *   -   Family
        -   Sample
        -   **Variables**
        -   **Model formula**
        -   Statistics shown
    *   -   **Benchmark (JNR)**
        -   No
        -   Four layers
        -   No
        -   Distance threshold, distance curve
    *   -   **Moving Window**
        -   No
        -   Three layers
        -   No
        -   Distance threshold, distance curve
    *   -   **GLM (Logistic Regression)**
        -   Yes
        -   No
        -   Yes
        -   Coefficients, odds ratios
    *   -   **Random Forest**
        -   Yes
        -   No
        -   Yes
        -   Variable importance
    *   -   **iCAR (Bayesian Spatial)**
        -   Yes
        -   No
        -   Yes
        -   Coefficients with intervals, spatial effect, sampling diagnostics

The app does not check the range of a parameter. A value the method cannot use makes the training fail, with the error under the row.

.. _risk-train-jnr:

Benchmark (JNR)
"""""""""""""""

.. shot: train-form-jnr | The "New model" dialog with Model = Benchmark (JNR), Dataset = calibration, the four Variables fields filled in (Forest-loss variable = loss_forest_tmf_2001_2010, Forest-edge variable = forest_tmf_edge, Forest variable = forest_tmf, Subjurisdiction variable = subj), each with its hint, and Model name = v1. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/train-form-jnr.png
    :alt: The New model dialog for the JNR benchmark, with its four variable fields

The benchmark assumes that the risk of deforestation only depends on the distance to the forest edge and on the subjurisdiction. It follows the benchmark of the JNR risk-mapping method, with the ``riskmapjnr`` library. It uses no feature layers and no sample, and it is the baseline the other models are compared against.

Training finds the *distance threshold*: the distance to the forest edge within which the chosen share of the period's deforestation happened (99.5 % by default). The forest between the edge and the threshold is then cut into distance classes that widen with the distance. The map of the classes per subjurisdiction, and the deforestation rate of each class, are computed in the `Inference <risk-inference_>`_ step.

**Variables** (all required):

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Field
        -   Layer to choose
    *   -   **Forest-loss variable**
        -   The forest-loss layer of the period: 1 where forest was lost, 0 elsewhere. Usually the dataset's target. The layer must hold only 0 and 1, and at least one pixel at 1.
    *   -   **Forest-edge variable**
        -   The distance to the forest edge, in metres, at the start of the period (see `Derived layers <risk-derived_>`_).
    *   -   **Forest variable**
        -   The forest mask at the start of the period (1 = forest).
    *   -   **Subjurisdiction variable**
        -   The layer of subjurisdiction zones the rates are computed for.

**Advanced parameters**:

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parameter
        -   Default
        -   What it does
    *   -   **Block rows**
        -   128
        -   The number of raster rows read at a time. A larger value uses more memory and fewer reads. It does not change the result.
    *   -   **Deforestation threshold (%)**
        -   99.5
        -   The cumulative share of deforestation that defines the distance threshold. The app searches the threshold up to 5000 m from the forest edge, in steps of 30 m: when the share is not reached within that distance, the training fails (see `Common messages <risk-train-messages_>`_). Use a value below 100.

.. _risk-train-mw:

Moving Window
"""""""""""""

The moving window model gives each forest pixel the deforestation rate observed around it: the share of the forest of a square window, centred on the pixel, that was lost during the period, turned into a yearly rate. It is a spatial rule, without machine learning and without a sample, computed with the method of the ``riskmapjnr`` library. One model holds several window sizes, and each size gives its own risk map: a small window keeps local detail, a large one shows a broader trend.

Training finds the same distance threshold as the benchmark, then writes one local-rate raster per window size. The length of the period is read from the years in the target's name.

**Variables** (all required): **Forest-loss variable**, **Forest-edge variable** and **Forest variable**, as for `Benchmark (JNR) <risk-train-jnr_>`_. The forest-loss and forest layers must be on the same grid, which is the case for harmonized layers.

**Advanced parameters**:

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parameter
        -   Default
        -   What it does
    *   -   **Window sizes (px, comma-separated)**
        -   5, 11, 21
        -   The sides of the windows, in pixels, separated by commas. Each size must be a whole, odd number, not larger than **Block rows**.
    *   -   **Block rows**
        -   256
        -   The number of raster rows read at a time. A larger value uses more memory and fewer reads.
    *   -   **Deforestation threshold (%)**
        -   99.5
        -   As for the benchmark: the cumulative share of deforestation that defines the distance threshold, searched up to 5000 m from the forest edge.

.. _risk-train-glm:

GLM (Logistic Regression)
"""""""""""""""""""""""""

The generalized linear model (GLM) is a logistic regression: it estimates the probability of deforestation from a weighted sum of the features. It is fast to train and easy to read, since each feature gets one coefficient that tells in which direction, and how strongly, it moves the risk. The app fits it with the ``LogisticRegression`` of the scikit-learn library, with that library's default settings apart from the three parameters below.

Training data: a sample, and the dataset's target and features read at the sample points. Points with a missing value in one of the layers are left out. Output: a deforestation-probability map in the `Inference <risk-inference_>`_ step, and the coefficients in the model's statistics.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parameter
        -   Default
        -   What it does
    *   -   **Model formula**
        -   From the dataset
        -   See `The model formula <risk-train-formula_>`_.
    *   -   **Solver**
        -   lbfgs
        -   The algorithm that fits the coefficients: lbfgs, liblinear, newton-cg, sag or saga. lbfgs suits most cases.
    *   -   **Max iterations**
        -   1000
        -   The largest number of iterations of the solver. Raise it when the statistics show that the solver used all of them (see `GLM statistics <risk-train-stats-glm_>`_).
    *   -   **Random seed**
        -   1234
        -   Makes the fit reproducible.

.. _risk-train-rf:

Random Forest
"""""""""""""

A random forest is a set of decision trees, each grown on a random part of the training points and of the features. Each tree votes on whether a pixel is at risk, and the votes are averaged into a probability. The model captures non-linear effects and interactions between features without having to write them in the formula. The app fits it with the ``RandomForestClassifier`` of the scikit-learn library.

Training data and output are those of the GLM, with importance scores of the features instead of coefficients.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parameter
        -   Default
        -   What it does
    *   -   **Model formula**
        -   From the dataset
        -   See `The model formula <risk-train-formula_>`_.
    *   -   **Number of trees**
        -   100
        -   The number of trees. More trees give a steadier model and a slower training; 100 to 500 is typical.
    *   -   **Max depth**
        -   15
        -   The deepest a tree may grow. A lower value guards against overfitting.
    *   -   **Min samples per leaf**
        -   2
        -   The fewest training points a leaf may hold. A higher value smooths the predictions.
    *   -   **Random seed**
        -   1234
        -   Makes the trees reproducible.

.. _risk-train-icar:

iCAR (Bayesian Spatial)
"""""""""""""""""""""""

The intrinsic conditional autoregressive (iCAR) model is a logistic regression with one more term: a *spatial random effect*, called rho, estimated for each cell of a coarse grid laid over the area. Rho captures what the features do not explain and that neighbouring cells share, for example a region where deforestation is higher than its roads and slopes suggest. The model is Bayesian: it is fitted by Markov chain Monte Carlo (MCMC) sampling with the ``forestatrisk`` library. It is the slowest family to train.

Training data: as for the GLM. Output: a deforestation-probability map in the `Inference <risk-inference_>`_ step, the coefficients with their credible intervals, and a raster of rho interpolated to a fine grid.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parameter
        -   Default
        -   What it does
    *   -   **Model formula**
        -   From the dataset
        -   See `The model formula <risk-train-formula_>`_. The spatial term ``cell`` is added by the app.
    *   -   **Cell size (km)**
        -   10
        -   The side of the square cells of the spatial grid. Each cell gets its own rho, linked to its neighbours.
    *   -   **MCMC iterations**
        -   4000
        -   The sampling iterations kept after the burn-in. More iterations improve the estimates and take longer.
    *   -   **Burn-in iterations**
        -   4000
        -   The first iterations, discarded so that the sampling settles before it is recorded. The training time grows with the sum of the two.
    *   -   **Thinning factor**
        -   1
        -   Keeps one iteration every so many. 1 keeps all of them.
    *   -   **Prior variance (rho)**
        -   -1
        -   The prior variance of the spatial effect. -1 uses a uniform prior.
    *   -   **Beta start**
        -   -99
        -   The starting value of the coefficients. -99 starts them from the estimates of a logistic regression; any other value starts all of them at that value.
    *   -   **Random seed**
        -   1234
        -   Makes the sampling reproducible.
    *   -   **Interpolation cell size**
        -   0.1
        -   The cell size, in kilometres, the fitted rho is interpolated to for its output raster.

.. shot: train-form-icar-warning | The "New model" dialog with Model = iCAR (Bayesian Spatial), Dataset = calibration and Sample = sample_2001_2010, showing the orange warning "Training this iCAR model could take about 12 min, mostly because of subj (34 categories; about 11× faster without it). …" between the Sample field and the Model name. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/train-form-icar-warning.png
    :alt: The New model dialog for iCAR with the warning about a long training

.. attention::

    Each category of a categorical layer adds a coefficient, and the training time of iCAR grows with the square of the number of coefficients. When the app estimates that the training would take more than ten minutes, and that leaving out one categorical layer would at least halve it, the dialog shows a warning such as "Training this iCAR model could take about 3 h, mostly because of subj (106 categories; about 40× faster without it). …". The training is not blocked. To shorten it, duplicate the dataset in the `Dataset <risk-dataset_>`_ step and drop that layer, or delete its ``C()`` term from the formula under **Advanced parameters**. The estimate uses the number of sample points, the formula and the two iteration counts; it is approximate.

.. _risk-train-details:

Model details and statistics
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Select the information icon (**Details**) of a "ready" row. The dialog, titled with the model's name, has two tabs. **Close** closes it.

.. shot: train-details-config | The details dialog of glm_v1 on the Configuration tab: Model, Dataset, Sample and Model name shown as read-only fields, and the Advanced parameters panel open with the Model formula, Solver, Max iterations and Random seed. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/train-details-config.png
    :alt: The Configuration tab of a model's details

**Configuration** shows, read-only, what the model was trained with, in the layout of the **New model** form: **Model**, **Dataset**, **Sample**, the **Variables**, **Model name** and, under **Advanced parameters**, the formula and the parameters. Nothing can be edited: to change a setting, train another model.

**Statistics** shows what the training measured. It starts with a row of cards, followed by a table or a chart that depends on the family.

.. attention::

    All the statistics describe the fit to the training data, as the note at the bottom of the tab recalls: "* Training fit — measured on the same samples the model was fitted to. For map accuracy, run an evaluation." They do not tell how accurate the map is: that is the purpose of the `Evaluation <risk-evaluation_>`_ step.

The cards:

.. list-table::
    :header-rows: 1
    :widths: 28 18 54

    *   -   Card
        -   Families
        -   Meaning
    *   -   **Samples**
        -   GLM, RF, iCAR
        -   The number of sample points used, after the points with a missing value were left out.
    *   -   **Events**
        -   GLM, RF, iCAR
        -   The number of those points where the target is 1 (forest was lost), followed in parentheses by the sample design: its strategy, its allocation when it has one, and its name. In a balanced sample this share is set by the design: it is not the share of deforestation in the landscape.
    *   -   **Deviance**
        -   GLM, RF, iCAR
        -   How far the fitted probabilities are from the observed 0 and 1 of the training points (twice the summed log-loss): the lower, the closer the fit. Compare it only between models trained on the same dataset and sample. For iCAR, the 95 % credible interval follows in parentheses.
    *   -   **Deviance explained vs. null**
        -   iCAR
        -   The share of the deviance of a model without any feature (one that predicts the same probability everywhere) that the model removes.
    *   -   **Distance threshold (m)**
        -   JNR, MW
        -   The distance to the forest edge found by the training.
    *   -   **Deforestation within (%)**
        -   JNR, MW
        -   The share of the period's deforestation that lies within that distance. It is the first value above the **Deforestation threshold (%)** parameter.
    *   -   **Total deforested (ha)**
        -   JNR, MW
        -   The area of forest lost during the period, from the forest-loss layer.
    *   -   **Vulnerability classes**
        -   JNR
        -   The number of distance classes between the forest edge and the threshold.
    *   -   **Vrho**
        -   iCAR
        -   The variance of the spatial effect, with its 95 % credible interval in parentheses. The larger it is, the more rho may differ from one cell to the next.
    *   -   **Rho min (cell-level)**, **Rho max (cell-level)**, **Rho SD (cell-level)**
        -   iCAR
        -   The lowest value, the highest value and the standard deviation of rho over the cells of the spatial grid (not over the interpolated raster). A spread close to zero means that the spatial effect adds little to the features.
    *   -   **Trained at**
        -   All
        -   The date and time the training ended.

A card is shown only when its value exists. Numbers are written with a comma between thousands (for example "12,345").

.. _risk-train-stats-glm:

GLM statistics
""""""""""""""

.. shot: train-stats-glm | The details dialog of glm_v1 on the Statistics tab: the Samples, Events, Deviance and Trained at cards, the Coefficients table (Predictor, Estimate, Odds ratio, Effect with red and green bars), the "Show categorical levels separately" switch with its information icon, the two Intercept lines, the "Solver iterations" line and the training-fit note. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/train-stats-glm.png
    :alt: The Statistics tab of a GLM with its coefficient table

The **Coefficients** table has one row per term of the formula:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Column
        -   How to read it
    *   -   **Predictor**
        -   The term, as written in the formula (for example ``scale(altitude)``).
    *   -   **Estimate**
        -   The coefficient, on the log-odds scale. Positive: the risk rises with the feature. Negative: the risk falls. Since continuous features are standardized by ``scale()``, an estimate is the effect of one standard deviation of the feature, and estimates can be compared with each other.
    *   -   **Odds ratio**
        -   The exponential of the estimate: by how much the odds of deforestation are multiplied. Above 1 the feature raises the risk; below 1 it lowers it.
    *   -   **Effect**
        -   A bar drawn from a centre line: to the right in red for a positive estimate, to the left in green for a negative one. Its length is relative to the largest estimate of the table, so bars compare the terms of one model, not two models.

A categorical layer has one coefficient per category, each compared against a *reference* category. The table first shows such a layer as a single row, named with the category it stands for (for example ``subj (= 9)``): its strongest contrast. **Show categorical levels separately** lists every category on its own row (``subj = 9``). The information icon next to the switch (**Reading the coefficients**) explains the rule and names the reference category of each layer.

Under the table:

-   "Intercept (design term): …" and "Intercept (fitted): …" are two separate numbers: the constant term of the formula and the intercept fitted by the solver.
-   "Solver iterations: 85 / 1000 (below the cap suggests convergence — heuristic, not a guarantee)" gives the iterations used out of **Max iterations**. When the two numbers are equal, the solver was stopped by the cap: train again with more iterations.

The GLM gives no intervals: the size of an estimate alone does not tell whether the effect is certain.

.. _risk-train-stats-rf:

Random Forest statistics
""""""""""""""""""""""""

.. shot: train-stats-rf | The details dialog of rf_v1 on the Statistics tab: the Samples, Events, Deviance and Trained at cards, the "Variable importance" header with its "exploratory" chip, the horizontal bar chart with the features sorted from the most to the least important, and the "OOB accuracy (training sample)" line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/train-stats-rf.png
    :alt: The Statistics tab of a random forest with its variable importance chart

**Variable importance** is a bar chart with the features sorted from the most to the least important, limited to the first 15. A bar measures how much the trees relied on the feature to separate lost from kept forest; the bars of all the terms add up to 1. Point at a bar to read its value.

The **exploratory** chip is a reminder to read the chart with care. This kind of importance favours continuous layers and layers with many categories, and it does not tell whether a feature raises or lowers the risk, nor that it causes deforestation.

A categorical layer is shown as one bar, the sum of its categories. **Show categorical levels separately** gives each category its own bar.

"OOB accuracy (training sample): …" is the out-of-bag (OOB) accuracy: each tree is tested on the training points it did not see. It is measured on the training sample and does not replace an evaluation.

.. _risk-train-stats-icar:

iCAR statistics
"""""""""""""""

.. shot: train-stats-icar | The details dialog of icar_v1 on the Statistics tab: the Samples, Events, Deviance (with interval), Deviance explained vs. null, Vrho, Rho min, Rho max, Rho SD and Trained at cards, the Coefficients table (Predictor, Estimate, SD, CI 2.5%, CI 97.5%, Effect), the note "Posterior mean with 95% credible interval. Intervals crossing zero are muted." and the MCMC diagnostics panel open with its two lines. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/train-stats-icar.png
    :alt: The Statistics tab of an iCAR model with coefficients, credible intervals and sampling diagnostics

The **Coefficients** table reads like the GLM's, with the uncertainty of each coefficient:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Column
        -   How to read it
    *   -   **Predictor**
        -   The term of the formula.
    *   -   **Estimate**
        -   The mean of the sampled values of the coefficient, on the log-odds scale.
    *   -   **SD**
        -   Their standard deviation.
    *   -   **CI 2.5%** and **CI 97.5%**
        -   The two ends of the 95 % credible interval. When both have the same sign, the direction of the effect is supported by the data. When the interval crosses zero, it is not.
    *   -   **Effect**
        -   The same bar as for the GLM. It is grey when the interval crosses zero.

Categorical layers are shown as for the GLM. The single row then stands for the largest estimate among the categories whose interval does not cross zero, or the largest of all when none qualifies.

The spatial effect is not in the table: read it in the **Vrho** and rho cards.

**MCMC diagnostics** is a panel under the table. It tells whether the sampling can be trusted, with two numbers explained by its information icon (**About MCMC diagnostics**):

-   *R-hat* compares the first and the second half of the recorded sampling. It is close to 1 when the sampling was stable; above 1.1, the two halves clearly differ.
-   The *effective sample* is the number of independent values the recorded iterations are worth. Below 100, the ends of the intervals are imprecise.

The panel has up to two lines:

-   "Coefficient mixing — worst R-hat …, smallest effective sample …." gives the worst case over all the coefficients. When it passes one of the two limits, the panel is open with an orange alert icon and adds "Coefficient chains may not have converged; treat the estimates above with caution. Consider more MCMC iterations.": train again with more **MCMC iterations**.
-   "Spatial effect (Vrho) — R-hat …, effective sample …." gives the same for Vrho. Vrho often mixes slowly; the line then reads "The spatial effect (Vrho) mixed slowly (…); its interval is less reliable than shown. More iterations would sharpen it." This alone does not put the coefficients in doubt.

The app keeps these numbers, not the sampled values themselves: there are no trace plots.

.. _risk-train-stats-rmj:

Benchmark and Moving Window statistics
""""""""""""""""""""""""""""""""""""""

.. shot: train-stats-jnr | The details dialog of jnr_v1 on the Statistics tab: the Distance threshold (m) (330), Deforestation within (%) (99.54), Total deforested (ha), Vulnerability classes and Trained at cards, and the chart "Cumulative deforestation by distance to forest edge" with its dashed vertical line labelled with the threshold in metres. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/train-stats-jnr.png
    :alt: The Statistics tab of a JNR benchmark model with the cumulative deforestation curve

**Cumulative deforestation by distance to forest edge** is a curve: the horizontal axis is the distance to the forest edge in metres, the vertical axis the share of the period's deforestation found within that distance. The dashed vertical line, labelled with its value in metres, is the distance threshold. A curve that rises fast means that deforestation stays close to the forest edge.

The curve is read from the distance table the training wrote (``tab_dist.csv``). The same curve is saved as a picture next to it.

Retrain a model
^^^^^^^^^^^^^^^

A model cannot be edited or run again from its row. To train with other settings, select **New model** and give the model a new name: the earlier model stays in the list, so that the two can be compared.

Selecting **Add** with the name of an existing model opens the **Replace existing?** confirmation ("A model named 'glm_v1' already exists. Training will replace it and delete its files. This cannot be undone."). **Replace** starts the training; the earlier model is removed when the new training succeeds, and kept when it fails.

.. attention::

    Replacing deletes the files of the earlier model at the end of the new training. The training table of a GLM, a random forest or an iCAR model, and the rasters and the distance table of a Moving Window or JNR model trained on the same dataset, are named after the model and the dataset, not after the date: the new training writes them under the same names, and they are deleted with the earlier model. To reuse a name, delete the earlier model first (see `Delete a model <risk-train-delete_>`_), then train the new one.

The name of a model whose training is still running cannot be used again until it ends.

.. _risk-train-delete:

Delete a model
^^^^^^^^^^^^^^

Select the bin icon (**Delete**) of the model. The **Delete model?** confirmation reads "Delete model 'glm_v1'? This removes it from the project and deletes its files. This cannot be undone." Select **Delete** to confirm.

The model is removed from the project and its files are deleted. The predictions already made with it stay in the project, with their maps: delete them in the `Inference <risk-inference_>`_ step if they are no longer needed. The dataset and the sample are not changed.

Files written
^^^^^^^^^^^^^

The models are saved in the project's folder, ``module_results/spatial_risk_module/<project>/``, in one folder per family:

.. list-table::
    :header-rows: 1
    :widths: 24 76

    *   -   Family
        -   Files
    *   -   **Benchmark (JNR)**
        -   ``rmj_bm/<dataset>/tab_dist.csv`` (the cumulative deforestation per distance) and ``perc_dist_<dataset>.png`` (its curve).
    *   -   **Moving Window**
        -   ``rmj_mw/<dataset>/tab_dist.csv``, ``perc_dist_<dataset>.png`` and one ``ldefrate_mw_<size>.tif`` per window size (the local deforestation rate).
    *   -   **GLM (Logistic Regression)**
        -   ``far_glm/glm_<name>_<date>_<time>.pickle`` (the fitted model) and ``samples_glm_<name>.csv`` (the training table: the dataset's layers read at the sample points).
    *   -   **Random Forest**
        -   ``far_rf/rf_<name>_<date>_<time>.pickle`` and ``samples_rf_<name>.csv``.
    *   -   **iCAR (Bayesian Spatial)**
        -   ``far_icar/icar_<name>_<date>_<time>.pickle``, ``samples_icar_<name>.csv`` and ``rho_<name>_<date>_<time>.tif`` (the interpolated spatial effect).

.. attention::

    The files of a Moving Window or JNR model are in a folder named after the dataset, not after the model. Two Moving Window models (or two JNR models) trained on the same dataset share that folder: the second training overwrites the distance table and the rasters of the window sizes they have in common, and deleting one of the two models deletes the files of both. Keep one Moving Window model and one JNR model per dataset, with all the window sizes needed in it.

.. _risk-train-messages:

Common messages
^^^^^^^^^^^^^^^

Shown in red in the **New model** dialog:

"Enter a model name (letters, numbers, - or _)."
    The **Model name** is empty, or holds none of the allowed characters.

"A model named 'v1' is currently being trained — wait for it to finish or pick another name."
    A training with this family and name is still running. Wait for its row to turn "ready", or change the name.

"Select a valid dataset." or "Select a valid sample."
    Nothing is chosen in **Dataset** or **Sample**, or the chosen one is no longer in the project. For a sample, create one in the `Sampling <risk-sampling_>`_ step first.

"MW and JNR models need a change layer with a start and end year in its name as the target (e.g. forest_loss_2015_2020); '…' has none. Use GLM, RF or iCAR for this dataset."
    The name of the dataset's target does not hold two years. Choose a dataset whose target is a change layer between two years, or another family.

"Select a layer for 'Forest variable'."
    A field under **Variables** is empty. All of them are required.

"'Forest variable' = '…' is not a feature in dataset '…'."
    The layer chosen under **Variables** belongs to another dataset: the dataset was changed after the layer was chosen. Choose the layer again.

"The model formula is still being generated — wait a moment and try again."
    The app is still writing the formula of the selected dataset. Select **Add** again after a moment.

"The formula must have the form '<target terms> ~ <predictor terms>' with exactly one '~'."
    The formula is empty, has no ``~`` or several, or has nothing on one side.

"The formula could not be parsed: …"
    The formula is not valid Patsy syntax, for example an unclosed parenthesis. The end of the message names the problem.

"The left-hand side must include the dataset target '…'." or "Only the target and 'trial' are allowed on the left-hand side; remove: …"
    Restore the left-hand side written by the app: ``I(<target>) + trial``.

"Not allowed on the right-hand side: … ('trial' and the target belong on the left; 'cell' is added automatically by iCAR)."
    Remove the named terms from the right-hand side.

"Unknown variables for this dataset: …"
    The formula names a layer that is not a feature of the selected dataset. Correct the name, or add the layer to the dataset in the `Dataset <risk-dataset_>`_ step.

Shown in red under a "failed" row (select **details** for the full text):

"The forest-loss layer '…' is not binary: its values range from … to …, but only 0 and 1 are allowed (1 = deforested, 0 = not). …"
    The layer chosen as **Forest-loss variable** is not a 0/1 layer: for example a layer with one value per period, a percentage, or a fill value that is not declared as the raster's nodata. Choose a binary forest-loss layer.

"The forest-loss layer '…' has no deforested pixels: no pixel holds the value 1, so there is nothing to train on. …"
    Check that the right layer and period were chosen.

"Increase maximal distance defined in argument 'dist_bins'."
    For a JNR or Moving Window model: the **Deforestation threshold (%)** is not reached within 5000 m of the forest edge, the largest distance the app searches. Train again with a lower threshold, and check that the **Forest-edge variable** is the distance to the forest edge at the start of the period.

"'win_size' must be an odd number." or "'win_size' must be lower or equal to 'blk_rows'."
    A value of **Window sizes (px, comma-separated)** is even, or larger than **Block rows**. Correct the list, or raise **Block rows**.

"Layer '…' was harmonized before the app stored the categories of categorical layers. Harmonize it again in the Harmonization step."
    A categorical feature of the dataset has no stored categories. Harmonize the layer again in the `Harmonization <risk-harmonization_>`_ step, then train again.

"Unknown error"
    The training failed without an error text. Train again; if it fails again, check the dataset's layers in the earlier steps.

Shown in the **Statistics** tab:

"Reading statistics from the saved model file…"
    The model was trained before the app recorded statistics: the app reads what it can from the model's files. Nothing is changed in the project.

"No statistics stored for this model. It was trained before statistics were recorded and nothing recoverable was found on disk."
    Train the model again to get its statistics. For an iCAR model, the tab adds "Credible intervals require the posterior draws, which were not kept — retrain to compute them."

"The distance table (tab_dist.csv) is no longer on disk — retrain to regenerate it."
    The file behind the distance curve of a JNR or Moving Window model was deleted, for example with another model trained on the same dataset. Train the model again to get the curve back.

.. _risk-inference:

Inference
---------

A trained model is a set of rules; a *prediction* is the map those rules give for one date. The **Inference** step applies a model of the `Train <risk-train_>`_ step to the layers of a `dataset <risk-dataset_>`_ and writes a *risk map*: a raster in which every pixel holds a relative risk of the event of the dataset's target (deforestation, for example), from 1 (lowest) upwards. The dataset decides the date: apply the model to the dataset of the calibration period to check it, to the dataset of a later period to validate it, or to the most recent layers to forecast.

The step also imports a risk map made outside the app, so that it can be shown on the map and scored in `Evaluation <risk-evaluation_>`_ next to the app's own predictions.

The step is locked until the project has a model. Until then, its tab reads "Train a model first".

.. shot: inference-list | The Inference step of the demo project martinique: the description line, the New prediction button and the Predictions (8) table (jnr_v1__calibration, mw_v1__calibration, which holds the two windows, then the calibration and validation predictions of glm_v1, rf_v1 and icar_v1), each row with its dataset under the name, its model chip, the "ready" status and the map / Details / Delete icons; one row shown on the map. Crop to the step panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/inference-list.png
    :alt: The Inference step with three predictions

The prediction list
^^^^^^^^^^^^^^^^^^^

Under the **New prediction** button, the **Predictions** table has one row per prediction. A moving-window run that wrote several maps (one per window size) is a single row. An empty list reads "No predictions yet — run a model above."

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Part of the row
        -   Description
    *   -   **Name**
        -   The prediction's name and, under it, the dataset it was computed on. An imported raster shows "imported" instead of a dataset.
    *   -   **Model**
        -   The model that made the map. For an imported raster, the name it was imported under.
    *   -   **Status**
        -   "running" while the map is being computed or imported, "ready" once it is saved in the project, or "failed". A failed row shows its error in red under it; when the text is cut, select **details** to read it whole.
    *   -   **Show on map** / **Remove from map**
        -   Adds the prediction to the map, or takes it off (see `Show a prediction on the map <risk-inference-map_>`_). While the layer is being prepared, the icon is an hourglass.
    *   -   **Details**
        -   Opens a read-only summary of how the prediction was produced (see `Details of a prediction <risk-inference-details_>`_).
    *   -   **Delete**
        -   Deletes the prediction (see `Delete a prediction <risk-inference-delete_>`_).
    *   -   **Edit**
        -   Only on a failed row: reopens the form with the values of the failed run. Adding it again starts a new run and removes the failed row.
    *   -   **Dismiss**
        -   Only on a failed row: removes the row from the list. Nothing is deleted from the project.

A running row has no action: a run cannot be stopped once started. Each run also shows as a task notification, titled "Predicting: … on …" for a model run or "Importing prediction '…'" for an import.

.. _risk-inference-new:

Create a prediction
^^^^^^^^^^^^^^^^^^^

.. shot: inference-form-model | The "New prediction" dialog with Source = Run a model, Trained model = glm_v1, Dataset = validation, Mask layer = forest_tmf (2010), and the Prediction name glm_v1__validation__forest_tmf_2010 suggested from them with its "Will be saved as '…'." line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/inference-form-model.png
    :alt: The New prediction dialog set to run a GLM model

1.  Select **New prediction**.
2.  Leave **Source** on **Run a model**.
3.  Choose the **Trained model**, then the **Dataset** to apply it to.
4.  Fill in the fields that depend on the model (see the table below): **Mask layer** for a GLM, Random Forest or iCAR model, **Window sizes** for a moving-window model.
5.  Check the **Prediction name**, then select **Add**.

The dialog closes and the new row appears in the list as "running". Several predictions can run at the same time.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Field
        -   What it does
        -   Default and limits
    *   -   **Source**
        -   **Run a model** computes a map with a model of the project. **Import a raster** brings in a map made elsewhere (see `Import a risk map <risk-inference-import_>`_).
        -   **Run a model**.
    *   -   **Trained model**
        -   The model that computes the risk map.
        -   Required. Lists the models of the `Train <risk-train_>`_ step.
    *   -   **Dataset**
        -   The dataset whose layers the model is applied to. It sets the date of the map: the model reads the dataset's features, and the benchmark and moving-window models also read its target.
        -   Required. The dataset needs a target, and it must hold every variable the model uses, under the same names as in training.
    *   -   **Window sizes**
        -   Only for a moving-window model: the trained window sizes to run, shown as chips such as "5×5". Each selected window writes its own risk map.
        -   All the model's windows. At least one.
    *   -   **Mask layer**
        -   Only for a GLM, Random Forest or iCAR model: a harmonized raster that limits where the model predicts. Pixels where this raster is 0 or nodata get no risk value. The usual choice is the forest cover at the start of the period, so that only forest gets a risk. **No mask (predict everywhere)** predicts on every pixel where all the features have data.
        -   Required: pick a layer or **No mask (predict everywhere)**. When the project has exactly one Hansen forest-cover layer, it is preselected; otherwise the field starts empty. Every harmonized raster is offered except the deforestation targets that cover an interval of years.
    *   -   **Prediction name**
        -   The name of the prediction in the lists and in its files.
        -   Suggested as the model, the dataset and (for a masked model) the mask, joined by two underscores; a run without mask ends in ``nomask``. Letters, digits, ``-`` and ``_`` are kept; any other character becomes ``_``. The line under the field shows the name the prediction is saved under.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/mask.gif
    :alt: A model applied without a mask gives a risk to every pixel where its features have data, cleared land and town included; with the forest at the start of the period as mask, only forest pixels get a risk and the others get none

For a moving-window model, the prediction is saved once per window, with ``_w`` and the window size added to the name (for example ``mw_v1__validation_w5`` and ``mw_v1__validation_w11``); the line under the name lists them all.

When the name is already used, the line under the field warns that creating will replace it, and **Add** asks for confirmation (**Replace existing?**) before it overwrites the existing raster. A name used by a prediction that is still running is refused. To keep both maps, type another name.

What each model needs from the dataset
""""""""""""""""""""""""""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Model
        -   What the run reads
    *   -   GLM, Random Forest
        -   The dataset's features named in the model formula. The dataset's target only gives the grid of the output.
    *   -   iCAR
        -   The same, plus the raster of spatial random effects (rho) written at training. That raster is coarser than the project grid: at prediction it is resampled to each pixel by bilinear interpolation and added to the model's linear predictor.
    *   -   Benchmark (JNR)
        -   The dataset's target (deforestation during the dataset's period) and the three layers chosen at training: forest at the start of the period, distance to forest edge and subjurisdictions. The dataset must hold layers with those names.
    *   -   Moving window
        -   The dataset's target, and the forest and distance-to-forest-edge layers chosen at training, plus the local deforestation rates computed at training for each window.

The benchmark and moving-window models compute a table of deforestation rates over the dataset's period, so they need the length of that period. The app reads it from the name of the dataset's target, as the difference between the first two four-digit years in it (``…_2010_2020`` gives ten years). The target must be a binary layer: 1 for deforested, 0 for not.

.. _risk-inference-output:

What a run writes
^^^^^^^^^^^^^^^^^

Every prediction is a single-band GeoTIFF of whole numbers from 1 to 65535 on the project grid, with 0 as nodata. A higher value means a higher risk. The app writes no separate probability raster: the values below are the only output.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Model
        -   Values of the risk map
        -   Files, in the project folder
    *   -   GLM, Random Forest, iCAR
        -   The predicted probability of deforestation, stretched linearly from 0–1 to 1–65535 (a probability of one in a million or less gives 1, a probability of 1 gives 65535). 0 where a feature has no data or where the mask excludes the pixel.
        -   ``far_glm``, ``far_rf`` or ``far_icar``, then a folder named after the prediction, then ``<dataset>.tif``.
    *   -   Benchmark (JNR)
        -   Vulnerability classes by subjurisdiction: the class number multiplied by 1000, plus the number of the subjurisdiction, from 1001 to 30999. Classes follow the distance to the forest edge (bins set at training). 0 outside the forest at the start of the period.
        -   ``rmj_bm``, then a folder named after the prediction, then ``prob_bm_<dataset>.tif`` and ``defrate_cat_bm_<dataset>.csv``.
    *   -   Moving window
        -   The local deforestation rate computed at training for that window, in classes from 1 to 65535. Pixels farther from the forest edge than the distance threshold found at training are set to class 1, the lowest. 0 outside the forest at the start of the period.
        -   ``rmj_mw``, then a folder named after the prediction, then a folder named after the dataset, then ``prob_mw_<window>_<dataset>.tif`` and ``defrate_cat_mw_<window>_<dataset>.csv`` for each window.

The benchmark and moving-window runs also write a *deforestation-rate table* next to each map (``defrate_cat_*.csv``), with one line per class of the map. It is what `Deforestation allocation <risk-allocation_>`_ reads to turn the map into hectares. Its columns:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Column
        -   Content
    *   -   ``cat``
        -   The class (the pixel value of the risk map).
    *   -   ``nfor``
        -   Pixels of the class that were forest at the start of the dataset's period.
    *   -   ``ndefor``
        -   Pixels of the class deforested during the period.
    *   -   ``rate_obs``
        -   The observed yearly deforestation rate of the class: 1 − (1 − ``ndefor``/``nfor``) raised to the power 1/years.
    *   -   ``rate_mod``
        -   The relative rate given by the model. Moving window: the class number stretched back linearly to a rate between one in a million and 1, and 0 for class 1. Benchmark: ``ndefor``/``nfor``.
    *   -   ``rate_abs``
        -   ``rate_mod`` multiplied by one correction factor for the whole map, chosen so that the rates applied to the forest of each class give back the total deforestation observed in the period.
    *   -   ``time_interval``, ``pixel_area``
        -   The length of the period in years, and the area of a pixel in hectares.
    *   -   ``defor_dens``
        -   The deforestation expected per pixel and per year, in hectares: ``rate_abs`` × ``pixel_area`` / ``time_interval``.

The benchmark table lists only the classes that hold forest. A GLM, Random Forest or iCAR run writes no such table; `Evaluation <risk-evaluation_>`_ computes one for every map it scores.

.. _risk-inference-import:

Import a risk map
^^^^^^^^^^^^^^^^^

.. shot: inference-form-import | The "New prediction" dialog with Source = Import a raster, a GeoTIFF picked in Select raster file, Value scale = Probability 0..1 (rescaled to 1..65535), the "What the import expects" list, and the Prediction name suggested from the file name with its "Will be saved as '…'." line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/inference-form-import.png
    :alt: The New prediction dialog set to import a raster

A risk map produced outside the app (for example with the deforisk plugin in QGIS) becomes a prediction of the project. The project needs its reference raster first, which is set in the `Harmonization <risk-harmonization_>`_ step: the import is placed on that grid.

1.  Select **New prediction**, then choose **Import a raster** in **Source**.
2.  In **Select raster file**, pick the file in your SEPAL folder.
3.  Choose the **Value scale** of the file.
4.  Check the **Prediction name**, then select **Add**.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Field
        -   What it does
        -   Default and limits
    *   -   **Select raster file**
        -   The risk map to import.
        -   A GeoTIFF (``.tif`` or ``.tiff``) with exactly one band of numbers and a coordinate reference system. Any projection and pixel size: the file is warped onto the project grid with nearest-neighbour resampling.
    *   -   **Value scale**
        -   How the values of the file are read. **Probability 0..1 (rescaled to 1..65535)**: the values are probabilities and are stretched to the app's scale, like the output of a GLM. **Risk scale 1..65535 (used as is)**: the values are already on the app's scale; they are rounded to whole numbers and kept.
        -   Required, no default. The values of the file must fit the scale chosen (see `Common messages <risk-inference-messages_>`_).
    *   -   **Prediction name**
        -   The name of the imported map in the lists.
        -   Suggested from the file name. Spaces become hyphens; characters other than letters, digits, ``.``, ``-`` and ``_`` are dropped. An import never replaces a prediction: when the name is taken, ``-2``, ``-3`` and so on is added, and the line under the field shows the name the import gets.

How the values are read:

-   Pixels that hold the file's nodata value, and pixels outside the file's extent, are left out of the map.
-   On the risk scale, 0 is nodata.
-   On the probability scale, 0 is a real value, the lowest probability, and is kept (it becomes 1).
-   A higher value must mean a higher risk.

The file is checked in two stages. When **Add** is selected, the dialog checks that it opens, has one band and has a coordinate reference system; a problem is shown in red in the dialog, which stays open. The range of values is checked afterwards, by the running row, because it reads the whole file: a file that does not fit the chosen scale gives a "failed" row with the reason. Use **Edit** on that row to change the scale or the file.

The imported map is written to the ``imported_predictions`` folder of the project, as a raster of the same kind as the app's own predictions. The original file is not changed.

.. _risk-inference-map:

Show a prediction on the map
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: inference-map | The map of the demo project with a GLM prediction shown: the green-orange-red-black risk ramp over Martinique and the legend "Deforestation risk" with its "Lower risk" and "Higher risk" ends. Include the Predictions row with its map icon on. Crop to the map and the row.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/inference-map.png
    :alt: A prediction shown on the map with its legend

Select **Show on map** on a "ready" row. The first time, the app may build a reduced-resolution copy of the raster to draw it quickly, which takes a moment on a large area: the icon is an hourglass until the layer is on the map. Select **Remove from map** to take it off. A moving-window row adds or removes all its maps together. The map view does not move: zoom to the area of interest yourself.

The colours are fixed for each kind of model, so that two maps of the same kind compare directly. All ramps run from green through orange and red to black; they differ in where the colours change:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Prediction
        -   Colour ramp
    *   -   GLM, Random Forest, iCAR, imported raster
        -   Green at 1, orange at 39322, red at 52429, black at 65535 (probabilities of about 0, 0.6, 0.8 and 1).
    *   -   Benchmark (JNR)
        -   Dark green at 1001, green at 2000, orange at 10000, red at 20000, black at 30999: the colour follows the vulnerability class.
    *   -   Moving window
        -   Dark green at 1, green at 2, orange at 200, red at 2000, black at 65535: most of the ramp is spent on the low classes, where most pixels are.

Pixels with no value (0) are transparent.

The map legend is titled **Deforestation risk** and shows the ramp between **Lower risk** and **Higher risk**. It carries no numbers, because the pixel values are relative. When several layers are on the map, the legend lists the prediction under its name; the maps of a moving-window row are listed one by one.

.. _risk-inference-details:

Details of a prediction
^^^^^^^^^^^^^^^^^^^^^^^

Select **Details** on a "ready" row to open a read-only dialog, titled with the prediction's name, that says how the map was produced. The values were saved with the prediction when it was written: they stay the same when the model is trained again, renamed or deleted afterwards.

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Part
        -   Content
    *   -   **Source** and **Created**
        -   **Run a model** or **Import a raster**, and the date and time of the run.
    *   -   **Model**
        -   The kind of model (**Trained model**), its **Model name**, and the choices made in the form: **Mask layer** for a GLM, Random Forest or iCAR run, **Window sizes** for a moving-window run. **Advanced parameters** unfolds the **Model formula** and the parameters the model was trained with.
    *   -   **Dataset**
        -   The **Dataset** the model was applied to, its **Target** and its **Features**.
    *   -   **Output**
        -   The path of the raster (**Output raster**), or one line per window (for example **Window 5**) for a moving-window run.

For an imported raster, the dialog reads "This raster was imported, not produced by a model in this project." and shows the **Value scale** chosen, the **Source file**, its **Source CRS**, **Source resolution**, **Source data type** and **Source value range**, then the **Output raster**.

Select **Close** to leave the dialog.

.. _risk-inference-delete:

Delete a prediction
^^^^^^^^^^^^^^^^^^^

Select **Delete** on the row, then confirm in the **Delete predictions?** dialog. The prediction is removed from the project and its raster is deleted from disk; a moving-window row deletes the maps of all its windows, and the dialog says how many rasters go. A prediction shown on the map is taken off first. This cannot be undone.

Evaluations already saved keep their tables and plots. The deforestation-rate tables written next to a benchmark or moving-window map stay on disk.

.. _risk-inference-messages:

Common messages
^^^^^^^^^^^^^^^

"Select a valid trained model." or "Select a valid dataset."
    Choose a value in **Trained model** and in **Dataset**.

"Assign a mask layer, or pick 'No mask'."
    A GLM, Random Forest or iCAR run needs a decision about the mask. Choose a layer in **Mask layer**, or **No mask (predict everywhere)**.

"Select at least one window size."
    Keep at least one chip in **Window sizes**.

"Enter a prediction name (letters, numbers, - or _)."
    The name is empty, or holds no letter or digit.

"A prediction named '…' is currently being generated — wait for it to finish or pick another name."
    A running row already uses this name. Wait for it to end, or type another name.

"Dataset '…' is missing variable(s) used by model '…': …. Add them to the dataset with the same names used for training, or choose another dataset."
    The dataset lacks a variable of the model formula. Add the named variables to the dataset in the `Dataset <risk-dataset_>`_ step, under the names used in training, or choose a dataset that has them.

"Dataset '…' has no target set."
    Give the dataset a target in the `Dataset <risk-dataset_>`_ step.

"Cannot derive time_interval from target '…'."
    A benchmark or moving-window run reads the length of the period from the name of the dataset's target, which must hold two four-digit years (the start and the end of the period). Choose a dataset whose target is named that way.

"The forest-loss layer '…' is not binary: its values range from … to …, but only 0 and 1 are allowed (1 = deforested, 0 = not)."
    The target of the dataset is not a 0/1 deforestation layer. The message lists the usual causes: a layer with one class per period, a percentage or continuous layer, or a fill value such as 255 that is not declared as nodata.

"The forest-loss layer '…' has no deforested pixels: …"
    No pixel of the target holds the value 1. Check that the right layer and period were chosen.

"JNRBenchmarkModel requires feature '…' but it was not found in the dataset features."
    The dataset lacks one of the layers the benchmark model was trained with (forest, distance to forest edge or subjurisdictions). The message lists the layers the dataset has. Add the missing layer to the dataset under the same name.

"Set the reference raster in the Harmonization step before importing a prediction: the import is warped onto that grid."
    The project has no reference raster yet. Set it in the `Harmonization <risk-harmonization_>`_ step, then import.

"Select a raster file to import.", "Enter a name for the imported prediction." or "Choose the value scale of the raster."
    Fill in the field named by the message.

"The raster has … bands; a prediction must have exactly one."
    Export the risk band alone to a GeoTIFF and import that file.

"The raster has no coordinate reference system, so it cannot be placed on the project grid. Assign a CRS to the file first."
    Assign the coordinate reference system in a GIS, then import again.

"Values range from … to …, but the raster was declared as probabilities 0..1. Either pick the 1..65535 risk scale or rescale the file."
    The file holds values above 1. Use **Edit** on the failed row and choose **Risk scale 1..65535 (used as is)**, or rescale the file to 0–1.

"Values range from … to …, at or below 1, but the raster was declared on the 1..65535 risk scale — that is a probability raster. Pick the probability 0..1 scale instead."
    Use **Edit** on the failed row and choose **Probability 0..1 (rescaled to 1..65535)**.

"Values range from … to …, above the 1..65535 risk scale. Rescale the file first."
    Rescale the file so that its highest value is 65535 or less.

"The raster holds negative values (range … to …); a risk map cannot. Check that fill values are declared as the raster's nodata."
    A fill value such as -9999 is read as data. Declare it as the nodata value of the file, then import again.

"The raster is constant (range … to …, every pixel is the same value); it carries no risk information."
    Check that the right file and band were exported.

"Could not toggle prediction on map: …"
    The layer could not be added or removed. The text after the colon gives the cause, for example a raster file that is no longer on disk.

.. _risk-evaluation:

Evaluation
----------

The **Evaluation** step measures how well risk maps match what happened. It lays a coarse grid of square cells over the area and compares, cell by cell, the area of the event (deforestation, for example) a map predicts with the area observed over a period, as in the validation of the Jurisdictional and Nested REDD+ (JNR) risk-mapping tool. The fields and charts speak of deforestation and forest whatever the event (see `Events other than deforestation <risk-background-events_>`_). Every map of one evaluation is scored against the same observed layer, the *truth*, so maps from different models and different datasets compare on equal terms.

The step is locked until the project has a prediction. Until then, its tab reads "Run inference to create predictions first".

.. shot: evaluation-list | The Evaluation step of the demo project: the description line with its information icon, the New evaluation button and the Saved evaluations (1) table with its one row (truth loss_forest_tmf_2010_2020 with "… minutes ago" under it, 9 maps, the "ready" status, the Details and Delete icons). Crop to the step panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/evaluation-list.png
    :alt: The Evaluation step with two saved evaluations

The evaluation list
^^^^^^^^^^^^^^^^^^^

The information icon next to the description opens **About map evaluation**, a short reminder of the inputs and of the four indices.

Under the **New evaluation** button, the **Saved evaluations** table has one row per run, oldest first. Runs are saved with the project. An empty list reads "No saved evaluations yet — run one above."

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Part of the row
        -   Description
    *   -   **Truth**
        -   The name of the truth layer, followed by its year when it has one. Under it, when the run was started: "just now", "12 minutes ago", "3 hours ago", "5 days ago", or the date after 30 days.
    *   -   **Maps**
        -   The number of maps the run was asked to score.
    *   -   **Status**
        -   "running", "ready" once the results are saved, or "failed" with the error in red under the row.
    *   -   **Details**
        -   Opens the results (see `Read the results <risk-evaluation-results_>`_).
    *   -   **Delete**
        -   Deletes the run (see `Delete an evaluation <risk-evaluation-delete_>`_).
    *   -   **Dismiss**
        -   Only on a failed row: removes the row from the list.

The same truth can be evaluated several times: each run is its own row and keeps its own files. A run cannot be stopped once started; it also shows as a task notification titled "Evaluating predictions (…)".

.. _risk-evaluation-new:

Create an evaluation
^^^^^^^^^^^^^^^^^^^^

.. shot: evaluation-form | The "New evaluation" dialog of the demo project with Truth — observed deforestation = loss_forest_tmf_2010_2020, Forest at period start = forest_tmf (2010), Interval (years) = 10 with its hint, Maps to evaluate (empty = all) left empty, Cell size(s) = "50, 100", the four metrics as chips and Recompute defrate on. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/evaluation-form.png
    :alt: The New evaluation dialog filled in for the 2010 to 2020 period

1.  Select **New evaluation**.
2.  In **Truth — observed deforestation**, choose the layer of deforestation observed during the period to validate against.
3.  Check **Forest at period start** and **Interval (years)**, which the app fills in from the truth when it can.
4.  In **Maps to evaluate (empty = all)**, choose the predictions to score, or leave the field empty to score them all.
5.  Set the cell sizes and the other options, then select **Add**.

The run appears in the list as "running". A problem with the form is shown in red in the dialog, which stays open.

.. list-table::
    :header-rows: 1
    :widths: 24 46 30

    *   -   Field
        -   What it does
        -   Default and limits
    *   -   **Truth — observed deforestation**
        -   The raster of deforestation that happened during the validation period: 1 where forest was lost, any other value elsewhere.
        -   Required. Lists every harmonized layer of the project, with its year when it has one.
    *   -   **Forest at period start**
        -   The forest cover at the start of that period: 1 for forest. It defines the forest that could be lost, so only this forest (and the pixels lost in the truth) counts.
        -   Required, and different from the truth. Starts on the project's first Hansen forest-cover layer. When a predefined deforestation target is chosen as truth, it switches to the forest layer that pairs with it (same forest definition, start year of the target) if the project has it.
    *   -   **Interval (years)**
        -   The length of the validation period.
        -   Read from the name of the truth as the difference between its first two four-digit years; editable. A whole number above zero.
    *   -   **Maps to evaluate (empty = all)**
        -   The predictions to score. Each entry reads as the kind of model (with the window size for a moving-window map), the prediction's name, then its dataset.
        -   Empty, which means every prediction of the project.
    *   -   **Cell size(s) — coarse grid (pixels)**
        -   The side of the square cells of the grid, in pixels of the project grid. Give several sizes, separated by commas or spaces, to see how the scores change with the scale: each size adds a line per map to the results.
        -   ``300``. Whole numbers above zero; a size typed twice is used once.
    *   -   **Metrics to show**
        -   The indices shown in the results table and charts: MedAE, R², RMSE and wRMSE. All four are always computed and saved in the files; this only chooses what the results show.
        -   All four. At least one.
    *   -   **Recompute defrate**
        -   When on, the deforestation-rate table of each map is computed again from the truth. When off, a table already computed for the same map and the same truth by an earlier run is used again, which saves time on a large area.
        -   On.

When the truth is a predefined deforestation target and its forest layer is not in the project, a line under **Forest at period start** names the layer and year to add and harmonize in `Variables <risk-variables_>`_ ("This target pairs with … (…) as forest at period start: add and process it in Variables to evaluate."). The evaluation can still run with another forest layer, but the forest it counts would then not match the truth.

.. tip::

    A cell of 300 pixels on a 30 m grid is 9 km wide, or 8100 ha. Small cells ask the map to place deforestation precisely; large cells only ask it to get the broad pattern right. Compare maps at the same cell size.

.. _risk-evaluation-method:

What is computed
^^^^^^^^^^^^^^^^

For each map, the run goes through these steps:

1.  *Rates per class.* The pixels of the map are grouped by value (their risk class). For each class, the app counts the pixels that were forest at the start of the period and those deforested in the truth. Each class gets a relative rate that grows linearly with its value, from 0 for value 1 to 1 for value 65535. All the rates are then multiplied by one correction factor, so that, applied to the forest of each class, they give back the total deforestation observed. The map therefore decides only *where* deforestation is predicted, never *how much*.
2.  *Predicted and observed per cell.* The area is cut into square cells of the chosen size (the cells of the last row and column may be smaller). In each cell, the predicted deforestation is the sum, over its pixels, of the corrected rate of their class multiplied by the pixel area; the observed deforestation is the area lost in the truth. Both are in hectares, over the whole period. Cells with no forest at the start of the period are left out.
3.  *Indices.* The predicted and observed values of the remaining cells are compared with the four indices below, each rounded to two decimals.

.. list-table::
    :header-rows: 1
    :widths: 14 46 40

    *   -   Index
        -   Definition
        -   How to read it
    *   -   MedAE
        -   Median absolute error: the median, over the cells, of the absolute difference between predicted and observed deforestation, in hectares.
        -   The error of a typical cell. Lower is better. It ignores the few cells with very large errors.
    *   -   R²
        -   The square of the correlation coefficient between predicted and observed deforestation over the cells. No unit, from 0 to 1.
        -   The share of the cell-to-cell variation that the map follows. Higher is better. It rewards a map that ranks the cells well, even when its values are too high or too low.
    *   -   RMSE
        -   Root mean squared error: the square root of the mean of the squared differences, in hectares.
        -   Lower is better. Large errors weigh much more than in MedAE, so a few badly predicted hotspots raise it.
    *   -   wRMSE
        -   The same, with each cell weighted by its share of the forest at the start of the period.
        -   Lower is better. Cells with little forest (at the edge of the area, or mostly cleared) count less.

Because of the correction in step 1, the total predicted over the forest equals the total observed for every map. A difference in the indices between two maps is therefore a difference in where they place deforestation. Compare indices only between rows of the same cell size: errors in hectares grow with the size of the cells.

.. note::

    The rates of step 1 are computed the same way for every kind of map, including benchmark maps and imported rasters: the pixel value is read as a relative risk. A map whose higher values do not mean a higher risk scores badly.

A map that cannot be scored (for example because its raster is no longer on disk) is left out of the results without stopping the run: check that the table has a line for each map you chose.

.. _risk-evaluation-results:

Read the results
^^^^^^^^^^^^^^^^

Select **Details** on a "ready" row. The results open in a wide dialog, titled with the name of the truth, with three tabs: **Table**, **Charts** and **Pred. vs obs.** Select **Close** to leave it. A run in which no map could be scored reads "No indices stored for this run."

Table
"""""

.. shot: evaluation-table | The results dialog of the demo evaluation on the Table tab: one line per map and cell size (nine maps, cell sizes 50 and 100, 18 lines) with the columns prediction, model, period, truth, csize_coarse_grid, csize_coarse_grid_ha, ncell, MedAE, R2, RMSE, wRMSE. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/evaluation-table.png
    :alt: The Table tab of the evaluation results

The table has one line per map and per cell size, sorted by cell size, then dataset, then model.

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Column
        -   Content
    *   -   ``prediction``
        -   The map's identifier: the model, the dataset, ``y`` with the year of the model's own dataset and, for a moving-window map, the window (for example ``glm_v1__validation_y2001`` for a map of the ``validation`` dataset by a model trained on 2001 data). The ``model`` column gives the prediction's full name.
    *   -   ``model``
        -   The label of the map: the kind of model (GLM, RF, ICAR, MW with its window, JNR) followed by the prediction's name.
    *   -   ``period``
        -   The dataset the map was computed on ("imported" for an imported raster).
    *   -   ``truth``
        -   The truth layer of the run.
    *   -   ``csize_coarse_grid``, ``csize_coarse_grid_ha``
        -   The side of the cells in pixels, and the area of a full cell in hectares.
    *   -   ``ncell``
        -   The number of cells compared (those with forest at the start of the period).
    *   -   ``MedAE``, ``R2``, ``RMSE``, ``wRMSE``
        -   The indices chosen in **Metrics to show**.

Charts
""""""

.. shot: evaluation-charts | The results dialog of the demo evaluation on the Charts tab: four bar charts, two per row, titled "MedAE (ha) ↓", "R² ↑", "RMSE (ha) ↓" and "wRMSE (ha) ↓", each with one group of bars per map (nine groups) and one bar per cell size (legend "csize 50 px", "csize 100 px"). Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/evaluation-charts.png
    :alt: The Charts tab comparing the maps on each index

The **Charts** tab compares the maps, with one bar chart per index shown, two per row: "MedAE (ha) ↓", "R² ↑", "RMSE (ha) ↓" and "wRMSE (ha) ↓". The arrow gives the direction of a better score: down for the errors, up for R².

In each chart, the horizontal axis lists the maps (the label of the map, then its dataset) and each map has one bar per cell size, in shades from light to dark as the cells grow. With several cell sizes, a legend names them ("csize 300 px"); select an entry to hide or show its bars. Point at a bar to read the map, the value and the cell size.

Predicted against observed
""""""""""""""""""""""""""

.. shot: evaluation-pred-obs | The results dialog of the demo evaluation on the "Pred. vs obs." tab with Cell size (pixels) = 50: the cards of the nine maps side by side, each with the model chip, the prediction name, the "dataset · target" line, the scatter titled "Grid cells of … ha" with the red dashed line and the "MedAE = … ha / R2 = … / n = 588" block, and the Download plot link; the tooltip of one point open. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/evaluation-pred-obs.png
    :alt: The predicted against observed plots of the nine maps

The **Pred. vs obs.** tab shows one card per map, side by side, for one cell size. When the run has several cell sizes, choose one in **Cell size (pixels)**; the tab opens on the smallest.

Each card is headed by the kind of model, the prediction's name and, under them, its dataset and the dataset's target. The plot has one point per grid cell:

-   The horizontal axis is the observed deforestation of the cell and the vertical axis the predicted one, both in hectares and on the same range.
-   The red dashed line is the line of perfect agreement. A point above it is a cell where the map predicts more deforestation than was observed; a point below it, less. The tighter the cloud around the line, the better the map.
-   The title gives the area of a cell ("Grid cells of … ha"), and the block in the upper-left corner repeats the MedAE, the R² and the number of cells (n) of the map at this cell size.
-   Point at a cell to read its number, its observed and predicted deforestation, its forest area at the start of the period and its residual (predicted minus observed), all in hectares.
-   Zoom with the mouse wheel; both axes zoom together, so the line keeps its slope.

A map with more than 10000 cells is thinned for display: the plot area is divided into a fine grid of 200 by 200 squares and one point is kept in each square that holds any. The shape of the cloud and every isolated point remain, and the points kept show their true values. A line under the plot then reads, for example, "Showing 8,412 of 25,300 points". The indices and the files always use every cell.

**Download plot** under each card saves the plot as a PNG image, with all the points, the title, the 1:1 line and the indices: use it in reports.

Output files
^^^^^^^^^^^^

Each run writes its files to its own folder inside the project folder: ``evaluation``, then a folder named after the truth, then a folder named after the run.

.. list-table::
    :header-rows: 1
    :widths: 42 58

    *   -   File
        -   Content
    *   -   ``indices_all.csv``
        -   The results table: one line per map and cell size, with the four indices.
    *   -   ``defrate_cat_<map>_<dataset>.csv``
        -   The deforestation-rate table of one map against the truth, with the columns described in `What a run writes <risk-inference-output_>`_.
    *   -   ``pred_obs_<map>_<dataset>_<cell size>.csv``
        -   One line per cell: ``cell``, ``nfor_obs`` and ``ndefor_obs`` (pixels of forest at start and of deforestation), ``nfor_obs_ha``, ``ndefor_obs_ha`` and ``ndefor_pred_ha`` (the same and the prediction, in hectares).
    *   -   ``pred_obs_<map>_<dataset>_<cell size>.png``
        -   The predicted against observed plot.
    *   -   ``indices_<map>_<dataset>_<cell size>.csv``
        -   The indices of one map at one cell size.

Here ``<map>`` is the label of the ``model`` column. The latest run on a truth also copies its files into the truth's folder, one level up.

.. _risk-evaluation-delete:

Delete an evaluation
^^^^^^^^^^^^^^^^^^^^

Select **Delete** on the row, then confirm in the **Delete evaluation?** dialog. The run is removed from the project and its own folder is deleted. The copies in the truth's folder stay. The predictions are not changed. This cannot be undone.

Common messages
^^^^^^^^^^^^^^^

"No harmonized variables yet — complete earlier steps first."
    The project has no harmonized layer to use as truth. Add and harmonize the observed deforestation and the forest cover of the validation period in `Variables <risk-variables_>`_ and `Harmonization <risk-harmonization_>`_.

"No predictions available yet — run inference first."
    **New evaluation** is disabled because the project has no prediction left. Create one in `Inference <risk-inference_>`_.

"Select a truth (deforestation) variable." or "Select a forest-at-start variable."
    Fill in **Truth — observed deforestation** and **Forest at period start**.

"The forest-at-start layer must be a forest map, not the truth layer itself."
    The same layer is chosen in both fields. Choose the forest cover at the start of the period in **Forest at period start**.

"The interval (years) could not be read from the truth variable's name: enter the number of years it covers."
    The name of the truth does not hold two years. Type the length of the period in **Interval (years)**.

"Interval (years) must be a whole number." or "Interval (years) must be a positive number."
    Type the number of years as a whole number above zero.

"Enter at least one cell size (pixels).", "Cell size(s) must be whole numbers." or "Cell size(s) must be positive."
    Type the cell sizes as whole numbers above zero, separated by commas or spaces, for example ``100, 300, 1000``.

"Select at least one metric to show."
    Keep at least one chip in **Metrics to show**.

"Selected variable no longer exists in the project."
    A layer chosen in the form was removed while the dialog was open. Close the dialog and start again.

"No indices stored for this run."
    None of the maps could be scored. Check that the rasters of the predictions still exist (show them on the map in `Inference <risk-inference_>`_) and that the truth and forest layers are the right ones, then run the evaluation again.

"Interactive chart unavailable — showing the saved image instead."
    The table of cells behind a plot is no longer on disk, so the card shows the saved PNG. Run the evaluation again to get the interactive plot back.

"Figure file not found: …"
    Neither the table of cells nor the image of this map is on disk, for example because the files were moved or deleted by hand. Run the evaluation again.

.. _risk-tools:

Tools
-----

The **Tools** panel holds the tools that sit outside the main workflow. They work on the results of the workflow steps, and they do not change them. For now the panel has one tool, **Deforestation allocation**.

To open the panel, select **Tools** on the left side of the app window (see `The app window <risk-window_>`_). The panel opens as a dialog over the map:

-   on its left side, a narrow column has one icon per tool. Hover over an icon to view the tool's name, and select it to open the tool;
-   at the top, the tool's name, a one-line description and an information button that opens a summary of the method and its references; and
-   below, the tool itself.

The panel is never locked, but a tool needs the results it works on: **Deforestation allocation** needs at least one prediction.

.. shot: tools-panel | The Tools dialog of the demo project with the Deforestation allocation tool: the icon column on the left, the title with its information button and description, the New allocation button and the list with its one run, allocation_1, "ready", with its map icon. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/tools-panel.png
    :alt: The Tools dialog with the Deforestation allocation tool and two allocation runs

.. _risk-allocation:

Deforestation allocation
^^^^^^^^^^^^^^^^^^^^^^^^

A risk map ranks the forest pixels of a jurisdiction, but it does not say how many hectares a given area is expected to lose. **Deforestation allocation** answers that question for a *project area* inside the jurisdiction: it takes the deforestation expected in the whole jurisdiction over a forecast period, and shares it among the pixels according to their risk class. The sum over the pixels of the project area is the deforestation allocated to the project.

Each *allocation run* needs:

-   a risk map: one of the project's predictions (see `Inference <risk-inference_>`_);
-   the *deforestation-rate table* of that risk map: one row per risk class, with the number of forest pixels and the deforestation rate of the class;
-   the borders of the project area;
-   the deforestation expected in the jurisdiction, in hectares; and
-   the length of the forecast period, in years.

A run returns two figures, the annual and the entire-period deforestation of the project area, and optionally a map of the deforestation density.

The tool follows the allocation step of the deforisk QGIS plugin (see `Method and background <risk-background_>`_).

The run list
""""""""""""

Below **New allocation**, the **Deforestation allocation** list shows the saved runs of the project and the runs in progress. While the project has none, the list reads "No allocation runs yet."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Column
        -   Description
    *   -   **Run name**
        -   The name of the run. The line below gives the prediction it used (model, run and dataset), the forecast period, the date of the run and the deforestation allocated over the entire period (for example "GLM · glm_v1 — calibration · 4 yr · 2026-11-26 · 1,249.6 ha").
    *   -   **Annual**
        -   The deforestation allocated to the project area per year (for example "312.4 ha/yr"). A run in progress shows a dash.
    *   -   **Status**
        -   "ready" for a saved run, "running" while the run is computed and "failed" when it stopped on an error.

The icons at the right side of a row depend on its state. Hover over an icon to view its name.

.. list-table::
    :header-rows: 1
    :widths: 22 18 60

    *   -   Action
        -   Shown on
        -   What it does
    *   -   **Show on map** / **Remove from map**
        -   A saved run that wrote a density map
        -   Adds the run's density map to the map, or removes it. The icon turns into an hourglass while the layer is prepared.
    *   -   **Details**
        -   A saved run
        -   Opens the inputs and the results of the run (see `The Details dialog <risk-allocation-details_>`_).
    *   -   **Delete**
        -   A saved run
        -   Deletes the run and its files (see `Delete a run <risk-allocation-delete_>`_).
    *   -   **Edit**
        -   A failed run
        -   Opens the form again with the values of the failed run, to correct them and run again.
    *   -   **Dismiss**
        -   A failed run
        -   Removes the failed row from the list. Nothing is deleted: a failed run has no files.

A failed run shows its error in red under the row. Select "details" at the end of the line to read the whole message. A saved run can show a line in red too: it is a warning about the result (see `Common messages <risk-allocation-messages_>`_).

The density map is drawn from green (lowest density) through yellow to red (highest density), stretched between the lowest and the highest value of the map. Its legend, **Deforestation density (ha/pixel/year)**, shows these two values.

.. note::

    The rows of failed runs are kept for the session only. They disappear when another project is opened or the app is restarted.

.. _risk-allocation-create:

Create an allocation run
""""""""""""""""""""""""

.. shot: tools-allocation-form | The Deforestation allocation form of the demo project, filled in: Run name "allocation_1", Risk map = "RF · rf_v1__validation__forest_tmf_2010 — validation", Deforestation-rate table = "Automatic — resolved from the prediction" with the hint "No saved table. Computed on run from the forest layer below and the period's deforestation map.", Forest at period start (rate table) = forest_tmf_2010, Project borders = District with Martinique, La Trinite and Gros-Morne selected and the hint "Boundary 116079 will be downloaded when the run starts.", Forest mask = forest_tmf_2020, Expected jurisdictional deforestation (ha) = 4000, Forecast period (years) = 10, Deforestation-density map = "Project borders only". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/tools-allocation-form.png
    :alt: The Deforestation allocation form with every field filled in

To create a run:

1.  Select **New allocation**.
2.  Check the **Run name**.
3.  Select the **Risk map**.
4.  Check the line under **Deforestation-rate table**: it names the table the run will use. When the table has to be computed, select the **Forest at period start (rate table)** layer.
5.  Select the **Project borders**.
6.  Optionally select a **Forest mask**.
7.  Enter the **Expected jurisdictional deforestation (ha)** and the **Forecast period (years)**.
8.  Optionally choose a **Deforestation-density map**.
9.  Select **Add**.

The form is checked when **Add** is selected. When a value is missing or wrong, a red message at the bottom of the form says which one, and the run does not start. Otherwise the dialog closes, the run appears in the list as "running", and a task notification reads "Allocating deforestation for (run name)". When the run ends, its row turns "ready" and shows its figures.

**Cancel** closes the form without running.

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Option
        -   What it does
    *   -   **Run name**
        -   The name of the run in the list. The form suggests ``allocation_1``, ``allocation_2`` and so on. Required. Two saved runs can have the same name: a run never replaces another one. Only a name of a run that is still "running" is refused.
    *   -   **Risk map**
        -   The prediction to allocate with. The list holds every prediction of the project, shown as model, run and dataset, including the risk maps imported with **Import prediction** in the `Inference <risk-inference_>`_ step. Required. While the project has no prediction, the form reads "No predictions in this project yet — run Inference first (external risk maps are imported there)."
    *   -   **Deforestation-rate table**
        -   Where the rate table comes from: **Automatic — resolved from the prediction** (the default) or **Custom table file…** (see `The deforestation-rate table <risk-allocation-table_>`_). The information icon inside the field explains the choices.
    *   -   **Use another table…**
        -   Shown with **Custom table file…** only. Selects a .csv file in your SEPAL folder. Required in that case.
    *   -   **Forest at period start (rate table)**
        -   Shown only when the table will be computed by the run. One of the harmonized or derived rasters of the project: the forest cover at the start of the period of the prediction's dataset. Required in that case. The form fills it in with, in this order: the **Mask layer** the prediction was made with, the forest variable of a benchmark or moving-window model, or the first Hansen forest layer among the features of the dataset. While it is empty, the hint reads "Pick a layer to compute the rate table."
    *   -   **Project borders**
        -   How the project area is given (see the next table). The default is **Vector file**. Required. The line under the field names what the run will use, or reads "Nothing selected yet — the run needs a project area."
    *   -   **Forest mask**
        -   Optional. One of the harmonized or derived rasters of the project. Only the pixels where this raster equals 1 receive deforestation. Leave it empty when the risk map already covers forest only, as the hint says: "The risk map is already forest-masked". When the project has no such raster, the field is replaced by "No processed raster variables in this project yet."
    *   -   **Expected jurisdictional deforestation (ha)**
        -   The deforestation expected over the whole area covered by the risk map during the whole forecast period, in hectares. Required, zero or more. The app does not estimate this figure: it comes from your jurisdictional baseline.
    *   -   **Forecast period (years)**
        -   The length of the forecast period. The default is 4. It must be greater than zero, and it can have decimals.
    *   -   **Deforestation-density map**
        -   **Do not generate** (the default) writes no map. **Project borders only** writes the density map over the project area. **Whole area of interest** writes it over the whole risk map, which gives a large file for a large area at fine resolution.

The project borders can be given in five ways:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   **Project borders**
        -   What to select
    *   -   **Country**
        -   A country. Its boundary is downloaded when the run starts, and the hint reads "Boundary (code) will be downloaded when the run starts."
    *   -   **Region**
        -   A country, then a first-level administrative unit.
    *   -   **District**
        -   A country, a first-level unit, then a second-level unit.
    *   -   **Vector file**
        -   A file in your SEPAL folder, selected in **Borders vector file**: .gpkg, .shp, .geojson or .json.
    *   -   **Earth Engine asset**
        -   A table asset of Google Earth Engine (GEE). The whole asset is used, or only the features that have one value in one column: in that case both the column and the value are required. The asset is downloaded when the run starts.

Whatever the method, the borders must be polygons with a coordinate reference system (CRS), and they must overlap the risk map. They may be in any CRS: the run reprojects them onto the risk map. Changing the method clears what was selected with the previous one.

.. important::

    The risk map must be in a projected CRS in metres, because the pixels are converted to hectares. A risk map in degrees is refused. The grid of the project is set in the `Harmonization <risk-harmonization_>`_ step.

.. _risk-allocation-table:

The deforestation-rate table
""""""""""""""""""""""""""""

The rate table is a comma-separated values (CSV) file with one row per risk class. The allocation reads four columns:

::

    cat         risk class, a whole number above zero, one row per class
    nfor        number of forest pixels of the class at the start of the period
    rate_mod    relative deforestation rate of the class
    pixel_area  area of one pixel in hectares, the same on every row

The tables written by the app have more columns (``ndefor``, ``rate_obs``, ``rate_abs``, ``time_interval`` and ``defor_dens``), which the allocation does not read.

With **Automatic — resolved from the prediction**, the app looks for the table in this order and takes the first one it finds:

1.  for an imported risk map, the table of the most recent run of the `Evaluation <risk-evaluation_>`_ step that included it;
2.  the table saved with the prediction, for a benchmark or a moving-window prediction;
3.  the table next to the raster of a moving-window prediction;
4.  for the other models, the table computed by an earlier allocation run on the same prediction; and
5.  otherwise the table is computed when the run starts.

The line under the field shows the result as soon as a risk map is selected:

.. list-table::
    :header-rows: 1
    :widths: 40 60

    *   -   Under the field
        -   Meaning
    *   -   **table from the model run** and a file name
        -   The table saved with a benchmark or a moving-window prediction. For a benchmark prediction a warning adds: "This table's rates are the deforestation observed in the prediction's own period (the app applies the JNR benchmark without a model-period rate table). Override it if you have a calibration/historical table."
    *   -   **table beside the raster** and a file name
        -   The table found next to a moving-window raster.
    *   -   **table from the evaluation run** and a file name
        -   The table of an imported risk map. A line below names the evaluation it comes from: "Rates from the evaluation against (truth) (date)."
    *   -   **table chosen by you** and a file name
        -   The file selected with **Custom table file…**.
    *   -   A file name alone
        -   A table computed by an earlier run, used again.
    *   -   "No saved table. Computed on run from the forest layer below and the period's deforestation map."
        -   The run computes the table. The **Forest at period start (rate table)** field appears.
    *   -   A warning alone
        -   No table can be found or computed. The warning gives the reason (see `Common messages <risk-allocation-messages_>`_).

A computed table is built from three rasters: the risk map, the target of the prediction's dataset (the deforestation of the period) and the forest layer at the start of the period. The length of the period is read from the name of the target, which must hold two years of four digits (for example ``loss_forest_tmf_2001_2010``). The table is saved next to the prediction raster as ``defrate_cat_<model>_<dataset>.csv``, and later runs on the same prediction use it again.

Use **Custom table file…** to allocate with a table from another run or another tool, for example a table of the calibration period for a benchmark map. The table must belong to the risk map: same classes and same pixel size.

.. _risk-allocation-compute:

How the figures are computed
""""""""""""""""""""""""""""

The run goes through these steps:

1.  The borders are reprojected onto the risk map and the risk map is cut to them. A pixel that the borders touch is kept.
2.  The pixels of the project area are counted per risk class. Pixels with the value 0 (no data) are left out. With a **Forest mask**, the pixels where the mask is not 1 are left out too.
3.  The rates of the table are scaled so that, over all the forest pixels of the table, they add up to the expected jurisdictional deforestation. This gives each class a *deforestation density*: the hectares one pixel of that class is expected to lose per year.
4.  The annual figure is the sum, over the classes, of the number of project pixels times the density of the class. The entire-period figure is the annual figure times the forecast period.

With D the expected jurisdictional deforestation (ha), Y the forecast period (years), A the pixel area of the table (ha) and i a risk class:

::

    rho           = D / (A * sum_i(nfor_i * rate_mod_i))
    rate_abs_i    = rate_mod_i * rho
    defor_dens_i  = rate_abs_i * A / Y            (ha per pixel per year)

    annual  (ha/yr) = sum_i(count_i * defor_dens_i)
    entire  (ha)    = annual * Y

where ``count_i`` is the number of project pixels of class i. A class of the project area that is not in the table gets a density of zero, and the run reports it as a warning.

When the app computes the table, the columns come from the counts per class over the period of T years:

::

    nfor_i      = pixels of class i that are forest at the start of the period
    ndefor_i    = pixels of class i deforested during the period
    rate_obs_i  = 1 - (1 - ndefor_i / nfor_i) ^ (1 / T)
    rate_mod_i  = ((i - 2) * 999999 / 65533 + 1) * 0.000001    (0 for class 1)

A pixel counts as forest at the start when it is 1 in the forest layer or 1 in the deforestation layer. ``rate_mod`` rises in a straight line from 0.000001 for class 2 to 1 for class 65535. In the table of a benchmark prediction, ``rate_mod`` is the share of the forest pixels of the class deforested in the period, ``ndefor / nfor``.

The density map holds, for every pixel, the density of its class in ha per pixel per year. Pixels left out of the count have no data (-9999).

.. _risk-allocation-details:

The Details dialog
""""""""""""""""""

.. shot: tools-allocation-details | The details dialog of the run allocation_1 of the demo project: the Inputs section (Risk map rf_v1__validation__forest_tmf_2010, Deforestation-rate table "computed from the dataset (forest at period start: forest_tmf_2010)", Project borders "District — …", Forest mask forest_tmf_2020, Expected jurisdictional deforestation (ha) 4000, Forecast period (years) 10) and the Results section (Annual 16.8 ha/yr, Entire period 168.5 ha, Output table, Created). Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/tools-allocation-details.png
    :alt: The details dialog of an allocation run with its inputs and results

Select **Details** on a saved run to read what it used and what it found. Nothing can be changed there. **Close** closes the dialog.

.. list-table::
    :header-rows: 1
    :widths: 32 68

    *   -   Field
        -   Content
    *   -   **Inputs**
        -
    *   -   **Risk map**
        -   The name of the prediction, followed by "(prediction)". It stays even if the prediction is deleted later.
    *   -   **Deforestation-rate table**
        -   Where the table came from: **table from the model run**, **table beside the raster**, **table from the evaluation run**, **table chosen by you** (with the file name) or **computed from the dataset** (with the forest layer used, when this run computed the table).
    *   -   **Project borders**
        -   The method (**Country**, **Region**, **District**, **Vector file** or **Earth Engine asset**) and what was selected: the code of the administrative unit, the file name or the asset.
    *   -   **Forest mask**
        -   The file name of the mask, or "The risk map is already forest-masked" when the run had none.
    *   -   **Expected jurisdictional deforestation (ha)**
        -   As entered.
    *   -   **Forecast period (years)**
        -   As entered.
    *   -   **Results**
        -
    *   -   **Annual**
        -   The deforestation allocated to the project area per year, in ha/yr.
    *   -   **Entire period**
        -   The annual figure times the forecast period, in ha.
    *   -   **Output table**
        -   The path of the result table of the run.
    *   -   **Created**
        -   The date of the run.

The warnings of the run, if any, are listed in red at the bottom.

Output files
""""""""""""

Each run has its own folder in the project folder, ``allocation/<run name>_<run id>/``. The run id is added by the app, so two runs with the same name never share a folder. Characters of the name other than letters, digits, hyphens and underscores are replaced by underscores.

.. list-table::
    :header-rows: 1
    :widths: 38 62

    *   -   File
        -   Content
    *   -   ``defor_project.csv``
        -   The result: two rows, annual and entire period.
    *   -   ``defrate_cat_forecast.csv``
        -   The rate table of the run, with ``rate_abs`` and ``defor_dens`` computed for the forecast.
    *   -   ``project_borders.gpkg``
        -   The project borders as the run used them, whatever the method.
    *   -   ``project_borders_repro.gpkg``
        -   The same borders in the CRS of the risk map.
    *   -   ``project_riskmap.tif``
        -   The risk map cut to the project borders.
    *   -   ``project_mask.tif``
        -   The forest mask on the grid of the cut risk map. Written only with a **Forest mask**.
    *   -   ``deforestation_density_map.tif``
        -   The density map, in ha per pixel per year. Written only when a **Deforestation-density map** was asked for.

``defor_project.csv`` has three columns:

::

    period,length (yr),deforestation (ha)
    annual,1,312.4
    entire,4,1249.6

Because the run keeps its own copy of the borders, its results stay readable when the file or the asset they came from changes.

.. _risk-allocation-delete:

Delete a run
""""""""""""

To delete a saved run:

1.  Select **Delete** on its row.
2.  In the **Delete allocation run** dialog, confirm.

The run leaves the project and its folder is deleted, with the result table and the density map. If the density map is on the map, it is removed. This cannot be undone.

The rate table computed next to a prediction raster is not deleted with the run: the next run on that prediction uses it again.

.. _risk-allocation-messages:

Common messages
"""""""""""""""

In the form
###########

"Give the allocation run a name."
    Enter a **Run name**.

"An allocation named (name) is currently running — wait for it to finish or pick another name."
    A run with this name has not ended yet. Wait, or change the **Run name**.

"Choose a risk map from the project's predictions."
    Select a **Risk map**.

"Choose the rate-table file, or switch back to automatic resolution."
    **Custom table file…** is selected and no file is chosen. Select the file in **Use another table…**, or select **Automatic — resolved from the prediction**.

"The forecast period must be at least one year."
    The **Forecast period (years)** is empty, zero or negative. Enter a value above zero.

"Expected jurisdictional deforestation cannot be negative (hectares)."
    The **Expected jurisdictional deforestation (ha)** is empty or negative. Enter zero or more.

"Choose the project borders." / "Choose the project borders vector file." / "Choose the administrative area for the project borders." / "Choose the Earth Engine asset for the project borders."
    The **Project borders** are incomplete: finish the selection of the chosen method.

"Choose a value for the (column) filter on the borders asset."
    A column of the asset is selected with no value. Select the value, or use the whole asset.

"The selected (rate table, mask, forest-at-start or project borders) file does not exist: (path)"
    The file was moved or deleted. Select another one.

"Choose the forest layer at the start of the prediction's period: the rate table will be computed from it."
    Select the **Forest at period start (rate table)** layer.

"The rate table cannot be computed: the dataset's target (name) has no start and end year in its name (e.g. 'forest_loss_2015_2020'), so the period length is unknown. Select a rate table manually."
    The length of the period is read from the name of the target. Select **Custom table file…** and choose a table.

"No rate table for moving-window prediction (name): expected (file) beside the raster. Re-run inference or select a table manually." or "No rate table recorded for JNR prediction (name). Re-run inference or select a table manually."
    The table written with the prediction is missing. Run the prediction again in the `Inference <risk-inference_>`_ step, or select **Custom table file…**.

"Evaluate this imported map first (it has no dataset to compute a rate table from), or select a rate table manually."
    An imported risk map gets its table from the `Evaluation <risk-evaluation_>`_ step. Evaluate the map there, or select **Custom table file…**.

On a failed run
###############

"Rate table is missing required column(s): …"
    The table needs the columns ``cat``, ``nfor``, ``rate_mod`` and ``pixel_area``. The other messages that start with "Rate table" name the column to correct: ``cat`` holds whole numbers above zero with no duplicate; the other columns hold no negative or missing value; and ``pixel_area`` is the same on every row.

"Rate table denominator sum(nfor * rate_mod) is zero: the table carries no deforestation risk, so no deforestation can be allocated."
    Every class of the table has a rate of zero or no forest. Use another table.

"Risk-map pixel area (…) does not match the rate table's pixel_area (…): the table belongs to a different raster."
    The two areas differ by more than 1 %. Use the table made for this risk map.

"None of the project's risk classes appear in the rate table: the table does not belong to this risk map."
    Use the table made for this risk map.

"The risk map must use a projected, metre-based CRS: allocation converts pixel counts to hectares. Reproject it (e.g. to the local UTM zone) first."
    The risk map is in degrees. Use a prediction made on a grid in metres.

"Could not crop the risk map to the project borders: they do not intersect the risk map." or "No eligible risk-map pixels inside the project borders: the borders do not intersect the risk map (or the mask removes every pixel)."
    The project area is outside the risk map, or the **Forest mask** has no pixel equal to 1 inside it. Check the borders and the mask.

"The selected project borders contain no features." / "The selected project borders have no CRS, so they cannot be reprojected onto the risk map." / "The selected project borders have no usable geometry: every feature is null or empty." / "The selected project borders mix real geometry with (n) null or empty feature(s). Fix the source data before running."
    Correct the file or the asset, then select **Edit** on the failed row and run again.

"The project borders must be polygons; got (types). A points or lines layer cannot crop a risk map."
    Select a polygon layer.

"Could not fetch the boundary for administrative area (code)." or "The Earth Engine borders export produced no file."
    The boundary could not be downloaded. Select **Edit** on the failed row and run again.

On a saved run
##############

"(n) project pixel(s) (share) carry risk classes absent from the rate table (…); they were allocated zero deforestation."
    Some classes of the project area are not in the table, so the figures are lower than they should be. Check that the table belongs to the risk map. For a benchmark prediction, a class that had no forest in the period of the table has no row.

"Could not toggle the density map of (name): (error)"
    The density map could not be added to the map or removed from it. The message gives the cause.

.. _risk-background:

Method and background
---------------------

This chapter explains the ideas behind the steps of the app. Read it once: the step chapters refer to it.

What a deforestation risk map is
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A *deforestation risk map* gives every forest pixel of an area a value that ranks its chance of being deforested: the higher the value, the higher the risk. The map says *where* deforestation is most likely, not *how much* there will be. The amount comes from somewhere else: from the deforestation observed in a past period (see `Validation on a coarse grid <risk-background-validation_>`_) or from a figure given by the user (see `Allocation <risk-background-allocation_>`_).

Risk maps are used in Reducing Emissions from Deforestation and forest Degradation (REDD+) to share the deforestation expected in a jurisdiction among the areas inside it. The Verified Carbon Standard (VCS) of Verra describes this use in its Jurisdictional and Nested REDD+ (JNR) framework, in the *JNR Risk Mapping Tool* and in the tool *VT0007 Unplanned Deforestation Allocation (UDef-A)*.

A map is built by relating past deforestation to what may explain it: the distance to the forest edge, to roads, to rivers and to towns, the altitude, the slope, protected areas and so on. Every model of the app learns this relation over a past period and applies it to the forest of a later date. The same approach maps the risk of other events (see `Events other than deforestation <risk-background-events_>`_).

Periods and years
^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/periods.gif
    :alt: Three forests at 2001, 2010 and 2020. The losses of 2001–2010 train a model whose risk map at 2010 is checked against the losses of 2010–2020. The losses of both periods then train a model whose risk map at 2020 is used for the allocation

The method works with three years, t1, t2 and t3, and four periods:

.. list-table::
    :header-rows: 1
    :widths: 18 18 64

    *   -   Period
        -   Years
        -   Use
    *   -   Calibration
        -   t1 to t2
        -   A model is trained on the deforestation of this period.
    *   -   Validation
        -   t2 to t3
        -   The model trained on the calibration period predicts the risk at t2, and the map is compared with the deforestation observed in this period.
    *   -   Historical
        -   t1 to t3
        -   A model is trained again on the whole period, to use all the data.
    *   -   Forecast
        -   from t3
        -   The model of the historical period predicts the risk at t3. This map is the one used to allocate future deforestation.

The app has no field for t1, t2 and t3. The years are the ones chosen for the layers, and a period is a *dataset*:

1.  In the `Variables <risk-variables_>`_ step, add the forest cover for each of the three years (2001, 2010 and 2020 in the demo project). Add the variables that change with time for the years needed.
2.  In the `Derived layers <risk-derived_>`_ step, build one forest-loss layer per period from two forest years (for example ``loss_forest_tmf_2001_2010``), and the distances to the forest edge at the start of each period. The deforestation layers of the catalogue of variables give the same result in one step.
3.  In the `Dataset <risk-dataset_>`_ step, create one dataset per period: its target is the loss layer of the period, and its features are the layers at the start of the period. A dataset made to predict at a later date holds the same features at that date.
4.  In the `Train <risk-train_>`_ step, train a model on the dataset of the calibration period. In the `Inference <risk-inference_>`_ step, apply it to the dataset whose features are at t2. In the `Evaluation <risk-evaluation_>`_ step, compare the map with the loss of the validation period.
5.  Train again on the historical period, predict at t3, and use that map in `Deforestation allocation <risk-allocation_>`_.

.. note::

    The length of a period is read from the two years in the name of its loss layer. Keep both years in the name of a target.

The models
^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/models.gif
    :alt: Left, the benchmark splits the forest into stripes by distance to the edge, each twice as wide as the last, up to a threshold, and colours each stripe by its event rate. Right, a window slides over the forest and colours each pixel by the share of events around it; a larger window gives a smoother map

The app has five models, in two groups (see `The models <risk-models_>`_ for their options).

The first group follows the risk-mapping approach of the *JNR Risk Mapping Tool*, as implemented in the riskmapjnr Python package. These models use the layers of the dataset only, with no sample of points:

-   **Benchmark (JNR)** assumes that the risk falls with the distance to the forest edge. A distance threshold is the distance within which a chosen share of the deforestation of the period took place (99.5 % by default). The forest within the threshold is split into distance classes whose limits follow a geometric series, and each class is split again by subjurisdiction. Each of these classes gets the deforestation rate observed in it. This map is the reference the other models are compared with.
-   **Moving Window** gives each pixel the deforestation rate observed around it, in a square window of a chosen size. Each window size gives its own map (5, 11 and 21 pixels by default). Beyond the distance threshold the risk is set to the lowest class.

The second group is the statistical models, which follow the approach of the forestatrisk Python package: a sample of points is drawn in the `Sampling <risk-sampling_>`_ step, the model relates the target to the features at these points, and the fitted model predicts a probability of deforestation for every pixel:

-   **GLM (Logistic Regression)** is a logistic regression: each feature has one coefficient, which makes the model easy to read;
-   **Random Forest** is a set of decision trees, which handles effects that are not linear and interactions between features; and
-   **iCAR (Bayesian Spatial)** is a logistic regression with one more term, a spatial effect estimated on square cells, which accounts for what the features do not explain in each part of the area. It is fitted with forestatrisk and is the slowest of the three.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/statistical.gif
    :alt: Sample points read their distance to the forest edge and fall onto a plot as event or no event; a curve fitted to them colours every forest pixel by its distance; Random Forest fits steps instead of a curve; iCAR adds a spatial effect per square cell, raising the risk where there are more events than distance explains

Risk classes
^^^^^^^^^^^^

Whatever the model, a risk map is a raster of whole numbers from 1 to 65535, where 0 means no data:

-   a statistical model predicts a probability, which is rescaled to classes 1 to 65535;
-   a moving-window map holds the local rate rescaled to classes 2 to 65535, and class 1 for the pixels with no risk;
-   a benchmark map holds one class per distance class and subjurisdiction; and
-   an imported risk map is brought onto the same scale when it is imported.

A class says nothing by itself. It gets a meaning from the *deforestation-rate table* of the map, which gives for each class the number of forest pixels and a deforestation rate (see `The deforestation-rate table <risk-allocation-table_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/classes.gif
    :alt: For each class of a risk map, the forest pixels and the deforested pixels of the period are counted into one row of the rate table, and their ratio gives the class its deforestation rate; the rates then colour the map, from low to high

.. _risk-background-validation:

Validation on a coarse grid
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/validation.gif
    :alt: A coarse grid over the risk map gives each cell a predicted and an observed amount, and each cell becomes a point on a predicted-versus-observed plot around the 1:1 line

A risk map cannot be checked pixel by pixel: a pixel is deforested or not, while the map gives a risk. The `Evaluation <risk-evaluation_>`_ step compares areas instead:

1.  The area is cut into square cells of a chosen size in pixels (300 by default). Several sizes can be asked for at once.
2.  The rate table of the map is computed over the validation period, so that the map predicts the same total deforestation as the one observed. Each class then has a density, in ha per pixel.
3.  In each cell, the predicted deforestation is the sum of the densities of its pixels, and the observed deforestation is the area of its deforested pixels. Cells with no forest at the start of the period are left out.
4.  The two series are compared with four indices.

.. list-table::
    :header-rows: 1
    :widths: 18 82

    *   -   Index
        -   Meaning
    *   -   R²
        -   The square of the correlation between predicted and observed deforestation. Closer to 1 is better.
    *   -   MedAE
        -   The median absolute error, in ha. Lower is better.
    *   -   RMSE
        -   The root mean squared error, in ha. Lower is better.
    *   -   wRMSE
        -   The RMSE with each cell weighted by its forest area, in ha. Lower is better.

Because the totals are made equal first, these indices measure how well the map places the deforestation, not how much it predicts. Compare the maps on the same truth and the same cell size.

.. _risk-background-allocation:

Allocation
^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/allocation.gif
    :alt: A total quantity is shared out over the risk classes in proportion to rate times pixel count and spread over the map; the share inside a project polygon is then counted

Allocation is the same computation turned to the future. The rates of the table are scaled so that they add up to the deforestation expected in the jurisdiction over the forecast period, which the user gives. Each class then has a density in ha per pixel per year, and the deforestation of any area inside the jurisdiction is the sum of the densities of its pixels (see `How the figures are computed <risk-allocation-compute_>`_). This is the quantity adjustment described in *VT0007 Unplanned Deforestation Allocation (UDef-A)*, used with the module VMD0055.

.. _risk-background-events:

Events other than deforestation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The app maps the risk of any event given as a binary layer: 1 where the event happened during a period, 0 where it could have happened and did not. Deforestation is the event the method was designed for and the one of the examples, but the same workflow maps the risk of forest degradation, selective logging or fire.

The `catalogue of variables <risk-variables-catalogue_>`_ offers these targets besides the deforestation layers:

.. list-table::
    :header-rows: 1
    :widths: 18 44 38

    *   -   Event
        -   Target layer
        -   Period in the name
    *   -   Forest degradation
        -   **Forest degradation (JRC TMF)**
        -   Yes: a **Start year** and an **End year**.
    *   -   Selective logging
        -   **Selective logging (MapBiomas Brazil)**, for an AOI inside Brazil
        -   Yes with **Over a period**; no with **By year**.
    *   -   Fire
        -   **Burned area (MODIS / VIIRS)**, **Burned area (MapBiomas)**, or **Active fires (MODIS / VIIRS / FIRMS)** with the measure **Any detection (0/1)**
        -   No: the layer covers one year or one month.

A layer of your own works as well, added as a categorical raster with 1 for the event (see `Add your own variable <risk-variables-custom_>`_). **Loss — change detection** and **Gain — change detection** also make a target from any two presence masks of the same thing, for example a MapBiomas land-cover mask at two years (see `Derived layers <risk-derived_>`_). **Fire history (MODIS)** and **Fire history (MapBiomas)** are continuous layers that look back before the period: they are features, not targets.

What applies to such a target:

-   **GLM (Logistic Regression)**, **Random Forest** and **iCAR (Bayesian Spatial)** learn any binary target from any features.
-   **Benchmark (JNR)** and **Moving Window** are forest-change models. They need a forest layer at the start of the period, its distance to the forest edge, and a target whose name holds a start and an end year. The app accepts an interval target such as **Forest degradation (JRC TMF)**, with the TMF forest of the start year as forest layer. It refuses a target of one year, such as a burned area (see `Common messages <risk-train-messages_>`_).
-   `Evaluation <risk-evaluation_>`_ scores a map of any event. In **Forest at period start**, choose a 0/1 layer of the area where the event could happen; for **Forest degradation (JRC TMF)**, the app proposes the undisturbed TMF forest of the start year when the project has it. **Interval (years)** is read from the name of the truth only when it holds two years: type it otherwise. The field names, charts and legends speak of deforestation and forest whatever the event, and a risk map is shown with the legend **Deforestation risk**.
-   **Deforestation allocation** does not apply: it shares an expected area of deforestation among the forest pixels of each risk class.

To map the risk of another event:

1.  In `Variables <risk-variables_>`_, add the target of each period (for example **Burned area (MODIS / VIIRS)** for two years), the features as they were at the start of each period, and a 0/1 layer of the area where the event can happen (for example a forest cover or a land-cover mask).
2.  In `Harmonization <risk-harmonization_>`_, put every layer on one grid.
3.  In `Dataset <risk-dataset_>`_, create one dataset per period, with the event of the period as target.
4.  In `Sampling <risk-sampling_>`_, draw a stratified sample on the target of the first period, masked to the area at risk.
5.  In `Train <risk-train_>`_, train **GLM (Logistic Regression)**, **Random Forest** or **iCAR (Bayesian Spatial)** on the first dataset.
6.  In `Inference <risk-inference_>`_, apply the model to the dataset of the later period, with the area at risk as **Mask layer**, and score the map in `Evaluation <risk-evaluation_>`_ against the event of that period.

Coming from the deforisk QGIS plugin
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Spatial Risk is the successor of the deforisk QGIS plugin. The steps are the same, in other places:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   In the plugin
        -   In Spatial Risk
    *   -   Get variables
        -   `Area of interest <risk-aoi_>`_, `Variables <risk-variables_>`_, `Harmonization <risk-harmonization_>`_ and `Derived layers <risk-derived_>`_
    *   -   Choice of the years
        -   The years of the forest layers in `Variables <risk-variables_>`_, then one `dataset <risk-dataset_>`_ per period
    *   -   Benchmark
        -   `Train <risk-train_>`_ with **Benchmark (JNR)**, then `Inference <risk-inference_>`_
    *   -   FAR models: sample the observations
        -   `Sampling <risk-sampling_>`_
    *   -   FAR models: fit the model
        -   `Train <risk-train_>`_ with **GLM (Logistic Regression)**, **Random Forest** or **iCAR (Bayesian Spatial)**
    *   -   FAR models: predict
        -   `Inference <risk-inference_>`_
    *   -   MW models
        -   `Train <risk-train_>`_ with **Moving Window**, then `Inference <risk-inference_>`_
    *   -   Validation
        -   `Evaluation <risk-evaluation_>`_
    *   -   Allocation (a box of the Validation tab)
        -   `Tools <risk-tools_>`_, **Deforestation allocation**

What differs:

-   The data come from GEE through SEPAL, and the app runs in your SEPAL session.
-   The variables come from a catalogue of predefined layers, each with its own options, and from your own data: a local raster, a local vector file or a GEE image asset. Besides forest cover, altitude, slope, protected areas, rivers, roads, towns and subjurisdictions, the catalogue has climate, fire, surface-water and land-cover layers.
-   The target can be another event than deforestation, such as forest degradation or fire (see `Events other than deforestation <risk-background-events_>`_).
-   The three years are not set once for the project. A project can hold several datasets, sample designs, models, predictions and evaluations, so periods and models can be compared side by side.
-   The logistic regression and the random forest are fitted with the scikit-learn library. The iCAR model is fitted with forestatrisk.
-   A risk map made outside the app can be imported in the `Inference <risk-inference_>`_ step, then evaluated and used for allocation like the others.
-   An evaluation compares several maps with one truth chosen by the user, so that maps of different datasets are compared on equal terms.
-   Some defaults differ. The moving-window sizes are 5, 11 and 21 pixels, the cell of the validation grid is 300 pixels and the iCAR cell is 10 km. Check each default against your own protocol.
-   The rate table of a benchmark prediction holds the rates observed in the period of the prediction's own dataset. To allocate with the rates of another period, give that table with **Custom table file…**.
-   In the allocation, the project borders can be an administrative boundary or a GEE asset as well as a vector file, and the density map can be limited to the project area.

.. _risk-use-case:

Use case
--------

This use case follows an analyst of a jurisdictional REDD+ (reducing emissions from deforestation and forest degradation) programme from an empty app to a validated deforestation risk map and a project allocation. The jurisdiction is Martinique, an island of the Lesser Antilles. The forest data is JRC Tropical Moist Forest (TMF), read at three dates: 2001, 2010 and 2020. The example follows the "Get started" tutorial of the deforisk QGIS plugin, so that plugin users can compare the results of the two tools.

The analyst:

-   calibrates five models on the deforestation of 2001 to 2010: the benchmark, a moving-window model and the three statistical models;
-   validates their risk maps against the deforestation of 2010 to 2020; and
-   allocates an expected jurisdictional deforestation to a project area with the map that scored best.

.. note::

    A forest layer of a given year is the forest on 1 January of that year. The period 2001 to 2010 therefore holds the losses of the calendar years 2001 to 2009, and the period 2010 to 2020 those of 2010 to 2019. The plugin's tutorial starts in 2000, but the TMF forest layer of the app starts in 2001: the calibration period is one year shorter.

.. note::

    The values the analyst types (names, thresholds, hectares, years) are examples. They show how the app is used; they are not an official assessment of Martinique.

    The figures quoted in this use case (sizes, times, scores and hectares) come from a run of the app on 27 November 2026. They will differ slightly when the data sources are updated.

Set up the project
^^^^^^^^^^^^^^^^^^

1.  **Project**: select **New project**, enter ``martinique`` in **Project name** and select **Create** (see `Project <risk-project_>`_).
2.  **Area of Interest**: in the `Area of interest <risk-aoi_>`_ step, choose the **Country/Province** method, then Martinique, and confirm the selection. Every later step is clipped to this boundary. The island is small, about 1100 km², so downloads and model runs are short.

Until an area is selected, the next step is locked with "Select an area of interest first".

Add the variables
^^^^^^^^^^^^^^^^^

In the `Variables <risk-variables_>`_ step, the analyst adds ten predefined layers. For each one:

1.  Select **New variable**.
2.  Leave **Source** on **Predefined** and choose the layer in **Variable**.
3.  Set the parameters of the table below and select **Add**.

.. list-table::
    :header-rows: 1

    *   -   Variable
        -   Parameters
        -   Name in the project
        -   Used for
    *   -   **Forest cover (JRC TMF)**
        -   **Year** 2001, **Forest definition** **Undisturbed forest only** (the default)
        -   ``forest_tmf`` (2001)
        -   Forest at the start of the calibration period
    *   -   **Forest cover (JRC TMF)**
        -   **Year** 2010, same definition
        -   ``forest_tmf`` (2010)
        -   Forest at the end of calibration and at the start of validation
    *   -   **Forest cover (JRC TMF)**
        -   **Year** 2020, same definition
        -   ``forest_tmf`` (2020)
        -   Forest at the end of the validation period
    *   -   **Subjurisdiction (FAO GAUL)**
        -   Defaults (districts)
        -   ``subj``
        -   Stratification of the benchmark
    *   -   **Altitude (DEM)**
        -   Defaults
        -   ``altitude``
        -   Predictor of the statistical models
    *   -   **Slope (DEM)**
        -   Defaults
        -   ``slope``
        -   Predictor
    *   -   **Roads (OSM / GRIP4)**
        -   Defaults
        -   ``roads``
        -   Source of the distance to roads
    *   -   **Rivers (OSM)**
        -   Defaults
        -   ``rivers``
        -   Source of the distance to rivers
    *   -   **Towns / urban areas (JRC GHSL)**
        -   **Year** 2010, the date between the two periods; other parameters by default
        -   ``towns`` (2010)
        -   Source of the distance to towns
    *   -   **Protected areas (WDPA)**
        -   Defaults
        -   ``protected_area``
        -   Predictor

The three forest layers must share the same forest definition: a definition other than the default is part of the variable name, and the models look layers up by name.

With **Undisturbed forest only**, forest that becomes degraded is no longer forest, so the loss layers built below count degradation as well as clearing. To count clearing only, choose **Undisturbed + degraded forest** for the three years: the layers are then named ``forest_tmf_degraded``.

The layers are Earth Engine layers, so each row starts as a layer to download. The analyst selects **Download 10 pending** and waits until every row has its file.

In this example, the ten downloads take about one minute.

.. shot: use-case-variables | The Variables step of the martinique project after the downloads: the source-variables list with the ten rows (forest_tmf for 2001, 2010 and 2020, subj, altitude, slope, roads, rivers, towns, protected_area), all downloaded, and forest_tmf (2010) shown on the map over Martinique with its legend. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/use-case-variables.png
    :alt: The ten source variables of the project, downloaded, with the 2010 forest cover on the map

.. tip::

    **Deforestation (JRC TMF)**, in the same list, downloads the deforestation of a period in one layer. Unlike the loss layer that this use case builds from two forest layers in the Derived layers step, it does not count degradation alone as loss. The forest layers are needed in both cases.

Harmonize on one grid
^^^^^^^^^^^^^^^^^^^^^

The `Harmonization <risk-harmonization_>`_ step is locked with "Add at least one variable first" until a variable exists. It brings every layer onto one grid:

1.  Select the **REFERENCE** strip, which reads "Not set — choose a raster and CRS". The **Reference & projection** dialog opens.
2.  In **Reference raster**, choose ``forest_tmf_2001``: the forest layer is the one whose spatial detail matters most.
3.  In **EPSG**, enter ``EPSG:5490`` (RGAF09 / UTM zone 20N), the projection of the plugin's tutorial. The ⌖ icon would suggest ``EPSG:32620``, the WGS 84 UTM zone of Martinique, which also works.
4.  Keep the value the app fills in **Resolution (m)**, the pixel size of the TMF layer (30 m).
5.  Select **Set reference**.
6.  Select **Harmonize 10 pending** and wait until every row reads "ready".

In this example, the grid is 1797 by 1524 pixels (about 54 by 46 km), and the harmonization of the ten layers takes less than a minute.

.. shot: use-case-reference | The Reference & projection dialog of the Harmonization step, filled: Reference raster forest_tmf_2001, EPSG EPSG:5490, Resolution (m) 30, the Set reference button. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/use-case-reference.png
    :alt: The reference raster, the projection and the resolution of the analysis grid

Derive the model inputs
^^^^^^^^^^^^^^^^^^^^^^^

The models need three kinds of layers that no source provides directly: the deforestation of each period, the distance to the forest edge and the distances to roads, rivers and towns. The `Derived layers <risk-derived_>`_ step builds them from the harmonized layers. It is locked with "Harmonize variables first" until then.

For each row of the table, the analyst selects **New derived layer**, chooses the **Operation** and its inputs, checks the name the dialog announces and selects **Add**.

.. list-table::
    :header-rows: 1

    *   -   Operation
        -   Inputs
        -   Layer created
    *   -   **Loss — change detection**
        -   **Start layer** ``forest_tmf_2001``, **End layer** ``forest_tmf_2010``
        -   ``loss_forest_tmf_2001_2010``
    *   -   **Loss — change detection**
        -   **Start layer** ``forest_tmf_2010``, **End layer** ``forest_tmf_2020``
        -   ``loss_forest_tmf_2010_2020``
    *   -   **Edge — distance to mask edge**
        -   **Harmonized variable** ``forest_tmf_2001``
        -   ``forest_tmf_edge`` (2001)
    *   -   **Edge — distance to mask edge**
        -   **Harmonized variable** ``forest_tmf_2010``
        -   ``forest_tmf_edge`` (2010)
    *   -   **Distance — distance to mask**
        -   **Harmonized variable** ``roads``
        -   ``roads_dist``
    *   -   **Distance — distance to mask**
        -   **Harmonized variable** ``rivers``
        -   ``rivers_dist``
    *   -   **Distance — distance to mask**
        -   **Harmonized variable** ``towns_2010``
        -   ``towns_dist`` (2010)

Each layer is listed as soon as it is submitted, with the status "running", then "ready". Several can run at the same time.

In a loss layer, 1 is forest at the start that is gone at the end, 0 is forest that remained, and pixels that were not forest at the start hold no data. The two years in its name are how the benchmark and the moving-window model, and later the evaluation, know the length of the period.

.. shot: use-case-derived | The Derived layers step with its seven rows ready (the two loss layers, forest_tmf_edge for 2001 and 2010, roads_dist, rivers_dist, towns_dist) and loss_forest_tmf_2001_2010 shown on the map, zoomed on a deforestation front so that stable forest and Forest loss are both visible, with the legend. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/use-case-derived.png
    :alt: The seven derived layers and the 2001 to 2010 forest loss on the map

Build the two datasets
^^^^^^^^^^^^^^^^^^^^^^

A dataset names one target and the features that explain it. In the `Dataset <risk-dataset_>`_ step, the analyst makes one per period.

Calibration
"""""""""""

1.  Select **New dataset**.
2.  In **Target variable**, choose ``loss_forest_tmf_2001_2010``.
3.  In **Feature variables**, choose ``forest_tmf (2001)``, ``forest_tmf_edge (2001)``, ``subj``, ``altitude``, ``slope``, ``roads_dist``, ``rivers_dist``, ``towns_dist`` and ``protected_area``.
4.  Enter ``calibration`` in **Dataset name** and select **Add**.

A layer that exists for several years is listed once per year. Choosing one year of a layer greys out its other years: a dataset holds one year per variable. ``towns_dist`` exists for one year only, so it is listed by its name alone.

The forest layer, the forest-edge distance and the subjurisdictions must be features: the benchmark and the moving-window model choose their inputs among the layers of the dataset. The raw ``roads``, ``rivers`` and ``towns`` masks are left out, because their distance layers carry the information.

.. shot: use-case-dataset | The New dataset dialog filled for the calibration dataset: Target variable loss_forest_tmf_2001_2010, Feature variables with the nine chips (forest_tmf (2001), forest_tmf_edge (2001), subj, altitude, slope, roads_dist, rivers_dist, towns_dist, protected_area), Dataset name calibration. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/use-case-dataset.png
    :alt: The calibration dataset: one target and nine features

Validation
""""""""""

1.  On the ``calibration`` row, select **Duplicate**. The dialog opens with the same choices.
2.  Change **Target variable** to ``loss_forest_tmf_2010_2020``.
3.  In **Feature variables**, remove ``forest_tmf (2001)`` and ``forest_tmf_edge (2001)``, and choose the same two layers for 2010.
4.  Enter ``validation`` in **Dataset name** and select **Add**.

The two datasets now hold features with the same names, taken at the start of their own period. This is what lets a model trained on one be applied to the other.

Draw the training sample
^^^^^^^^^^^^^^^^^^^^^^^^

The statistical models learn from points, not from every pixel. In the `Sampling <risk-sampling_>`_ step, the analyst draws them inside the 2001 forest, with as many deforested points as stable ones:

1.  Select **New sampling design**.
2.  In **Sampling design**, choose "stratified".
3.  In **Strata raster**, choose ``loss_forest_tmf_2001_2010``: its two values, 0 and 1, are the two classes.
4.  In **Mask variable (optional)**, choose ``forest_tmf (2001)``.
5.  In **Allocation**, choose "deforisk", which draws the requested number of points from each class.
6.  Keep 10000 in **Number of samples**, and 1234 in **Random seed** (in **Advanced**), the values of the plugin's tutorial: the sample holds 10000 points per class.
7.  Enter ``sample_2001_2010`` in **Sample name** and select **Add**.

The benchmark and the moving-window model read whole layers and need no sample.

Train five models
^^^^^^^^^^^^^^^^^

The `Train <risk-train_>`_ step is locked with "Create a dataset first" until a dataset exists. Martinique is small, so the analyst trains the five families on the ``calibration`` dataset. `The models <risk-models_>`_ explains each family.

The benchmark
"""""""""""""

1.  Select **New model** and choose **Benchmark (JNR)** in **Model**.
2.  In **Dataset**, choose ``calibration``.
3.  Under **Variables**, choose:

    -   **Forest-loss variable**: ``loss_forest_tmf_2001_2010``;
    -   **Forest-edge variable**: ``forest_tmf_edge``;
    -   **Forest variable**: ``forest_tmf``; and
    -   **Subjurisdiction variable**: ``subj``.

4.  Keep ``v1`` in **Model name** and select **Add**. The model is saved as ``jnr_v1``.

.. shot: use-case-train-jnr | The New model dialog filled for the benchmark: Model Benchmark (JNR), Dataset calibration, the Variables section with Forest-loss variable loss_forest_tmf_2001_2010, Forest-edge variable forest_tmf_edge, Forest variable forest_tmf, Subjurisdiction variable subj, Model name v1 with its "Saved as" line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/use-case-train-jnr.png
    :alt: The benchmark model form with its four layers chosen

The moving window
"""""""""""""""""

The analyst repeats the procedure with **Moving Window** and the same three layers (this model has no subjurisdiction). Under **Advanced parameters**, **Window sizes (px, comma-separated)** is changed from its default to ``11, 21``: the model, ``mw_v1``, will produce one risk map per window.

The statistical models
""""""""""""""""""""""

The app offers three statistical models, and the analyst trains all of them with their default parameters. The procedure is the same for each:

1.  Select **New model** and choose **GLM (Logistic Regression)**, **Random Forest** or **iCAR (Bayesian Spatial)**.
2.  In **Dataset**, choose ``calibration``; in **Sample**, choose ``sample_2001_2010``.
3.  Open **Advanced parameters**. **Model formula** is filled with the target and every feature of the dataset. Delete the term ``C(forest_tmf)`` and the ``+`` before it: the sample was drawn inside the forest, so this layer has the same value at every point and explains nothing.
4.  Keep ``v1`` in **Model name** and select **Add**. The models are saved as ``glm_v1``, ``rf_v1`` and ``icar_v1``.

**iCAR (Bayesian Spatial)** is fitted by sampling, with 4000 burn-in and 4000 kept iterations by default, and is the slowest of the five. Each category of a categorical feature such as ``subj`` adds to its training time; the dialog warns when it expects the training to be slow.

Each model appears in the list with the status "running", then "ready". **Details** on a row opens what the model learned, in its **Statistics** tab: for the benchmark, the distance to the forest edge within which most of the deforestation happened; for the GLM, the coefficient of each predictor; for the random forest, the importance of each feature. These figures describe the fit on the calibration data, not the accuracy of the map.

In this example, the benchmark, the moving-window model, the GLM and the random forest are each trained in a few seconds. The iCAR model keeps its default iterations; the dialog warns that it could take about 12 min, mostly because of the 34 categories of ``subj``, and the training takes about 14 minutes.

In the **Statistics** tab, the benchmark's **Distance threshold (m)** is 330: 99.54 % of the deforestation of 2001 to 2010 lies within 330 m of the forest edge (the plugin's tutorial finds 240 m). The strongest coefficient of the GLM is that of ``forest_tmf_edge``, about −4.8, followed by ``altitude`` (about −0.6) and ``slope`` (about −0.4). All three are negative: the risk falls with the distance to the forest edge, with altitude and with slope. The random forest also ranks ``forest_tmf_edge`` first in its **Variable importance**.

Predict the risk maps
^^^^^^^^^^^^^^^^^^^^^

The `Inference <risk-inference_>`_ step applies a trained model to a dataset. It is locked with "Train a model first" until then. The analyst makes eight runs with **New prediction**, one per model and dataset of the table:

.. list-table::
    :header-rows: 1

    *   -   **Trained model**
        -   **Dataset**
        -   Other fields
        -   Maps created
    *   -   ``jnr_v1``
        -   ``calibration``
        -   None
        -   ``jnr_v1__calibration``
    *   -   ``mw_v1``
        -   ``calibration``
        -   **Window sizes**: the two windows, both selected
        -   ``mw_v1__calibration_w11`` and ``_w21``
    *   -   ``glm_v1``, ``rf_v1`` and ``icar_v1``
        -   ``calibration``
        -   **Mask layer**: ``forest_tmf (2001)``
        -   ``glm_v1__calibration__forest_tmf_2001``, and the same for ``rf_v1`` and ``icar_v1``
    *   -   ``glm_v1``, ``rf_v1`` and ``icar_v1``
        -   ``validation``
        -   **Mask layer**: ``forest_tmf (2010)``
        -   ``glm_v1__validation__forest_tmf_2010``, and the same for ``rf_v1`` and ``icar_v1``

For each run, the analyst keeps the suggested **Prediction name** and selects **Add**. The statistical models ask for a mask because they can predict on every pixel: the forest at the start of the period keeps the map to the pixels that can still be deforested. **Mask layer** starts empty, because the app preselects only a Hansen forest layer.

.. note::

    A benchmark or moving-window model looks in the dataset for the layer chosen as its **Forest-loss variable**, by name. The ``validation`` dataset does not hold ``loss_forest_tmf_2001_2010``, so a run of ``jnr_v1`` or ``mw_v1`` on it fails. The statistical models need only their features, which have the same names in both datasets: they are the ones applied to both.

**Show on map** on a row draws the map with the legend **Deforestation risk**, from **Lower risk** to **Higher risk**. The nine maps have the same general pattern: the risk is highest at the forest edge, along the roads and around the areas already cleared, and falls towards the interior of the forest.

.. shot: use-case-risk-map | The Inference step with the eight prediction rows ready (mw_v1__calibration holds the two windows) and glm_v1__validation__forest_tmf_2010 shown on the map over the whole island, with the Deforestation risk legend (Lower risk to Higher risk). No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/use-case-risk-map.png
    :alt: The nine risk maps of the project and one of them on the map of Martinique

Validate and choose a model
^^^^^^^^^^^^^^^^^^^^^^^^^^^

The `Evaluation <risk-evaluation_>`_ step scores every map against the same observed deforestation. The analyst uses the validation period, which no model saw during training:

1.  Select **New evaluation**.
2.  In **Truth — observed deforestation**, choose ``loss_forest_tmf_2010_2020``. **Interval (years)** fills with 10, read from the two years of the name.
3.  In **Forest at period start**, choose ``forest_tmf (2010)``.
4.  Leave **Maps to evaluate (empty = all)** empty: the nine maps are scored.
5.  Enter ``50, 100`` in **Cell size(s) — coarse grid (pixels)**, the small cells that suit an island. On a 30 m grid, the cells are 1.5 km and 3 km wide.
6.  Select **Add**.

The run is listed with its truth and its number of maps. **Details** on its row opens the results in three tabs.

**Table** has one row per map and cell size, with four indices. MedAE, RMSE and wRMSE are errors, in hectares of deforestation per cell: the lower, the better. R² is the squared correlation between predicted and observed values across cells: the higher, the better. The analyst ranks the maps on wRMSE, which weights each cell by its forest area, and uses R² to confirm the order.

In this example, the grid has 588 cells of 50 pixels (225 ha) and 169 cells of 100 pixels (900 ha). The table below gives the indices of the nine maps at both cell sizes, in hectares except R², from the lowest wRMSE to the highest:

.. list-table::
    :header-rows: 1

    *   -   Map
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

The three ``validation`` maps have the lowest wRMSE at both cell sizes, and ``rf_v1__validation__forest_tmf_2010`` ranks first. The benchmark has the highest R² at both sizes. The two moving-window maps score lowest, the 21-pixel window ahead of the 11-pixel one. The plugin's tutorial finds iCAR best (R² 0.65 at 50 px); here the three statistical models are close to each other.

**Charts** draws one chart per index, with one bar per map, which makes the ranking visible at a glance.

.. shot: use-case-evaluation | The evaluation dialog of the run whose truth is loss_forest_tmf_2010_2020, on the Table tab: the nine maps with MedAE, R², RMSE and wRMSE at cell sizes 50 and 100. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/use-case-evaluation.png
    :alt: The accuracy indices of the nine risk maps against the 2010 to 2020 deforestation

**Pred. vs obs.** plots, for one map, the deforestation predicted in each cell against the deforestation observed there. With a good map, the points lie along the diagonal. Points far above it are cells where the map expected more deforestation than happened; points far below it are cells where a new front opened that the map did not foresee.

.. shot: use-case-pred-obs | The same evaluation dialog on the Pred. vs obs. tab, Cell size (pixels) 50, with the chart of the best-ranked map, rf_v1__validation__forest_tmf_2010: Observed deforestation (ha) on the horizontal axis, Predicted deforestation (ha) on the vertical axis, one point per grid cell. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/use-case-pred-obs.png
    :alt: Predicted against observed deforestation per grid cell for the best map

Reading the comparison, the analyst keeps three things in mind:

-   The benchmark is the reference. A model is worth its extra work only if it clearly beats ``jnr_v1__calibration``.
-   The two moving-window maps differ only by their window: the better one tells which neighbourhood size suits the island.
-   Each statistical model has two maps, which answer different questions. The ``calibration`` maps were drawn with the forest of 2001, like the benchmark and the moving-window maps, so they are the ones to compare with them. The ``validation`` maps use the forest of 2010 and show what the models give with up-to-date layers.

.. tip::

    A second evaluation with ``loss_forest_tmf_2001_2010``, ``forest_tmf (2001)`` and the maps of the ``calibration`` dataset shows how each model fits the period it was trained on. A model that does much better there than on the validation period has learned the past too closely.

In this example, the analyst keeps ``rf_v1__validation__forest_tmf_2010``, the map with the lowest wRMSE: 7.99 ha against 11.0 ha for the benchmark at 50 px, and 22.79 ha against 37.66 ha at 100 px. The benchmark keeps the higher R² (0.72 and 0.83, against 0.65 and 0.78). Part of the random forest's lead comes from its up-to-date layers: with the forest of 2001, the benchmark beats the three ``calibration`` maps of the statistical models on every index.

Allocate deforestation to a project
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The programme expects 4000 ha of deforestation on the island over the next ten years (the example figure of the plugin's tutorial). A project inside the island needs its share of it. The `Deforestation allocation <risk-allocation_>`_ tool, in **Tools**, spreads the jurisdictional figure over the risk map and sums what falls inside the project:

1.  Open **Tools**, then **Deforestation allocation**, and select **New allocation**.
2.  In **Risk map**, choose the map selected in the evaluation, here ``rf_v1__validation__forest_tmf_2010``.
3.  Leave **Deforestation-rate table** on **Automatic — resolved from the prediction**. For a benchmark or moving-window map, the table saved with the map is used. For a GLM, Random Forest or iCAR map, the table is computed when the run starts, and **Forest at period start (rate table)** appears, filled with the mask used for the prediction: keep it.
4.  In **Project borders**, choose **District**, then Martinique, its first-level unit La Trinite and the district Gros-Morne, which stands for the project area. A real project would use **Vector file** with its own boundary.
5.  In **Forest mask**, choose ``forest_tmf (2020)``, so that only the forest still standing at the latest date counts.
6.  Enter 4000 in **Expected jurisdictional deforestation (ha)** and 10 in **Forecast period (years)**.
7.  In **Deforestation-density map**, choose **Project borders only**.
8.  Keep the suggested **Run name** and select **Add**.

When the run is ready, its row shows the **Annual** figure, in ha/yr. **Details** adds the **Entire period** figure, in ha: the deforestation expected inside the project over the ten years. **Show density map** draws the density map, in hectares per pixel and per year, which shows where in the project the deforestation is expected.

In this example, ``allocation_1`` allocates 16.8 ha/yr to Gros-Morne, 168.5 ha over the ten years: about 4 % of the 4000 ha expected on the island (the plugin's tutorial allocates 10.7 ha/yr).

.. shot: use-case-allocation | The Deforestation allocation tool after the run: the allocation_1 row with its Annual figure, 16.8 ha/yr, and the density map of Gros-Morne shown on the map with its legend "Deforestation density (ha/pixel/year)". No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/en/img/use-case-allocation.png
    :alt: The allocation run and the deforestation-density map of the project area

.. important::

    The allocation spreads the figure the analyst entered: it does not forecast how much forest the island will lose. It is only as good as that figure and as the risk map, which is why the map is validated first.

Next steps
^^^^^^^^^^

From here, the analyst can:

-   add predictors (fire, climate) in `Variables <risk-variables_>`_, duplicate the datasets with the new features and train the statistical models again, to see whether the indices improve;
-   follow the historical and forecast periods of `Method and background <risk-background_>`_ to make the map that a real allocation would use;
-   evaluate with more cell sizes (for example 50, 100, 300) to check that the ranking holds at other scales; and
-   select **Save** before closing the app, and reopen the project later from `Project <risk-project_>`_ to go on.

.. _risk-references:

References
----------

Method and software:

-   Vieilledent G. 2021. forestatrisk: a Python package for modelling and forecasting deforestation in the tropics. Journal of Open Source Software 6(59): 2975. https://doi.org/10.21105/joss.02975
-   Vieilledent G. et al. 2023. Spatial scenario of tropical deforestation and carbon emissions for the 21st century. bioRxiv 485306. https://doi.org/10.1101/2022.03.22.485306
-   forestatrisk Python package: https://ecology.ghislainv.fr/forestatrisk
-   riskmapjnr Python package: https://ecology.ghislainv.fr/riskmapjnr
-   deforisk QGIS plugin: https://deforisk-qgis-plugin.org/ (source code: https://github.com/ghislainv/deforisk-qgis-plugin; https://doi.org/10.5281/zenodo.12593893)
-   Verra. 2021. JNR Risk Mapping Tool, v0.1 (draft).
-   Verra. 2024. VT0007 Unplanned Deforestation Allocation (UDef-A), v1.0.
-   Verra. VMD0055.

Data sources of the catalogue of variables:

-   Forest cover and deforestation: Hansen M.C. et al. 2013. High-resolution global maps of 21st-century forest cover change. Science 342(6160): 850-853. https://doi.org/10.1126/science.1244693. Hansen Global Forest Change: https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2025_v1_13
-   Forest cover, deforestation and degradation: Vancutsem C. et al. 2021. Long-term (1990-2019) monitoring of forest cover changes in the humid tropics. Science Advances 7(10): eabe1603. https://doi.org/10.1126/sciadv.abe1603. JRC Tropical Moist Forest: https://developers.google.com/earth-engine/datasets/catalog/projects_JRC_TMF_v1_2024_AnnualChanges
-   Altitude and slope: NASA SRTM 30 m, https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003; Copernicus GLO-30, https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30 (© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA); NASADEM, https://developers.google.com/earth-engine/datasets/catalog/NASA_NASADEM_HGT_001
-   Protected areas: UNEP-WCMC and IUCN, Protected Planet. World Database on Protected Areas (WDPA), https://developers.google.com/earth-engine/datasets/catalog/WCMC_WDPA_current_polygons; WD-OECM, https://developers.google.com/earth-engine/datasets/catalog/WCMC_WDOECM_current_polygons
-   Rivers: OSM Water Layer, https://gee-community-catalog.org/projects/osm_water/
-   Roads: OpenStreetMap, https://www.openstreetmap.org/; Meijer J.R. et al. 2018. Global patterns of current and future road infrastructure (GRIP4). Environmental Research Letters 13: 064006. https://doi.org/10.1088/1748-9326/aabd42 (PBL/GLOBIO, CC BY 4.0), https://gee-community-catalog.org/projects/grip/
-   Towns: JRC Global Human Settlement Layer (GHSL), built-up surface, https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_BUILT_S; settlement model (SMOD), https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_SMOD
-   Subjurisdictions: FAO Global Administrative Unit Layers (GAUL), https://developers.google.com/earth-engine/datasets/catalog/FAO_GAUL_2015_level2
-   Precipitation, temperature and dry spells: Copernicus Climate Change Service, ERA5-Land Monthly Aggregates, https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR, and Daily Aggregates, https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR; Climate Hazards Center UCSB, CHIRPS Daily, https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY
-   Burned area and fire history: NASA LP DAAC, MODIS MCD64A1, https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MCD64A1; VIIRS VNP64A1, https://developers.google.com/earth-engine/datasets/catalog/NASA_VIIRS_002_VNP64A1
-   Active fires: NASA LP DAAC, MODIS MOD14A1 and MYD14A1, https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD14A1; VIIRS VNP14A1, https://developers.google.com/earth-engine/datasets/catalog/NASA_VIIRS_002_VNP14A1; NASA FIRMS, https://developers.google.com/earth-engine/datasets/catalog/FIRMS
-   Surface water: Pekel J.-F. et al. 2016. Nature 540: 418-422. JRC Global Surface Water v1.4, https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater
-   Land cover, deforestation, fire, logging and water in South America: MapBiomas, CC-BY-SA 4.0, https://mapbiomas.org

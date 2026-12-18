Spatial Risk
============
*Mapea dónde es más probable que ocurra a continuación un evento como la deforestación, la degradación forestal o los incendios, a partir de los eventos pasados y de sus factores*

.. labels-ok: Apps; Map; Source Code; Documentation; Report Bug; Logger

**Spatial Risk** es una aplicación de SEPAL para mapear el riesgo de un evento en un área de interés (AOI). El evento es cualquier cambio dado como un mapa de dónde ocurrió: la mayoría de las veces la deforestación, pero también la degradación forestal, la tala selectiva o los incendios. La aplicación:

-   reúne las capas que explican el evento (cobertura forestal en varias fechas, área quemada, elevación, caminos, áreas protegidas y otras) desde Google Earth Engine (GEE) o desde tus propios archivos;
-   las alinea sobre una misma grilla y deriva de ellas capas de cambio forestal y de distancia;
-   extrae puntos de muestreo y entrena modelos estadísticos y de aprendizaje automático con los eventos pasados;
-   predice un mapa de riesgo para todo el AOI con cada modelo; y
-   puntúa los mapas de riesgo contra los eventos observados en un período posterior, para poder comparar los modelos.

Una herramienta aparte asigna a un área de proyecto una cantidad esperada de deforestación a partir de un mapa de riesgo. Los rásteres, los puntos de muestreo, los modelos, los mapas de riesgo y las tablas de evaluación se guardan como archivos en tu carpeta personal de SEPAL.

Este artículo está dirigido a quienes usan SEPAL: analistas de monitoreo forestal y de REDD+ (reducción de las emisiones debidas a la deforestación y la degradación forestal), y cualquier persona que mapee el riesgo de un evento sobre el territorio. Describe cada parte de la aplicación, en el orden de uso. La mayoría de los ejemplos tratan de la deforestación, el evento para el que se diseñó el método; `Eventos distintos de la deforestación <risk-background-events_>`_ explica qué cambia para los demás.

La aplicación es la sucesora del `complemento deforisk de QGIS <https://deforisk-qgis-plugin.org/>`_ y lleva el mismo enfoque a SEPAL, donde la preparación de los datos y los modelos se ejecutan en tu sesión de SEPAL.

.. _risk-workflow:

El flujo de trabajo de un vistazo
---------------------------------

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/workflow.gif
    :alt: Nueve pasos se desbloquean uno tras otro a medida que cada uno pasa su salida al siguiente; el muestreo alimenta el entrenamiento solo para los modelos estadísticos; la inferencia también desbloquea la herramienta de asignación; un arco vuelve al paso de variables

El panel **Flujo de trabajo** contiene nueve pasos, que se usan de arriba abajo. Un paso permanece bloqueado hasta que el paso anterior haya producido lo que necesita. Las demás partes de la aplicación se abren desde la barra lateral izquierda (consulta `La ventana de la aplicación <risk-window_>`_).

.. list-table::
    :header-rows: 1
    :widths: 22 46 32

    *   -   Parte
        -   Propósito
        -   Disponible cuando
    *   -   `Proyecto <risk-project_>`_
        -   Crear, guardar, abrir, renombrar o eliminar un proyecto, la carpeta que contiene todo tu trabajo.
        -   Siempre
    *   -   1. `Área de interés <risk-aoi_>`_
        -   Seleccionar el área que se va a analizar. Todos los pasos siguientes se recortan a ella.
        -   Siempre
    *   -   2. `Variables <risk-variables_>`_
        -   Añadir las capas de entrada de los modelos de riesgo.
        -   Hay un AOI seleccionado
    *   -   3. `Armonización <risk-harmonization_>`_
        -   Definir el ráster de referencia y la proyección, y luego alinear todas las variables sobre esa grilla.
        -   El proyecto tiene al menos una variable
    *   -   4. `Capas derivadas <risk-derived_>`_
        -   Construir capas nuevas a partir de las armonizadas: cambio entre dos años (por ejemplo, la pérdida de bosque) y capas de borde y de distancia.
        -   Al menos una variable está armonizada
    *   -   5. `Conjunto de datos <risk-dataset_>`_
        -   Agrupar las capas de las que aprende un modelo: un objetivo, el evento, y sus características.
        -   Al menos una variable está armonizada
    *   -   6. `Muestreo <risk-sampling_>`_
        -   Extraer de un ráster conjuntos de puntos de muestreo con nombre.
        -   Al menos una variable ráster está armonizada
    *   -   7. `Entrenar <risk-train_>`_
        -   Elegir un modelo, configurar sus parámetros y entrenarlo.
        -   El proyecto tiene un conjunto de datos
    *   -   8. `Inferencia <risk-inference_>`_
        -   Ejecutar un modelo entrenado sobre un conjunto de datos para producir un mapa de riesgo, o importar un mapa de riesgo.
        -   El proyecto tiene un modelo
    *   -   9. `Evaluación <risk-evaluation_>`_
        -   Puntuar los mapas de riesgo contra una capa de eventos observados.
        -   El proyecto tiene una predicción
    *   -   `Resumen del proyecto <risk-summary_>`_
        -   Listas de solo lectura de todo lo que contiene el proyecto abierto.
        -   Hay un proyecto abierto
    *   -   `Herramientas <risk-tools_>`_
        -   Herramientas fuera del flujo de trabajo principal: `Asignación de deforestación <risk-allocation_>`_.
        -   Hay un proyecto abierto

Los pasos son espacios de trabajo, no un asistente de sentido único: vuelve en cualquier momento a cualquier paso desbloqueado para añadir una variable, un conjunto de datos o un modelo.

.. _risk-setup:

Preparación
-----------

Requisitos:

-   una cuenta de SEPAL; y
-   una cuenta de GEE conectada a SEPAL. La aplicación la usa para consultar los límites administrativos y para descargar capas.

Para iniciar la aplicación, abre el menú **Apps** de SEPAL, busca la aplicación y selecciónala. La aplicación se ejecuta en tu sesión de SEPAL y guarda tus proyectos en tu carpeta personal de SEPAL, en ``module_results/spatial_risk_module/``.

.. note::

    El proceso de inicio puede tardar varios minutos.

.. _risk-window:

La ventana de la aplicación
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-window | The whole app window with the demo project martinique open and the Project dialog closed: the collapsed rail on the left, the map framed on Martinique with one harmonized layer and its legend at the bottom centre, the Workflow panel on the right on step 3 / 9 Harmonization, and the task log button in the lower-right corner. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/intro-window.png
    :alt: La ventana de la aplicación: la barra lateral a la izquierda, el mapa en el centro y el panel Flujo de trabajo a la derecha

El mapa ocupa toda la ventana. Una barra estrecha de iconos recorre el lado izquierdo y el panel **Flujo de trabajo** está en el lado derecho. Cuando la aplicación se inicia, el cuadro de diálogo `Proyecto <risk-project_>`_ se abre sobre el mapa.

La barra lateral izquierda
""""""""""""""""""""""""""

Para usar la barra lateral:

-   Pasa el cursor sobre un icono para ver su nombre.
-   Selecciona la flecha del borde de la barra para expandirla y mostrar los nombres. La barra expandida muestra arriba el nombre de la aplicación, seguido de un punto ("Spatial Risk ●") mientras el proyecto abierto tenga cambios sin guardar.
-   Selecciona el pin de la parte superior de la barra expandida para mantenerla expandida. Una barra expandida que no está fijada se pliega cuando seleccionas un lugar del mapa.

De arriba abajo, la barra contiene:

-   **Map**: muestra el mapa sin ningún cuadro de diálogo encima;
-   **Proyecto**: abre el cuadro de diálogo `Proyecto <risk-project_>`_;
-   **Resumen del proyecto**: abre el cuadro de diálogo `Resumen del proyecto <risk-summary_>`_; y
-   **Herramientas**: abre el cuadro de diálogo `Herramientas <risk-tools_>`_.

Cada cuadro de diálogo se cierra con la cruz de su esquina superior derecha.

.. note::

    Mientras uno de estos cuadros de diálogo está abierto, la barra no responde. Cierra primero el cuadro de diálogo.

En la parte inferior de la barra hay tres enlaces al repositorio de GitHub de la aplicación (**Source Code**, **Documentation** y **Report Bug**) y luego dos botones:

-   El botón de tema alterna, con cada selección, entre el tema oscuro (icono de luna), el tema claro (icono de sol) y un tema automático que sigue la configuración de tu sistema. El navegador recuerda el tema para la próxima sesión.
-   El selector de idioma cambia el idioma de la aplicación: inglés, español, francés o portugués. Las etiquetas cambian de inmediato, incluidas las leyendas que ya están en el mapa.

En una ventana de navegador de menos de 960 píxeles de ancho, la barra lateral se convierte en una barra en la parte superior de la ventana, el panel **Flujo de trabajo** se acopla en la parte inferior y el indicador de tareas descrito en `Mensajes y tareas <risk-window-feedback_>`_ queda oculto.

El panel Flujo de trabajo
"""""""""""""""""""""""""

.. shot: intro-workflow-header | The top of the Workflow panel for the demo project on the Harmonization step: the strip of nine segments (all nine filled, the third with a ring), then the row with the left arrow, the badge "3 / 9", the name Harmonization, the count chip "17 rasters", the caret and the right arrow. Crop to the header.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/intro-workflow-header.png
    :alt: El encabezado del panel Flujo de trabajo, con la franja de segmentos de los pasos y la fila del título

El panel **Flujo de trabajo** muestra un paso a la vez. Ciérralo con la cruz de su encabezado y vuelve a abrirlo con la pestaña del borde derecho de la ventana.

El encabezado del panel tiene dos filas.

La primera fila es una franja de nueve segmentos, uno por paso:

-   un segmento relleno es un paso que ya tiene resultados;
-   un segmento gris liso es un paso desbloqueado pero todavía vacío;
-   un segmento rayado es un paso bloqueado; y
-   un anillo marca el paso que está en pantalla.

Pasa el cursor sobre un segmento para leer el nombre del paso y lo que contiene (por ejemplo "Variables · 4 variables") o, en un paso bloqueado, lo que falta. Selecciona un segmento para abrir su paso. Un segmento bloqueado no hace nada.

La segunda fila muestra:

-   una insignia con la posición del paso (por ejemplo "3 / 9");
-   el nombre del paso;
-   una etiqueta con lo que contiene el paso: el nombre del AOI en **Área de interés**, un conteo en los demás pasos (por ejemplo "4 variables", "5 rásteres", "2 salidas", "1 conjunto de datos", "2 diseños de muestreo", "3 modelos", "3 predicciones", "1 evaluación"), o "aún nada"; y
-   una flecha a cada lado, para ir al paso anterior o al siguiente. Las flechas se saltan los pasos bloqueados.

Selecciona el nombre para abrir la lista de los nueve pasos. Cada paso desbloqueado muestra su número y lo que contiene. Un paso bloqueado muestra un candado y el motivo, y no se puede seleccionar:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Paso
        -   Motivo que se muestra mientras está bloqueado
    *   -   **Variables**
        -   "Seleccioná primero un área de interés"
    *   -   **Armonización**
        -   "Agregá al menos una variable primero"
    *   -   **Capas derivadas**
        -   "Armonizá las variables primero"
    *   -   **Conjunto de datos**
        -   "Armonizá las variables primero"
    *   -   **Muestreo**
        -   "Armonizá al menos una variable ráster primero"
    *   -   **Entrenar**
        -   "Creá primero un conjunto de datos"
    *   -   **Inferencia**
        -   "Entrená primero un modelo"
    *   -   **Evaluación**
        -   "Ejecutá la inferencia para crear predicciones primero"

El mapa
"""""""

El mapa muestra el AOI del proyecto abierto y todas las capas que añades desde un paso: variables, capas armonizadas y derivadas, puntos de muestreo, mapas de riesgo y mapas de densidad de deforestación. Al abrir o crear otro proyecto se quitan las capas del anterior y el mapa se encuadra en el nuevo AOI.

El control de capas del mapa lista estas capas y dos mapas base: un mapa base CartoDB claro u oscuro, que sigue el tema, y Google Satellite. Después de un cambio de tema, el mapa base vuelve a CartoDB.

Una leyenda flota en la parte inferior central del mapa en cuanto hay en él una capa con leyenda. Cuando hay varias de esas capas en el mapa, la leyenda tiene un selector para elegir la capa que describe. De forma predeterminada muestra la capa más reciente. Selecciona la flecha de la leyenda para plegarla o desplegarla.

.. _risk-window-feedback:

Mensajes y tareas
"""""""""""""""""

La aplicación informa de lo que hace en dos lugares.

Los *mensajes* aparecen en la esquina superior derecha:

-   Un mensaje de confirmación, de información o de precaución desaparece después de tres segundos, o cuando lo seleccionas.
-   Un mensaje de error permanece hasta que lo seleccionas, para que se pueda leer.
-   Un mensaje que se repite varias veces seguidas se muestra una sola vez, con un contador (por ejemplo "(x2)").

Las *tareas* son las operaciones largas: descargas, armonización, muestreo, entrenamiento, inferencia, evaluación y asignación. Se ejecutan en segundo plano, de modo que el resto de la aplicación sigue disponible. Mientras una tarea se ejecuta, un indicador en la esquina inferior derecha muestra su título y su último paso. Los títulos de las tareas son:

.. list-table::
    :header-rows: 1
    :widths: 55 45

    *   -   Título
        -   Se inicia desde
    *   -   "Descargando capas de GEE", "Descargando la capa (i)/(n): '(nombre)'", "Descargando la capa '(nombre)'"
        -   `Variables <risk-variables_>`_ y `Armonización <risk-harmonization_>`_
    *   -   "Armonizando variables", "Armonizando (nombre)"
        -   `Armonización <risk-harmonization_>`_
    *   -   "Generando la capa de cambio ((operación))", "Aplicando (operación) a '(nombre)'"
        -   `Capas derivadas <risk-derived_>`_
    *   -   "Generando la muestra '(nombre)'"
        -   `Muestreo <risk-sampling_>`_
    *   -   "Entrenando el modelo '(nombre)'"
        -   `Entrenar <risk-train_>`_
    *   -   "Prediciendo: (modelo) sobre (conjunto de datos)", "Importando la predicción '(nombre)'"
        -   `Inferencia <risk-inference_>`_
    *   -   "Evaluando predicciones ((verdad))"
        -   `Evaluación <risk-evaluation_>`_
    *   -   "Asignando la deforestación de '(nombre)'"
        -   `Asignación de deforestación <risk-allocation_>`_

Durante una descarga, el indicador alterna entre la capa y sus teselas (por ejemplo "'(nombre)' — tesela 3/12"), o indica "'(nombre)' — en cola, esperando a que termine otra descarga".

.. shot: intro-task-log | The lower-right corner of the window with the Logger panel open during a harmonization of the demo project: the header "Logger" with its cross, and timestamped lines START Harmonizing variables, several STEP lines and one DONE line. Crop to the panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/intro-task-log.png
    :alt: El panel Logger con las líneas de una tarea de armonización

Para leer el historial de la sesión, selecciona el botón del reloj junto al indicador. El panel **Logger** lista todas las tareas con la hora de cada línea:

-   "START": la tarea comenzó;
-   "STEP": un paso de la tarea;
-   "DONE": la tarea terminó;
-   "FAIL": la tarea falló, con el error; y
-   "CNCL": la tarea fue cancelada.

Antes de la primera tarea, el panel indica "No activity yet." Ciérralo con su cruz.

Una tarea que falla también muestra un mensaje de error, y su fila en la lista del paso recibe el estado "falló" con los detalles.

.. _risk-project:

Proyecto
--------

Todo el trabajo se hace dentro de un *proyecto*: un AOI, sus variables, conjuntos de datos, diseños de muestreo, modelos, predicciones y evaluaciones. Un proyecto es una carpeta en tu carpeta personal de SEPAL.

Usa el cuadro de diálogo **Proyecto** para crear, guardar, abrir, renombrar y eliminar proyectos. Se abre solo cuando la aplicación se inicia. Después, selecciona **Proyecto** en la barra lateral izquierda.

.. important::

    La aplicación no guarda el proyecto por sí sola después de cada cambio. Una tarea en segundo plano escribe el archivo del proyecto cuando termina, pero los ajustes que cambias entretanto solo se conservan cuando seleccionas **Guardar**. Guarda antes de cerrar la pestaña del navegador o de abrir otro proyecto.

Cuando no hay ningún proyecto abierto
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-continue | The Project dialog right after the app starts, with saved projects and none open: the tinted card "Continue where you left off" with the name martinique, the Continue button and "modified 2 hr ago", then the buttons New project and "Manage projects… (1)". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/intro-project-continue.png
    :alt: El cuadro de diálogo Proyecto sin ningún proyecto abierto, que ofrece continuar con el último proyecto

Si hay proyectos guardados, el cuadro de diálogo ofrece el último modificado en una tarjeta titulada **Continuar donde lo dejaste**, con su nombre y cuándo se modificó (por ejemplo "modificado hace 2 h"). Selecciona **Continuar** para abrirlo.

Si no hay ningún proyecto guardado, el cuadro de diálogo indica **Ningún proyecto abierto** y "Creá un proyecto y definí su área de interés en la pestaña Área de interés — o abrí uno guardado."

Debajo hay dos botones:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Botón
        -   Descripción
    *   -   **Nuevo proyecto**
        -   Pide un nombre y crea un proyecto vacío (consulta `Crear un proyecto <risk-project-create_>`_).
    *   -   **Gestionar proyectos… (3)**
        -   Lista los proyectos guardados, para abrir, renombrar o eliminar uno (consulta `Abrir, renombrar y eliminar proyectos <risk-project-manage_>`_). La etiqueta indica cuántos hay. Si no hay ningún proyecto guardado, el botón indica **Aún no hay proyectos guardados** y está deshabilitado.

.. tip::

    No es necesario crear primero un proyecto. Ve directamente al paso `Área de interés <risk-aoi_>`_ y selecciona un área: la aplicación crea un proyecto con el nombre del área y la fecha de hoy (por ejemplo ``Martinique_20261126``). Si ese nombre ya está en uso, añade ``_2``, ``_3`` y así sucesivamente.

Cuando hay un proyecto abierto
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-open | The Project dialog with the demo project open and saved: the tinted card with martinique in bold, the "saved" chip and the pencil icon, the line "10 raw · 17 harmonized · 5 models", the line "saved 5 min ago", then the buttons New, Manage and Save. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/intro-project-open.png
    :alt: El cuadro de diálogo Proyecto con un proyecto abierto

El cuadro de diálogo muestra una tarjeta con:

-   el nombre del proyecto;
-   una etiqueta: **guardado** cuando nada ha cambiado desde el último guardado o desde que se abrió el proyecto, o **sin guardar**, en naranja, en cuanto algo cambia;
-   un icono de lápiz, para renombrar el proyecto;
-   el número de variables y de modelos (por ejemplo "9 crudas · 12 armonizadas · 3 modelos"); y
-   cuándo se guardó el proyecto por última vez (por ejemplo "guardado hace 5 min"), o "nunca guardado".

Debajo de la tarjeta hay tres botones: **Nuevo** crea otro proyecto, **Gestionar** abre la lista de proyectos guardados y **Guardar** guarda el proyecto abierto.

La etiqueta **sin guardar** también se muestra en el cuadro de diálogo **Resumen del proyecto**, y un punto sigue al nombre de la aplicación en la parte superior de la barra expandida ("Spatial Risk ●").

.. _risk-project-create:

Crear un proyecto
^^^^^^^^^^^^^^^^^

.. shot: intro-project-new | The "New Project" form open over the Project dialog, with martinique typed in the Project name field and the Create button enabled. Crop to the form.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/intro-project-new.png
    :alt: El formulario Nuevo proyecto con un nombre de proyecto escrito

Para crear un proyecto:

1.  Selecciona **Nuevo proyecto** (o **Nuevo** cuando hay un proyecto abierto).
2.  Si el proyecto abierto tiene cambios sin guardar, se abre el cuadro de diálogo **¿Descartar cambios sin guardar?**. Selecciona **Cancelar** para volver y guardar, o **Descartar y crear** para continuar sin guardar.
3.  Ingresa un nombre en el campo **Nombre del proyecto** del formulario **Nuevo proyecto**.
4.  Selecciona **Crear** (o presiona Enter).

El nombre solo acepta letras, números, espacios, guiones (``-``) y guiones bajos (``_``). Los espacios al inicio y al final se eliminan. El nombre no puede estar vacío y debe ser distinto del de todos los proyectos guardados. Se comprueba mientras escribes:

-   "Usá solo letras, números, espacios, guiones y guiones bajos": quita los demás caracteres.
-   "Ya existe un proyecto llamado '(nombre)'.": elige otro nombre, o selecciona **Cargarlo en su lugar** para abrir **Gestionar proyectos** con ese proyecto seleccionado.

La aplicación confirma con "Proyecto '(nombre)' creado.", el cuadro de diálogo se cierra y el mapa se vacía. El proyecto nuevo está vacío y marcado como **sin guardar**: se escribe en tu carpeta personal de SEPAL la primera vez que seleccionas **Guardar**, o cuando termina su primera tarea. Empieza por el paso `Área de interés <risk-aoi_>`_.

.. _risk-project-save:

Guardar un proyecto
^^^^^^^^^^^^^^^^^^^

Para guardar el proyecto abierto, selecciona **Proyecto** en la barra lateral izquierda y luego **Guardar**.

La aplicación guarda el archivo del proyecto junto con el AOI, y confirma con "Guardado en (ruta del archivo del proyecto)". Dos recordatorios pueden seguir a la ruta:

-   "(nota: aún sin variables)": el proyecto no tiene ninguna variable; o
-   "(nota: aún sin ráster de referencia)": el proyecto tiene variables pero no tiene ráster de referencia (consulta `Armonización <risk-harmonization_>`_).

La etiqueta indica entonces **guardado**.

Cuando un proyecto que nunca se guardó en esta sesión tiene el nombre de un proyecto que ya está en tu carpeta personal de SEPAL, el cuadro de diálogo **¿Sobrescribir el proyecto existente?** pregunta "Ya existe un proyecto guardado llamado '(nombre)'. ¿Sobrescribirlo?". Selecciona **Sobrescribir** para reemplazar el archivo del proyecto guardado, o **Cancelar** para conservarlo.

.. _risk-project-manage:

Abrir, renombrar y eliminar proyectos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-manage | The "Manage projects" dialog with the one saved project of the demo, martinique, selected and carrying the outlined "open" chip, its row showing the chips ("10 raw", "17 harmonized", "5 models", "9 predictions"), "modified 5 min ago", and on the right its size, a pencil and a red bin; the Search projects field empty; Cancel and Load at the bottom. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/intro-project-manage.png
    :alt: El cuadro de diálogo Gestionar proyectos con tres proyectos guardados

**Gestionar proyectos** lista todos los proyectos guardados, en orden alfabético, con:

-   una etiqueta **abierto** en el proyecto que está abierto ahora;
-   etiquetas con su número de variables fuente ("9 crudas"), de capas armonizadas y derivadas ("12 armonizadas"), de modelos ("3 modelos (2 entrenados)") y de predicciones ("3 predicciones"). La etiqueta de modelos tiene color cuando al menos un modelo está entrenado, y la de predicciones cuando hay al menos una predicción;
-   cuándo se modificó por última vez (por ejemplo "modificado hace 2 días");
-   su tamaño en disco, medido cuando se abre el cuadro de diálogo ("…" hasta que se conoce); y
-   un icono de lápiz y un icono de papelera roja.

Un proyecto cuyo archivo no se puede leer muestra el motivo, o "archivo de proyecto ilegible", en lugar de las etiquetas. No se puede abrir, pero sí se puede eliminar.

Si no hay ningún proyecto guardado, el cuadro de diálogo indica "No se encontraron proyectos guardados."

Para abrir un proyecto:

1.  Ingresa texto en el campo **Buscar proyectos** para conservar solo los proyectos cuyo nombre lo contiene, en mayúsculas o minúsculas. Cuando ninguno lo contiene, la lista indica "Ningún proyecto coincide con '(texto)'."
2.  Selecciona un proyecto.
3.  Selecciona **Cargar** (o presiona Enter).

La aplicación confirma con "Proyecto '(nombre)' cargado.", cierra el cuadro de diálogo, encuadra el AOI en el mapa y desbloquea los pasos que el proyecto ha alcanzado.

.. attention::

    Abrir un proyecto, con **Cargar** o **Continuar**, reemplaza el que está abierto sin preguntar. Los cambios sin guardar del proyecto abierto se pierden: selecciona primero **Guardar**.

Para renombrar un proyecto:

1.  Selecciona el icono de lápiz de su fila, o el que está junto al nombre del proyecto abierto.
2.  Ingresa el nuevo nombre en el campo **Nombre del proyecto**. Sigue las mismas reglas que el nombre de un proyecto nuevo.
3.  Selecciona **Renombrar** (o presiona Enter). El botón permanece deshabilitado mientras el nombre no sea válido o no haya cambiado.

La aplicación renombra la carpeta del proyecto y su archivo de proyecto, y confirma con "Proyecto '(nombre anterior)' renombrado a '(nombre nuevo)'." Cuando el proyecto renombrado es el que está abierto, la aplicación lo vuelve a abrir desde los archivos guardados, y por eso hay que guardarlo antes.

Para eliminar un proyecto:

1.  Selecciona el icono de papelera roja de su fila. El cuadro de diálogo **¿Eliminar proyecto?** indica el tamaño de la carpeta del proyecto.
2.  Ingresa el nombre del proyecto en el campo de confirmación, exactamente, con las mismas mayúsculas y minúsculas.
3.  Selecciona **Eliminar** (o presiona Enter).

La aplicación confirma con "Proyecto '(nombre)' eliminado." y **Gestionar proyectos** permanece abierto.

.. attention::

    Al eliminar se borra toda la carpeta del proyecto: rásteres, muestras, modelos entrenados y predicciones. No se puede deshacer.

    Eliminar el proyecto abierto lo cierra primero, y sus cambios sin guardar se pierden. El cuadro de diálogo lo advierte: "Este proyecto está abierto. Se cerrará y se perderán los cambios sin guardar."

Dónde están los archivos
^^^^^^^^^^^^^^^^^^^^^^^^

Cada proyecto es una carpeta con el nombre del proyecto, dentro de ``module_results/spatial_risk_module/`` en tu carpeta personal de SEPAL:

.. list-table::
    :header-rows: 1
    :widths: 35 65

    *   -   Dentro de la carpeta del proyecto
        -   Contenido
    *   -   ``<project name>_project.json``
        -   El archivo del proyecto: la lista de variables, conjuntos de datos, diseños de muestreo, modelos, predicciones y evaluaciones, y sus ajustes. Una carpeta sin este archivo no aparece en la lista de proyectos.
    *   -   ``aoi.geojson``
        -   El contorno del AOI.
    *   -   ``data_raw/``
        -   Las capas fuente descargadas o preparadas en el paso `Variables <risk-variables_>`_.
    *   -   ``data/``
        -   Los rásteres armonizados y derivados, todos sobre la grilla del proyecto.
    *   -   ``samples/``
        -   Los diseños de muestreo.
    *   -   ``allocation/``
        -   Una carpeta por cada ejecución de la herramienta `Asignación de deforestación <risk-allocation_>`_.

Las demás carpetas contienen los modelos, los mapas de riesgo y los resultados de las evaluaciones. El capítulo de cada paso indica lo que este escribe.

.. note::

    No muevas, renombres ni edites estos archivos mientras la aplicación está en ejecución. Usa el icono de lápiz para renombrar un proyecto: el archivo del proyecto almacena la ruta completa de cada capa, y la aplicación las actualiza todas.

Mensajes frecuentes
^^^^^^^^^^^^^^^^^^^

"No hay proyecto para guardar. Creá o cargá uno primero."
    Se seleccionó **Guardar** sin que hubiera ningún proyecto abierto. Crea un proyecto, o abre uno, primero.

"Guarda el proyecto antes de renombrarlo."
    El proyecto abierto tiene cambios sin guardar o nunca se guardó. Selecciona **Guardar** y luego selecciona de nuevo el icono de lápiz.

"Una tarea en segundo plano sigue escribiendo en este proyecto. Espera a que termine antes de renombrarlo."
    Una descarga, una armonización, un entrenamiento u otra tarea de este proyecto sigue en ejecución. Espera a que termine (síguela en el indicador de tareas) y luego renombra.

"Una tarea en segundo plano sigue escribiendo en este proyecto. Espera a que termine antes de eliminarlo."
    Lo mismo, para una eliminación. El campo de confirmación queda oculto hasta que la tarea termina: selecciona **Cancelar**, espera y luego selecciona de nuevo el icono de papelera roja.

"Una tarea en segundo plano sigue escribiendo en este proyecto. Espera a que termine antes de volver a cargarlo."
    El proyecto que estás abriendo todavía tiene una tarea en ejecución, iniciada antes de que salieras de él. Espera a que la tarea termine y luego selecciona **Cargar** de nuevo.

"Algunas capas en la nube no se pudieron reconstruir y no aparecen en la lista: (nombres). Siguen guardadas en el proyecto; vuelve a cargarlo cuando Earth Engine esté disponible."
    El proyecto se abrió, pero las capas de GEE indicadas, que todavía no se habían descargado, no se pudieron preparar de nuevo. Comprueba tu conexión con GEE y luego vuelve a abrir el proyecto con **Gestionar** y **Cargar**. No se pierde nada.

.. _risk-summary:

Resumen del proyecto
--------------------

.. shot: intro-summary-models | The Project Summary dialog for the demo project on the Trained models tab: the header with martinique, the "saved" chip and the line "AOI: Martinique — years: 2001, 2010, 2020 — 10 raw · 17 processed · …", the seven tabs, and the table "Models (5)" with its line "5 model(s) · 5 trained" and the columns Name, Type, Year, Samples, Deviance, Params. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/intro-summary-models.png
    :alt: El cuadro de diálogo Resumen del proyecto en la pestaña Modelos entrenados

El cuadro de diálogo **Resumen del proyecto** reúne, en un solo lugar, todo lo que contiene el proyecto abierto. Es de solo lectura: desde él no se puede ejecutar, editar ni eliminar nada. Úsalo para revisar un proyecto antes de entrenar o de elaborar un informe, y ve al paso correspondiente para cambiar algo.

Para abrirlo, selecciona **Resumen del proyecto** en la barra lateral izquierda. Si no hay ningún proyecto abierto, indica "No hay proyecto abierto. Creá o cargá un proyecto primero."

El encabezado muestra:

-   el nombre del proyecto y su etiqueta **guardado** o **sin guardar**; y
-   una línea con el nombre del AOI, los años encontrados en las capas del proyecto y el número de variables crudas, capas procesadas, conjuntos de datos, muestras, modelos, predicciones y evaluaciones.

Debajo hay siete pestañas. Cada una contiene una tabla, con su título seguido del número de filas, una línea de totales y, cuando está vacía, un mensaje breve. Un valor que no está definido se muestra como "—". Pasa el cursor sobre una celda recortada para leerla completa.

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Pestaña
        -   Tabla
    *   -   **Variables crudas**
        -   **Variables fuente**: las capas añadidas en el paso `Variables <risk-variables_>`_. Totales: el número de capas, y cuántas son vectoriales y ráster. Columnas:

            -   **Nombre**, con una etiqueta **ref** en el ráster de referencia;
            -   **Tipo**: vector o ráster;
            -   **Tipo de ráster**; y
            -   **Año**.

            Vacía: "Aún no hay variables crudas."
    *   -   **Variables armonizadas**
        -   **Variables derivadas**: las capas sobre la grilla del proyecto, tanto las creadas en el paso `Armonización <risk-harmonization_>`_ como las creadas en el paso `Capas derivadas <risk-derived_>`_. Totales: como arriba. Columnas:

            -   **Nombre**;
            -   **Derivado de**: la variable fuente con cuyo nombre empieza el nombre de la capa, o "—";
            -   **Tipo de ráster**; y
            -   **Año**.

            Vacía: "Aún no hay variables armonizadas."
    *   -   **Conjuntos de datos**
        -   **Conjuntos de datos**: los conjuntos de datos del paso `Conjunto de datos <risk-dataset_>`_. Totales: el número de conjuntos de datos. Columnas:

            -   **Nombre**;
            -   **Objetivo**: la capa que se va a predecir;
            -   **Vars**: el número de características; y
            -   **Año**.

            Vacía: "Aún no hay conjuntos de datos registrados."
    *   -   **Muestras**
        -   **Diseños de muestreo**: los conjuntos de puntos del paso `Muestreo <risk-sampling_>`_. Totales: el número de diseños y de puntos. Columnas:

            -   **Nombre**;
            -   **Estrategia**, seguida de la asignación cuando el diseño tiene una;
            -   **Puntos (conteos por clase)**: el número de puntos y, en un diseño estratificado, el número por clase (las diez primeras clases, y luego por ejemplo "+2 más"); y
            -   **Semilla**.

            Vacía: "Aún no se generaron diseños de muestreo."
    *   -   **Modelos entrenados**
        -   **Modelos**: los modelos del paso `Entrenar <risk-train_>`_. Totales: el número de modelos, y cuántos están entrenados. Columnas:

            -   **Nombre**, con una marca de verificación verde cuando el modelo está entrenado;
            -   **Tipo**;
            -   **Año**;
            -   **Muestras**: el número de puntos de muestreo usados;
            -   **Desvianza**, redondeada a tres decimales; y
            -   **Parámetros**: los parámetros del modelo.

            Vacía: "Aún no se entrenaron modelos."
    *   -   **Predicciones**
        -   **Predicciones**: los mapas de riesgo del paso `Inferencia <risk-inference_>`_. Totales: el número de predicciones, y cuántas están activas. Columnas:

            -   **Modelo**;
            -   **Conjunto de datos**;
            -   **Año**;
            -   **Ventana**; y
            -   **Activa**: una marca de verificación, o "—".

            Vacía: "Aún no se generaron predicciones."
    *   -   **Evaluaciones**
        -   **Evaluaciones**: las ejecuciones guardadas del paso `Evaluación <risk-evaluation_>`_. Totales: el número de evaluaciones. Columnas:

            -   **Nombre**;
            -   **# Pred**: el número de predicciones comparadas;
            -   **Tamaños de celda**;
            -   **Métricas**: las métricas elegidas, o "all"; y
            -   **Creado**.

            Vacía: "Aún no hay evaluaciones guardadas."

Las tablas siguen al proyecto: una capa, un modelo o una predicción aparece en su pestaña en cuanto su paso lo ha creado.

.. _risk-aoi:

Área de interés
---------------

.. labels-ok: Método de selección de AOI; Límites administrativos; Geometrías personalizadas; País/Provincia; Nivel administrativo 1; Nivel administrativo 2; Archivo vectorial; Dibujar figura(s) en el mapa; Archivo de puntos; Nombre del asset; Crea un nombre para tu AOI; Selecciona un Asset; Usar selección; Tabla de archivos; columna; Valor; id; latitud; longitud

El área de interés (AOI) es el área para la que el proyecto mapea el riesgo. Cada variable predefinida se recorta a ella cuando se obtiene de Google Earth Engine (GEE), y todos los pasos siguientes trabajan dentro de ella.

Abre el paso **Área de interés**, el primer paso del panel **Flujo de trabajo**. El paso siempre está disponible, incluso sin ningún proyecto abierto. Una vez seleccionada un área, el encabezado del paso muestra el nombre del área.

.. shot: aoi-admin | The Area of Interest step with AOI selection method = Country/Province, Country/Province = Martinique, after Select AOI: the Martinique outline drawn on the map, zoomed to it. Crop to the Workflow panel plus the map.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/aoi-admin.png
    :alt: Martinica seleccionada como área administrativa y dibujada en el mapa

Seleccionar el área
^^^^^^^^^^^^^^^^^^^

Para seleccionar el AOI:

1.  Elige un método en el menú desplegable **Método de selección de AOI**.
2.  Completa los campos del método.
3.  Selecciona **Usar selección** (o presiona la tecla Enter). El botón permanece deshabilitado hasta que los campos estén completos.

La aplicación confirma con "El AOI ha sido seleccionada".

.. shot: aoi-methods | The Area of Interest step with the AOI selection method dropdown open, showing the two groups (Administrative definitions, Custom geometries) and the seven methods. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/aoi-methods.png
    :alt: Los métodos de selección del AOI, en dos grupos

El menú desplegable lista los métodos en dos grupos, **Límites administrativos** y **Geometrías personalizadas**:

.. list-table::
    :header-rows: 1
    :widths: 20 45 35

    *   -   Método
        -   Campos
        -   Notas
    *   -   **País/Provincia**
        -   **País/Provincia**: un país.
        -   Los límites son la edición 2024 de las Capas Mundiales de Unidades Administrativas (GAUL) de la Organización de las Naciones Unidas para la Alimentación y la Agricultura (FAO), leídas desde GEE.
    *   -   **Nivel administrativo 1**
        -   **País/Provincia** y luego **Nivel administrativo 1**: una unidad de primer nivel (una región, un estado o un departamento).
        -   Cada lista se llena una vez elegido el nivel superior.
    *   -   **Nivel administrativo 2**
        -   **País/Provincia**, **Nivel administrativo 1** y luego **Nivel administrativo 2**: una unidad de segundo nivel (una provincia o un distrito).
        -
    *   -   **Archivo vectorial**
        -   **Archivo vectorial**: un archivo .shp, .geojson, .gpkg o .kml de tu carpeta de SEPAL. **columna** y **Valor**: filtro opcional.
        -   Con **columna** en "All features", todas las entidades del archivo forman el AOI. Elige una columna y luego un valor para conservar solo las entidades que coinciden.
    *   -   **Dibujar figura(s) en el mapa**
        -   Figuras dibujadas en el mapa con las herramientas de dibujo que aparecen, y un nombre opcional en **Crea un nombre para tu AOI**.
        -   Todas las figuras dibujadas forman juntas el AOI. Sin nombre, el AOI se llama ``drawn_`` más la fecha y la hora.
    *   -   **Archivo de puntos**
        -   **Tabla de archivos**: una tabla .csv o .txt. **id**, **latitud** y **longitud**: tres columnas distintas de la tabla.
        -   Las coordenadas se leen como grados decimales (WGS84).
    *   -   **Nombre del asset**
        -   **Selecciona un Asset**: una tabla (colección de entidades) o una imagen de GEE que puedas leer, elegida de la lista de tus assets o ingresada con su ID completo.
        -   En una tabla, "Column" y "Value" conservan solo las entidades que coinciden, como en un archivo vectorial.

.. tip::

    Todo lo que viene después de este paso (descargas, armonización, muestreo, inferencia) crece con el área. Empieza con una provincia o un distrito mientras aprendes a usar la aplicación.

Qué ocurre cuando se selecciona un área
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Cuando se selecciona un área:

-   El área se dibuja en el mapa y el mapa se acerca a ella.
-   Si no hay ningún proyecto abierto, la aplicación crea uno, con el nombre del área y la fecha de hoy (por ejemplo ``Martinique_20261126``). Si ya existe un proyecto con ese nombre, el nuevo recibe ``_2``, ``_3`` y así sucesivamente. Consulta `Proyecto <risk-project_>`_.
-   El área se guarda con el proyecto. Un área dibujada y un área leída de un archivo vectorial o de puntos también se escriben en ``aoi.geojson`` (en WGS84) en la carpeta del proyecto. Un área administrativa y un asset de GEE se guardan solo como referencia (el código administrativo o el ID del asset) y se leen de nuevo desde GEE cada vez que se abre el proyecto.
-   El paso `Variables <risk-variables_>`_ se desbloquea.

Cuando se vuelve a abrir un proyecto, el paso muestra el método y los campos con los que se seleccionó el área, y el área se dibuja en el mapa. Un área que provino de un archivo vectorial o de puntos se dibuja a partir de la copia guardada en el proyecto: el archivo no se vuelve a leer.

Cambiar el AOI
^^^^^^^^^^^^^^

Para cambiar el AOI, selecciona otra área de la misma manera. El área nueva reemplaza de inmediato el AOI del proyecto.

.. attention::

    Cambiar el AOI no cambia nada más en el proyecto. Las variables ya añadidas conservan el área con la que se añadieron, y los archivos ya descargados, armonizados, muestreados o predichos siguen recortados al área anterior. Para trabajar en otra área, crea un proyecto nuevo (consulta `Proyecto <risk-project_>`_).

Mensajes frecuentes
^^^^^^^^^^^^^^^^^^^

"El AOI ha sido seleccionada"
    El área está seleccionada, dibujada en el mapa y guardada con el proyecto.

"Por favor, dibuje una figura en el mapa"
    Se eligió **Dibujar figura(s) en el mapa**, pero el mapa no contiene ninguna figura. Dibuja al menos una figura con las herramientas de dibujo y luego selecciona **Usar selección** de nuevo.

"No features found where (column) = (value)"
    Ninguna entidad del archivo vectorial tiene ese valor en esa columna. Elige otro valor, o vuelve a poner **columna** en "All features".

"Duplicate column selected — each column must be different"
    En **Archivo de puntos**, la misma columna está elegida dos veces entre **id**, **latitud** y **longitud**. Elige tres columnas distintas.

"Parece que no tienes acceso al asset seleccionado o este no existe."
    El ID del asset de GEE es incorrecto, o el asset no está compartido con tu cuenta de GEE. Comprueba el ID y la configuración de uso compartido del asset en GEE.

.. _risk-variables:

Variables
---------

Una *variable* es una capa de entrada del modelo de riesgo: la cobertura forestal de un año dado, la elevación, los caminos, las áreas protegidas, etc. El paso **Variables** reúne las *variables fuente* del proyecto, las capas tal como vienen de su fuente. El paso `Armonización <risk-harmonization_>`_ las lleva luego todas a una misma grilla.

Abre el paso **Variables** del panel **Flujo de trabajo**. Hasta que se selecciona un AOI, el paso está bloqueado e indica "Seleccioná primero un área de interés".

Una variable es:

-   **Predefinida**: una capa lista para usar, construida en GEE a partir de un conjunto de datos publicado y recortada a tu AOI (consulta `El catálogo predefinido <risk-variables-catalogue_>`_); o
-   **Usuario**: tus propios datos, como archivo ráster, archivo vectorial o asset de imagen de GEE (consulta `Añadir tu propia variable <risk-variables-custom_>`_).

Tres propiedades de una variable importan en los pasos siguientes:

-   Su *tipo de datos*: ráster o vector. Una variable vectorial se rasteriza durante la armonización.
-   Su *tipo de ráster*: **Continuo** para valores medidos (como la elevación) o **Categórico** para clases y máscaras 0/1. Determina cómo se remuestrea y se dibuja la capa, y cómo la usan los modelos.
-   Su *año*. Una variable *estática* no tiene año (elevación, ríos). Una variable *temporal* describe un año y se añade una vez por cada año que necesites (la cobertura forestal de 2001, 2010 y 2020 da tres variables).

Cada variable se almacena con una *clave*: su nombre, seguido de ``_`` y su año cuando lo tiene (por ejemplo ``forest_tmf_2010``). La clave es también el nombre del archivo descargado. Dos variables no pueden compartir una clave.

La lista de variables
^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-list | The Variables step of the demo project before the download: the New variable button, the Source variables (10) table with forest_tmf for 2001, 2010 and 2020, subj, altitude, slope, roads, rivers, towns (2010) and protected_area, all with the status "pending", the subtitle "raster · cloud" and the Download icon, and under the table the Download 10 pending button. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/variables-list.png
    :alt: El paso Variables con variables fuente descargadas y pendientes

De arriba abajo, el paso contiene:

-   una descripción de una línea con un botón de información, que abre **Sobre las variables y sus fuentes de datos**;
-   el botón **Nueva variable**;
-   la tabla **Variables fuente**, con el número de variables entre paréntesis y una flecha para plegarla; y
-   el botón de descarga masiva, que se muestra solo mientras algunas variables no se han descargado todavía (consulta `Descargar las variables <risk-variables-download_>`_).

Si todavía no hay ninguna variable, la tabla indica "Aún no se agregaron variables."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Columna
        -   Descripción
    *   -   **Nombre**
        -   El nombre de la variable. Debajo, una línea indica el tipo de datos y dónde están los datos ahora: "raster · nube" para una capa de GEE que todavía no se ha descargado, "raster · local" o "vector · local" para un archivo de tu carpeta de SEPAL. Una etiqueta **ref** marca la variable a partir de la cual se construye el ráster de referencia del proyecto (consulta `Armonización <risk-harmonization_>`_).
    *   -   **Año**
        -   El año de una variable temporal. Vacío en una estática.
    *   -   **Estado**
        -   "pendiente": una capa de GEE que espera ser descargada; "en ejecución": su descarga está en curso; o "listo": la variable es un archivo local.
    *   -   **Acciones**
        -   Los botones de la fila (ver abajo). Pasa el cursor sobre un botón para ver su nombre.

Las acciones de la fila, de izquierda a derecha:

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Acción
        -   Descripción
    *   -   **Descargar**
        -   Descarga esta variable desde GEE. Se muestra solo en las filas con estado "pendiente". Mientras la descarga se ejecuta, el botón es un reloj de arena.
    *   -   **Mostrar en el mapa** / **Quitar del mapa**
        -   Dibuja la capa en el mapa, o la quita (consulta `Mostrar una variable en el mapa <risk-variables-map_>`_). Un asset de GEE ingresado con un ID que no empieza por ``users/`` ni por ``projects/`` no tiene botón de mapa hasta que se descarga.
    *   -   **Editar**
        -   Abre el cuadro de diálogo **Editar variable** (consulta `Editar una variable <risk-variables-edit_>`_).
    *   -   **Eliminar**
        -   Quita la variable del proyecto (consulta `Eliminar una variable <risk-variables-remove_>`_).

**Editar** y **Eliminar** están deshabilitados en una fila mientras esta se descarga.

Añadir una variable predefinida
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-add-predefined | The Add Variable dialog with Source = Predefined, Variable = Forest cover (Hansen GFC), the read-only Variable type (Google Earth Engine asset), Tree cover threshold (%) = 30, Year = 2020 with its hint "Forest cover on 1 January 2020, i.e. the state at the end of 2019.", the read-only Raster type (Categorical), the collapsed Visualization parameters panel and the line "Will be saved as 'forest_gfc_tc30_2020'.". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/variables-add-predefined.png
    :alt: El cuadro de diálogo Añadir variable completado para una capa predefinida de cobertura forestal

Para añadir una variable predefinida:

1.  Selecciona **Nueva variable**. Se abre el cuadro de diálogo **Añadir variable**.
2.  Deja **Fuente** en **Predefinida**.
3.  Elige una capa en **Variable**. La lista está agrupada por tema. Una vez elegida una capa, el icono de información del lado derecho del campo abre una descripción de la capa: cómo se construye y de dónde vienen los datos.
4.  Completa los campos propios de la capa: sus parámetros, y su **Año** o su **Año inicial** y **Año final** (consulta `El catálogo predefinido <risk-variables-catalogue_>`_).
5.  Opcional: abre **Parámetros avanzados** o **Parámetros de visualización** para cambiarlos (ver abajo).
6.  Selecciona **Añadir** (o presiona la tecla Enter).

El cuadro de diálogo se cierra y la variable se suma a la lista con el estado "pendiente". Todavía no se descarga nada (consulta `Descargar las variables <risk-variables-download_>`_).

Para salir del cuadro de diálogo sin añadir nada, selecciona **Cancelar** o presiona la tecla Esc. Seleccionar un punto fuera del cuadro de diálogo no lo cierra.

Los campos del formulario:

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Campo
        -   Qué hace
    *   -   **Fuente**
        -   **Predefinida** o **Usuario**. Valor predeterminado: **Predefinida**.
    *   -   **Variable**
        -   La capa del catálogo.
    *   -   **Tipo de variable**
        -   Solo lectura: toda capa predefinida es un **Asset de Google Earth Engine**.
    *   -   Los parámetros de la capa
        -   Campos que dependen de la capa, cada uno con una indicación debajo. Empiezan con los valores predeterminados del catálogo. La **Región MapBiomas** se preselecciona según el país del AOI.
    *   -   **Año**
        -   En una capa temporal: el año, elegido entre los años que cubre la fuente, del más reciente al más antiguo. Empieza en el año más reciente. En las capas de cobertura forestal, la indicación detalla la fecha, por ejemplo "Cobertura forestal al 1 de enero de 2020, es decir, el estado al final de 2019."
    *   -   **Año inicial** y **Año final**
        -   En una capa que mapea un cambio a lo largo de un período, en lugar de **Año**. Ambos están vacíos al principio y hay que elegirlos. El año final debe ser posterior al año inicial. El bosque se toma al 1 de enero del año inicial, y cuentan los eventos hasta el 31 de diciembre del año anterior al año final.
    *   -   **Período**
        -   En la mayoría de las capas de cambio, encima de los dos años: **En un período** (predeterminado) pide **Año inicial** y **Año final**; **Un año** pide un solo **Año** y mapea los cambios de ese año calendario. En varias capas de clima y de fuego, un campo con el mismo nombre está debajo de **Año** y permite elegir **Año completo** (predeterminado) o un mes, de **Enero** a **Diciembre**.
    *   -   **Tipo de ráster**
        -   Solo lectura: **Continuo** o **Categórico**. En algunas capas depende de un parámetro (por ejemplo la **Medida** de los focos de fuego activo).
    *   -   **Parámetros avanzados**
        -   Un panel plegado con los parámetros que la mayoría de los usuarios no toca, que se muestra en las capas que los tienen. Su título cuenta los valores que difieren de los predeterminados, por ejemplo "(modificados: 2)". **Restablecer valores predeterminados** los restaura todos.
    *   -   **Parámetros de visualización**
        -   Un panel plegado con los colores de la capa en el mapa (consulta `Parámetros de visualización <risk-variables-vis_>`_).

Debajo de los campos, una línea muestra la clave que tendrá la variable, por ejemplo "Se guardará como 'forest_gfc_tc30_2020'.". Los parámetros forman parte del nombre: un valor no predeterminado le añade un código corto (``roads_grip``, ``slope_pct``, ``precipitation_sep``), y algunos parámetros se escriben siempre (``forest_gfc_tc30``, ``temperature_2m_median``). Por eso la misma capa se puede añadir varias veces con ajustes distintos, cada vez como una variable propia.

Si la clave ya se usa en el proyecto, la línea indica "'forest_gfc_tc30_2020' ya existe — al crearlo se reemplazará." y **Añadir** pide confirmación en el cuadro de diálogo **¿Reemplazar variable?**. Reemplazar una variable que ya estaba descargada la devuelve al estado "pendiente": hay que descargarla de nuevo.

Un año, un mes o una fuente para los que el conjunto de datos no tiene datos se rechaza en rojo dentro del cuadro de diálogo, antes de enviar nada a GEE.

.. _risk-variables-catalogue:

El catálogo predefinido
^^^^^^^^^^^^^^^^^^^^^^^

El catálogo contiene 26 capas en ocho grupos. En las tablas siguientes, *avanzado* marca un parámetro que está en el panel **Parámetros avanzados**, y el primer valor indicado para un parámetro es su valor predeterminado, salvo que se indique lo contrario. Todas las capas son rásteres recortados al AOI. Las capas binarias valen 1 donde el elemento está presente y 0 en el resto.

Terreno
"""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Datos
        -   Qué ofrece
        -   Parámetros
    *   -   **Altitud (MDE)**
        -   Un modelo digital de elevación (MDE): NASA SRTM de 30 m de forma predeterminada.
        -   Elevación en metros. Continua, estática.
        -   **Fuente de elevación** (avanzado): **SRTM (NASA)**, **Copernicus GLO-30** o **NASADEM**.
    *   -   **Pendiente (MDE)**
        -   Los mismos modelos de elevación.
        -   Pendiente del terreno. Continua, estática.
        -   **Fuente de elevación** (avanzado), como en la altitud. **Unidad de pendiente** (avanzado): **Grados** o **Porcentaje** (45° = 100 %).

Infraestructura
"""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Datos
        -   Qué ofrece
        -   Parámetros
    *   -   **Áreas protegidas (WDPA)**
        -   La Base de Datos Mundial sobre Áreas Protegidas (WDPA) y, opcionalmente, la base de datos de otras medidas eficaces de conservación basadas en áreas (OMEC).
        -   Máscara binaria, 1 = dentro de un área protegida. Estática con **Actual**, una variable por año con **Por año**.
        -   **Período**: **Actual** (todos los sitios que hay hoy en la base de datos) o **Por año** (los sitios designados hasta el 31 de diciembre del **Año** elegido, desde 2000; los límites son los actuales). Avanzado: **Estado** (predeterminado: **Designado**, **Inscrito**, **Establecido** y **Propuesto**; se puede añadir **Adoptado**), **Tipos de sitio** (**Áreas protegidas**, predeterminado, y **OMEC**), **Categorías UICN** (cuatro grupos de categorías de la Unión Internacional para la Conservación de la Naturaleza, todos seleccionados), **Tipo de designación** (**Nacional**, **Internacional**, **Regional**, todos seleccionados) y **Áreas marinas** (**Incluir áreas marinas** o **Excluir áreas marinas**).
    *   -   **Caminos (OSM / GRIP4)**
        -   OpenStreetMap (OSM) de forma predeterminada, o el Global Roads Inventory Project (GRIP4), una instantánea de alrededor de 2018.
        -   Máscara binaria, 1 = camino. Estática.
        -   **Fuente de caminos** (avanzado): **OpenStreetMap** o **GRIP4 (~2018)**. Con GRIP4, **Tipos de vía** (avanzado): **Autopistas**, **Vías primarias**, **Vías secundarias**, **Vías terciarias** y **Vías locales**, todas seleccionadas de forma predeterminada. Un tipo de vía ausente del AOI da una capa con todos los valores en cero.
    *   -   **Pueblos / áreas urbanas (JRC GHSL)**
        -   La Global Human Settlement Layer (GHSL) del Centro Común de Investigación (JRC).
        -   Máscara binaria, 1 = urbano, para la época quinquenal más cercana al año elegido. Temporal.
        -   **Año**: desde 1975. **Definición de urbano** (avanzado): **Umbrales de población + construido** (predeterminado), con **Umbral de población** (1 a 999, predeterminado 15 personas por celda de 100 m) y **Umbral de construido (m²)** (1 a 999, predeterminado 90); o **Clases del modelo de asentamientos (SMOD)**, con **Clases de asentamiento** (siete clases a 1 km; las cuatro urbanas están seleccionadas de forma predeterminada).

Agua
""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Datos
        -   Qué ofrece
        -   Parámetros
    *   -   **Ríos (OSM)**
        -   La OSM Water Layer.
        -   Máscara binaria, 1 = agua. Estática.
        -   **Clases de agua** (avanzado): **Lago o río grande**, **Río principal**, **Canal** y **Arroyo** están seleccionadas; se puede añadir **Océano**.
    *   -   **Agua superficial (JRC GSW)**
        -   JRC Global Surface Water, versión 1.4 (1984 a 2021, 30 m).
        -   Máscara binaria, 1 = agua. Estática. Faltan los cambios posteriores a 2021.
        -   **Ocurrencia mínima de agua (%)** (avanzado): 1 a 100, predeterminado 1. **Tipos de agua** (avanzado): **Permanente** y **Estacional** están seleccionadas; se puede añadir **Efímera**.
    *   -   **Agua superficial (MapBiomas)**
        -   MapBiomas Agua para Brasil, Bolivia y Perú.
        -   Máscara binaria, 1 = agua en el año o en el mes elegido. Temporal.
        -   **Región MapBiomas**: **Brasil**, **Bolivia** o **Perú**. **Año**: desde 1985. **Período**: **Año completo** o un mes (Perú solo tiene mapas anuales).

Bosque
""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Datos
        -   Qué ofrece
        -   Parámetros
    *   -   **Cobertura forestal (Hansen GFC)**
        -   Hansen Global Forest Change (GFC).
        -   Máscara binaria, 1 = bosque al 1 de enero del año elegido: los píxeles por encima del umbral de cobertura arbórea en 2000, menos la pérdida de todos los años anteriores. Temporal.
        -   **Umbral de cobertura arbórea (%)**: 1 a 100, predeterminado 30. **Año**: desde 2001.
    *   -   **Cobertura forestal (JRC TMF)**
        -   JRC Tropical Moist Forest (TMF), cambios anuales.
        -   Máscara binaria, 1 = bosque al 1 de enero del año elegido. Temporal.
        -   **Año**: desde 2001. **Definición de bosque** (avanzado): **Solo bosque no perturbado**, **Bosque no perturbado + degradado** o **No perturbado + degradado + regeneración**.
    *   -   **Cobertura del suelo (MapBiomas)**
        -   La cobertura del suelo anual de MapBiomas de la región elegida.
        -   Una máscara 0/1 de los grupos de cobertura del suelo seleccionados, una máscara 0/1 de una clase, o un mapa con una clase por grupo. Temporal.
        -   **Región MapBiomas**: **Brasil**, **Panamazonía**, **Bolivia**, **Colombia**, **Ecuador**, **Paraguay**, **Perú** o **Venezuela**. **Salida**: **Máscara de los grupos elegidos**, **Máscara de una clase** o **Una clase por grupo**. Con la máscara, **Grupos con valor 1**: **Bosque** (predeterminado), **Otra vegetación natural**, **Agropecuario**, **Sin vegetación**, **Agua**. Con una clase, **Clase con valor 1**: una clase de la leyenda de MapBiomas de la región, por ejemplo **Palma aceitera**, **Minería** o **Infraestructura urbana**; una clase que tiene subclases las incluye. **Año**: desde 1985; el último año depende de la región.

Cambio forestal
"""""""""""""""

Estas capas son *objetivos* listos para usar: el evento que el modelo aprende a predecir. Valen 1 donde el bosque presente al inicio cambió durante el período, 0 donde permaneció, y sin datos donde no había bosque al inicio. Todas requieren un **Año inicial** y un **Año final**.

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Datos
        -   Qué ofrece
        -   Parámetros
    *   -   **Deforestación (Hansen GFC)**
        -   Hansen GFC.
        -   1 = bosque al 1 de enero del año inicial que se pierde antes del 1 de enero del año final.
        -   **Umbral de cobertura arbórea (%)**: 1 a 100, predeterminado 30. **Período**, y luego los años, desde 2001.
    *   -   **Deforestación (JRC TMF)**
        -   JRC TMF, cambios anuales.
        -   1 = bosque al inicio que al final es tierra deforestada, regeneración o agua nueva. La degradación por sí sola no cuenta.
        -   **Período**, y luego los años, desde 2001. **Definición de bosque** (avanzado), como en la cobertura forestal TMF.
    *   -   **Deforestación (MapBiomas)**
        -   El producto de deforestación y vegetación secundaria de MapBiomas.
        -   1 = vegetación al inicio que se elimina antes del año final.
        -   **Región MapBiomas**: **Brasil**, **Bolivia**, **Paraguay** o **Perú**. **Período**, y luego los años; el primer año depende de la región. **Vegetación considerada** (avanzado): **Vegetación primaria** o **Vegetación primaria y secundaria**.
    *   -   **Degradación forestal (JRC TMF)**
        -   JRC TMF, cambios anuales.
        -   1 = bosque no perturbado al inicio que se registra como degradado en algún año del período; 0 = bosque que sigue sin perturbar al final.
        -   **Período**, y luego los años, desde 2001.
    *   -   **Tala selectiva (MapBiomas Brasil)**
        -   La colección de degradación de MapBiomas Brasil (1988 a 2024). El AOI debe estar dentro de Brasil.
        -   **Por año**: 1 = talado en el año. **En un período**: 1 = talado al menos una vez en el período; se excluyen los píxeles que no eran bosque nativo al inicio.
        -   **Período**: **Por año** (predeterminado, con un **Año**) o **En un período** (con un **Año inicial** y un **Año final**).

Fuego
"""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Datos
        -   Qué ofrece
        -   Parámetros
    *   -   **Área quemada (MODIS / VIIRS)**
        -   Los productos mensuales de área quemada MODIS MCD64A1 (desde noviembre de 2000) o VIIRS VNP64A1 (desde marzo de 2012), de unos 463 m.
        -   Máscara binaria, 1 = quemado durante el año o el mes elegido. Temporal.
        -   **Año**: desde 2001. **Período**: **Año completo** o un mes. **Sensor** (avanzado): **MODIS (MCD64A1)** o **VIIRS (VNP64A1)**.
    *   -   **Área quemada (MapBiomas)**
        -   MapBiomas Fuego para Brasil, Colombia, Paraguay y Perú, 30 m.
        -   Máscara binaria, 1 = quemado durante el año o el mes elegido. Temporal.
        -   **Región MapBiomas**. **Año**; el primer año depende de la región. **Período**: **Año completo** o un mes. **Fuente del área quemada** (avanzado): **Colección MapBiomas Fuego** o **Monitor del Fuego (Brasil, mensual)**, para los meses recientes desde enero de 2019.
    *   -   **Focos de fuego activo (MODIS / VIIRS / FIRMS)**
        -   Detecciones de fuego activo, de aproximadamente 1 km.
        -   Para el año o el mes elegido: una máscara 0/1 de cualquier detección, el número de días con fuego, o la potencia radiativa máxima del fuego en megavatios (MW). Temporal. Categórica para la máscara, continua para las otras dos medidas.
        -   **Medida**: **Cualquier detección (0/1)**, **Días con fuego** o **Potencia radiativa máxima (MW)**. **Año**: desde 2001. **Período**. Avanzado: **Confianza de detección** (**Baja o superior**, **Nominal o superior** de forma predeterminada, **Solo alta**) y **Fuente** (**MODIS (MOD14A1 + MYD14A1)**, **VIIRS (VNP14A1)** o **NASA FIRMS**, que no tiene potencia radiativa).
    *   -   **Historial de fuego (MODIS)**
        -   El área quemada de MODIS de forma predeterminada, o los focos activos de MODIS.
        -   Al inicio del año o del mes elegido, mirando hacia atrás un número de años: cuántos de esos lapsos de 12 meses tuvieron fuego, o los años completos transcurridos desde el último fuego. El período en sí nunca se incluye. Continua, temporal.
        -   **Medida**: **Años con fuego** o **Años desde el último fuego**. **Ventana (años)**: 1 a 20, predeterminado 10. **Año**. **Período**. **Datos de fuego** (avanzado): **Área quemada** o **Focos activos**.
    *   -   **Historial de fuego (MapBiomas)**
        -   El área quemada anual de MapBiomas Fuego, 30 m.
        -   Al 1 de enero del año elegido, mirando hacia atrás un número de años: cuántos de esos años se quemaron, o los años completos transcurridos desde el último fuego. Continua, temporal.
        -   **Región MapBiomas**: **Brasil**, **Colombia**, **Paraguay** o **Perú**. **Medida** y **Ventana (años)**, como arriba. **Año**.

Clima
"""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Datos
        -   Qué ofrece
        -   Parámetros
    *   -   **Precipitación (ERA5-Land / CHIRPS)**
        -   Totales mensuales de ERA5-Land (unos 11 km) o lluvia diaria de CHIRPS (unos 5,5 km, solo entre 50°S y 50°N).
        -   Precipitación total en mm para el año o el mes elegido. Continua, temporal.
        -   **Año**: desde 2001. **Período**: **Año completo** o un mes. **Datos de lluvia** (avanzado): **ERA5-Land** o **CHIRPS**.
    *   -   **Temperatura 2 m (ERA5-Land)**
        -   ERA5-Land, unos 11 km.
        -   Temperatura del aire a 2 m en °C para el año o el mes elegido. Continua, temporal.
        -   **Métrica de agregación**: **Media**, **Máximo**, **Mínimo** o **Mediana** (predeterminado). Combina las 12 medias mensuales para un año completo, o las medias diarias para un solo mes. **Año**: desde 2001. **Período**.
    *   -   **Período seco (CHIRPS / ERA5-Land)**
        -   Lluvia diaria de CHIRPS (predeterminado) o de ERA5-Land.
        -   Sequedad al inicio del año o del mes elegido, medida sobre una ventana retrospectiva. Continua, temporal. Los resultados dependen mucho de la fuente y del umbral.
        -   **Medida**: **Días sin lluvia**, **Días secos** o **Lluvia total (mm)**. **Umbral de lluvia (mm/día)**: 1 a 50, predeterminado 1 (no se pide para la lluvia total). **Ventana (días)**: 7 a 999, predeterminado 365. **Año**: desde 2001. **Período**. **Datos de lluvia** (avanzado): **CHIRPS** (predeterminado) o **ERA5-Land**.

Unidades administrativas
""""""""""""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variable
        -   Datos
        -   Qué ofrece
        -   Parámetros
    *   -   **Subjurisdicción (FAO GAUL)**
        -   FAO GAUL, edición 2024.
        -   Un ráster categórico en el que cada unidad administrativa del AOI tiene su propio valor. Estática. Se usa para estratificar los modelos Jurisdictional and Nested REDD+ (JNR) (consulta `Los modelos <risk-models_>`_).
        -   **Nivel administrativo** (avanzado): **Distrito (nivel 2)** (predeterminado) o **Provincia (nivel 1)**.

.. note::

    Una capa de MapBiomas necesita un AOI que esté dentro de la región elegida. La comprobación se hace cuando se descarga la capa, y la descarga de esa capa se detiene si menos del 95 % del AOI está dentro de la región.

.. _risk-variables-custom:

Añadir tu propia variable
^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-add-custom | The Add Variable dialog with Source = User, Name = "concessions", Variable type = Local raster file, a GeoTIFF picked in Select file, Year (optional) empty, Raster type = Categorical, the Visualization parameters panel open with the two classes 0 Absent and 1 Present, the Palette button and the legend preview, and the line "Will be saved as 'concessions'.". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/variables-add-custom.png
    :alt: El cuadro de diálogo Añadir variable completado para un archivo ráster local

Para añadir tu propia capa:

1.  Selecciona **Nueva variable**.
2.  Pon **Fuente** en **Usuario**.
3.  Ingresa un **Nombre**.
4.  Elige el **Tipo de variable**: **Archivo ráster local**, **Asset de Google Earth Engine** o **Archivo vectorial local**.
5.  Completa los campos de ese tipo (consulta la tabla siguiente).
6.  Selecciona **Añadir** (o presiona la tecla Enter).

.. list-table::
    :header-rows: 1
    :widths: 25 20 55

    *   -   Campo
        -   Se muestra para
        -   Qué hace
    *   -   **Nombre**
        -   Todos los tipos
        -   El nombre de la variable en las listas, las leyendas y los nombres de archivo. Obligatorio. La línea debajo del campo muestra la clave que recibe la variable ("Se guardará como '…'.") o advierte que la clave ya existe.
    *   -   **Tipo de variable**
        -   Todos los tipos
        -   De dónde viene la capa. Valor predeterminado: **Archivo ráster local**.
    *   -   **Seleccionar archivo**
        -   Archivos ráster y vectoriales
        -   Un archivo de tu carpeta de SEPAL. Un archivo ráster es un archivo .tif, .tiff, .vrt o .nc. Un archivo vectorial es un archivo .geojson, .json, .gpkg o .shp.
    *   -   **Selecciona un Asset**
        -   Asset de GEE
        -   Una imagen de GEE, elegida de la lista de tus assets de imagen o ingresada con su ID completo. Las tablas no aparecen en la lista: una variable que viene de un asset de GEE es un ráster.
    *   -   **Banda**
        -   Archivo ráster y asset de GEE
        -   Se muestra solo cuando el ráster tiene dos bandas o más: una variable usa una sola banda. El campo empieza en la primera banda. Un ráster de una sola banda se usa tal cual.
    *   -   **Escala (m, opcional)**
        -   Asset de GEE
        -   El tamaño de píxel, en metros, que se usa cuando se descarga el asset. Si se deja vacío, el asset se descarga a 30 m.
    *   -   **Año (opcional)**
        -   Todos los tipos
        -   El año de una capa temporal, para que el mismo nombre se pueda añadir una vez por año. Déjalo vacío en una capa estática.
    *   -   **Tipo de ráster**
        -   Archivo ráster y asset de GEE
        -   **Continuo** para valores medidos o **Categórico** para clases y máscaras 0/1. Valor predeterminado: **Categórico**.
    *   -   **Método de rasterización**
        -   Archivo vectorial
        -   Cómo las entidades se convierten en píxeles durante la armonización: ``binary`` da 1 donde hay una entidad y 0 en el resto; ``unique`` da un valor por entidad. Valor predeterminado: ``binary``.
    *   -   **Parámetros de visualización**
        -   Todos los tipos
        -   Un panel plegado con los colores de la capa en el mapa (consulta `Parámetros de visualización <risk-variables-vis_>`_).

En cuanto se elige un ráster, la aplicación lee sus bandas ("Leyendo las bandas…"). **Añadir** permanece deshabilitado mientras se leen, y también si no se pueden leer ("No se pudieron leer las bandas: …").

Un archivo local se usa donde está: la aplicación no lo copia al proyecto. Un asset de GEE se añade con el estado "pendiente" y se descarga como una capa predefinida, recortado al AOI.

.. tip::

    No hace falta que una variable esté en la grilla, la extensión o el sistema de referencia de coordenadas del proyecto. El paso `Armonización <risk-harmonization_>`_ alinea todas las capas.

.. _risk-variables-vis:

Parámetros de visualización
^^^^^^^^^^^^^^^^^^^^^^^^^^^

El panel **Parámetros de visualización** define cómo se dibuja una capa en el mapa y en su leyenda. Nunca cambia los datos. Sus campos dependen del tipo de ráster, y una vista previa de la leyenda cierra el panel.

.. shot: variables-vis-continuous | The Add Variable dialog for a User variable of type Local raster file with Raster type = Continuous and the Visualization parameters panel open: Colour ramp (low to high) = Viridis with its colour bar, the Invert ramp switch, Min and Max filled in after Stretch to the layer's values (2–98 %), the hint under that button, and the gradient legend preview with its three ticks. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/variables-vis-continuous.png
    :alt: Los campos de visualización de una capa continua

En una capa continua:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Opción
        -   Qué hace
    *   -   **Rampa de color (de bajo a alto)**
        -   Los colores desde el valor más bajo hasta el más alto: **Escala de grises** (predeterminada en tus propias capas), **Azules**, **Verdes**, **Naranjas**, **Frío a cálido**, **Viridis**, **Terreno**, **Calor** o **Magma**. Una capa predefinida cuya rampa propia no es ninguna de estas también la ofrece, primera en la lista, como **Predeterminado**.
    *   -   **Invertir rampa**
        -   Invierte la rampa.
    *   -   **Mín** y **Máx**
        -   Los valores en los dos extremos de la rampa. Deja ambos vacíos para que la aplicación ajuste la rampa a los valores propios de la capa. Completa ambos o ninguno, con **Mín** menor que **Máx**.
    *   -   **Ajustar a los valores de la capa (2–98 %)**
        -   Solo en tus propias capas. Lee los percentiles 2 y 98 de la capa (en un asset de GEE, sobre el AOI) y los escribe en **Mín** y **Máx**.

En una capa categórica, el panel lista las clases, una fila por valor:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Opción
        -   Qué hace
    *   -   **Buscar las clases en la capa**
        -   Solo en tus propias capas. Lista los valores encontrados en una muestra de la capa (en un asset de GEE, sobre el AOI). Las clases que ya están en la lista conservan su color, su etiqueta y su visibilidad. Un valor poco frecuente puede pasar inadvertido: añádelo a mano. En un archivo vectorial con el método ``unique``, el botón lista una clase por entidad, en el orden del archivo, con el nombre tomado de la primera columna de texto del archivo.
    *   -   Cuadro de color
        -   Abre un selector de color para la clase.
    *   -   **Etiqueta**
        -   El nombre de la clase en la leyenda.
    *   -   Icono de ojo
        -   Oculta o muestra la clase. Una clase oculta se dibuja transparente, al igual que todo valor que no esté en la lista. Al menos una clase debe permanecer visible.
    *   -   Icono de cruz
        -   Quita la clase de la lista.
    *   -   **Añadir un valor**
        -   Añade una clase para el número entero ingresado (selecciona el icono de más o presiona la tecla Enter).
    *   -   **Paleta**
        -   Vuelve a colorear todas las clases con una paleta: **Set1**, **Set2**, **Tab10** o **Paired**.

Una capa categórica contiene como máximo 50 clases. Una capa propia nueva empieza con dos clases, 0 (**Ausente**) y 1 (**Presente**). En un archivo vectorial con el método ``binary``, la clase 0 empieza oculta, de modo que solo las entidades se dibujan sobre el mapa base. Un archivo vectorial con el método ``unique`` empieza sin ninguna clase y se puede añadir así: entonces se dibuja con colores automáticos.

En una capa predefinida, el panel empieza con los colores propios del catálogo. En cuanto un campo difiere de ellos, el título del panel indica "Parámetros de visualización (modificados)", y **Restablecer estilo predeterminado** restaura el estilo del catálogo. La capa **Subjurisdicción (FAO GAUL)** no tiene campos: "Los colores se asignan al azar, uno por valor."

.. _risk-variables-download:

Descargar las variables
^^^^^^^^^^^^^^^^^^^^^^^

Una capa de GEE, sea predefinida o un asset propio, debe descargarse antes de poder armonizarla. Para descargar:

-   una variable, selecciona **Descargar** en su fila; o
-   todas las variables que todavía no se han descargado, selecciona el botón que está debajo de la tabla, por ejemplo **Descargar 2 pendientes**.

El número del botón cuenta las variables con estado "pendiente" cuya descarga no ha comenzado. Mientras hay descargas en ejecución, el botón aparece delineado y muestra un reloj de arena. Aun así inicia las variables que todavía no se están descargando. Cuando todas las variables pendientes ya se están descargando, indica **Descargar** y no hace nada. El botón desaparece cuando todas las variables son locales.

.. shot: variables-download | The Variables step of the demo project while the bulk download of its ten variables runs: the rows being downloaded with the status "running" and an hourglass in place of their Download button, their Edit and Delete icons greyed, the outlined bulk button with its hourglass, and the task notification "Downloading layer …/10: '…'" with its tile count "'…' — tile …/…". Crop to the Workflow panel plus the notification.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/variables-download.png
    :alt: Dos variables en descarga, con su notificación de progreso

Qué hace una descarga:

-   GEE construye la capa y la recorta al AOI. La aplicación la obtiene tesela por tesela y escribe un GeoTIFF por variable en la carpeta ``data_raw`` del proyecto, con el nombre de la clave de la variable (por ejemplo ``forest_tmf_2010.tif``).
-   El archivo está en coordenadas geográficas (EPSG:4326). Su tamaño de píxel es de 30 m, excepto en las capas cuya fuente es más gruesa (por ejemplo unos 463 m para el área quemada de MODIS y unos 11 km para ERA5-Land) y en un asset propio con una **Escala (m, opcional)**.
-   Los rásteres se exportan de uno en uno. Una descarga iniciada mientras otra se ejecuta espera su turno.
-   Una vez escrito su archivo, la variable se convierte en un ráster local: su fila indica "raster · local" y "listo". El proyecto se guarda.

Una notificación sigue el trabajo: "Descargando capas de GEE" en una descarga masiva o "Descargando la capa '(nombre)'" en una fila, y luego, para cada capa, "Descargando la capa 1/3: '(nombre)'", sus teselas ("'(nombre)' — tesela 3/12") y, cuando espera detrás de otra descarga, "'(nombre)' — en cola, esperando a que termine otra descarga".

En una descarga masiva, una capa que falla no detiene a las demás: las capas descargadas antes y después de ella se conservan, y la notificación termina con "La descarga falló: …" y el motivo.

Si ya hay en el proyecto un archivo con el nombre de la variable (por ejemplo después de eliminar la variable sin borrar su archivo), la aplicación pregunta primero, en el cuadro de diálogo **Esta capa ya está descargada** o **Algunas capas ya están descargadas**. El cuadro de diálogo lista cada archivo con su tamaño y su fecha:

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Botón
        -   Qué hace
    *   -   **Volver a descargar**
        -   Descarga de nuevo y reemplaza los archivos.
    *   -   **Conservar existentes**
        -   Usa los archivos tal como están y descarga solo las demás capas.
    *   -   **Cancelar**
        -   No inicia nada.

.. _risk-variables-subj:

El aviso de subjurisdicción
"""""""""""""""""""""""""""

La capa **Subjurisdicción (FAO GAUL)** da a cada unidad administrativa un número, a partir de 1. Cuando se descarga, la aplicación cuenta las unidades del AOI:

-   Hasta 254 unidades, la capa se guarda como ráster de 8 bits y no se muestra nada.
-   A partir de 255 unidades, la capa se guarda como ráster de 16 bits para que cada unidad conserve su propio valor, y una advertencia lo indica: "(nombre): (n) unidades administrativas, guardado como ráster de 16 bits para que cada unidad conserve su propio valor."
-   Por encima de 999 unidades, la advertencia añade que la estratificación JNR distingue como máximo 999 unidades: "usa el nivel de provincia o una AOI más pequeña para los modelos JNR." Para seguirla, añade la capa de nuevo con **Nivel administrativo** en **Provincia (nivel 1)**, o trabaja con un AOI más pequeño.

.. _risk-variables-map:

Mostrar una variable en el mapa
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Selecciona **Mostrar en el mapa** en una fila para dibujar la variable. El botón muestra un reloj de arena mientras la capa se carga y luego se convierte en **Quitar del mapa**. Puede haber varias variables en el mapa a la vez.

-   Una capa de GEE con estado "pendiente" la dibuja GEE, antes de cualquier descarga. Es la forma más rápida de revisar una capa y sus parámetros.
-   Un ráster local se dibuja a partir de su archivo.
-   Un archivo vectorial local se dibuja como contornos, con los colores de sus clases.

Una variable ráster añade su leyenda al mapa: un recuadro de color por clase en una capa categórica, o una barra de color con su valor más bajo y más alto en una continua, con la unidad cuando el catálogo la conoce (por ejemplo metros para la altitud). Una capa dibujada con colores al azar, como las subjurisdicciones, lleva la marca "Categórico — colores asignados al azar". Una variable vectorial no tiene leyenda.

Los colores son los de los `Parámetros de visualización <risk-variables-vis_>`_ de la variable. Una capa propia que no los tiene se dibuja en blanco y negro (categórica) o en tonos de gris ajustados a sus valores (continua).

Abrir otro proyecto vacía el mapa.

.. _risk-variables-edit:

Editar una variable
^^^^^^^^^^^^^^^^^^^

Selecciona **Editar** en una fila para abrir el cuadro de diálogo **Editar variable**. Es el cuadro de diálogo **Añadir variable**, completado con los ajustes de la variable, y su botón indica **Guardar**. Una capa predefinida ya descargada se abre en su formulario del catálogo, con sus parámetros.

Lo que hace **Guardar** depende de lo que haya cambiado:

.. list-table::
    :header-rows: 1
    :widths: 35 65

    *   -   Cambio
        -   Efecto
    *   -   Nada
        -   El cuadro de diálogo se cierra. La variable queda intacta.
    *   -   Solo los **Parámetros de visualización**
        -   Se guardan los colores nuevos. Los archivos y la copia armonizada se conservan, y una capa que está en el mapa se vuelve a dibujar.
    *   -   Cualquier otra cosa (la capa, un parámetro, el año, el nombre, el archivo, el asset, la banda, la escala, el tipo de ráster o el método de rasterización)
        -   La variable se construye de nuevo. Una capa de GEE vuelve al estado "pendiente" y hay que descargarla de nuevo. Su copia armonizada se descarta, así que la variable debe armonizarse de nuevo. Su capa se quita del mapa.

.. attention::

    Si la variable editada es la fuente del ráster de referencia, el ráster de referencia se restablece, y la aplicación advierte: "El ráster de referencia se restableció porque su capa fuente '(nombre)' cambió — volvé a configurarlo en el paso Armonización."

Los detalles de una variable (sus parámetros, si usa los colores del catálogo, su grilla y la ruta de su archivo) los muestra el botón **Detalles** del paso `Armonización <risk-harmonization_>`_, no este paso.

.. _risk-variables-remove:

Eliminar una variable
^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-remove | The "Remove variable?" dialog for the downloaded altitude variable: the message "Remove 'altitude' from this project? This cannot be undone.", the unticked checkbox "Also delete the file from disk (… MB)", the file path data_raw/altitude.tif under it, and the Cancel and Remove buttons. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/variables-remove.png
    :alt: El cuadro de diálogo Eliminar variable con su casilla para borrar el archivo

Para eliminar una variable:

1.  Selecciona **Eliminar** en su fila. Se abre el cuadro de diálogo **¿Eliminar variable?**.
2.  Opcional: marca "Eliminar también el archivo del disco (tamaño)" para borrar también el archivo de la variable. El cuadro de diálogo lista los archivos afectados.
3.  Selecciona **Eliminar**.

La variable sale de la lista y del mapa, y el proyecto se guarda de inmediato. No se puede deshacer.

La casilla nunca viene marcada, y solo se ofrece cuando marcarla borraría algo:

-   En una capa descargada, borra el GeoTIFF de la carpeta ``data_raw`` del proyecto y los archivos que lo acompañan. La aplicación confirma: "Se eliminaron 1 archivo(s) del disco (…)." Sin la marca, el archivo se queda, y la aplicación lo vuelve a encontrar si la misma variable se añade y se descarga más adelante.
-   Un archivo que está fuera de la carpeta del proyecto, como un archivo ráster o vectorial propio, nunca se borra. El cuadro de diálogo lo indica: "El archivo está fuera de la carpeta de este proyecto (…) y se conservará: solo se eliminan los archivos creados por la aplicación."
-   Un archivo que también usa otra variable del proyecto se conserva: "El archivo también lo usa '(nombre)' y se conservará."
-   Una capa con estado "pendiente" no tiene archivo, así que el cuadro de diálogo no muestra ninguna casilla.

Si la variable es la fuente del ráster de referencia, el cuadro de diálogo añade "Es la fuente del ráster de referencia, por lo que el ráster de referencia también se eliminará.", y después de la eliminación hay que definir de nuevo el ráster de referencia en el paso `Armonización <risk-harmonization_>`_.

Mensajes frecuentes
^^^^^^^^^^^^^^^^^^^

"Seleccioná una variable de la lista."
    Se seleccionó **Añadir** con **Fuente** en **Predefinida** y sin ninguna capa elegida. Elige una capa en **Variable**.

"El año es obligatorio para esta variable."
    La capa es temporal. Elige un **Año**.

"(campo): elige un año de la lista."
    Un **Año inicial**, un **Año final** o el **Año** está vacío, o no se ofrece para los ajustes actuales. Elígelo de nuevo en su lista.

"El año final debe ser posterior al año inicial."
    Elige un **Año final** posterior al **Año inicial**.

"(campo) debe ser un número entero entre (mín) y (máx)."
    Un parámetro numérico está vacío, no es un número entero o está fuera de rango. Ingresa un valor dentro del rango indicado.

"Selecciona al menos una opción para (campo)."
    Un parámetro con varias opciones no tiene ninguna seleccionada. Selecciona al menos una.

"Sin datos para (año): esta capa necesita datos de (inicio) a (fin) y la fuente elegida cubre de (primero) a (último). Elige otro año, período o fuente."
    El conjunto de datos no cubre el período solicitado. Elige otro **Año**, otro **Período** u otra fuente en **Parámetros avanzados**.

"NASA FIRMS no tiene potencia radiativa del fuego. Elige MODIS o VIIRS como fuente, u otra medida."
    En los focos de fuego activo, cambia la **Fuente** en **Parámetros avanzados**, o la **Medida**.

"MapBiomas (región) tiene esta capa de (primero) a (último)."
    El año está fuera de la colección de esa región. Elige un año dentro del rango, u otra **Región MapBiomas**.

"Solo el (n)% del AOI está dentro de MapBiomas (región) (se necesita al menos el 95%). Elige la región de MapBiomas que contiene el AOI."
    Se muestra cuando se descarga una capa de MapBiomas. Edita la variable y elige la región que contiene el AOI. Si ninguna región lo contiene, la capa no se puede usar para este AOI.

"El nombre de la variable es obligatorio."
    Ingresa un **Nombre** para tu propia variable.

"No se pudieron leer las bandas: (error)"
    No se pudo abrir el archivo ráster o el asset de GEE. Comprueba que el archivo sea un ráster válido, o que el asset exista y esté compartido con tu cuenta de GEE, y luego elígelo de nuevo.

"Mín y Máx deben ser números, Mín menor que Máx, o ambos vacíos."
    En **Parámetros de visualización**, completa tanto **Mín** como **Máx**, o vacía ambos.

"Busca las clases o añade un valor."
    Una capa categórica no tiene ninguna clase en la lista. Selecciona **Buscar las clases en la capa**, o ingresa un valor en **Añadir un valor**.

"Muestra al menos una clase."
    Todas las clases están ocultas. Selecciona el icono de ojo de al menos una clase.

"Introduce un número entero que no esté ya en la lista."
    El valor ingresado en **Añadir un valor** no es un número entero, o ya está en la lista.

"Esta capa tiene valores no enteros: cambia su tipo de ráster a continuo."
    **Buscar las clases en la capa** encontró valores decimales. Pon **Tipo de ráster** en **Continuo**.

"Más de 50 valores: esta capa parece continua."
    **Buscar las clases en la capa** encontró más valores de los que una capa categórica puede listar. Pon **Tipo de ráster** en **Continuo**, o lista a mano los valores que se van a dibujar.

"Más de 50 entidades: la capa se dibuja con colores automáticos."
    Un archivo vectorial con el método ``unique`` tiene más entidades de las que admite la lista de clases. Aun así, la variable se puede añadir.

"Solo se encontraron 0 y 1: 0 empieza oculto (transparente). Haz clic en su ojo para dibujarlo."
    No es un error. Selecciona el icono de ojo de la clase 0 para dibujarla también.

"'(clave)' ya existe — al crearlo se reemplazará."
    Ya hay en el proyecto una variable con el mismo nombre y el mismo año. Cambia el nombre, el año o un parámetro para conservar ambas, o confirma el reemplazo.

"La descarga falló: (error)"
    La descarga de una capa se detuvo. El motivo sigue al mensaje. Las capas descargadas antes del fallo se conservan. Corrige la causa cuando el mensaje la indique (por ejemplo una región de MapBiomas) y luego selecciona **Descargar** de nuevo.

"El ráster de referencia se restableció porque su capa fuente '(nombre)' cambió — volvé a configurarlo en el paso Armonización."
    La variable a partir de la cual se construyó el ráster de referencia fue editada o reemplazada. Define de nuevo el ráster de referencia en el paso `Armonización <risk-harmonization_>`_.

"El ráster de referencia se restableció porque su capa fuente '(nombre)' fue eliminada — volvé a configurarlo en el paso Armonización."
    Lo mismo, después de eliminar la variable.

"No se pudo alternar '(clave)' en el mapa: (error)"
    No se pudo dibujar la capa. El motivo sigue al mensaje.

"No se pudieron eliminar los archivos: (error)"
    La variable se eliminó del proyecto, pero su archivo no se pudo borrar. El motivo sigue al mensaje.

"No hay proyecto activo — completá el paso de AOI primero."
    No hay ningún proyecto abierto. Selecciona un área en el paso `Área de interés <risk-aoi_>`_, o abre un proyecto.

.. _risk-harmonization:

Armonización
------------

Las variables de origen provienen de lugares distintos: cada una tiene su propio sistema de referencia de coordenadas (SRC), tamaño de píxel y extensión, y algunas son archivos vectoriales. Un modelo solo puede leer capas que se superponen píxel a píxel. El paso **Armonización** lleva todas las variables de origen a una sola cuadrícula, la *cuadrícula de referencia*: el mismo SRC, el mismo tamaño de píxel y la misma extensión. Los rásteres se reproyectan y se remuestrean sobre ella, y las capas vectoriales se rasterizan sobre ella. Los resultados son las *variables armonizadas* que usan los pasos siguientes.

Abre el paso **Armonización** del panel **Flujo de trabajo**. Permanece bloqueado hasta que el proyecto tiene una variable: "Agregá al menos una variable primero" (consulta `Variables <risk-variables_>`_). Después, el paso cuenta los rásteres armonizados y derivados del proyecto, por ejemplo "3 rásteres".

El paso se lee de arriba abajo:

-   una línea de ayuda con un icono de información, que abre **Sobre la armonización**;
-   el botón **REFERENCIA**, que indica la cuadrícula de referencia y abre su formulario;
-   la lista **Variables**, con una fila por variable de origen y su estado de armonización; y
-   el botón **Armonizar N pendientes**, visible mientras al menos una capa necesite armonizarse.

.. shot: harmonization-list | The Harmonization step of the demo project martinique after the harmonization: the REFERENCE button reading "forest_tmf · EPSG:5490 · 30 m", the Variables (10) list with forest_tmf 2001 (with its "ref" chip), 2010 and 2020, subj, altitude, slope, roads, rivers, towns (2010) and protected_area, all "ready" with their map, details and delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/harmonization-list.png
    :alt: El paso Armonización con la cuadrícula de referencia definida y la mayoría de las variables armonizadas

.. _risk-harmonization-reference:

La cuadrícula de referencia
^^^^^^^^^^^^^^^^^^^^^^^^^^^

La cuadrícula de referencia se define a partir de un ráster del proyecto, el *ráster de referencia*, transformado al SRC y al tamaño de píxel que elijas. La copia transformada fija las tres propiedades que comparten después todas las capas armonizadas: el SRC, el tamaño de píxel y la extensión.

Mientras no se defina una referencia, el botón **REFERENCIA** es naranja y muestra "Sin definir — elegí un ráster y un CRS", y no se puede armonizar nada. Una vez definida, resume la elección, por ejemplo "forest_tmf · EPSG:5490 · 30 m".

Definir la referencia
"""""""""""""""""""""

.. shot: harmonization-reference | The "Reference & projection" dialog of the demo project: Reference raster = forest_tmf_2001, EPSG = EPSG:32620 (filled by the crosshairs icon, with its tooltip "Suggest the UTM zone of the reference raster" visible), Resolution (m) = 30, and the Cancel and Set reference buttons.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/harmonization-reference.png
    :alt: El cuadro de diálogo Referencia y proyección con un ráster, un código EPSG y una resolución

1.  Selecciona el botón **REFERENCIA**. Se abre el cuadro de diálogo **Referencia y proyección**.
2.  Elige el **Ráster de referencia**. Elige la capa cuyo detalle espacial importa más, normalmente la capa de cobertura forestal de la que se deriva el objetivo de deforestación.
3.  Ingresa el código **EPSG** del SRC de análisis, o selecciona el icono de mira del campo para completar la zona Universal Transversal de Mercator (UTM) del ráster.
4.  Revisa la **Resolución (m)**.
5.  Selecciona **Fijar referencia**. El cuadro de diálogo se cierra y el botón muestra "Estableciendo la cuadrícula de referencia…" mientras se transforma el ráster. El formulario no se puede abrir y no se puede armonizar nada hasta que termine la transformación.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Opción
        -   Qué hace
    *   -   **Ráster de referencia**
        -   El ráster que define la cuadrícula. La lista contiene todas las variables ráster del proyecto, con el nombre que tienen en el proyecto (una capa con año termina con él, por ejemplo ``forest_tmf_2010``). Las variables vectoriales no aparecen. El ráster debe estar en el disco: una capa que sigue en la nube debe descargarse antes en `Variables <risk-variables_>`_. Sin valor por defecto.
    *   -   **EPSG**
        -   El SRC de la cuadrícula, como código EPSG con o sin su prefijo (``5490`` o ``EPSG:5490``). Vacío por defecto: elegir un ráster nunca lo completa. El icono de mira ("Sugerir la zona UTM del ráster de referencia") lee el ráster y escribe el código de su zona UTM, que aún puedes editar. Usa un SRC proyectado en metros.
    *   -   **Resolución (m)**
        -   El tamaño de píxel de todas las capas armonizadas. Debe ser un número mayor que cero. 30 por defecto. Cuando se elige un ráster, el campo toma el tamaño de píxel propio de esa capa, redondeado al metro; sigue siendo editable.

Con un SRC geográfico (por ejemplo EPSG:4326), el formulario muestra "… es un sistema geográfico, por lo que el tamaño de píxel se interpreta en grados, no en metros. Normalmente conviene un sistema proyectado como UTM." Es solo un consejo: la referencia se puede definir igualmente.

El ráster de referencia se transforma con el método de remuestreo de su tipo de ráster (vecino más cercano para una capa categórica, bilineal para una continua). En la lista **Variables**, su fila lleva el chip **ref**. El ráster de referencia es una variable de origen como las demás: su propia fila también debe armonizarse.

Cambiar la referencia
"""""""""""""""""""""

Para cambiar el ráster, el SRC o el tamaño de píxel, vuelve a abrir el formulario desde el botón **REFERENCIA**: muestra la elección actual. Selecciona **Fijar referencia** para aplicar la nueva.

Una referencia nueva desplaza la cuadrícula, por lo que las capas armonizadas sobre la anterior ya no encajan:

-   Cada fila cuya capa armonizada no está en la nueva cuadrícula vuelve a "pendiente", y **Armonizar N pendientes** la cuenta de nuevo. Los archivos antiguos permanecen en el disco hasta que la capa se armoniza otra vez, lo que los sobrescribe.
-   La capa armonizada de esas filas ya no se puede agregar al mapa ni eliminar hasta que se armonice de nuevo.
-   Las `capas derivadas <risk-derived_>`_ no se actualizan: siguen "listo" sobre la cuadrícula anterior. Créalas de nuevo una vez armonizadas sus entradas.
-   Los conjuntos de datos, las muestras y los modelos construidos sobre la cuadrícula anterior tampoco se actualizan.

.. attention::

    Define la referencia antes de armonizar un proyecto grande, y cámbiala solo cuando sea necesario: cada capa debe armonizarse de nuevo, y cada capa derivada debe crearse otra vez.

Editar en `Variables <risk-variables_>`_ la variable de origen en la que se basa la referencia borra la referencia: "El ráster de referencia se restableció porque su capa fuente '…' cambió — volvé a configurarlo en el paso Armonización."

.. _risk-harmonization-list:

La lista de variables
^^^^^^^^^^^^^^^^^^^^^

La lista **Variables** tiene una fila por cada variable de origen que el paso procesa: todos los rásteres y todas las variables vectoriales activas.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Parte de la fila
        -   Descripción
    *   -   **Nombre**
        -   El nombre de la variable, el chip **ref** en el ráster de referencia y, bajo el nombre, su tipo y origen: "raster" o "vector", y luego **local** (el archivo está en el disco) o **nube** (la capa sigue en Google Earth Engine (GEE)).
    *   -   **Año**
        -   El año de una variable que lo tiene; de lo contrario, vacío.
    *   -   **Estado**
        -   El estado de armonización de la fila (ver más abajo).
    *   -   **Armonizar**
        -   Armoniza solo esta variable. Aparece en cada fila que no está "listo"; disponible en las filas "pendiente" y "sin descarga" una vez definida la referencia.
    *   -   **Mostrar en el mapa** / **Quitar del mapa**
        -   Agrega la capa armonizada al mapa, o la quita. La capa se nombra con el prefijo ``[H]`` en la lista de capas del mapa, y su leyenda se agrega con ella. Disponible en las filas "listo"; en las demás filas, solo se puede quitar una capa que ya está en el mapa.
    *   -   **Detalles**
        -   Abre los detalles de la fila (consulta `El cuadro de diálogo Detalles <risk-harmonization-details_>`_). Siempre disponible.
    *   -   **Eliminar**
        -   Elimina la capa armonizada (consulta `Eliminar una capa armonizada <risk-harmonization-remove_>`_). Disponible en las filas "listo".

Los valores de estado:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Estado
        -   Significado
    *   -   "listo"
        -   La variable está armonizada sobre la cuadrícula de referencia actual.
    *   -   "pendiente"
        -   La variable necesita armonizarse: nunca se armonizó, no hay referencia definida, la referencia cambió, la variable se editó en `Variables <risk-variables_>`_, su tipo de ráster o su método de rasterización ya no coincide con la capa armonizada, o la capa es categórica y fue armonizada por una versión de la aplicación que no guardaba sus categorías.
    *   -   "sin descarga"
        -   La variable sigue en la nube. Al armonizarla, primero se descarga.
    *   -   "en ejecución"
        -   Una ejecución está trabajando en la variable.
    *   -   "comprobando…"
        -   La aplicación está leyendo los archivos para decidir. Esto solo ocurre en proyectos armonizados con una versión anterior de la aplicación; mientras tanto, bajo la lista se muestra "Comprobando qué capas necesitan armonización…".

Cómo se armonizan las variables
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/harmonization.gif
    :alt: Una cuadrícula de referencia cae sobre un ráster categórico, un ráster continuo y líneas vectoriales; las celdas categóricas copian la clase más cercana, las continuas mezclan los valores y las celdas que cruzan las líneas toman un solo valor; los tres resultados se apilan, alineados celda por celda

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Variable
        -   Tratamiento
    *   -   Ráster categórico
        -   Se reproyecta sobre la cuadrícula de referencia con remuestreo por vecino más cercano, para que no se invente ningún valor de clase nuevo. Después se leen los valores distintos del resultado y se guardan como las categorías de la capa, que el entrenamiento de modelos necesita.
    *   -   Ráster continuo
        -   Se reproyecta sobre la cuadrícula de referencia con remuestreo bilineal.
    *   -   Vector, **Método de rasterización** binary
        -   Se reproyecta al SRC de referencia y se graba sobre la cuadrícula: 1 donde hay una entidad, 0 en el resto. El resultado se registra como capa continua.
    *   -   Vector, **Método de rasterización** unique
        -   Se reproyecta al SRC de referencia y se graba sobre la cuadrícula con un valor por entidad, numeradas desde 1 en el orden del archivo, y 0 en el resto. El resultado es una capa categórica. El archivo puede contener como máximo 255 entidades.

El tipo de ráster y el método de rasterización son propiedades de la variable de origen, definidas en `Variables <risk-variables_>`_. Un ráster conserva su propio tipo de dato. Una variable vectorial inactiva no se armoniza y no tiene fila.

Armonizar las variables
^^^^^^^^^^^^^^^^^^^^^^^

Para armonizar todo lo que lo necesita:

1.  Define la referencia (consulta `La cuadrícula de referencia <risk-harmonization-reference_>`_).
2.  Selecciona **Armonizar N pendientes** bajo la lista. El número cuenta las filas que están "pendiente", "sin descarga" o "comprobando…".
3.  Espera a que termine la ejecución. El botón y las filas en las que trabaja muestran un reloj de arena, y la tarea "Armonizando variables" informa del progreso (consulta `La ventana de la aplicación <risk-window_>`_). Puedes seguir usando los demás pasos.

La ejecución primero descarga todas las variables que siguen en la nube, luego comprueba cada capa en el disco y procesa solo las que lo necesitan: primero los rásteres y después los vectores. Una capa que ya está sobre la cuadrícula de referencia se omite. Un archivo de origen más reciente que su capa armonizada (por ejemplo, descargado de nuevo) se armoniza otra vez, aunque su fila indicara "listo". Cada capa se guarda en el proyecto en cuanto termina, de modo que una ejecución que falla conserva las capas terminadas antes del fallo.

Para armonizar una sola variable, selecciona el icono **Armonizar** de su fila. Solo esa variable se descarga, si hace falta, y se armoniza; su tarea lleva su nombre, por ejemplo "Armonizando forest_tmf_2010".

Solo trabaja una ejecución a la vez: mientras se ejecuta, los demás iconos **Armonizar** no están disponibles. Cuando todas las filas están "listo", el botón **Armonizar N pendientes** desaparece.

Para armonizar de nuevo una capa "listo", elimina su capa armonizada (consulta `Eliminar una capa armonizada <risk-harmonization-remove_>`_): su fila vuelve a "pendiente".

.. note::

    Armoniza de nuevo cada vez que agregues o edites una variable de origen. Solo se procesan las capas nuevas o editadas.

.. _risk-harmonization-details:

El cuadro de diálogo Detalles
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Selecciona el icono **Detalles** de una fila para abrir un cuadro de diálogo de solo lectura titulado con el nombre y el año de la capa. Ciérralo con **Cerrar**.

.. shot: harmonization-details | The details dialog of the harmonized forest_tmf 2010 row of the demo project, titled "Layer details — forest_tmf (2010)", with Source layer, the catalogue parameters, Visualization parameters, Target CRS = EPSG:5490, Resolution = 30.0, Resampling method = nearest, Matches the current reference grid = Yes, Processing steps = reprojected_matched and File path.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/harmonization-details.png
    :alt: El cuadro de diálogo de detalles de una capa armonizada

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Campo
        -   Contenido
    *   -   **Capa de origen**
        -   La variable de origen a partir de la cual se crea la capa.
    *   -   Parámetros
        -   Para una variable predefinida, un campo por cada parámetro con el que se agregó.
    *   -   **Parámetros de visualización**
        -   Para una variable predefinida: **Predeterminado del catálogo** o **Personalizado**.
    *   -   **SRC de destino** y **Resolución**
        -   El SRC y el tamaño de píxel de la capa armonizada.
    *   -   **Método de remuestreo**
        -   El método con el que se remuestreó la capa. Antes de armonizar la capa, el método que se usará, por ejemplo "Vecino más cercano (por defecto para categórico)". Vacío ("—") para un vector, que se rasteriza, no se remuestrea.
    *   -   **Coincide con la cuadrícula de referencia actual**
        -   **Sí** cuando la capa está sobre la cuadrícula actual, **No** cuando la referencia cambió desde entonces, o el motivo por el que la capa está desactualizada: "Desactualizada: el tipo de ráster cambió desde que se armonizó" o "Desactualizada: faltan sus categorías (armonizada con una versión anterior)".
    *   -   **Pasos de procesamiento**
        -   "Reproyección a la cuadrícula de referencia" para un ráster, "Rasterización" para un vector.
    *   -   **Ruta del archivo**
        -   El archivo armonizado en el disco.

Un campo sin nada que mostrar indica "—", como ocurre con la mayoría antes de armonizar la variable.

.. _risk-harmonization-remove:

Eliminar una capa armonizada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Selecciona el icono **Eliminar** de una fila "listo". Se abre el cuadro de diálogo **¿Eliminar la variable armonizada?**.
2.  Para borrar también el ráster, selecciona la casilla **Eliminar también el archivo del disco (…)**, que indica el tamaño (**Eliminar también los N archivos del disco (…)** cuando la capa tiene varios archivos). Los archivos afectados se enumeran bajo el mensaje. Sin ella, el archivo permanece en el disco y se sobrescribe la próxima vez que se armonice la variable.
3.  Selecciona **Eliminar**, o **Cancelar** para conservar la capa.

La capa sale del proyecto, del mapa y de la leyenda, y su fila vuelve a "pendiente". La variable de origen no se modifica. Cualquier conjunto de datos, muestra o modelo que use la capa debe construirse de nuevo.

Cuando el archivo no se puede borrar, el cuadro de diálogo no tiene casilla e indica el motivo: "El archivo también lo usa '…' y se conservará." (otra variable o la referencia apunta al mismo archivo) o "El archivo está fuera de la carpeta de este proyecto (…) y se conservará: solo se eliminan los archivos creados por la aplicación."

Qué se escribe en el disco
^^^^^^^^^^^^^^^^^^^^^^^^^^

Todos los archivos son GeoTIFF en la carpeta del proyecto (consulta `Proyecto <risk-project_>`_):

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Capa
        -   Archivo
    *   -   Ráster de referencia
        -   ``data/<name>_reprojected_<year>.tif``
    *   -   Ráster armonizado
        -   ``data/<name>_reprojected_matched_<year>.tif``
    *   -   Vector rasterizado
        -   ``data_raw/<name>_<year>.tif``

Una capa sin año no tiene la parte ``_<year>``. El archivo del proyecto registra cada capa armonizada con su cuadrícula, y se guarda después de cada capa.

Mensajes comunes
^^^^^^^^^^^^^^^^

"Añadí variables en el paso Variables primero."
    El proyecto no tiene ninguna variable de origen. Agrega al menos una en `Variables <risk-variables_>`_.

"Elegí un ráster de referencia."
    Se envió el formulario, o se seleccionó el icono de mira, sin **Ráster de referencia**. Elige uno.

"Ingresá un código EPSG para la grilla de análisis."
    El campo **EPSG** está vacío. Ingresa un código, o selecciona el icono de mira para obtener la zona UTM.

"… is not a coordinate system we can resolve. Enter an EPSG code such as 32618."
    El campo **EPSG** no contiene un código conocido. Corrígelo.

"El tamaño de píxel debe ser un número mayor que cero."
    Corrige el campo **Resolución (m)**.

"Descargá la capa en el paso Variables antes de calcular UTM automáticamente."
    El ráster elegido aún no tiene un archivo que leer. Descárgalo en `Variables <risk-variables_>`_ y luego selecciona de nuevo el icono de mira.

"Auto-UTM falló: …"
    No se pudo leer el ráster para encontrar su zona UTM. El mensaje termina con la causa. Aún puedes ingresar el código EPSG a mano.

"Ya se está estableciendo una cuadrícula de referencia — esperá a que termine y volvé a intentarlo."
    Se envió el formulario mientras todavía se transformaba una referencia anterior. Espera a que el botón **REFERENCIA** muestre la nueva cuadrícula y luego abre de nuevo el formulario.

"No se pudo configurar el ráster de referencia: …"
    No se pudo transformar el ráster; el mensaje termina con la causa. La referencia anterior, si la había, se conserva. Comprueba que el ráster está descargado (su fila indica **local**) y que su archivo aún existe.

"La armonización falló: …"
    La ejecución se detuvo en una capa; el mensaje termina con la causa. Las capas terminadas antes siguen "listo". Dos causas provienen de la propia aplicación:

    -   "Cannot rasterize with mode='unique': … features found, but unique mode only supports up to 255 unique values." Edita la variable vectorial en `Variables <risk-variables_>`_ y define su **Método de rasterización** como binary, o reduce el archivo a 255 entidades como máximo.
    -   "Reprojection of '…' produced an all-nodata raster (…) from a valid input (…). The output was not registered; re-run the processing step." La capa armonizada salió vacía y no se agregó al proyecto. Armoniza la variable de nuevo.

"Algunas capas categóricas se armonizaron antes de que la aplicación guardara sus categorías, que ahora necesita el entrenamiento de modelos: …. Vuelve a armonizarlas."
    Aparece bajo la lista en un proyecto creado con una versión anterior. Las capas que nombra están "pendiente": selecciona **Armonizar N pendientes**.

"El ráster de referencia se restableció porque su capa fuente '…' cambió — volvé a configurarlo en el paso Armonización."
    La variable de origen en la que se basa la referencia se editó en `Variables <risk-variables_>`_. Define la referencia de nuevo y luego armoniza.

"No se pudieron eliminar los archivos: …"
    La capa se eliminó del proyecto, pero su archivo no se pudo borrar. El mensaje termina con la causa.

"No se pudo alternar '…' en el mapa: …"
    La capa no se pudo agregar al mapa; el mensaje termina con la causa. Comprueba que su archivo aún existe, o armoniza la variable de nuevo.

.. _risk-derived:

Capas derivadas
---------------

Algunas de las capas que necesita un modelo de riesgo no son datos de origen: se calculan a partir de otras capas. El paso **Capas derivadas** las construye a partir de las variables armonizadas. Ofrece cuatro operaciones: dos *detecciones de cambios*, que comparan una capa en dos años (por ejemplo, el bosque perdido entre 2001 y 2010, el objetivo habitual de un modelo de deforestación), y dos *transformaciones de distancia*, que miden la distancia a un elemento (por ejemplo, la distancia al borde del bosque o al camino más cercano). Las capas derivadas están sobre la cuadrícula de referencia y se pueden usar en un `conjunto de datos <risk-dataset_>`_ como cualquier variable armonizada.

Abre el paso **Capas derivadas** del panel **Flujo de trabajo**. Permanece bloqueado hasta que se armoniza una variable: "Armonizá las variables primero" (consulta `Armonización <risk-harmonization_>`_). Después, el paso cuenta sus capas, por ejemplo "2 salidas".

El paso contiene una línea de ayuda con un icono de información, que abre **Sobre las operaciones de capas derivadas**, el botón **Nueva capa derivada** y la lista **Variables derivadas**.

.. shot: derived-list | The Derived layers step of the demo project: the New derived layer button and the Derived variables (7) list with loss_forest_tmf_2001_2010 and loss_forest_tmf_2010_2020 (no year), forest_tmf_edge (2001), forest_tmf_edge (2010), roads_dist, rivers_dist and towns_dist (2010), all "ready" with their map, details and delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/derived-list.png
    :alt: El paso Capas derivadas con cuatro capas listas y una en ejecución

.. _risk-derived-operations:

Las cuatro operaciones
^^^^^^^^^^^^^^^^^^^^^^

.. list-table::
    :header-rows: 1
    :widths: 28 36 36

    *   -   Operación
        -   Propósito
        -   Entradas
    *   -   **Pérdida — detección de cambios**
        -   Marca dónde algo presente en el año inicial ya no está en el año final, por ejemplo la deforestación entre dos años de cobertura forestal.
        -   Dos capas con año: la inicial y la final.
    *   -   **Ganancia — detección de cambios**
        -   Marca dónde algo ausente en el año inicial está presente en el año final, por ejemplo la regeneración.
        -   Dos capas con año: la inicial y la final.
    *   -   **Borde — distancia al borde de la máscara**
        -   Para cada píxel dentro de una máscara, la distancia al borde de la máscara. En una máscara de bosque, es la distancia al borde del bosque.
        -   Una capa armonizada o derivada.
    *   -   **Distancia — distancia a la máscara**
        -   Para cada píxel fuera de una máscara, la distancia al píxel más cercano de la máscara. Con caminos, ríos o poblados, es la distancia al camino, río o poblado más cercano.
        -   Una capa armonizada o derivada.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/derived.gif
    :alt: Un rectángulo de bosque en 2001 pierde una esquina y gana una franja en 2010; la capa de pérdida tiene datos dentro del bosque de 2001 y marca la esquina perdida, la capa de ganancia tiene datos fuera de él y marca la franja que volvió a crecer; la transformación de borde mide hacia dentro desde el borde del bosque, la de distancia hacia fuera desde los caminos y los poblados

Las cuatro esperan *máscaras de presencia*: capas donde 1 significa presente y 0 significa ausente. La aplicación no comprueba los valores de las entradas: elegir capas adecuadas depende de ti.

Detección de cambios: pérdida y ganancia
""""""""""""""""""""""""""""""""""""""""

Las dos entradas deben ser máscaras de presencia del mismo elemento en dos años distintos, de la misma fuente o de dos fuentes. La salida es una capa categórica con tres valores:

.. list-table::
    :header-rows: 1
    :widths: 16 42 42

    *   -   Valor
        -   Pérdida
        -   Ganancia
    *   -   1 (evento)
        -   Presente al inicio, ausente al final.
        -   Ausente al inicio, presente al final.
    *   -   0 (estable)
        -   Presente en ambos años.
        -   Ausente en ambos años.
    *   -   255 (sin datos)
        -   Todo lo demás: ausente al inicio, o sin datos en alguna de las dos capas.
        -   Todo lo demás: presente al inicio, o sin datos en alguna de las dos capas.

La salida se nombra según la operación, la entrada y los dos años: ``loss_forest_tmf_2001_2010``. Con entradas de dos nombres distintos, se conservan ambos: ``loss_<start>_<start year>_<end>_<end year>``. Una capa de cambio no lleva año propio.

Transformaciones de distancia: borde y distancia
""""""""""""""""""""""""""""""""""""""""""""""""

La entrada es una máscara de presencia. La salida es una capa continua de distancias en números enteros, medidas en las unidades del SRC de referencia (metros con un SRC proyectado):

-   **Borde — distancia al borde de la máscara** da, dentro de la máscara (valor 1), la distancia al píxel más cercano de valor 0. Los píxeles de valor 0 reciben 0.
-   **Distancia — distancia a la máscara** da, fuera de la máscara, la distancia al píxel más cercano de valor 1. Los píxeles de valor 1 reciben 0.

La salida se nombra según su entrada y la operación, ``forest_tmf_edge`` o ``roads_dist``, y conserva el año de su entrada: la lista muestra "forest_tmf_edge (2001)".

.. _risk-derived-create:

Crear una capa derivada
^^^^^^^^^^^^^^^^^^^^^^^

.. shot: derived-dialog-loss | The "New derived layer" dialog of the demo project with Operation = Loss — change detection and its hint, Start layer = forest_tmf_2001, End layer = forest_tmf_2010, the italic help text under them, the line "Will be created as 'loss_forest_tmf_2001_2010'." and the Cancel and Add buttons.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/derived-dialog-loss.png
    :alt: El cuadro de diálogo Nueva capa derivada configurado para una pérdida de bosque entre 2001 y 2010

1.  Selecciona **Nueva capa derivada**. Se abre el cuadro de diálogo del mismo nombre.
2.  Elige la **Operación**. Los campos que hay debajo cambian según la operación.
3.  Elige la capa o las capas de entrada.
4.  Revisa el nombre en la última línea: "Se creará como '…'." El nombre se construye a partir de las entradas y no se puede editar.
5.  Selecciona **Añadir**. El cuadro de diálogo se cierra y la capa aparece de inmediato en la lista con el estado "en ejecución".

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Opción
        -   Qué hace
    *   -   **Operación**
        -   Una de las `cuatro operaciones <risk-derived-operations_>`_. **Pérdida — detección de cambios** por defecto. Una indicación bajo el campo resume la operación elegida.
    *   -   **Capa inicial**
        -   Solo pérdida y ganancia. La máscara en el año más antiguo. La lista contiene las capas ráster armonizadas y derivadas que tienen año, en orden alfabético, nombradas con su año (por ejemplo ``forest_tmf_2001``). Sin valor por defecto.
    *   -   **Capa final**
        -   Solo pérdida y ganancia. La máscara en el año más reciente, de la misma lista. Debe ser otra capa, y su año debe ser posterior al de la capa inicial. Sin valor por defecto.
    *   -   **Variable armonizada**
        -   Solo borde y distancia. La máscara desde la que se mide. La lista contiene todas las capas armonizadas y derivadas del proyecto. Sin valor por defecto.

.. shot: derived-dialog-dist | The "New derived layer" dialog with Operation = Distance — distance to mask and its hint, Harmonized variable = roads with its hint "Input — a binary (0/1) mask, e.g. forest cover or roads.", and the line "Will be created as 'roads_dist'."

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/derived-dialog-dist.png
    :alt: El cuadro de diálogo Nueva capa derivada configurado para una distancia a caminos

Mientras las entradas estén incompletas o no sean válidas, la última línea indica "Selecciona entradas válidas para ver el nombre de salida.", y **Añadir** muestra el mismo mensaje en rojo en lugar de crear la capa. Para una pérdida o una ganancia, esto ocurre cuando las dos capas son la misma o cuando el año inicial no es anterior al año final.

El cuadro de diálogo se cierra con **Cancelar** o con la tecla Esc; seleccionar fuera de él no lo cierra. Cada apertura parte de un formulario vacío.

Se pueden calcular varias capas derivadas al mismo tiempo: abre de nuevo el cuadro de diálogo mientras otras se ejecutan. Solo la misma capa no se puede iniciar dos veces ("'…' ya se está creando.").

Crear una capa de nuevo
"""""""""""""""""""""""

Una capa derivada no se recalcula cuando cambian sus entradas. Después de armonizar de nuevo una entrada, o de cambiar la cuadrícula de referencia, la capa conserva el estado "listo" con su contenido anterior. Para actualizarla, créala de nuevo con la misma operación y las mismas entradas: el nombre es el mismo, así que la capa nueva reemplaza a la anterior.

-   Para una pérdida o una ganancia que ya existe, la aplicación pregunta antes, porque la capa suele ser el objetivo de un modelo: **¿Reemplazar existente?**, "'…' ya existe y será reemplazado. ¿Continuar?". Selecciona **Reemplazar** para calcularla de nuevo, o **Cancelar**.
-   Una capa de borde o de distancia se reemplaza sin preguntar.

Las dos entradas de una pérdida o una ganancia deben estar sobre la misma cuadrícula: cuando una de ellas sigue sobre una cuadrícula de referencia anterior, la ejecución falla y lo indica (consulta `Mensajes comunes <risk-derived-messages_>`_).

.. _risk-derived-list:

La lista de capas derivadas
^^^^^^^^^^^^^^^^^^^^^^^^^^^

La lista **Variables derivadas** muestra las capas derivadas del proyecto y, después, las capas que se están calculando en esta sesión. Cuando está vacía, indica "Aún no hay variables derivadas."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Parte de la fila
        -   Descripción
    *   -   **Nombre**
        -   El nombre de la capa, con su año entre paréntesis cuando lo tiene, y debajo la variable de origen de la que procede (para una pérdida o una ganancia, que no tiene año, la primera capa de la variable inicial: ``forest_tmf_2001`` tanto para ``loss_forest_tmf_2001_2010`` como para ``loss_forest_tmf_2010_2020``), o **desconocido** cuando ninguna variable de origen coincide.
    *   -   **Año**
        -   El año heredado de la entrada de una capa de borde o de distancia. Vacío para una pérdida o una ganancia.
    *   -   **Estado**
        -   "en ejecución" mientras se calcula la capa, "listo" una vez que forma parte del proyecto, "falló" cuando la ejecución se detuvo por un error.
    *   -   **Mostrar en el mapa** / **Quitar del mapa**
        -   Agrega la capa al mapa con su leyenda, o la quita. La capa se nombra con el prefijo ``[D]`` en la lista de capas del mapa. El icono es un reloj de arena mientras se carga la capa.
    *   -   **Detalles**
        -   Abre los detalles de la capa (ver más abajo).
    *   -   **Eliminar**
        -   Elimina la capa (consulta `Eliminar una capa derivada <risk-derived-delete_>`_).
    *   -   **Descartar**
        -   Solo en una fila "falló": borra la fila.

Una fila "en ejecución" no tiene acciones: una ejecución no se puede cancelar. Una fila "falló" muestra el error en rojo debajo, cortado a dos líneas; selecciona **detalles** para leerlo completo. Las filas en ejecución y fallidas pertenecen a la sesión: desaparecen cuando se recarga la aplicación, mientras que las capas "listo" se guardan en el proyecto.

Cada ejecución tiene además su propia tarea, "Generando la capa de cambio (loss)", "Generando la capa de cambio (gain)" o "Aplicando edge a '…'" (consulta `La ventana de la aplicación <risk-window_>`_).

Los detalles de una capa derivada
"""""""""""""""""""""""""""""""""

Selecciona el icono **Detalles** de una fila "listo". El cuadro de diálogo de solo lectura lleva como título el nombre de la capa; ciérralo con **Cerrar**.

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Campo
        -   Contenido
    *   -   **Operación**
        -   La operación de la que procede la capa.
    *   -   **Capas de entrada**
        -   Las dos capas de una pérdida o una ganancia, cada una con su año, o la variable de origen de una capa de borde o de distancia.
    *   -   **Años**
        -   Los dos años de una pérdida o una ganancia, o el año de una capa de borde o de distancia.
    *   -   **Pasos de procesamiento**
        -   Los pasos por los que pasó el archivo, por ejemplo "Reproyección a la cuadrícula de referencia, Borde — distancia al borde de la máscara". Vacío ("—") para una pérdida o una ganancia.
    *   -   **Ruta del archivo**
        -   El archivo de la capa en el disco.

.. _risk-derived-delete:

Eliminar una capa derivada
^^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Selecciona el icono **Eliminar** de la fila. Se abre el cuadro de diálogo **¿Eliminar la capa derivada?**.
2.  Para borrar también el ráster, selecciona la casilla **Eliminar también el archivo del disco (…)**. Sin ella, el archivo permanece en el disco y se sobrescribe cuando la capa se crea de nuevo.
3.  Selecciona **Eliminar**, o **Cancelar** para conservar la capa.

La capa sale del proyecto, del mapa y de la leyenda. Cualquier conjunto de datos, muestra o modelo que la use debe construirse de nuevo. Como en `Armonización <risk-harmonization-remove_>`_, el cuadro de diálogo no tiene casilla e indica el motivo cuando el archivo se comparte con otra capa o está fuera de la carpeta del proyecto.

Qué se escribe en el disco
^^^^^^^^^^^^^^^^^^^^^^^^^^

Cada capa derivada es un GeoTIFF en la carpeta ``data`` del proyecto (consulta `Proyecto <risk-project_>`_):

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Capa
        -   Archivo
    *   -   Pérdida o ganancia
        -   ``<layer name>.tif``, por ejemplo ``loss_forest_tmf_2001_2010.tif``
    *   -   Borde o distancia
        -   El nombre de la entrada, sus pasos de procesamiento, la operación y el año: ``forest_tmf_reprojected_matched_edge_2001.tif``, o ``<name>_rasterized_dist.tif`` para una entrada vectorial sin año

El archivo del proyecto se guarda cada vez que una capa está lista.

.. _risk-derived-messages:

Mensajes comunes
^^^^^^^^^^^^^^^^

"Ejecutá primero el paso Armonización."
    El proyecto no tiene ninguna variable armonizada. Armoniza al menos una en `Armonización <risk-harmonization_>`_.

"Selecciona entradas válidas para ver el nombre de salida."
    El formulario está incompleto, o las dos capas de una pérdida o una ganancia no encajan. Elige dos capas distintas, con el año más antiguo en la capa inicial.

"'…' ya se está creando."
    La misma capa sigue en ejecución. Espera a que su fila indique "listo" antes de crearla de nuevo.

"La detección de cambios falló: …"
    La ejecución de pérdida o ganancia se detuvo; el mensaje termina con la causa y permanece bajo la fila "falló". Cuando indica "'…' and '…' are not on the same grid — re-run Process so both layers are aligned to the base raster.", una de las dos entradas está sobre una cuadrícula de referencia anterior: armoniza ambas en `Armonización <risk-harmonization_>`_ y luego crea la capa de nuevo.

"La creación de la capa derivada falló: …"
    La ejecución de borde o distancia se detuvo; el mensaje termina con la causa y permanece bajo la fila "falló". Selecciona **Descartar** para borrar la fila y luego crea la capa de nuevo.

"No se pudieron eliminar los archivos: …"
    La capa se eliminó del proyecto, pero su archivo no se pudo borrar. El mensaje termina con la causa.

"No se pudo alternar '…' en el mapa: …"
    La capa no se pudo agregar al mapa; el mensaje termina con la causa. Comprueba que su archivo aún existe, o crea la capa de nuevo.

.. _risk-dataset:

Conjunto de datos
-----------------

Un *conjunto de datos* es una selección de capas con nombre con la que un modelo se entrena y predice. Contiene:

-   un *objetivo*, la capa que el modelo aprende a predecir; y
-   una o más *características*, las capas que explican el objetivo (por ejemplo la altitud, la pendiente o la distancia a caminos, ríos, poblados o al borde del bosque).

Un conjunto de datos no almacena datos propios. Solo nombra capas del proyecto, cada una con su año cuando la capa existe para varios años. Los valores se leen de esas capas más adelante, cuando se entrena un modelo (consulta `Entrenar <risk-train_>`_) o se predice un mapa de riesgo (consulta `Inferencia <risk-inference_>`_).

Abre el paso **Conjunto de datos** del flujo de trabajo. Se desbloquea cuando el proyecto tiene una capa armonizada; hasta entonces aparece atenuado con el motivo "Armonizá las variables primero" (consulta `Armonización <risk-harmonization_>`_). La línea de la parte superior del paso indica "Agrupá las capas de las que aprende un modelo: un objetivo (qué predecir) y las características (los predictores)." El botón de información que hay junto a ella abre la ayuda **Sobre objetivos y características**.

.. shot: dataset-list | The Dataset step of the demo project martinique with two datasets in the Datasets list: calibration (subtitle "loss_forest_tmf_2001_2010 · 9 features", Feats 9, Year 2001, green "ready") and validation (subtitle "loss_forest_tmf_2010_2020 · 9 features", Year 2010), each with its Details, Edit, Duplicate and Delete icons; the New dataset button above the list. Crop to the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/dataset-list.png
    :alt: El paso Conjunto de datos con dos conjuntos de datos en la lista

El objetivo
^^^^^^^^^^^

El objetivo es una capa binaria en la que 1 marca el evento y 0 marca la ausencia de evento. El evento puede ser cualquier cambio cartografiado de esta forma: deforestación, degradación forestal, tala selectiva o un área quemada, del `catálogo <risk-variables-catalogue_>`_ o de tus propios datos (consulta `Eventos distintos de la deforestación <risk-background-events_>`_). En un proyecto de riesgo de deforestación, el evento es la deforestación: usa una capa de pérdida forestal creada en `Capas derivadas <risk-derived_>`_ a partir de dos años de cobertura forestal, en la que 1 es un píxel que perdió su bosque entre los dos años y 0 un píxel que lo conservó.

.. important::

    La aplicación lee 1 como el evento: en los modelos y en los puntos de muestra dibujados en el mapa. Una capa codificada al revés (1 = bosque que permanece) da un mapa de lo contrario del riesgo.

Periodos y años
^^^^^^^^^^^^^^^

La aplicación no tiene un ajuste aparte para un periodo de calibración o de validación. Un periodo se expresa mediante las capas y los años que nombra un conjunto de datos:

-   Una capa que existe para dos o más años es *temporal*. Aparece una vez por año, por ejemplo "forest_tmf (2010)", y elegir una entrada elige la capa de ese año.
-   Una capa sin año, o con un solo año, es *estática* y aparece solo con su nombre (por ejemplo "altitude").
-   Cada capa temporal de un conjunto de datos tiene su propio año: el objetivo y las características no tienen por qué compartirlo.

Para entrenar en un periodo y comprobar el resultado en otro, crea un conjunto de datos por periodo, como sugiere la ayuda del paso: por ejemplo, un conjunto de datos cuyo objetivo es la pérdida forestal del primer periodo, con las características tal como eran al inicio de ese periodo, y un segundo conjunto de datos construido del mismo modo para el segundo periodo. Luego entrena un modelo con el primer conjunto de datos, y predice y evalúa con el segundo (consulta `Inferencia <risk-inference_>`_ y `Evaluación <risk-evaluation_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/dataset.gif
    :alt: Un estante con las capas del proyecto por año; un primer conjunto de datos nombra la pérdida de bosque de 2001–2010 como objetivo y el bosque de 2001, el borde del bosque de 2001, la altitud y la distancia a caminos como características; un segundo conjunto nombra la pérdida de 2010–2020 y las capas de 2010; un modelo entrenado con el primero y aplicado al segundo da el mapa de riesgo de 2010

.. tip::

    Nombra cada conjunto de datos según su periodo, por ejemplo ``calibration`` y ``validation``. El nombre del conjunto de datos es lo que muestran los pasos **Entrenar** e **Inferencia**.

La lista de conjuntos de datos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

La lista **Conjuntos de datos** tiene una fila por conjunto de datos. Su encabezado muestra el número de conjuntos de datos, y la flecha que hay junto a él pliega o despliega la lista. Una lista vacía indica "Aún no hay conjuntos de datos registrados."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Columna
        -   Descripción
    *   -   **Nombre**
        -   El nombre del conjunto de datos. La línea de debajo da el objetivo y el número de características, por ejemplo "forest_loss · 6 variables".
    *   -   **Vars**
        -   El número de características.
    *   -   **Año**
        -   El año del conjunto de datos: el año del objetivo cuando el objetivo es temporal; de lo contrario, el año de las características temporales cuando todas usan el mismo. La celda está vacía cuando no se usa ninguna capa temporal, o cuando el objetivo es estático y las características usan años distintos.
    *   -   **Estado**
        -   Siempre "listo": un conjunto de datos se puede usar en cuanto se guarda.
    *   -   **Acciones**
        -   De izquierda a derecha: **Detalles**, **Editar**, **Duplicar** y **Eliminar**. Pasa el cursor sobre un icono para ver su nombre.

.. _risk-dataset-create:

Crear un conjunto de datos
^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: dataset-form | The "New dataset" dialog of the demo project: Target variable = loss_forest_tmf_2001_2010 with its hint, Feature variables showing the nine chips of the calibration dataset (forest_tmf (2001), forest_tmf_edge (2001), subj, altitude, slope, roads_dist, rivers_dist, towns_dist, protected_area) with the menu open so that a temporal layer shows one entry per year and the other years of an already chosen layer are greyed out, Dataset name = calibration with the line "Will be saved as 'calibration'.", and the Cancel and Add buttons. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/dataset-form.png
    :alt: El cuadro de diálogo Nuevo dataset con un objetivo, nueve características y un nombre

1.  Selecciona **Nuevo dataset**. Se abre el cuadro de diálogo **Nuevo dataset**.
2.  Elige la **Variable objetivo**.
3.  Elige una o más **Variables de características**. Cada elección se convierte en un chip; selecciona la cruz de un chip para quitarlo.
4.  Revisa el **Nombre del conjunto de datos**, o escribe el tuyo.
5.  Selecciona **Añadir**. El conjunto de datos se guarda de inmediato en el proyecto y aparece en la lista.

Selecciona **Cancelar** o presiona la tecla Escape para cerrar el cuadro de diálogo sin crear nada. Seleccionar fuera del cuadro de diálogo no lo cierra.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Campo
        -   Qué hace
        -   Valor por defecto y límites
    *   -   **Variable objetivo**
        -   La capa que el modelo predice: "Lo que el modelo predice — una máscara binaria donde 1 = evento (p. ej. deforestación)." El menú muestra todas las capas armonizadas y derivadas del proyecto, una capa temporal una vez por año, con el año más reciente primero.
        -   Vacío. Obligatorio. Una sola capa.
    *   -   **Variables de características**
        -   Las capas predictoras: "Capas predictoras que el modelo usa para explicar el objetivo." El menú muestra las mismas capas, sin la capa elegida como objetivo (en ninguno de sus años).
        -   Vacío. Al menos una. Una capa se usa una sola vez: después de elegir un año de una capa temporal, sus otros años aparecen atenuados. Para cambiar el año, quita primero el chip.
    *   -   **Nombre del conjunto de datos**
        -   El nombre con el que el conjunto de datos se guarda y aparece en las listas. La línea bajo el campo lo muestra: "Se guardará como 'dataset_1'."
        -   Se sugiere ``dataset_1``, ``dataset_2``… (el primer número libre). Obligatorio. Se permite un nombre ya en uso, tras una confirmación (ver más abajo).

La aplicación comprueba el formulario cuando se selecciona **Añadir**. Un problema se muestra en rojo en la parte inferior del cuadro de diálogo, que permanece abierto para las correcciones (consulta `Mensajes comunes <risk-dataset-messages_>`_). Después, la aplicación comprueba que el archivo de cada capa elegida existe en la carpeta del proyecto. No compara las cuadrículas de las capas: usa capas que provengan de los pasos **Armonización** y **Capas derivadas**, que comparten la cuadrícula del proyecto.

Cuando el nombre ya lo usa otro conjunto de datos, la línea bajo **Nombre del conjunto de datos** advierte "'calibration' ya existe — al crearlo se reemplazará." Al seleccionar **Añadir** se abre entonces el cuadro de diálogo **¿Reemplazar existente?**: selecciona **Reemplazar** para sobrescribir el conjunto de datos existente, o **Cancelar** para volver al formulario y cambiar el nombre.

Variables categóricas
"""""""""""""""""""""

El formulario no tiene ninguna opción para las capas categóricas. Que una capa sea continua o categórica es una propiedad de la propia capa, definida cuando la variable se agrega o se armoniza (consulta `Variables <risk-variables_>`_). El cuadro de diálogo **Detalles** del conjunto de datos indica cuáles de sus características son categóricas.

Ver los detalles
^^^^^^^^^^^^^^^^

.. shot: dataset-details | The "Dataset details — calibration" dialog of the demo project with its four read-only fields: Target variable (the loss layer with its year), Feature variables (the nine features, comma-separated), Year = 2001, Categorical features = the forest layer, subj and protected_area; the Close button. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/dataset-details.png
    :alt: El cuadro de diálogo de detalles de un conjunto de datos con su objetivo, características, año y variables categóricas

Selecciona **Detalles** (el icono de información) en una fila para abrir una vista de solo lectura del conjunto de datos:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Campo
        -   Contenido
    *   -   **Variable objetivo**
        -   El objetivo, seguido de su año entre paréntesis cuando la capa lo tiene.
    *   -   **Variables de características**
        -   Las características, separadas por comas, cada una seguida de su año cuando lo tiene.
    *   -   **Año**
        -   El año del conjunto de datos, como en la lista, o "—" cuando no tiene.
    *   -   **Variables categóricas**
        -   Las características cuyo tipo es categórico, o "—" cuando no hay ninguna.

Selecciona **Cerrar** para salir del cuadro de diálogo.

Editar un conjunto de datos
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Un conjunto de datos se puede editar en cualquier momento.

1.  Selecciona **Editar** (el icono de lápiz) en la fila del conjunto de datos. El formulario se abre con el objetivo y las características del conjunto de datos.
2.  Cambia la **Variable objetivo** o las **Variables de características**.
3.  Selecciona **Guardar**.

El **Nombre del conjunto de datos** no se puede cambiar: los modelos y las predicciones del proyecto se refieren a un conjunto de datos por su nombre. Para tener las mismas capas con otro nombre, duplica el conjunto de datos.

.. note::

    Un objetivo o una característica que se haya eliminado del proyecto desde entonces no aparece en el formulario y se omite cuando se guarda el conjunto de datos. Cuando el objetivo ya no existe, el formulario indica "Seleccioná una variable objetivo." hasta que se elige uno nuevo.

.. attention::

    Editar un conjunto de datos no vuelve a entrenar los modelos que se entrenaron con él. Entrénalos de nuevo para usar las capas nuevas (consulta `Entrenar <risk-train_>`_).

Duplicar un conjunto de datos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Duplicar es la forma rápida de construir el conjunto de datos de otro periodo o de probar un grupo distinto de características.

1.  Selecciona **Duplicar** (el icono de copia) en la fila del conjunto de datos. El formulario se abre como un conjunto de datos nuevo con el mismo objetivo y las mismas características, y el nombre del original seguido de ``_copy`` (por ejemplo ``calibration_copy``; luego ``_copy_2``, ``_copy_3``… cuando ese nombre está ocupado).
2.  Cambia el objetivo, las características o el nombre.
3.  Selecciona **Añadir**.

No se crea nada hasta que se selecciona **Añadir**.

Eliminar un conjunto de datos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Selecciona **Eliminar** (el icono de papelera) en la fila del conjunto de datos. El cuadro de diálogo **¿Eliminar conjunto de datos?** pregunta "¿Eliminar el conjunto de datos 'calibration' de este proyecto? Esta acción no se puede deshacer."
2.  Selecciona **Eliminar** para confirmar, o **Cancelar** para conservar el conjunto de datos.

Solo se elimina del proyecto el conjunto de datos. Sus capas permanecen en el proyecto, y no se borra ningún archivo. Los modelos entrenados con él y las predicciones hechas con él siguen en sus listas, pero aún se refieren al conjunto de datos por su nombre: no elimines un conjunto de datos que un modelo o una predicción todavía necesita.

.. _risk-dataset-messages:

Mensajes comunes
^^^^^^^^^^^^^^^^

"Ejecutá primero el paso Armonización."
    El proyecto aún no tiene ninguna capa armonizada. Armoniza las variables en `Armonización <risk-harmonization_>`_ y luego vuelve a este paso.

"El nombre del conjunto de datos es obligatorio."
    El campo **Nombre del conjunto de datos** está vacío. Escribe un nombre.

"Seleccioná una variable objetivo."
    No se eligió ningún objetivo, o el objetivo del conjunto de datos editado se eliminó del proyecto. Elige una capa en **Variable objetivo**.

"Seleccioná al menos una variable de características."
    No se eligió ninguna característica. Una característica que se acaba de elegir como objetivo se quita de las características: elige al menos otra capa en **Variables de características**.

"'…' ya existe — al crearlo se reemplazará."
    Otro conjunto de datos tiene este nombre. Cambia el nombre para conservar ambos, o selecciona **Añadir** y luego **Reemplazar** para sobrescribir el existente.

"Variable '…' has no valid file path: …"
    Aparece como notificación después de que se cierra el cuadro de diálogo: el archivo de esa capa no está en la carpeta del proyecto, y el conjunto de datos no se guarda. Genera la capa de nuevo en el paso del que procede (`Armonización <risk-harmonization_>`_ o `Capas derivadas <risk-derived_>`_) y luego crea el conjunto de datos de nuevo.

"No hay proyecto activo."
    No hay ningún proyecto abierto. Abre o crea uno (consulta `Proyecto <risk-project_>`_).

.. _risk-sampling:

Muestreo
--------

Un *diseño de muestreo* (o *muestra*) es un conjunto guardado de ubicaciones de puntos extraídas de los píxeles de una capa ráster. Solo almacena dónde están los puntos. Los valores del objetivo y de las características se leen en esos puntos más adelante, cuando se entrena un modelo con la muestra y un conjunto de datos (consulta `Entrenar <risk-train_>`_).

Tres de los cinco modelos se ajustan sobre puntos de muestra y necesitan un diseño de muestreo: **GLM (Regresión logística)**, **Bosque aleatorio** e **iCAR (Espacial bayesiano)**. **Referencia (JNR)** y **Ventana móvil** usan todos los píxeles y no necesitan ninguno, así que este paso se puede omitir para ellos (consulta `Los modelos <risk-models_>`_).

Abre el paso **Muestreo** del flujo de trabajo. Se desbloquea cuando el proyecto tiene una capa ráster armonizada; hasta entonces aparece atenuado con el motivo "Armonizá al menos una variable ráster primero" (consulta `Armonización <risk-harmonization_>`_). La línea de la parte superior del paso indica "Extraé una muestra persistente y con nombre de una variable ráster. Las muestras son seleccionables en el paso Entrenar y se pueden agregar al mapa." El botón de información que hay junto a ella abre la ayuda **Sobre los tipos de muestra**.

.. shot: sampling-list | The Sampling step of the demo project with its one row in the Sample designs list: sample_2001_2010 (subtitle "stratified / deforisk", Points "20000 (0:10000, 1:10000)", green "ready", shown on the map so its map icon is highlighted); the New sampling design button above the list. Crop to the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/sampling-list.png
    :alt: El paso Muestreo con dos diseños de muestreo terminados y uno en generación

La lista de muestras
^^^^^^^^^^^^^^^^^^^^

La lista **Diseños de muestreo** tiene una fila por muestra del proyecto, seguida de las muestras que se están generando o que fallaron en esta sesión. Su encabezado muestra el número de filas, y la flecha que hay junto a él pliega o despliega la lista. Una lista vacía indica "Aún no se generaron diseños de muestreo."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Columna
        -   Descripción
    *   -   **Nombre**
        -   El nombre de la muestra. La línea de debajo da el diseño y, para una muestra estratificada, la asignación, por ejemplo "stratified / deforisk".
    *   -   **Puntos**
        -   El número de puntos extraídos. Una muestra estratificada agrega el recuento por clase, por ejemplo "20000 (0:10000, 1:10000)"; se muestran como máximo diez clases, y las demás se resumen como "+3 más". La celda muestra "…" hasta que se extraen los puntos, y "—" para una muestra que falló antes de eso.
    *   -   **Estado**
        -   El estado de la fila (consulta la tabla siguiente).
    *   -   **Acciones**
        -   Para una muestra terminada, de izquierda a derecha: **Mostrar en el mapa** o **Quitar del mapa**, **Detalles** y **Eliminar**. Para una fila fallida o cancelada: **Descartar**. Una fila que aún se está generando no tiene ninguna acción.

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Estado
        -   Significado
    *   -   "en ejecución"
        -   Se están extrayendo los puntos, o la muestra espera a que otra termine de leer su ráster: la aplicación extrae una muestra a la vez.
    *   -   "teselando"
        -   Los puntos están extraídos y guardados, y se muestra su número. La aplicación está construyendo el archivo que se usa para dibujarlos en el mapa.
    *   -   "listo"
        -   La muestra está guardada en el proyecto y se puede usar en **Entrenar**.
    *   -   "falló"
        -   La muestra no se pudo generar. El motivo se muestra en rojo bajo la fila; selecciona "detalles" para leerlo completo. Selecciona **Descartar** (la cruz) para quitar la fila. No se agregó nada al proyecto.
    *   -   "cancelado"
        -   El proyecto se cerró antes de que comenzara la muestra. Selecciona **Descartar** para quitar la fila.

.. _risk-sampling-create:

Crear un diseño de muestreo
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: sampling-form-stratified | The "New sampling design" dialog of the demo project with Sampling design = stratified and its hint, Strata raster = loss_forest_tmf_2001_2010, Mask variable (optional) = forest_tmf (2001), Allocation = deforisk with its hint, the Adapt allocation to observed deforestation rate switch off, Number of samples = 10000 with the deforisk hint, Sample name = sample_2001_2010 with "Will be saved as 'sample_2001_2010'.", and the Advanced panel open on Random seed = 1234. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/sampling-form-stratified.png
    :alt: El cuadro de diálogo Nuevo diseño de muestreo configurado para una muestra estratificada con la asignación deforisk

1.  Selecciona **Nuevo diseño de muestreo**. Se abre el cuadro de diálogo **Nuevo diseño de muestreo**.
2.  Elige el **Diseño de muestreo**: ``random``, ``stratified`` o ``systematic``.
3.  Elige el ráster del que se extraen los puntos (**Ráster de área** o, para una muestra estratificada, **Ráster de estratos**) y, si hace falta, una **Variable de máscara (opcional)**.
4.  Define las opciones del diseño (consulta las tablas siguientes).
5.  Revisa el **Nombre de la muestra**, o escribe el tuyo.
6.  Selecciona **Añadir**. El cuadro de diálogo se cierra y la muestra aparece en la lista con el estado "en ejecución".

Los campos que se muestran dependen del diseño:

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Campo
        -   Qué hace
        -   Valor por defecto y límites
    *   -   **Diseño de muestreo**
        -   Cómo se ubican los puntos:

            -   ``random``: "Sorteo aleatorio uniforme sobre los píxeles válidos."
            -   ``stratified``: "Sorteos por clase según los valores del ráster (estratos)."
            -   ``systematic``: "Cuadrícula regular — por cantidad total o por espaciado de puntos."
        -   ``random``.
    *   -   **Ráster de área** (``random`` y ``systematic``) o **Ráster de estratos** (``stratified``)
        -   La capa ráster de la que se extraen los puntos. Sus píxeles que contienen datos son los *píxeles válidos*; sus píxeles sin datos nunca se muestrean. Para una muestra estratificada, cada valor distinto del ráster es una clase (estrato). El menú muestra las capas ráster del proyecto, con su año.
        -   La primera capa ráster en orden alfabético. Obligatorio.
    *   -   **Variable de máscara (opcional)**
        -   Un segundo ráster que restringe los píxeles válidos: "Solo se muestrean los píxeles donde esta máscara es distinta de cero (p. ej. bosque al inicio)." Los píxeles donde la máscara es 0 o sin datos se omiten.
        -   Vacío (sin máscara). La máscara debe estar sobre la misma cuadrícula que el ráster anterior, como ocurre con las capas que comparten la cuadrícula del proyecto.
    *   -   **Asignación**
        -   Solo para ``stratified``. Cómo se reparten los puntos entre las clases (consulta la tabla siguiente).
        -   ``equal``.
    *   -   **Adaptar asignación a la tasa de deforestación observada**
        -   Solo para ``stratified`` con la asignación ``deforisk``. Cuando está activado, el número de puntos por clase se calcula a partir del área muestreada en lugar de leerse de **Número de muestras**: "Reemplaza la cantidad: 1000 puntos por Mha de área muestreada, acotado a 10.000–50.000." El área muestreada es el área de todos los píxeles válidos, en millones de hectáreas (Mha).
        -   Desactivado. **Número de muestras** permanece en el formulario y aún debe contener un número positivo, pero su valor no se usa.
    *   -   **Definir cuadrícula por**
        -   Solo para ``systematic``. Define la cuadrícula por **Número de muestras** o por **Distancia entre puntos (m)**.
        -   **Número de muestras**.
    *   -   **Número de muestras**
        -   El número de puntos que se extraen: "Cantidad total de puntos a sortear." Con la asignación ``deforisk``, es el número de puntos por clase. No se muestra para una muestra sistemática definida por distancia.
        -   10000. Un número entero mayor que 0. El formulario no tiene límite superior. Cuando el número es igual o mayor que el número de píxeles válidos, cada píxel válido se convierte en un punto.
    *   -   **Distancia entre puntos (m)**
        -   Solo para ``systematic`` definido por distancia: "Espaciado de la cuadrícula en metros entre puntos vecinos."
        -   1000. Mayor que 0; un valor decimal se redondea a un número entero de metros.
    *   -   **Nombre de la muestra**
        -   El nombre con el que la muestra se guarda y aparece en las listas, y el nombre de sus archivos. La línea bajo el campo lo muestra: "Se guardará como 'random_1'."
        -   Se sugiere a partir del diseño: ``random_1``, ``stratified_1``, ``systematic_1``… (el primer número libre). Sigue al diseño hasta que escribes el tuyo. Obligatorio.
    *   -   **Semilla aleatoria** (en **Avanzado**)
        -   El punto de partida del sorteo aleatorio: "La misma semilla y entradas reproducen los mismos puntos." Selecciona **Avanzado** en la parte inferior del formulario para mostrarla.
        -   1234. Un número entero. Con el campo vacío, cada ejecución extrae puntos distintos. Una muestra sistemática no extrae nada al azar y no usa la semilla.

Las tres asignaciones de una muestra estratificada:

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Asignación
        -   Cómo se reparten los puntos
    *   -   ``equal``
        -   "Total repartido en partes iguales entre las clases." Cada clase recibe el número de muestras dividido por el número de clases, redondeado hacia abajo.
    *   -   ``proportional``
        -   "Total repartido proporcionalmente a la cantidad de píxeles de cada clase." Una clase que cubre el 90 % de los píxeles válidos recibe el 90 % de los puntos.
    *   -   ``deforisk``
        -   "Sortea la cantidad solicitada de CADA clase (estilo forestatrisk)." El total es el número de muestras multiplicado por el número de clases: con 10000 muestras y una capa de pérdida de dos clases (0 y 1), la muestra contiene 20000 puntos. Es el muestreo del complemento deforisk y del paquete forestatrisk (consulta `Método y antecedentes <risk-background_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/sampling.gif
    :alt: Sobre la misma capa de pérdida, una muestra aleatoria pone pocos puntos en píxeles deforestados, una muestra estratificada con la asignación deforisk pone tantos en píxeles deforestados como en bosque estable, y una cuadrícula sistemática conserva solo los puntos que caen en píxeles válidos

En todas las asignaciones, una clase con menos píxeles válidos que su cuota entrega todos sus píxeles, y los puntos que faltan no se trasladan a las demás clases: el total puede ser menor que el número solicitado.

.. tip::

    Para un modelo de riesgo de deforestación, el diseño habitual es ``stratified`` con la asignación ``deforisk``, la capa de pérdida forestal del periodo de calibración como **Ráster de estratos** y la cobertura forestal al inicio del periodo como máscara. La muestra contiene entonces tantos puntos deforestados (clase 1) como puntos de bosque que permaneció (clase 0). Para otro evento, usa su objetivo como **Ráster de estratos** y, como máscara, una capa del área donde puede ocurrir.

.. attention::

    Elige una capa categórica como **Ráster de estratos**. Cuando se elige una capa continua, el formulario advierte que "El muestreo estratificado crea una clase por cada valor de píxel distinto, así que un ráster continuo genera cientos de estratos." La advertencia no bloquea **Añadir**. Con la asignación ``deforisk``, el número de muestras se extrae de cada una de estas clases, así que la muestra puede volverse muy grande.

Cómo se construye la cuadrícula sistemática:

-   Por **Número de muestras**: la aplicación toma un píxel cada *k* filas y cada *k* columnas del ráster, donde *k* es la raíz cuadrada del número de píxeles válidos dividido por el número de muestras, redondeada a un número entero. Por eso el número de puntos obtenido es cercano al solicitado, no igual.
-   Por **Distancia entre puntos (m)**: la distancia se convierte en un número entero de píxeles, al menos uno, a lo largo de las filas y de las columnas.

En ambos casos la cuadrícula comienza en la primera fila y columna del ráster, y solo se conservan sus puntos que caen sobre píxeles válidos.

Cuando el nombre ya lo usa una muestra del proyecto, la línea bajo **Nombre de la muestra** advierte "'random_1' ya existe — al crearlo se reemplazará." Al seleccionar **Añadir** se abre entonces el cuadro de diálogo **¿Reemplazar existente?**, con el mensaje "Ya existe una muestra llamada 'random_1'. Al crearla se eliminará y se generará de nuevo." Selecciona **Reemplazar** para eliminar la muestra existente y sus archivos y generar la nueva, o **Cancelar** para volver al formulario. El nombre de una muestra que aún se está generando no se puede reutilizar.

Qué hace la ejecución
"""""""""""""""""""""

Después de seleccionar **Añadir**, la aplicación trabaja en segundo plano, y los demás pasos siguen disponibles:

1.  Lee el ráster (y la máscara) para encontrar los píxeles válidos y, para una muestra estratificada, las clases.
2.  Extrae los puntos y los guarda. El estado cambia a "teselando" y la celda **Puntos** muestra los recuentos.
3.  Construye el archivo que se usa para dibujar los puntos en el mapa, guarda la muestra en el proyecto y pone el estado en "listo".

La ejecución también aparece entre las notificaciones de la aplicación, como "Generando la muestra 'random_1'". Un fallo se informa allí y en la lista.

Solo una muestra lee su ráster a la vez. Una muestra iniciada mientras se extrae otra espera su turno con el estado "en ejecución".

La ejecución registra solo la ubicación de cada punto y el valor del ráster muestreado bajo él. El objetivo y las características de un conjunto de datos se leen en los puntos cuando se entrena un modelo; los puntos que caen sobre un píxel sin datos de alguna de las capas del conjunto de datos se excluyen del entrenamiento en ese momento.

Archivos de salida
""""""""""""""""""

Cada muestra escribe dos archivos en la carpeta ``samples`` de la carpeta del proyecto, con el nombre de la muestra::

    samples/
        stratified_1.gpkg
        stratified_1.pmtiles

-   El GeoPackage (``.gpkg``) contiene un punto por ubicación de muestra, en el centro de su píxel, en el sistema de referencia de coordenadas del ráster muestreado. Tiene tres columnas: ``strata`` (el valor del ráster muestreado en el punto), ``row`` y ``col`` (la posición del píxel en el ráster).
-   El archivo ``.pmtiles`` es una copia de los puntos preparada para mostrarse en el mapa. Cuando no se puede construir, la muestra se guarda igualmente y se puede usar, y el mapa dibuja los puntos a partir del GeoPackage.

.. _risk-sampling-map:

Mostrar una muestra en el mapa
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: sampling-map | The map of the demo project zoomed on a deforestation front of Martinique with the sample sample_2001_2010 shown: red points on deforested pixels and green points on remaining forest, over the basemap; in the Sample designs list beside it the map icon of sample_2001_2010 is highlighted. Capture the map and the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/sampling-map.png
    :alt: Una muestra estratificada en el mapa, con puntos rojos sobre píxeles deforestados y puntos verdes sobre bosque

Selecciona **Mostrar en el mapa** (el icono de mapa con un signo más) en la fila de una muestra terminada. El icono se convierte en un reloj de arena mientras se agrega la capa, y luego en **Quitar del mapa** (el icono de mapa con un signo menos), resaltado. Selecciónalo de nuevo para quitar los puntos del mapa. Se pueden mostrar varias muestras a la vez.

Los puntos se colorean según el valor del ráster muestreado bajo ellos:

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Color
        -   Puntos
    *   -   Rojo
        -   Puntos cuyo valor es 1: el evento, cuando el ráster muestreado es una capa de pérdida forestal.
    *   -   Verde
        -   Puntos con cualquier otro valor.

Los puntos no tienen entrada en la leyenda del mapa. Los colores tienen sentido cuando el ráster muestreado es una capa binaria en la que 1 es el evento. Para una muestra aleatoria o sistemática extraída de otro tipo de ráster, solo distinguen los píxeles de valor 1 de los demás.

.. note::

    Una muestra que aún no tiene archivo de mapa (por ejemplo, una creada con una versión anterior de la aplicación) lo obtiene la primera vez que se muestra, lo que tarda más.

Ver los detalles
^^^^^^^^^^^^^^^^

Selecciona **Detalles** (el icono de información) en la fila de una muestra terminada para abrir una copia de solo lectura del formulario con el que se creó la muestra: **Diseño de muestreo**, **Ráster de área** o **Ráster de estratos**, **Variable de máscara (opcional)**, **Asignación** y **Adaptar asignación a la tasa de deforestación observada** para una muestra estratificada, **Número de muestras** o **Distancia entre puntos (m)**, **Nombre de la muestra** y, bajo **Avanzado**, la **Semilla aleatoria**. Una opción que no se definió muestra "—". El número de puntos obtenido no se repite aquí: léelo en la columna **Puntos** de la lista.

Selecciona **Cerrar** para salir del cuadro de diálogo.

Una muestra no se puede editar. Para cambiar un diseño, crea una muestra nueva, con el mismo nombre para reemplazar la primera o con otro nombre para conservar ambas.

Eliminar una muestra
^^^^^^^^^^^^^^^^^^^^

1.  Selecciona **Eliminar** (el icono de papelera) en la fila de la muestra. El cuadro de diálogo **¿Eliminar muestra?** pregunta "¿Eliminar la muestra 'random_1'? Esto la elimina del proyecto y borra sus archivos. Esta acción no se puede deshacer."
2.  Selecciona **Eliminar** para confirmar, o **Cancelar** para conservar la muestra.

La muestra se quita del mapa y del proyecto, y sus dos archivos se borran. Los modelos ya entrenados con ella siguen en la lista de **Entrenar**.

.. _risk-sampling-messages:

Mensajes comunes
^^^^^^^^^^^^^^^^

"Creá variables ráster primero (el paso Armonización)."
    El proyecto no tiene ninguna capa ráster armonizada. Armoniza al menos una variable ráster en `Armonización <risk-harmonization_>`_.

"Asigná un nombre a la muestra."
    El campo **Nombre de la muestra** está vacío. Escribe un nombre.

"Se está generando una muestra llamada '…' — elige otro nombre."
    Una muestra con este nombre sigue "en ejecución" o "teselando". Escribe otro nombre, o espera a que esa muestra esté "listo".

"Seleccioná una variable ráster válida." o "Seleccioná una variable de máscara válida."
    La capa elegida ya no está en el proyecto. Elige otra capa en el campo.

"Ingresá un número positivo de muestras."
    **Número de muestras** está vacío, es 0 o es negativo. Escribe un número entero mayor que 0. Esto también se aplica cuando **Adaptar asignación a la tasa de deforestación observada** está activado.

"Ingresá una distancia positiva entre puntos (m)."
    **Distancia entre puntos (m)** está vacío, es 0 o es negativo. Escribe una distancia mayor que 0.

"'…' es una variable continua. El muestreo estratificado crea una clase por cada valor de píxel distinto, así que un ráster continuo genera cientos de estratos. Preferí una variable categórica, o usá muestreo aleatorio/sistemático."
    El **Ráster de estratos** es una capa continua. Elige una capa categórica, o cambia el **Diseño de muestreo** a ``random`` o ``systematic``.

"Mask shape (…) != raster shape (…); raster and mask must be co-registered."
    Aparece bajo una fila "falló": la máscara no tiene el mismo número de filas y columnas que el ráster muestreado. Elige una máscara que esté sobre la misma cuadrícula que el ráster y luego crea la muestra de nuevo.

"Variable '…' not found or has no path."
    Aparece bajo una fila "falló": el ráster o la máscara se eliminó del proyecto, o no tiene archivo, cuando comenzó la ejecución. Elige una capa que figure como armonizada y luego crea la muestra de nuevo.

"No se pudo alternar la muestra en el mapa: …"
    Los puntos no se pudieron agregar al mapa ni quitar de él; el final del mensaje indica el motivo. La muestra en sí no se ve afectada. Selecciona de nuevo el icono de mapa.

"Error desconocido."
    Aparece bajo una fila "falló" cuando la ejecución se detuvo sin dar un motivo. Selecciona **Descartar** y luego crea la muestra de nuevo.

.. _risk-train:

Entrenar
--------

El paso **Entrenar** ajusta los modelos de riesgo del proyecto. Un *modelo* es una familia de modelos (por ejemplo un bosque aleatorio) ajustada a un `conjunto de datos <risk-dataset_>`_ y, para las familias que aprenden de puntos, a una `muestra <risk-sampling_>`_. Un proyecto puede contener cualquier número de modelos: varias familias sobre el mismo conjunto de datos para compararlas, o la misma familia con parámetros distintos. Un modelo entrenado no produce ningún mapa por sí solo: los mapas se generan en el paso `Inferencia <risk-inference_>`_. **GLM (Regresión logística)**, **Bosque aleatorio** e **iCAR (Espacial bayesiano)** aprenden cualquier objetivo binario. **Referencia (JNR)** y **Ventana móvil** son modelos de cambio forestal: necesitan una capa de bosque, su distancia al borde del bosque y un objetivo con un año inicial y un año final en su nombre (consulta `Eventos distintos de la deforestación <risk-background-events_>`_).

Abre el paso **Entrenar** del panel **Flujo de trabajo**. Permanece bloqueado hasta que el proyecto tiene un conjunto de datos ("Creá primero un conjunto de datos"). El paso muestra el botón **Nuevo modelo** y la lista **Modelos**.

.. shot: train-list | The Train step of the demo project martinique with its five trained models (jnr_v1, mw_v1, glm_v1, rf_v1, icar_v1), each with its "dataset · sample" line ("calibration · —" for jnr_v1 and mw_v1, "calibration · sample_2001_2010" for the others), its Type chip (JNR, MW, GLM, RF, iCAR), the green "ready" status and the Details and Delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/train-list.png
    :alt: El paso Entrenar con el botón Nuevo modelo y la lista de modelos entrenados

La lista de modelos
^^^^^^^^^^^^^^^^^^^

Cada fila de **Modelos** es un modelo entrenado, o un entrenamiento que está en ejecución o que falló. Una lista vacía indica "Aún no hay modelos — configura y entrena uno arriba."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Parte de la fila
        -   Descripción
    *   -   **Nombre**
        -   El nombre con el que se guarda el modelo: la clave de la familia, un guion bajo y el nombre escrito en el formulario (por ejemplo ``glm_v1``). La línea de debajo da el conjunto de datos y la muestra con los que se entrenó el modelo, separados por "·"; una familia que no usa muestra indica "—" en su lugar. Una fila en ejecución o que falló muestra el nombre tal como se escribió (``v1``).
    *   -   **Tipo**
        -   La familia de modelos, como etiqueta corta: **JNR**, **MW**, **GLM**, **RF** o **iCAR**.
    *   -   **Estado**
        -   "listo" (punto verde): el modelo está entrenado y guardado en el proyecto. "en ejecución" (reloj de arena): el entrenamiento está en curso. "falló" (punto rojo): el entrenamiento se detuvo por un error; el error se muestra en rojo bajo la fila, y **detalles** abre su texto completo.
    *   -   **Detalles** (icono de información)
        -   Abre los detalles del modelo: su configuración y sus estadísticas de entrenamiento (consulta `Detalles y estadísticas del modelo <risk-train-details_>`_). Solo en una fila "listo".
    *   -   **Eliminar** (icono de papelera)
        -   Elimina el modelo (consulta `Eliminar un modelo <risk-train-delete_>`_). Solo en una fila "listo".
    *   -   **Descartar** (icono de cruz)
        -   Quita de la lista una fila "falló". No cambia nada en el proyecto.

Una fila "en ejecución" no tiene ninguna acción: un entrenamiento no se puede detener una vez iniciado. Las filas "en ejecución" y "falló" pertenecen a la sesión actual: desaparecen cuando se reinicia la aplicación, mientras que los modelos entrenados permanecen en el proyecto.

.. _risk-train-new:

Entrenar un modelo
^^^^^^^^^^^^^^^^^^

.. shot: train-form-glm | The "New model" dialog with Model = GLM (Logistic Regression), Dataset = calibration (target loss_forest_tmf_2001_2010), Sample = sample_2001_2010, Model name = v1 with the line "Will be saved as 'glm_v1'." and the Advanced parameters panel open, showing the Model formula without C(forest_tmf), Solver = lbfgs, Max iterations = 1000 and Random seed = 1234. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/train-form-glm.png
    :alt: El cuadro de diálogo Nuevo modelo completado para un GLM, con los parámetros avanzados abiertos

1.  Selecciona **Nuevo modelo**. Se abre el cuadro de diálogo **Nuevo modelo**.
2.  Elige la familia en **Modelo**. El icono de información dentro del campo abre una descripción breve de la familia seleccionada: su enfoque, los datos de entrenamiento que necesita y lo que produce.
3.  Elige el **Conjunto de datos**. Aporta el objetivo y las capas de características con las que se entrena el modelo.
4.  Para **GLM (Regresión logística)**, **Bosque aleatorio** e **iCAR (Espacial bayesiano)**, elige la **Muestra**: los puntos donde se leen los datos de entrenamiento en las capas del conjunto de datos.
5.  Para **Referencia (JNR)** y **Ventana móvil**, completa los campos de **Variables**: cada uno nombra la capa del conjunto de datos que cumple una función determinada (consulta `Los modelos <risk-models_>`_).
6.  Revisa el **Nombre del modelo**. La aplicación sugiere ``v1``, luego ``v2`` y así sucesivamente para cada familia.
7.  Opcionalmente, abre **Parámetros avanzados** para cambiar la fórmula o los parámetros de la familia. Todos los parámetros tienen un valor por defecto, así que este paso se puede omitir.
8.  Selecciona **Añadir**. La aplicación comprueba el formulario. Si falta algo, el motivo se muestra en rojo en la parte inferior del cuadro de diálogo, que permanece abierto para las correcciones. De lo contrario, el cuadro de diálogo se cierra y comienza el entrenamiento (consulta `Cómo se ejecuta el entrenamiento <risk-train-run_>`_).

**Cancelar** cierra el cuadro de diálogo sin entrenar. El cuadro de diálogo conserva la familia, el conjunto de datos y los valores de los parámetros para el siguiente modelo de la sesión; el nombre y la fórmula se restablecen.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Campo
        -   Descripción, valor por defecto y límites
    *   -   **Modelo**
        -   La familia de modelos: **Referencia (JNR)**, **Ventana móvil**, **GLM (Regresión logística)**, **Bosque aleatorio** o **iCAR (Espacial bayesiano)**. Comienza en **Referencia (JNR)**.
    *   -   **Conjunto de datos**
        -   Uno de los conjuntos de datos del proyecto, en orden alfabético. Comienza en el primero. Para **Referencia (JNR)** y **Ventana móvil**, el nombre del objetivo del conjunto de datos debe contener un año inicial y un año final (por ejemplo ``loss_forest_tmf_2001_2010``): de ellos se lee la duración del periodo.
    *   -   **Muestra**
        -   Una de las muestras del proyecto. Solo para las tres familias que aprenden de puntos. Cuando el proyecto no tiene ninguna, la lista indica "Sin muestras. Generá una en el paso Muestreo."
    *   -   **Variables**
        -   Solo para **Referencia (JNR)** y **Ventana móvil**: un menú desplegable por cada capa que la familia necesita. Cada uno muestra las características del conjunto de datos seleccionado y su objetivo. Todos los campos son obligatorios y comienzan vacíos.
    *   -   **Nombre del modelo**
        -   Obligatorio. Se conservan las letras, los dígitos, "-" y "_"; cualquier otro carácter se convierte en un guion bajo. La línea bajo el campo muestra el nombre con el que se guarda el modelo, por ejemplo "Se guardará como 'glm_v1'.", o indica que ya existe un modelo con ese nombre: "'glm_v1' ya existe — al crearlo se reemplazará."
    *   -   **Parámetros avanzados**
        -   Un panel, cerrado por defecto, con la **Fórmula del modelo** (para las tres familias que aprenden de puntos) y los parámetros de la familia. Un parámetro numérico que se deja vacío hace fallar el entrenamiento, excepto **Semilla aleatoria**.

.. _risk-train-formula:

La fórmula del modelo
"""""""""""""""""""""

**GLM (Regresión logística)**, **Bosque aleatorio** e **iCAR (Espacial bayesiano)** describen lo que aprenden con una *fórmula*, escrita en la sintaxis de la biblioteca Patsy. La aplicación la escribe a partir del conjunto de datos seleccionado ("Generando la fórmula a partir del dataset seleccionado…"), con esta forma::

    I(loss_forest_tmf_2001_2010) + trial ~ scale(altitude) + scale(roads_dist) + C(protected_area)

-   El lado izquierdo contiene el objetivo del conjunto de datos y ``trial``, una columna que la aplicación agrega a la tabla de entrenamiento.
-   El lado derecho contiene un término por cada característica del conjunto de datos. Una capa continua se envuelve en ``scale()``, que la centra y la estandariza. Una capa categórica se envuelve en ``C()``, que da a cada categoría su propio término.

La fórmula se puede editar, por ejemplo para quitar una característica o agregar una interacción. La aplicación la comprueba cuando se selecciona **Añadir**:

-   tiene exactamente un ``~``, con términos en ambos lados;
-   el lado izquierdo contiene el objetivo del conjunto de datos, y nada más que el objetivo y ``trial``;
-   el lado derecho usa solo características del conjunto de datos seleccionado, y no usa el objetivo, ``trial`` ni ``cell`` (iCAR agrega ``cell`` por sí mismo).

.. note::

    Una fórmula editada se descarta cuando se elige otro conjunto de datos y cuando se cierra el cuadro de diálogo. Quitar una característica de la fórmula no aligera la predicción: en el momento de predecir se siguen leyendo todas las capas de características del conjunto de datos.

Las categorías de una capa categórica se guardan cuando la capa se armoniza, y la aplicación las agrega a los términos ``C()`` cuando comienza el entrenamiento. Así, una predicción puede encontrar una categoría que no tiene ningún punto de muestra.

.. _risk-train-run:

Cómo se ejecuta el entrenamiento
""""""""""""""""""""""""""""""""

El entrenamiento se ejecuta en segundo plano: el cuadro de diálogo se cierra, aparece una fila "en ejecución" en **Modelos** y una notificación de tarea titulada "Entrenando el modelo 'v1'" sigue el trabajo. No hay porcentaje: la fila sigue "en ejecución" hasta que termina el entrenamiento. Mientras tanto se puede usar el resto de la aplicación.

Se pueden ejecutar varios entrenamientos al mismo tiempo: cada **Añadir** inicia de inmediato su propio entrenamiento, sin cola. Un entrenamiento no se puede cancelar.

Cuando termina el entrenamiento, el modelo se guarda en el proyecto y su fila pasa a "listo"; entonces se ofrece en el paso `Inferencia <risk-inference_>`_. Si el entrenamiento falla, la fila pasa a "falló" con el error debajo, y no se agrega nada al proyecto.

El tiempo necesario depende de la familia. **Referencia (JNR)** y **Ventana móvil** leen rásteres completos. **GLM (Regresión logística)** y **Bosque aleatorio** primero leen las capas del conjunto de datos en cada punto de muestra y luego se ajustan en poco tiempo. **iCAR (Espacial bayesiano)** es la más lenta (consulta `iCAR <risk-train-icar_>`_).

.. _risk-models:

Los modelos
^^^^^^^^^^^

La aplicación ofrece cinco familias, en este orden en el menú desplegable **Modelo**. Las dos primeras provienen del método de mapeo de riesgo Jurisdictional and Nested REDD+ (JNR) y no necesitan muestra; las otras tres son modelos estadísticos ajustados sobre una muestra. Consulta `Método y antecedentes <risk-background_>`_ para el método y `Referencias <risk-references_>`_ para las fuentes.

.. list-table::
    :header-rows: 1
    :widths: 24 16 16 16 28

    *   -   Familia
        -   Muestra
        -   **Variables**
        -   **Fórmula del modelo**
        -   Estadísticas mostradas
    *   -   **Referencia (JNR)**
        -   No
        -   Cuatro capas
        -   No
        -   Umbral de distancia, curva de distancia
    *   -   **Ventana móvil**
        -   No
        -   Tres capas
        -   No
        -   Umbral de distancia, curva de distancia
    *   -   **GLM (Regresión logística)**
        -   Sí
        -   No
        -   Sí
        -   Coeficientes, razones de probabilidades
    *   -   **Bosque aleatorio**
        -   Sí
        -   No
        -   Sí
        -   Importancia de las variables
    *   -   **iCAR (Espacial bayesiano)**
        -   Sí
        -   No
        -   Sí
        -   Coeficientes con intervalos, efecto espacial, diagnósticos del muestreo

La aplicación no comprueba el rango de un parámetro. Un valor que el método no puede usar hace fallar el entrenamiento, con el error bajo la fila.

.. _risk-train-jnr:

Referencia (JNR)
""""""""""""""""

.. shot: train-form-jnr | The "New model" dialog with Model = Benchmark (JNR), Dataset = calibration, the four Variables fields filled in (Forest-loss variable = loss_forest_tmf_2001_2010, Forest-edge variable = forest_tmf_edge, Forest variable = forest_tmf, Subjurisdiction variable = subj), each with its hint, and Model name = v1. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/train-form-jnr.png
    :alt: El cuadro de diálogo Nuevo modelo para el modelo de referencia JNR, con sus cuatro campos de variables

El modelo de referencia supone que el riesgo de deforestación solo depende de la distancia al borde del bosque y de la subjurisdicción. Sigue el modelo de referencia del método de mapeo de riesgo JNR, con la biblioteca ``riskmapjnr``. No usa capas de características ni muestra, y es la línea de base con la que se comparan los demás modelos.

El entrenamiento encuentra el *umbral de distancia*: la distancia al borde del bosque dentro de la cual ocurrió la proporción elegida de la deforestación del periodo (99.5 % por defecto). El bosque situado entre el borde y el umbral se divide después en clases de distancia que se ensanchan con la distancia. El mapa de las clases por subjurisdicción y la tasa de deforestación de cada clase se calculan en el paso `Inferencia <risk-inference_>`_.

**Variables** (todas obligatorias):

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Campo
        -   Capa que elegir
    *   -   **Variable de pérdida forestal**
        -   La capa de pérdida forestal del periodo: 1 donde se perdió bosque, 0 en el resto. Normalmente es el objetivo del conjunto de datos. La capa debe contener solo 0 y 1, y al menos un píxel en 1.
    *   -   **Variable de borde del bosque**
        -   La distancia al borde del bosque, en metros, al inicio del periodo (consulta `Capas derivadas <risk-derived_>`_).
    *   -   **Variable forestal**
        -   La máscara de bosque al inicio del periodo (1 = bosque).
    *   -   **Variable de subjurisdicción**
        -   La capa de zonas de subjurisdicción para las que se calculan las tasas.

**Parámetros avanzados**:

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parámetro
        -   Por defecto
        -   Qué hace
    *   -   **Filas por bloque**
        -   128
        -   El número de filas del ráster que se leen a la vez. Un valor mayor usa más memoria y menos lecturas. No cambia el resultado.
    *   -   **Umbral de deforestación (%)**
        -   99.5
        -   La proporción acumulada de deforestación que define el umbral de distancia. La aplicación busca el umbral hasta 5000 m del borde del bosque, en pasos de 30 m: cuando la proporción no se alcanza dentro de esa distancia, el entrenamiento falla (consulta `Mensajes comunes <risk-train-messages_>`_). Usa un valor inferior a 100.

.. _risk-train-mw:

Ventana móvil
"""""""""""""

El modelo de ventana móvil asigna a cada píxel de bosque la tasa de deforestación observada a su alrededor: la proporción del bosque de una ventana cuadrada, centrada en el píxel, que se perdió durante el periodo, convertida en una tasa anual. Es una regla espacial, sin aprendizaje automático y sin muestra, calculada con el método de la biblioteca ``riskmapjnr``. Un modelo contiene varios tamaños de ventana, y cada tamaño da su propio mapa de riesgo: una ventana pequeña conserva el detalle local, una grande muestra una tendencia más amplia.

El entrenamiento encuentra el mismo umbral de distancia que el modelo de referencia y luego escribe un ráster de tasa local por cada tamaño de ventana. La duración del periodo se lee de los años del nombre del objetivo.

**Variables** (todas obligatorias): **Variable de pérdida forestal**, **Variable de borde del bosque** y **Variable forestal**, como para `Referencia (JNR) <risk-train-jnr_>`_. Las capas de pérdida forestal y de bosque deben estar sobre la misma cuadrícula, como ocurre con las capas armonizadas.

**Parámetros avanzados**:

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parámetro
        -   Por defecto
        -   Qué hace
    *   -   **Tamaños de ventana (px, separados por coma)**
        -   5, 11, 21
        -   Los lados de las ventanas, en píxeles, separados por comas. Cada tamaño debe ser un número entero e impar, no mayor que **Filas por bloque**.
    *   -   **Filas por bloque**
        -   256
        -   El número de filas del ráster que se leen a la vez. Un valor mayor usa más memoria y menos lecturas.
    *   -   **Umbral de deforestación (%)**
        -   99.5
        -   Como para el modelo de referencia: la proporción acumulada de deforestación que define el umbral de distancia, buscado hasta 5000 m del borde del bosque.

.. _risk-train-glm:

GLM (Regresión logística)
"""""""""""""""""""""""""

El modelo lineal generalizado (GLM) es una regresión logística: estima la probabilidad de deforestación a partir de una suma ponderada de las características. Es rápido de entrenar y fácil de leer, ya que cada característica recibe un coeficiente que indica en qué dirección, y con qué fuerza, mueve el riesgo. La aplicación lo ajusta con ``LogisticRegression`` de la biblioteca scikit-learn, con la configuración por defecto de esa biblioteca salvo los tres parámetros siguientes.

Datos de entrenamiento: una muestra, y el objetivo y las características del conjunto de datos leídos en los puntos de muestra. Los puntos con un valor faltante en alguna de las capas se excluyen. Salida: un mapa de probabilidad de deforestación en el paso `Inferencia <risk-inference_>`_, y los coeficientes en las estadísticas del modelo.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parámetro
        -   Por defecto
        -   Qué hace
    *   -   **Fórmula del modelo**
        -   Del conjunto de datos
        -   Consulta `La fórmula del modelo <risk-train-formula_>`_.
    *   -   **Solucionador**
        -   lbfgs
        -   El algoritmo que ajusta los coeficientes: lbfgs, liblinear, newton-cg, sag o saga. lbfgs sirve para la mayoría de los casos.
    *   -   **Iteraciones máximas**
        -   1000
        -   El número máximo de iteraciones del solucionador. Auméntalo cuando las estadísticas muestren que el solucionador las usó todas (consulta `Estadísticas del GLM <risk-train-stats-glm_>`_).
    *   -   **Semilla aleatoria**
        -   1234
        -   Hace que el ajuste sea reproducible.

.. _risk-train-rf:

Bosque aleatorio
""""""""""""""""

Un bosque aleatorio es un conjunto de árboles de decisión, cada uno construido sobre una parte aleatoria de los puntos de entrenamiento y de las características. Cada árbol vota si un píxel está en riesgo, y los votos se promedian en una probabilidad. El modelo capta efectos no lineales e interacciones entre características sin tener que escribirlos en la fórmula. La aplicación lo ajusta con ``RandomForestClassifier`` de la biblioteca scikit-learn.

Los datos de entrenamiento y la salida son los del GLM, con puntuaciones de importancia de las características en lugar de coeficientes.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parámetro
        -   Por defecto
        -   Qué hace
    *   -   **Fórmula del modelo**
        -   Del conjunto de datos
        -   Consulta `La fórmula del modelo <risk-train-formula_>`_.
    *   -   **Número de árboles**
        -   100
        -   El número de árboles. Más árboles dan un modelo más estable y un entrenamiento más lento; lo habitual es de 100 a 500.
    *   -   **Profundidad máxima**
        -   15
        -   La profundidad máxima que puede alcanzar un árbol. Un valor menor protege contra el sobreajuste.
    *   -   **Mín. muestras por hoja**
        -   2
        -   El número mínimo de puntos de entrenamiento que puede contener una hoja. Un valor mayor suaviza las predicciones.
    *   -   **Semilla aleatoria**
        -   1234
        -   Hace que los árboles sean reproducibles.

.. _risk-train-icar:

iCAR (Espacial bayesiano)
"""""""""""""""""""""""""

El modelo condicional autorregresivo intrínseco (iCAR) es una regresión logística con un término más: un *efecto aleatorio espacial*, llamado rho, estimado para cada celda de una cuadrícula gruesa superpuesta al área. Rho capta lo que las características no explican y que las celdas vecinas comparten, por ejemplo una región donde la deforestación es mayor de lo que sugieren sus caminos y pendientes. El modelo es bayesiano: se ajusta mediante muestreo de Monte Carlo basado en cadenas de Markov (MCMC) con la biblioteca ``forestatrisk``. Es la familia más lenta de entrenar.

Datos de entrenamiento: como para el GLM. Salida: un mapa de probabilidad de deforestación en el paso `Inferencia <risk-inference_>`_, los coeficientes con sus intervalos de credibilidad y un ráster de rho interpolado a una cuadrícula fina.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parámetro
        -   Por defecto
        -   Qué hace
    *   -   **Fórmula del modelo**
        -   Del conjunto de datos
        -   Consulta `La fórmula del modelo <risk-train-formula_>`_. La aplicación agrega el término espacial ``cell``.
    *   -   **Tamaño de celda (km)**
        -   10
        -   El lado de las celdas cuadradas de la cuadrícula espacial. Cada celda recibe su propio rho, vinculado a sus vecinas.
    *   -   **Iteraciones MCMC**
        -   4000
        -   Las iteraciones de muestreo que se conservan después del calentamiento. Más iteraciones mejoran las estimaciones y tardan más.
    *   -   **Iteraciones de calentamiento**
        -   4000
        -   Las primeras iteraciones, que se descartan para que el muestreo se estabilice antes de registrarse. El tiempo de entrenamiento crece con la suma de ambas.
    *   -   **Factor de adelgazamiento**
        -   1
        -   Conserva una iteración de cada tantas. 1 las conserva todas.
    *   -   **Varianza a priori (rho)**
        -   -1
        -   La varianza a priori del efecto espacial. -1 usa una distribución a priori uniforme.
    *   -   **Beta inicial**
        -   -99
        -   El valor inicial de los coeficientes. -99 los inicia con las estimaciones de una regresión logística; cualquier otro valor los inicia todos en ese valor.
    *   -   **Semilla aleatoria**
        -   1234
        -   Hace que el muestreo sea reproducible.
    *   -   **Tamaño de celda de interpolación**
        -   0.1
        -   El tamaño de celda, en kilómetros, al que se interpola el rho ajustado para su ráster de salida.

.. shot: train-form-icar-warning | The "New model" dialog with Model = iCAR (Bayesian Spatial), Dataset = calibration and Sample = sample_2001_2010, showing the orange warning "Training this iCAR model could take about 12 min, mostly because of subj (34 categories; about 11× faster without it). …" between the Sample field and the Model name. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/train-form-icar-warning.png
    :alt: El cuadro de diálogo Nuevo modelo para iCAR con la advertencia sobre un entrenamiento largo

.. attention::

    Cada categoría de una capa categórica agrega un coeficiente, y el tiempo de entrenamiento de iCAR crece con el cuadrado del número de coeficientes. Cuando la aplicación estima que el entrenamiento tardaría más de diez minutos, y que excluir una capa categórica lo reduciría al menos a la mitad, el cuadro de diálogo muestra una advertencia como "Entrenar este modelo iCAR podría tardar unos 3 h, sobre todo por subj (106 categorías; aprox. 40× más rápido sin ella). …". El entrenamiento no se bloquea. Para acortarlo, duplica el conjunto de datos en el paso `Conjunto de datos <risk-dataset_>`_ y quita esa capa, o borra su término ``C()`` de la fórmula en **Parámetros avanzados**. La estimación usa el número de puntos de muestra, la fórmula y los dos recuentos de iteraciones; es aproximada.

.. _risk-train-details:

Detalles y estadísticas del modelo
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Selecciona el icono de información (**Detalles**) de una fila "listo". El cuadro de diálogo, titulado con el nombre del modelo, tiene dos pestañas. **Cerrar** lo cierra.

.. shot: train-details-config | The details dialog of glm_v1 on the Configuration tab: Model, Dataset, Sample and Model name shown as read-only fields, and the Advanced parameters panel open with the Model formula, Solver, Max iterations and Random seed. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/train-details-config.png
    :alt: La pestaña Configuración de los detalles de un modelo

**Configuración** muestra, en modo de solo lectura, con qué se entrenó el modelo, con la disposición del formulario **Nuevo modelo**: **Modelo**, **Conjunto de datos**, **Muestra**, las **Variables**, **Nombre del modelo** y, bajo **Parámetros avanzados**, la fórmula y los parámetros. No se puede editar nada: para cambiar un ajuste, entrena otro modelo.

**Estadísticas** muestra lo que midió el entrenamiento. Comienza con una fila de tarjetas, seguida de una tabla o un gráfico que depende de la familia.

.. attention::

    Todas las estadísticas describen el ajuste a los datos de entrenamiento, como recuerda la nota de la parte inferior de la pestaña: "* Ajuste de entrenamiento — medido sobre las mismas muestras con las que se ajustó el modelo. Para conocer la exactitud del mapa, ejecute una evaluación." No indican qué tan exacto es el mapa: ese es el propósito del paso `Evaluación <risk-evaluation_>`_.

Las tarjetas:

.. list-table::
    :header-rows: 1
    :widths: 28 18 54

    *   -   Tarjeta
        -   Familias
        -   Significado
    *   -   **Muestras**
        -   GLM, RF, iCAR
        -   El número de puntos de muestra usados, después de excluir los puntos con un valor faltante.
    *   -   **Eventos**
        -   GLM, RF, iCAR
        -   El número de esos puntos donde el objetivo es 1 (se perdió bosque), seguido entre paréntesis del diseño de muestreo: su estrategia, su asignación cuando la tiene y su nombre. En una muestra balanceada esta proporción la fija el diseño: no es la proporción de deforestación en el paisaje.
    *   -   **Devianza**
        -   GLM, RF, iCAR
        -   Qué tan lejos están las probabilidades ajustadas de los 0 y 1 observados en los puntos de entrenamiento (el doble de la pérdida logarítmica sumada): cuanto menor, más cercano el ajuste. Compárala solo entre modelos entrenados con el mismo conjunto de datos y la misma muestra. Para iCAR, le sigue entre paréntesis el intervalo de credibilidad del 95 %.
    *   -   **Devianza explicada vs. nula**
        -   iCAR
        -   La proporción de la devianza de un modelo sin ninguna característica (uno que predice la misma probabilidad en todas partes) que el modelo elimina.
    *   -   **Umbral de distancia (m)**
        -   JNR, MW
        -   La distancia al borde del bosque que encontró el entrenamiento.
    *   -   **Deforestación dentro del umbral (%)**
        -   JNR, MW
        -   La proporción de la deforestación del periodo que queda dentro de esa distancia. Es el primer valor por encima del parámetro **Umbral de deforestación (%)**.
    *   -   **Total deforestado (ha)**
        -   JNR, MW
        -   La superficie de bosque perdida durante el periodo, según la capa de pérdida forestal.
    *   -   **Clases de vulnerabilidad**
        -   JNR
        -   El número de clases de distancia entre el borde del bosque y el umbral.
    *   -   **Vrho**
        -   iCAR
        -   La varianza del efecto espacial, con su intervalo de credibilidad del 95 % entre paréntesis. Cuanto mayor es, más puede diferir rho de una celda a la siguiente.
    *   -   **Rho mínimo (por celda)**, **Rho máximo (por celda)**, **Rho DE (por celda)**
        -   iCAR
        -   El valor más bajo, el valor más alto y la desviación estándar de rho en las celdas de la cuadrícula espacial (no en el ráster interpolado). Una dispersión cercana a cero significa que el efecto espacial aporta poco a las características.
    *   -   **Entrenado el**
        -   Todas
        -   La fecha y la hora en que terminó el entrenamiento.

Una tarjeta se muestra solo cuando su valor existe. Los números se escriben con una coma entre los millares (por ejemplo "12,345").

.. _risk-train-stats-glm:

Estadísticas del GLM
""""""""""""""""""""

.. shot: train-stats-glm | The details dialog of glm_v1 on the Statistics tab: the Samples, Events, Deviance and Trained at cards, the Coefficients table (Predictor, Estimate, Odds ratio, Effect with red and green bars), the "Show categorical levels separately" switch with its information icon, the two Intercept lines, the "Solver iterations" line and the training-fit note. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/train-stats-glm.png
    :alt: La pestaña Estadísticas de un GLM con su tabla de coeficientes

La tabla **Coeficientes** tiene una fila por cada término de la fórmula:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Columna
        -   Cómo leerla
    *   -   **Predictor**
        -   El término, tal como está escrito en la fórmula (por ejemplo ``scale(altitude)``).
    *   -   **Estimación**
        -   El coeficiente, en la escala log-odds (logaritmo de la razón de probabilidades). Positivo: el riesgo aumenta con la característica. Negativo: el riesgo disminuye. Como las características continuas se estandarizan con ``scale()``, una estimación es el efecto de una desviación estándar de la característica, y las estimaciones se pueden comparar entre sí.
    *   -   **Razón de probabilidades**
        -   La exponencial de la estimación: por cuánto se multiplica la razón de probabilidades de deforestación. Por encima de 1, la característica aumenta el riesgo; por debajo de 1, lo reduce.
    *   -   **Efecto**
        -   Una barra dibujada desde una línea central: hacia la derecha en rojo para una estimación positiva, hacia la izquierda en verde para una negativa. Su longitud es relativa a la mayor estimación de la tabla, así que las barras comparan los términos de un mismo modelo, no dos modelos.

Una capa categórica tiene un coeficiente por categoría, cada uno comparado con una categoría de *referencia*. La tabla muestra primero una capa de este tipo como una sola fila, nombrada con la categoría que representa (por ejemplo ``subj (= 9)``): su contraste más fuerte. **Mostrar los niveles categóricos por separado** muestra cada categoría en su propia fila (``subj = 9``). El icono de información que hay junto al interruptor (**Cómo leer los coeficientes**) explica la regla y nombra la categoría de referencia de cada capa.

Bajo la tabla:

-   "Intercepto (término de diseño): …" e "Intercepto (ajustado): …" son dos números distintos: el término constante de la fórmula y el intercepto ajustado por el solucionador.
-   "Iteraciones del solucionador: 85 / 1000 (por debajo del límite sugiere convergencia — es una heurística, no una garantía)" da las iteraciones usadas respecto de **Iteraciones máximas**. Cuando los dos números son iguales, el solucionador se detuvo por el límite: entrena de nuevo con más iteraciones.

El GLM no da intervalos: el tamaño de una estimación por sí solo no indica si el efecto es seguro.

.. _risk-train-stats-rf:

Estadísticas del bosque aleatorio
"""""""""""""""""""""""""""""""""

.. shot: train-stats-rf | The details dialog of rf_v1 on the Statistics tab: the Samples, Events, Deviance and Trained at cards, the "Variable importance" header with its "exploratory" chip, the horizontal bar chart with the features sorted from the most to the least important, and the "OOB accuracy (training sample)" line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/train-stats-rf.png
    :alt: La pestaña Estadísticas de un bosque aleatorio con su gráfico de importancia de las variables

**Importancia de las variables** es un gráfico de barras con las características ordenadas de la más a la menos importante, limitado a las 15 primeras. Una barra mide cuánto se apoyaron los árboles en la característica para separar el bosque perdido del conservado; las barras de todos los términos suman 1. Apunta a una barra para leer su valor.

El chip **exploratorio** recuerda que el gráfico debe leerse con cuidado. Este tipo de importancia favorece las capas continuas y las capas con muchas categorías, y no indica si una característica aumenta o reduce el riesgo, ni que cause deforestación.

Una capa categórica se muestra como una sola barra, la suma de sus categorías. **Mostrar los niveles categóricos por separado** da a cada categoría su propia barra.

"Precisión OOB (muestra de entrenamiento): …" es la exactitud fuera de la bolsa (out-of-bag, OOB): cada árbol se prueba con los puntos de entrenamiento que no vio. Se mide sobre la muestra de entrenamiento y no reemplaza una evaluación.

.. _risk-train-stats-icar:

Estadísticas de iCAR
""""""""""""""""""""

.. shot: train-stats-icar | The details dialog of icar_v1 on the Statistics tab: the Samples, Events, Deviance (with interval), Deviance explained vs. null, Vrho, Rho min, Rho max, Rho SD and Trained at cards, the Coefficients table (Predictor, Estimate, SD, CI 2.5%, CI 97.5%, Effect), the note "Posterior mean with 95% credible interval. Intervals crossing zero are muted." and the MCMC diagnostics panel open with its two lines. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/train-stats-icar.png
    :alt: La pestaña Estadísticas de un modelo iCAR con coeficientes, intervalos de credibilidad y diagnósticos del muestreo

La tabla **Coeficientes** se lee como la del GLM, con la incertidumbre de cada coeficiente:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Columna
        -   Cómo leerla
    *   -   **Predictor**
        -   El término de la fórmula.
    *   -   **Estimación**
        -   La media de los valores muestreados del coeficiente, en la escala log-odds.
    *   -   **DE**
        -   Su desviación estándar.
    *   -   **IC 2.5%** e **IC 97.5%**
        -   Los dos extremos del intervalo de credibilidad del 95 %. Cuando ambos tienen el mismo signo, los datos respaldan la dirección del efecto. Cuando el intervalo cruza el cero, no.
    *   -   **Efecto**
        -   La misma barra que para el GLM. Es gris cuando el intervalo cruza el cero.

Las capas categóricas se muestran como para el GLM. La fila única representa entonces la mayor estimación entre las categorías cuyo intervalo no cruza el cero, o la mayor de todas cuando ninguna cumple esa condición.

El efecto espacial no está en la tabla: léelo en las tarjetas **Vrho** y de rho.

**Diagnósticos MCMC** es un panel bajo la tabla. Indica si se puede confiar en el muestreo, con dos números que explica su icono de información (**Acerca de los diagnósticos MCMC**):

-   *R-hat* compara la primera y la segunda mitad del muestreo registrado. Es cercano a 1 cuando el muestreo fue estable; por encima de 1.1, las dos mitades difieren claramente.
-   La *muestra efectiva* es el número de valores independientes al que equivalen las iteraciones registradas. Por debajo de 100, los extremos de los intervalos son imprecisos.

El panel tiene hasta dos líneas:

-   "Mezcla de los coeficientes — peor R-hat …, menor muestra efectiva …." da el peor caso entre todos los coeficientes. Cuando supera uno de los dos límites, el panel aparece abierto con un icono de alerta naranja y agrega "Es posible que las cadenas de los coeficientes no hayan convergido; interpreta las estimaciones anteriores con cautela. Considera más iteraciones MCMC.": entrena de nuevo con más **Iteraciones MCMC**.
-   "Efecto espacial (Vrho) — R-hat …, muestra efectiva …." da lo mismo para Vrho. Vrho suele mezclarse lentamente; la línea indica entonces "El efecto espacial (Vrho) se mezcló lentamente (…); su intervalo es menos fiable de lo mostrado. Más iteraciones lo afinarían." Esto por sí solo no pone en duda los coeficientes.

La aplicación conserva estos números, no los valores muestreados en sí: no hay gráficos de traza.

.. _risk-train-stats-rmj:

Estadísticas de Referencia y Ventana móvil
""""""""""""""""""""""""""""""""""""""""""

.. shot: train-stats-jnr | The details dialog of jnr_v1 on the Statistics tab: the Distance threshold (m) (330), Deforestation within (%) (99.54), Total deforested (ha), Vulnerability classes and Trained at cards, and the chart "Cumulative deforestation by distance to forest edge" with its dashed vertical line labelled with the threshold in metres. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/train-stats-jnr.png
    :alt: La pestaña Estadísticas de un modelo de referencia JNR con la curva de deforestación acumulada

**Deforestación acumulada según la distancia al borde del bosque** es una curva: el eje horizontal es la distancia al borde del bosque en metros, y el eje vertical la proporción de la deforestación del periodo que se encuentra dentro de esa distancia. La línea vertical discontinua, etiquetada con su valor en metros, es el umbral de distancia. Una curva que sube rápido significa que la deforestación se mantiene cerca del borde del bosque.

La curva se lee de la tabla de distancias que escribió el entrenamiento (``tab_dist.csv``). La misma curva se guarda como imagen junto a ella.

Volver a entrenar un modelo
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Un modelo no se puede editar ni ejecutar de nuevo desde su fila. Para entrenar con otros ajustes, selecciona **Nuevo modelo** y dale al modelo un nombre nuevo: el modelo anterior sigue en la lista, de modo que los dos se pueden comparar.

Seleccionar **Añadir** con el nombre de un modelo existente abre la confirmación **¿Reemplazar existente?** ("Ya existe un modelo llamado 'glm_v1'. El entrenamiento lo reemplazará y borrará sus archivos. Esta acción no se puede deshacer."). **Reemplazar** inicia el entrenamiento; el modelo anterior se elimina cuando el nuevo entrenamiento tiene éxito, y se conserva cuando falla.

.. attention::

    Reemplazar borra los archivos del modelo anterior al final del nuevo entrenamiento. La tabla de entrenamiento de un modelo GLM, de bosque aleatorio o iCAR, y los rásteres y la tabla de distancias de un modelo de Ventana móvil o JNR entrenado con el mismo conjunto de datos, se nombran según el modelo y el conjunto de datos, no según la fecha: el nuevo entrenamiento los escribe con los mismos nombres, y se borran junto con el modelo anterior. Para reutilizar un nombre, elimina primero el modelo anterior (consulta `Eliminar un modelo <risk-train-delete_>`_) y luego entrena el nuevo.

El nombre de un modelo cuyo entrenamiento sigue en ejecución no se puede usar de nuevo hasta que termine.

.. _risk-train-delete:

Eliminar un modelo
^^^^^^^^^^^^^^^^^^

Selecciona el icono de papelera (**Eliminar**) del modelo. La confirmación **¿Eliminar modelo?** indica "¿Eliminar el modelo 'glm_v1'? Esto lo elimina del proyecto y borra sus archivos. Esta acción no se puede deshacer." Selecciona **Eliminar** para confirmar.

El modelo se elimina del proyecto y sus archivos se borran. Las predicciones ya hechas con él permanecen en el proyecto, con sus mapas: elimínalas en el paso `Inferencia <risk-inference_>`_ si ya no se necesitan. El conjunto de datos y la muestra no cambian.

Archivos escritos
^^^^^^^^^^^^^^^^^

Los modelos se guardan en la carpeta del proyecto, ``module_results/spatial_risk_module/<project>/``, en una carpeta por familia:

.. list-table::
    :header-rows: 1
    :widths: 24 76

    *   -   Familia
        -   Archivos
    *   -   **Referencia (JNR)**
        -   ``rmj_bm/<dataset>/tab_dist.csv`` (la deforestación acumulada por distancia) y ``perc_dist_<dataset>.png`` (su curva).
    *   -   **Ventana móvil**
        -   ``rmj_mw/<dataset>/tab_dist.csv``, ``perc_dist_<dataset>.png`` y un ``ldefrate_mw_<size>.tif`` por cada tamaño de ventana (la tasa de deforestación local).
    *   -   **GLM (Regresión logística)**
        -   ``far_glm/glm_<name>_<date>_<time>.pickle`` (el modelo ajustado) y ``samples_glm_<name>.csv`` (la tabla de entrenamiento: las capas del conjunto de datos leídas en los puntos de muestra).
    *   -   **Bosque aleatorio**
        -   ``far_rf/rf_<name>_<date>_<time>.pickle`` y ``samples_rf_<name>.csv``.
    *   -   **iCAR (Espacial bayesiano)**
        -   ``far_icar/icar_<name>_<date>_<time>.pickle``, ``samples_icar_<name>.csv`` y ``rho_<name>_<date>_<time>.tif`` (el efecto espacial interpolado).

.. attention::

    Los archivos de un modelo de Ventana móvil o JNR están en una carpeta que lleva el nombre del conjunto de datos, no el del modelo. Dos modelos de Ventana móvil (o dos modelos JNR) entrenados con el mismo conjunto de datos comparten esa carpeta: el segundo entrenamiento sobrescribe la tabla de distancias y los rásteres de los tamaños de ventana que tienen en común, y eliminar uno de los dos modelos borra los archivos de ambos. Conserva un modelo de Ventana móvil y un modelo JNR por conjunto de datos, con todos los tamaños de ventana necesarios en él.

.. _risk-train-messages:

Mensajes comunes
^^^^^^^^^^^^^^^^

Aparecen en rojo en el cuadro de diálogo **Nuevo modelo**:

"Ingresá un nombre para el modelo (letras, números, - o _)."
    El **Nombre del modelo** está vacío, o no contiene ninguno de los caracteres permitidos.

"Se está entrenando un modelo llamado 'v1' — esperá a que termine o elegí otro nombre."
    Un entrenamiento con esta familia y este nombre sigue en ejecución. Espera a que su fila pase a "listo", o cambia el nombre.

"Seleccioná un conjunto de datos válido." o "Seleccioná una muestra válida."
    No se eligió nada en **Conjunto de datos** o en **Muestra**, o lo elegido ya no está en el proyecto. Para una muestra, crea primero una en el paso `Muestreo <risk-sampling_>`_.

"Los modelos MW y JNR necesitan como objetivo una capa de cambio con año inicial y final en su nombre (p. ej. forest_loss_2015_2020); '…' no los tiene. Usa GLM, RF o iCAR para este conjunto de datos."
    El nombre del objetivo del conjunto de datos no contiene dos años. Elige un conjunto de datos cuyo objetivo sea una capa de cambio entre dos años, u otra familia.

"Seleccioná una capa para 'Variable forestal'."
    Un campo de **Variables** está vacío. Todos son obligatorios.

"'Variable forestal' = '…' no es una característica en el conjunto de datos '…'."
    La capa elegida en **Variables** pertenece a otro conjunto de datos: el conjunto de datos se cambió después de elegir la capa. Elige la capa de nuevo.

"La fórmula del modelo todavía se está generando — espera un instante y vuelve a intentarlo."
    La aplicación aún está escribiendo la fórmula del conjunto de datos seleccionado. Selecciona **Añadir** de nuevo tras un momento.

"La fórmula debe tener la forma '<términos objetivo> ~ <términos predictores>' con exactamente un '~'."
    La fórmula está vacía, no tiene ``~`` o tiene varios, o no tiene nada en uno de los lados.

"No se pudo interpretar la fórmula: …"
    La fórmula no es sintaxis Patsy válida, por ejemplo un paréntesis sin cerrar. El final del mensaje nombra el problema.

"El lado izquierdo debe incluir el objetivo del dataset '…'." o "Solo el objetivo y 'trial' se permiten en el lado izquierdo; elimina: …"
    Restablece el lado izquierdo escrito por la aplicación: ``I(<target>) + trial``.

"No permitido en el lado derecho: … ('trial' y el objetivo van a la izquierda; 'cell' lo añade automáticamente iCAR)."
    Quita del lado derecho los términos nombrados.

"Variables desconocidas para este dataset: …"
    La fórmula nombra una capa que no es una característica del conjunto de datos seleccionado. Corrige el nombre, o agrega la capa al conjunto de datos en el paso `Conjunto de datos <risk-dataset_>`_.

Aparecen en rojo bajo una fila "falló" (selecciona **detalles** para ver el texto completo):

"The forest-loss layer '…' is not binary: its values range from … to …, but only 0 and 1 are allowed (1 = deforested, 0 = not). …"
    La capa elegida como **Variable de pérdida forestal** no es una capa 0/1: por ejemplo una capa con un valor por periodo, un porcentaje, o un valor de relleno que no está declarado como nodata del ráster. Elige una capa binaria de pérdida forestal.

"The forest-loss layer '…' has no deforested pixels: no pixel holds the value 1, so there is nothing to train on. …"
    Comprueba que se eligieron la capa y el periodo correctos.

"Increase maximal distance defined in argument 'dist_bins'."
    Para un modelo JNR o de Ventana móvil: el **Umbral de deforestación (%)** no se alcanza dentro de los 5000 m del borde del bosque, la distancia máxima que busca la aplicación. Entrena de nuevo con un umbral menor, y comprueba que la **Variable de borde del bosque** es la distancia al borde del bosque al inicio del periodo.

"'win_size' must be an odd number." o "'win_size' must be lower or equal to 'blk_rows'."
    Un valor de **Tamaños de ventana (px, separados por coma)** es par, o mayor que **Filas por bloque**. Corrige la lista, o aumenta **Filas por bloque**.

"Layer '…' was harmonized before the app stored the categories of categorical layers. Harmonize it again in the Harmonization step."
    Una característica categórica del conjunto de datos no tiene categorías guardadas. Armoniza la capa de nuevo en el paso `Armonización <risk-harmonization_>`_ y luego entrena de nuevo.

"Error desconocido"
    El entrenamiento falló sin un texto de error. Entrena de nuevo; si vuelve a fallar, revisa las capas del conjunto de datos en los pasos anteriores.

Aparecen en la pestaña **Estadísticas**:

"Leyendo las estadísticas del archivo del modelo guardado…"
    El modelo se entrenó antes de que la aplicación registrara estadísticas: la aplicación lee lo que puede de los archivos del modelo. No se cambia nada en el proyecto.

"No hay estadísticas almacenadas para este modelo. Se entrenó antes de que se registraran estadísticas y no se encontró nada recuperable en el disco."
    Entrena el modelo de nuevo para obtener sus estadísticas. Para un modelo iCAR, la pestaña agrega "Los intervalos de credibilidad requieren las muestras de la posterior, que no se conservaron — vuelva a entrenar para calcularlos."

"La tabla de distancias (tab_dist.csv) ya no está en el disco — vuelva a entrenar para regenerarla."
    El archivo en el que se basa la curva de distancia de un modelo JNR o de Ventana móvil se borró, por ejemplo junto con otro modelo entrenado con el mismo conjunto de datos. Entrena el modelo de nuevo para recuperar la curva.

.. _risk-inference:

Inferencia
----------

Un modelo entrenado es un conjunto de reglas; una *predicción* es el mapa que esas reglas dan para una fecha. El paso **Inferencia** aplica un modelo del paso `Entrenar <risk-train_>`_ a las capas de un `conjunto de datos <risk-dataset_>`_ y escribe un *mapa de riesgo*: un ráster en el que cada píxel contiene un riesgo relativo del evento del objetivo del conjunto de datos (la deforestación, por ejemplo), de 1 (el más bajo) en adelante. El conjunto de datos decide la fecha: aplica el modelo al conjunto de datos del período de calibración para comprobarlo, al de un período posterior para validarlo, o a las capas más recientes para hacer un pronóstico.

El paso también importa un mapa de riesgo elaborado fuera de la aplicación, para mostrarlo en el mapa y evaluarlo en `Evaluación <risk-evaluation_>`_ junto a las predicciones de la propia aplicación.

El paso está bloqueado hasta que el proyecto tiene un modelo. Hasta entonces, su pestaña dice "Entrená primero un modelo".

.. shot: inference-list | The Inference step of the demo project martinique: the description line, the New prediction button and the Predictions (8) table (jnr_v1__calibration, mw_v1__calibration, which holds the two windows, then the calibration and validation predictions of glm_v1, rf_v1 and icar_v1), each row with its dataset under the name, its model chip, the "ready" status and the map / Details / Delete icons; one row shown on the map. Crop to the step panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/inference-list.png
    :alt: El paso Inferencia con tres predicciones

La lista de predicciones
^^^^^^^^^^^^^^^^^^^^^^^^

Debajo del botón **Nueva predicción**, la tabla **Predicciones** tiene una fila por predicción. Una ejecución de ventana móvil que escribió varios mapas (uno por tamaño de ventana) ocupa una sola fila. Una lista vacía dice "Aún no hay predicciones — ejecuta un modelo arriba."

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Parte de la fila
        -   Descripción
    *   -   **Nombre**
        -   El nombre de la predicción y, debajo, el conjunto de datos sobre el que se calculó. Un ráster importado muestra "imported" en lugar de un conjunto de datos.
    *   -   **Modelo**
        -   El modelo que produjo el mapa. Para un ráster importado, el nombre con el que se importó.
    *   -   **Estado**
        -   "en ejecución" mientras el mapa se calcula o se importa, "listo" cuando ya está guardado en el proyecto, o "falló". Una fila fallida muestra su error en rojo debajo; cuando el texto aparece cortado, selecciona **detalles** para leerlo completo.
    *   -   **Mostrar en el mapa** / **Quitar del mapa**
        -   Añade la predicción al mapa o la quita (consulta `Mostrar una predicción en el mapa <risk-inference-map_>`_). Mientras se prepara la capa, el icono es un reloj de arena.
    *   -   **Detalles**
        -   Abre un resumen de solo lectura de cómo se produjo la predicción (consulta `Detalles de una predicción <risk-inference-details_>`_).
    *   -   **Eliminar**
        -   Elimina la predicción (consulta `Eliminar una predicción <risk-inference-delete_>`_).
    *   -   **Editar**
        -   Solo en una fila fallida: vuelve a abrir el formulario con los valores de la ejecución fallida. Al añadirla de nuevo se inicia una nueva ejecución y se quita la fila fallida.
    *   -   **Descartar**
        -   Solo en una fila fallida: quita la fila de la lista. No se elimina nada del proyecto.

Una fila en ejecución no tiene acciones: una ejecución no se puede detener una vez iniciada. Cada ejecución aparece también como una notificación de tarea, titulada "Prediciendo: … sobre …" para la ejecución de un modelo o "Importando la predicción '…'" para una importación.

.. _risk-inference-new:

Crear una predicción
^^^^^^^^^^^^^^^^^^^^

.. shot: inference-form-model | The "New prediction" dialog with Source = Run a model, Trained model = glm_v1, Dataset = validation, Mask layer = forest_tmf (2010), and the Prediction name glm_v1__validation__forest_tmf_2010 suggested from them with its "Will be saved as '…'." line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/inference-form-model.png
    :alt: El diálogo Nueva predicción configurado para ejecutar un modelo GLM

1.  Selecciona **Nueva predicción**.
2.  Deja **Fuente** en **Ejecutar un modelo**.
3.  Elige el **Modelo entrenado** y luego el **Conjunto de datos** al que se aplicará.
4.  Completa los campos que dependen del modelo (consulta la tabla de abajo): **Capa de máscara** para un modelo GLM, Random Forest o iCAR, **Tamaños de ventana** para un modelo de ventana móvil.
5.  Revisa el **Nombre de predicción** y selecciona **Añadir**.

El diálogo se cierra y la nueva fila aparece en la lista como "en ejecución". Se pueden ejecutar varias predicciones al mismo tiempo.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Campo
        -   Qué hace
        -   Valor predeterminado y límites
    *   -   **Fuente**
        -   **Ejecutar un modelo** calcula un mapa con un modelo del proyecto. **Importar un ráster** incorpora un mapa elaborado en otro lugar (consulta `Importar un mapa de riesgo <risk-inference-import_>`_).
        -   **Ejecutar un modelo**.
    *   -   **Modelo entrenado**
        -   El modelo que calcula el mapa de riesgo.
        -   Obligatorio. Lista los modelos del paso `Entrenar <risk-train_>`_.
    *   -   **Conjunto de datos**
        -   El conjunto de datos a cuyas capas se aplica el modelo. Fija la fecha del mapa: el modelo lee las características del conjunto de datos, y los modelos de referencia y de ventana móvil leen además su objetivo.
        -   Obligatorio. El conjunto de datos necesita un objetivo y debe contener todas las variables que usa el modelo, con los mismos nombres que en el entrenamiento.
    *   -   **Tamaños de ventana**
        -   Solo para un modelo de ventana móvil: los tamaños de ventana entrenados que se ejecutarán, mostrados como chips, por ejemplo "5×5". Cada ventana seleccionada escribe su propio mapa de riesgo.
        -   Todas las ventanas del modelo. Al menos una.
    *   -   **Capa de máscara**
        -   Solo para un modelo GLM, Random Forest o iCAR: un ráster armonizado que limita dónde predice el modelo. Los píxeles donde este ráster vale 0 o nodata no reciben ningún valor de riesgo. Lo habitual es elegir la cobertura forestal al inicio del período, para que solo el bosque reciba un riesgo. **Sin máscara (predecir en toda el área)** predice en todos los píxeles donde todas las características tienen datos.
        -   Obligatorio: elige una capa o **Sin máscara (predecir en toda el área)**. Cuando el proyecto tiene exactamente una capa de cobertura forestal de Hansen, queda preseleccionada; en caso contrario, el campo empieza vacío. Se ofrecen todos los rásteres armonizados, salvo los objetivos de deforestación que cubren un intervalo de años.
    *   -   **Nombre de predicción**
        -   El nombre de la predicción en las listas y en sus archivos.
        -   Se sugiere a partir del modelo, el conjunto de datos y (para un modelo con máscara) la máscara, unidos por dos guiones bajos; una ejecución sin máscara termina en ``nomask``. Se conservan las letras, los dígitos, ``-`` y ``_``; cualquier otro carácter se convierte en ``_``. La línea bajo el campo muestra el nombre con el que se guarda la predicción.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/mask.gif
    :alt: Un modelo aplicado sin máscara da un riesgo a cada píxel donde sus características tienen datos, incluidos los terrenos ya deforestados y el poblado; con el bosque al inicio del período como máscara, solo los píxeles de bosque reciben un riesgo y los demás ninguno

Para un modelo de ventana móvil, la predicción se guarda una vez por ventana, con ``_w`` y el tamaño de la ventana añadidos al nombre (por ejemplo ``mw_v1__validation_w5`` y ``mw_v1__validation_w11``); la línea bajo el nombre las enumera todas.

Cuando el nombre ya está en uso, la línea bajo el campo advierte que al crear la predicción se reemplazará la existente, y **Añadir** pide confirmación (**¿Reemplazar existente?**) antes de sobrescribir el ráster existente. Se rechaza un nombre que usa una predicción todavía en ejecución. Para conservar ambos mapas, escribe otro nombre.

Qué necesita cada modelo del conjunto de datos
""""""""""""""""""""""""""""""""""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Modelo
        -   Qué lee la ejecución
    *   -   GLM, Random Forest
        -   Las características del conjunto de datos nombradas en la fórmula del modelo. El objetivo del conjunto de datos solo aporta la cuadrícula de la salida.
    *   -   iCAR
        -   Lo mismo, más el ráster de efectos aleatorios espaciales (rho) escrito en el entrenamiento. Ese ráster es más grueso que la cuadrícula del proyecto: en la predicción se remuestrea a cada píxel por interpolación bilineal y se suma al predictor lineal del modelo.
    *   -   Referencia (JNR)
        -   El objetivo del conjunto de datos (la deforestación durante el período del conjunto de datos) y las tres capas elegidas en el entrenamiento: bosque al inicio del período, distancia al borde del bosque y subjurisdicciones. El conjunto de datos debe contener capas con esos nombres.
    *   -   Ventana móvil
        -   El objetivo del conjunto de datos y las capas de bosque y de distancia al borde del bosque elegidas en el entrenamiento, más las tasas locales de deforestación calculadas en el entrenamiento para cada ventana.

Los modelos de referencia y de ventana móvil calculan una tabla de tasas de deforestación sobre el período del conjunto de datos, por lo que necesitan la duración de ese período. La aplicación la lee del nombre del objetivo del conjunto de datos, como la diferencia entre los dos primeros años de cuatro dígitos que contiene (``…_2010_2020`` da diez años). El objetivo debe ser una capa binaria: 1 para deforestado, 0 para no deforestado.

.. _risk-inference-output:

Qué escribe una ejecución
^^^^^^^^^^^^^^^^^^^^^^^^^

Cada predicción es un GeoTIFF de una sola banda con números enteros de 1 a 65535 sobre la cuadrícula del proyecto, con 0 como nodata. Un valor más alto significa un riesgo mayor. La aplicación no escribe un ráster de probabilidad aparte: los valores siguientes son la única salida.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Modelo
        -   Valores del mapa de riesgo
        -   Archivos, en la carpeta del proyecto
    *   -   GLM, Random Forest, iCAR
        -   La probabilidad de deforestación predicha, estirada linealmente de 0–1 a 1–65535 (una probabilidad de uno en un millón o menos da 1, una probabilidad de 1 da 65535). 0 donde una característica no tiene datos o donde la máscara excluye el píxel.
        -   ``far_glm``, ``far_rf`` o ``far_icar``, luego una carpeta con el nombre de la predicción y luego ``<dataset>.tif``.
    *   -   Referencia (JNR)
        -   Clases de vulnerabilidad por subjurisdicción: el número de la clase multiplicado por 1000, más el número de la subjurisdicción, de 1001 a 30999. Las clases siguen la distancia al borde del bosque (intervalos fijados en el entrenamiento). 0 fuera del bosque al inicio del período.
        -   ``rmj_bm``, luego una carpeta con el nombre de la predicción y luego ``prob_bm_<dataset>.tif`` y ``defrate_cat_bm_<dataset>.csv``.
    *   -   Ventana móvil
        -   La tasa local de deforestación calculada en el entrenamiento para esa ventana, en clases de 1 a 65535. Los píxeles más alejados del borde del bosque que el umbral de distancia hallado en el entrenamiento se asignan a la clase 1, la más baja. 0 fuera del bosque al inicio del período.
        -   ``rmj_mw``, luego una carpeta con el nombre de la predicción, luego una carpeta con el nombre del conjunto de datos y luego ``prob_mw_<window>_<dataset>.tif`` y ``defrate_cat_mw_<window>_<dataset>.csv`` para cada ventana.

Las ejecuciones de referencia y de ventana móvil escriben además una *tabla de tasas de deforestación* junto a cada mapa (``defrate_cat_*.csv``), con una línea por clase del mapa. Es lo que lee `Asignación de deforestación <risk-allocation_>`_ para convertir el mapa en hectáreas. Sus columnas:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Columna
        -   Contenido
    *   -   ``cat``
        -   La clase (el valor de píxel del mapa de riesgo).
    *   -   ``nfor``
        -   Píxeles de la clase que eran bosque al inicio del período del conjunto de datos.
    *   -   ``ndefor``
        -   Píxeles de la clase deforestados durante el período.
    *   -   ``rate_obs``
        -   La tasa anual de deforestación observada de la clase: 1 − (1 − ``ndefor``/``nfor``) elevado a la potencia 1/años.
    *   -   ``rate_mod``
        -   La tasa relativa que da el modelo. Ventana móvil: el número de la clase estirado linealmente de vuelta a una tasa entre uno en un millón y 1, y 0 para la clase 1. Referencia: ``ndefor``/``nfor``.
    *   -   ``rate_abs``
        -   ``rate_mod`` multiplicado por un único factor de corrección para todo el mapa, elegido de modo que las tasas aplicadas al bosque de cada clase devuelvan la deforestación total observada en el período.
    *   -   ``time_interval``, ``pixel_area``
        -   La duración del período en años y el área de un píxel en hectáreas.
    *   -   ``defor_dens``
        -   La deforestación esperada por píxel y por año, en hectáreas: ``rate_abs`` × ``pixel_area`` / ``time_interval``.

La tabla de referencia solo enumera las clases que contienen bosque. Una ejecución GLM, Random Forest o iCAR no escribe una tabla de este tipo; `Evaluación <risk-evaluation_>`_ calcula una para cada mapa que evalúa.

.. _risk-inference-import:

Importar un mapa de riesgo
^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: inference-form-import | The "New prediction" dialog with Source = Import a raster, a GeoTIFF picked in Select raster file, Value scale = Probability 0..1 (rescaled to 1..65535), the "What the import expects" list, and the Prediction name suggested from the file name with its "Will be saved as '…'." line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/inference-form-import.png
    :alt: El diálogo Nueva predicción configurado para importar un ráster

Un mapa de riesgo producido fuera de la aplicación (por ejemplo, con el complemento deforisk de QGIS) se convierte en una predicción del proyecto. El proyecto necesita primero su ráster de referencia, que se define en el paso `Armonización <risk-harmonization_>`_: la importación se coloca sobre esa cuadrícula.

1.  Selecciona **Nueva predicción** y luego elige **Importar un ráster** en **Fuente**.
2.  En **Seleccionar archivo ráster**, elige el archivo en tu carpeta de SEPAL.
3.  Elige la **Escala de valores** del archivo.
4.  Revisa el **Nombre de predicción** y selecciona **Añadir**.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Campo
        -   Qué hace
        -   Valor predeterminado y límites
    *   -   **Seleccionar archivo ráster**
        -   El mapa de riesgo que se importará.
        -   Un GeoTIFF (``.tif`` o ``.tiff``) con exactamente una banda numérica y un sistema de referencia de coordenadas. Cualquier proyección y tamaño de píxel: el archivo se reproyecta a la cuadrícula del proyecto con remuestreo por vecino más cercano.
    *   -   **Escala de valores**
        -   Cómo se leen los valores del archivo. **Probabilidad 0..1 (se reescala a 1..65535)**: los valores son probabilidades y se estiran a la escala de la aplicación, como la salida de un GLM. **Escala de riesgo 1..65535 (se usa tal cual)**: los valores ya están en la escala de la aplicación; se redondean a números enteros y se conservan.
        -   Obligatorio, sin valor predeterminado. Los valores del archivo deben ajustarse a la escala elegida (consulta `Mensajes frecuentes <risk-inference-messages_>`_).
    *   -   **Nombre de predicción**
        -   El nombre del mapa importado en las listas.
        -   Se sugiere a partir del nombre del archivo. Los espacios se convierten en guiones; los caracteres que no sean letras, dígitos, ``.``, ``-`` y ``_`` se descartan. Una importación nunca reemplaza una predicción: cuando el nombre ya está ocupado, se añade ``-2``, ``-3`` y así sucesivamente, y la línea bajo el campo muestra el nombre que recibe la importación.

Cómo se leen los valores:

-   Los píxeles que contienen el valor nodata del archivo, y los píxeles fuera de la extensión del archivo, quedan fuera del mapa.
-   En la escala de riesgo, 0 es nodata.
-   En la escala de probabilidad, 0 es un valor real, la probabilidad más baja, y se conserva (se convierte en 1).
-   Un valor más alto debe significar un riesgo mayor.

El archivo se comprueba en dos etapas. Al seleccionar **Añadir**, el diálogo comprueba que se abre, que tiene una banda y que tiene un sistema de referencia de coordenadas; un problema se muestra en rojo en el diálogo, que permanece abierto. El rango de valores lo comprueba después la fila en ejecución, porque lee el archivo completo: un archivo que no se ajusta a la escala elegida da una fila "falló" con el motivo. Usa **Editar** en esa fila para cambiar la escala o el archivo.

El mapa importado se escribe en la carpeta ``imported_predictions`` del proyecto, como un ráster del mismo tipo que las predicciones de la propia aplicación. El archivo original no se modifica.

.. _risk-inference-map:

Mostrar una predicción en el mapa
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: inference-map | The map of the demo project with a GLM prediction shown: the green-orange-red-black risk ramp over Martinique and the legend "Deforestation risk" with its "Lower risk" and "Higher risk" ends. Include the Predictions row with its map icon on. Crop to the map and the row.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/inference-map.png
    :alt: Una predicción mostrada en el mapa con su leyenda

Selecciona **Mostrar en el mapa** en una fila "listo". La primera vez, la aplicación puede generar una copia del ráster a resolución reducida para dibujarlo rápido, lo que tarda un momento en un área grande: el icono es un reloj de arena hasta que la capa está en el mapa. Selecciona **Quitar del mapa** para quitarla. Una fila de ventana móvil añade o quita todos sus mapas a la vez. La vista del mapa no se mueve: acércate tú mismo al área de interés.

Los colores son fijos para cada tipo de modelo, de modo que dos mapas del mismo tipo se comparan directamente. Todas las rampas van del verde al negro pasando por el naranja y el rojo; se diferencian en dónde cambian los colores:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Predicción
        -   Rampa de color
    *   -   GLM, Random Forest, iCAR, ráster importado
        -   Verde en 1, naranja en 39322, rojo en 52429, negro en 65535 (probabilidades de aproximadamente 0, 0.6, 0.8 y 1).
    *   -   Referencia (JNR)
        -   Verde oscuro en 1001, verde en 2000, naranja en 10000, rojo en 20000, negro en 30999: el color sigue la clase de vulnerabilidad.
    *   -   Ventana móvil
        -   Verde oscuro en 1, verde en 2, naranja en 200, rojo en 2000, negro en 65535: la mayor parte de la rampa se dedica a las clases bajas, donde está la mayoría de los píxeles.

Los píxeles sin valor (0) son transparentes.

La leyenda del mapa se titula **Riesgo de deforestación** y muestra la rampa entre **Menor riesgo** y **Mayor riesgo**. No lleva números, porque los valores de píxel son relativos. Cuando hay varias capas en el mapa, la leyenda enumera la predicción bajo su nombre; los mapas de una fila de ventana móvil se enumeran uno por uno.

.. _risk-inference-details:

Detalles de una predicción
^^^^^^^^^^^^^^^^^^^^^^^^^^

Selecciona **Detalles** en una fila "listo" para abrir un diálogo de solo lectura, titulado con el nombre de la predicción, que indica cómo se produjo el mapa. Los valores se guardaron con la predicción cuando se escribió: no cambian aunque después el modelo se entrene de nuevo, se renombre o se elimine.

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Parte
        -   Contenido
    *   -   **Fuente** y **Creada**
        -   **Ejecutar un modelo** o **Importar un ráster**, y la fecha y la hora de la ejecución.
    *   -   **Modelo**
        -   El tipo de modelo (**Modelo entrenado**), su **Nombre del modelo** y las opciones elegidas en el formulario: **Capa de máscara** para una ejecución GLM, Random Forest o iCAR, **Tamaños de ventana** para una ejecución de ventana móvil. **Parámetros avanzados** despliega la **Fórmula del modelo** y los parámetros con los que se entrenó el modelo.
    *   -   **Conjunto de datos**
        -   El **Conjunto de datos** al que se aplicó el modelo, su **Objetivo** y sus **Variables explicativas**.
    *   -   **Salida**
        -   La ruta del ráster (**Ráster de salida**), o una línea por ventana (por ejemplo **Ventana 5**) para una ejecución de ventana móvil.

Para un ráster importado, el diálogo dice "Este ráster se importó; no lo produjo un modelo de este proyecto." y muestra la **Escala de valores** elegida, el **Archivo de origen**, su **CRS de origen**, **Resolución de origen**, **Tipo de dato de origen** y **Rango de valores de origen**, y luego el **Ráster de salida**.

Selecciona **Cerrar** para salir del diálogo.

.. _risk-inference-delete:

Eliminar una predicción
^^^^^^^^^^^^^^^^^^^^^^^

Selecciona **Eliminar** en la fila y luego confirma en el diálogo **¿Eliminar predicciones?**. La predicción se quita del proyecto y su ráster se borra del disco; una fila de ventana móvil elimina los mapas de todas sus ventanas, y el diálogo indica cuántos rásteres se borran. Una predicción mostrada en el mapa se quita primero de él. Esta acción no se puede deshacer.

Las evaluaciones ya guardadas conservan sus tablas y gráficos. Las tablas de tasas de deforestación escritas junto a un mapa de referencia o de ventana móvil permanecen en el disco.

.. _risk-inference-messages:

Mensajes frecuentes
^^^^^^^^^^^^^^^^^^^

"Seleccioná un modelo entrenado válido." o "Seleccioná un conjunto de datos válido."
    Elige un valor en **Modelo entrenado** y en **Conjunto de datos**.

"Asigná una capa de máscara o elegí 'Sin máscara'."
    Una ejecución GLM, Random Forest o iCAR necesita una decisión sobre la máscara. Elige una capa en **Capa de máscara**, o **Sin máscara (predecir en toda el área)**.

"Seleccione al menos un tamaño de ventana."
    Conserva al menos un chip en **Tamaños de ventana**.

"Ingresá un nombre de predicción (letras, números, - o _)."
    El nombre está vacío o no contiene ninguna letra ni dígito.

"Se está generando una predicción llamada '…' — esperá a que termine o elegí otro nombre."
    Una fila en ejecución ya usa este nombre. Espera a que termine o escribe otro nombre.

"Al conjunto de datos '…' le faltan variables que usa el modelo '…': …. Agregalas al conjunto de datos con los mismos nombres usados en el entrenamiento, o elegí otro conjunto de datos."
    Al conjunto de datos le falta una variable de la fórmula del modelo. Añade las variables indicadas al conjunto de datos en el paso `Conjunto de datos <risk-dataset_>`_, con los nombres usados en el entrenamiento, o elige un conjunto de datos que las tenga.

"Dataset '…' has no target set."
    Asigna un objetivo al conjunto de datos en el paso `Conjunto de datos <risk-dataset_>`_.

"Cannot derive time_interval from target '…'."
    Una ejecución de referencia o de ventana móvil lee la duración del período del nombre del objetivo del conjunto de datos, que debe contener dos años de cuatro dígitos (el inicio y el fin del período). Elige un conjunto de datos cuyo objetivo tenga un nombre así.

"The forest-loss layer '…' is not binary: its values range from … to …, but only 0 and 1 are allowed (1 = deforested, 0 = not)."
    El objetivo del conjunto de datos no es una capa de deforestación 0/1. El mensaje enumera las causas habituales: una capa con una clase por período, una capa de porcentaje o continua, o un valor de relleno como 255 que no está declarado como nodata.

"The forest-loss layer '…' has no deforested pixels: …"
    Ningún píxel del objetivo contiene el valor 1. Comprueba que se eligieron la capa y el período correctos.

"JNRBenchmarkModel requires feature '…' but it was not found in the dataset features."
    Al conjunto de datos le falta una de las capas con las que se entrenó el modelo de referencia (bosque, distancia al borde del bosque o subjurisdicciones). El mensaje enumera las capas que tiene el conjunto de datos. Añade la capa que falta al conjunto de datos con el mismo nombre.

"Defina el ráster de referencia en el paso de Armonización antes de importar una predicción: la importación se reproyecta a esa malla."
    El proyecto aún no tiene ráster de referencia. Defínelo en el paso `Armonización <risk-harmonization_>`_ y luego importa.

"Seleccione un archivo ráster para importar.", "Escriba un nombre para la predicción importada." o "Elija la escala de valores del ráster."
    Completa el campo que indica el mensaje.

"The raster has … bands; a prediction must have exactly one."
    Exporta solo la banda de riesgo a un GeoTIFF e importa ese archivo.

"The raster has no coordinate reference system, so it cannot be placed on the project grid. Assign a CRS to the file first."
    Asigna el sistema de referencia de coordenadas en un SIG y luego importa de nuevo.

"Values range from … to …, but the raster was declared as probabilities 0..1. Either pick the 1..65535 risk scale or rescale the file."
    El archivo contiene valores superiores a 1. Usa **Editar** en la fila fallida y elige **Escala de riesgo 1..65535 (se usa tal cual)**, o reescala el archivo a 0–1.

"Values range from … to …, at or below 1, but the raster was declared on the 1..65535 risk scale — that is a probability raster. Pick the probability 0..1 scale instead."
    Usa **Editar** en la fila fallida y elige **Probabilidad 0..1 (se reescala a 1..65535)**.

"Values range from … to …, above the 1..65535 risk scale. Rescale the file first."
    Reescala el archivo para que su valor más alto sea 65535 o menos.

"The raster holds negative values (range … to …); a risk map cannot. Check that fill values are declared as the raster's nodata."
    Un valor de relleno como -9999 se lee como dato. Decláralo como el valor nodata del archivo y luego importa de nuevo.

"The raster is constant (range … to …, every pixel is the same value); it carries no risk information."
    Comprueba que se exportaron el archivo y la banda correctos.

"No se pudo alternar la predicción en el mapa: …"
    No se pudo añadir ni quitar la capa. El texto tras los dos puntos indica la causa, por ejemplo un archivo ráster que ya no está en el disco.

.. _risk-evaluation:

Evaluación
----------

El paso **Evaluación** mide qué tan bien coinciden los mapas de riesgo con lo que ocurrió. Superpone al área una cuadrícula gruesa de celdas cuadradas y compara, celda por celda, el área del evento (la deforestación, por ejemplo) que predice un mapa con el área observada durante un período, como en la validación de la herramienta de mapeo de riesgo de Jurisdictional and Nested REDD+ (JNR). Los campos y los gráficos hablan de deforestación y de bosque sea cual sea el evento (consulta `Eventos distintos de la deforestación <risk-background-events_>`_). Todos los mapas de una evaluación se evalúan contra la misma capa observada, la *verdad*, de modo que los mapas de distintos modelos y distintos conjuntos de datos se comparan en igualdad de condiciones.

El paso está bloqueado hasta que el proyecto tiene una predicción. Hasta entonces, su pestaña dice "Ejecutá la inferencia para crear predicciones primero".

.. shot: evaluation-list | The Evaluation step of the demo project: the description line with its information icon, the New evaluation button and the Saved evaluations (1) table with its one row (truth loss_forest_tmf_2010_2020 with "… minutes ago" under it, 9 maps, the "ready" status, the Details and Delete icons). Crop to the step panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/evaluation-list.png
    :alt: El paso Evaluación con dos evaluaciones guardadas

La lista de evaluaciones
^^^^^^^^^^^^^^^^^^^^^^^^

El icono de información junto a la descripción abre **Sobre la evaluación de mapas**, un breve recordatorio de las entradas y de los cuatro índices.

Debajo del botón **Nueva evaluación**, la tabla **Evaluaciones guardadas** tiene una fila por ejecución, de la más antigua a la más reciente. Las ejecuciones se guardan con el proyecto. Una lista vacía dice "Aún no hay evaluaciones guardadas — ejecuta una arriba."

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Parte de la fila
        -   Descripción
    *   -   **Verdad**
        -   El nombre de la capa de verdad, seguido de su año cuando lo tiene. Debajo, cuándo se inició la ejecución: "ahora mismo", "hace 12 minutos", "hace 3 horas", "hace 5 días", o la fecha pasados 30 días.
    *   -   **Mapas**
        -   El número de mapas que se pidió evaluar en la ejecución.
    *   -   **Estado**
        -   "en ejecución", "listo" cuando los resultados están guardados, o "falló" con el error en rojo debajo de la fila.
    *   -   **Detalles**
        -   Abre los resultados (consulta `Leer los resultados <risk-evaluation-results_>`_).
    *   -   **Eliminar**
        -   Elimina la ejecución (consulta `Eliminar una evaluación <risk-evaluation-delete_>`_).
    *   -   **Descartar**
        -   Solo en una fila fallida: quita la fila de la lista.

La misma verdad se puede evaluar varias veces: cada ejecución es una fila propia y conserva sus propios archivos. Una ejecución no se puede detener una vez iniciada; aparece también como una notificación de tarea titulada "Evaluando predicciones (…)".

.. _risk-evaluation-new:

Crear una evaluación
^^^^^^^^^^^^^^^^^^^^

.. shot: evaluation-form | The "New evaluation" dialog of the demo project with Truth — observed deforestation = loss_forest_tmf_2010_2020, Forest at period start = forest_tmf (2010), Interval (years) = 10 with its hint, Maps to evaluate (empty = all) left empty, Cell size(s) = "50, 100", the four metrics as chips and Recompute defrate on. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/evaluation-form.png
    :alt: El diálogo Nueva evaluación completado para el período 2010 a 2020

1.  Selecciona **Nueva evaluación**.
2.  En **Verdad — deforestación observada**, elige la capa de deforestación observada durante el período contra el que se validará.
3.  Revisa **Bosque al inicio del período** e **Intervalo (años)**, que la aplicación completa a partir de la verdad cuando puede.
4.  En **Mapas a evaluar (vacío = todos)**, elige las predicciones que se evaluarán, o deja el campo vacío para evaluarlas todas.
5.  Define los tamaños de celda y las demás opciones, y luego selecciona **Añadir**.

La ejecución aparece en la lista como "en ejecución". Un problema con el formulario se muestra en rojo en el diálogo, que permanece abierto.

.. list-table::
    :header-rows: 1
    :widths: 24 46 30

    *   -   Campo
        -   Qué hace
        -   Valor predeterminado y límites
    *   -   **Verdad — deforestación observada**
        -   El ráster de la deforestación que ocurrió durante el período de validación: 1 donde se perdió bosque, cualquier otro valor en el resto.
        -   Obligatorio. Lista todas las capas armonizadas del proyecto, con su año cuando lo tienen.
    *   -   **Bosque al inicio del período**
        -   La cobertura forestal al inicio de ese período: 1 para bosque. Define el bosque que podía perderse, de modo que solo cuenta este bosque (y los píxeles perdidos en la verdad).
        -   Obligatorio, y distinto de la verdad. Empieza en la primera capa de cobertura forestal de Hansen del proyecto. Cuando se elige como verdad un objetivo de deforestación predefinido, cambia a la capa de bosque que le corresponde (misma definición de bosque, año inicial del objetivo) si el proyecto la tiene.
    *   -   **Intervalo (años)**
        -   La duración del período de validación.
        -   Se lee del nombre de la verdad como la diferencia entre sus dos primeros años de cuatro dígitos; se puede editar. Un número entero mayor que cero.
    *   -   **Mapas a evaluar (vacío = todos)**
        -   Las predicciones que se evaluarán. Cada entrada indica el tipo de modelo (con el tamaño de ventana para un mapa de ventana móvil), el nombre de la predicción y luego su conjunto de datos.
        -   Vacío, lo que significa todas las predicciones del proyecto.
    *   -   **Tamaño(s) de celda — cuadrícula gruesa (píxeles)**
        -   El lado de las celdas cuadradas de la cuadrícula, en píxeles de la cuadrícula del proyecto. Indica varios tamaños, separados por comas o espacios, para ver cómo cambian las puntuaciones con la escala: cada tamaño añade una línea por mapa a los resultados.
        -   ``300``. Números enteros mayores que cero; un tamaño escrito dos veces se usa una sola vez.
    *   -   **Métricas a mostrar**
        -   Los índices que se muestran en la tabla y los gráficos de resultados: MedAE, R², RMSE y wRMSE. Los cuatro se calculan y se guardan siempre en los archivos; esto solo elige lo que muestran los resultados.
        -   Los cuatro. Al menos uno.
    *   -   **Recalcular tasa de deforestación**
        -   Cuando está activado, la tabla de tasas de deforestación de cada mapa se calcula de nuevo a partir de la verdad. Cuando está desactivado, se reutiliza una tabla ya calculada para el mismo mapa y la misma verdad por una ejecución anterior, lo que ahorra tiempo en un área grande.
        -   Activado.

Cuando la verdad es un objetivo de deforestación predefinido y su capa de bosque no está en el proyecto, una línea bajo **Bosque al inicio del período** nombra la capa y el año que hay que añadir y armonizar en `Variables <risk-variables_>`_ ("Este objetivo se compara con … (…) como bosque al inicio del período: agrégalo y procésalo en Variables para evaluar."). La evaluación puede ejecutarse igualmente con otra capa de bosque, pero entonces el bosque que cuenta no coincidiría con la verdad.

.. tip::

    Una celda de 300 píxeles sobre una cuadrícula de 30 m mide 9 km de lado, es decir, 8100 ha. Las celdas pequeñas exigen al mapa ubicar la deforestación con precisión; las celdas grandes solo le exigen acertar el patrón general. Compara los mapas con el mismo tamaño de celda.

.. _risk-evaluation-method:

Qué se calcula
^^^^^^^^^^^^^^

Para cada mapa, la ejecución sigue estos pasos:

1.  *Tasas por clase.* Los píxeles del mapa se agrupan por valor (su clase de riesgo). Para cada clase, la aplicación cuenta los píxeles que eran bosque al inicio del período y los deforestados en la verdad. Cada clase recibe una tasa relativa que crece linealmente con su valor, de 0 para el valor 1 a 1 para el valor 65535. Luego todas las tasas se multiplican por un único factor de corrección para que, aplicadas al bosque de cada clase, devuelvan la deforestación total observada. Por lo tanto, el mapa solo decide *dónde* se predice la deforestación, nunca *cuánta*.
2.  *Predicho y observado por celda.* El área se divide en celdas cuadradas del tamaño elegido (las celdas de la última fila y columna pueden ser más pequeñas). En cada celda, la deforestación predicha es la suma, sobre sus píxeles, de la tasa corregida de su clase multiplicada por el área del píxel; la deforestación observada es el área perdida en la verdad. Ambas están en hectáreas, para todo el período. Las celdas sin bosque al inicio del período quedan fuera.
3.  *Índices.* Los valores predichos y observados de las celdas restantes se comparan con los cuatro índices siguientes, cada uno redondeado a dos decimales.

.. list-table::
    :header-rows: 1
    :widths: 14 46 40

    *   -   Índice
        -   Definición
        -   Cómo leerlo
    *   -   MedAE
        -   Error absoluto mediano: la mediana, sobre las celdas, de la diferencia absoluta entre la deforestación predicha y la observada, en hectáreas.
        -   El error de una celda típica. Cuanto más bajo, mejor. Ignora las pocas celdas con errores muy grandes.
    *   -   R²
        -   El cuadrado del coeficiente de correlación entre la deforestación predicha y la observada sobre las celdas. Sin unidad, de 0 a 1.
        -   La parte de la variación entre celdas que el mapa sigue. Cuanto más alto, mejor. Premia a un mapa que ordena bien las celdas, aunque sus valores sean demasiado altos o demasiado bajos.
    *   -   RMSE
        -   Raíz del error cuadrático medio: la raíz cuadrada de la media de las diferencias al cuadrado, en hectáreas.
        -   Cuanto más bajo, mejor. Los errores grandes pesan mucho más que en el MedAE, de modo que unos pocos focos mal predichos lo elevan.
    *   -   wRMSE
        -   Lo mismo, con cada celda ponderada por su parte del bosque al inicio del período.
        -   Cuanto más bajo, mejor. Las celdas con poco bosque (en el borde del área, o en su mayor parte desmontadas) cuentan menos.

Debido a la corrección del paso 1, el total predicho sobre el bosque es igual al total observado para todos los mapas. Una diferencia en los índices entre dos mapas es, por lo tanto, una diferencia en dónde ubican la deforestación. Compara los índices solo entre filas con el mismo tamaño de celda: los errores en hectáreas crecen con el tamaño de las celdas.

.. note::

    Las tasas del paso 1 se calculan de la misma manera para todos los tipos de mapa, incluidos los mapas de referencia y los rásteres importados: el valor de píxel se lee como un riesgo relativo. Un mapa cuyos valores más altos no significan un riesgo mayor obtiene una mala puntuación.

Un mapa que no se puede evaluar (por ejemplo, porque su ráster ya no está en el disco) queda fuera de los resultados sin detener la ejecución: comprueba que la tabla tiene una línea para cada mapa que elegiste.

.. _risk-evaluation-results:

Leer los resultados
^^^^^^^^^^^^^^^^^^^

Selecciona **Detalles** en una fila "listo". Los resultados se abren en un diálogo ancho, titulado con el nombre de la verdad, con tres pestañas: **Tabla**, **Gráficos** y **Pred. vs obs.** Selecciona **Cerrar** para salir. Una ejecución en la que no se pudo evaluar ningún mapa dice "No hay índices almacenados para esta ejecución."

Tabla
"""""

.. shot: evaluation-table | The results dialog of the demo evaluation on the Table tab: one line per map and cell size (nine maps, cell sizes 50 and 100, 18 lines) with the columns prediction, model, period, truth, csize_coarse_grid, csize_coarse_grid_ha, ncell, MedAE, R2, RMSE, wRMSE. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/evaluation-table.png
    :alt: La pestaña Tabla de los resultados de la evaluación

La tabla tiene una línea por mapa y por tamaño de celda, ordenada por tamaño de celda, luego por conjunto de datos y luego por modelo.

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Columna
        -   Contenido
    *   -   ``prediction``
        -   El identificador del mapa: el modelo, el conjunto de datos, ``y`` con el año del propio conjunto de datos del modelo y, para un mapa de ventana móvil, la ventana (por ejemplo ``glm_v1__validation_y2001`` para un mapa del conjunto de datos ``validation`` hecho por un modelo entrenado con datos de 2001). La columna ``model`` da el nombre completo de la predicción.
    *   -   ``model``
        -   La etiqueta del mapa: el tipo de modelo (GLM, RF, ICAR, MW con su ventana, JNR) seguido del nombre de la predicción.
    *   -   ``period``
        -   El conjunto de datos sobre el que se calculó el mapa ("imported" para un ráster importado).
    *   -   ``truth``
        -   La capa de verdad de la ejecución.
    *   -   ``csize_coarse_grid``, ``csize_coarse_grid_ha``
        -   El lado de las celdas en píxeles y el área de una celda completa en hectáreas.
    *   -   ``ncell``
        -   El número de celdas comparadas (las que tienen bosque al inicio del período).
    *   -   ``MedAE``, ``R2``, ``RMSE``, ``wRMSE``
        -   Los índices elegidos en **Métricas a mostrar**.

Gráficos
""""""""

.. shot: evaluation-charts | The results dialog of the demo evaluation on the Charts tab: four bar charts, two per row, titled "MedAE (ha) ↓", "R² ↑", "RMSE (ha) ↓" and "wRMSE (ha) ↓", each with one group of bars per map (nine groups) and one bar per cell size (legend "csize 50 px", "csize 100 px"). Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/evaluation-charts.png
    :alt: La pestaña Gráficos, que compara los mapas en cada índice

La pestaña **Gráficos** compara los mapas, con un gráfico de barras por cada índice mostrado, dos por fila: "MedAE (ha) ↓", "R² ↑", "RMSE (ha) ↓" y "wRMSE (ha) ↓". La flecha indica el sentido de una mejor puntuación: hacia abajo para los errores, hacia arriba para R².

En cada gráfico, el eje horizontal enumera los mapas (la etiqueta del mapa y luego su conjunto de datos) y cada mapa tiene una barra por tamaño de celda, en tonos de claro a oscuro a medida que crecen las celdas. Con varios tamaños de celda, una leyenda los nombra ("csize 300 px"); selecciona una entrada para ocultar o mostrar sus barras. Pasa el cursor sobre una barra para leer el mapa, el valor y el tamaño de celda.

Predicho frente a observado
"""""""""""""""""""""""""""

.. shot: evaluation-pred-obs | The results dialog of the demo evaluation on the "Pred. vs obs." tab with Cell size (pixels) = 50: the cards of the nine maps side by side, each with the model chip, the prediction name, the "dataset · target" line, the scatter titled "Grid cells of … ha" with the red dashed line and the "MedAE = … ha / R2 = … / n = 588" block, and the Download plot link; the tooltip of one point open. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/evaluation-pred-obs.png
    :alt: Los gráficos de predicho frente a observado de los nueve mapas

La pestaña **Pred. vs obs.** muestra una tarjeta por mapa, una al lado de otra, para un tamaño de celda. Cuando la ejecución tiene varios tamaños de celda, elige uno en **Tamaño de celda (píxeles)**; la pestaña se abre en el más pequeño.

Cada tarjeta está encabezada por el tipo de modelo, el nombre de la predicción y, debajo, su conjunto de datos y el objetivo de ese conjunto de datos. El gráfico tiene un punto por celda de la cuadrícula:

-   El eje horizontal es la deforestación observada de la celda y el eje vertical la predicha, ambas en hectáreas y con el mismo rango.
-   La línea roja discontinua es la línea de concordancia perfecta. Un punto por encima de ella es una celda donde el mapa predice más deforestación de la observada; un punto por debajo, menos. Cuanto más ceñida esté la nube a la línea, mejor es el mapa.
-   El título indica el área de una celda ("Celdas de cuadrícula de … ha"), y el bloque de la esquina superior izquierda repite el MedAE, el R² y el número de celdas (n) del mapa con este tamaño de celda.
-   Pasa el cursor sobre una celda para leer su número, su deforestación observada y predicha, su área de bosque al inicio del período y su residuo (predicho menos observado), todo en hectáreas.
-   Haz zoom con la rueda del ratón; ambos ejes se amplían juntos, de modo que la línea conserva su pendiente.

Un mapa con más de 10000 celdas se reduce para mostrarlo: el área del gráfico se divide en una cuadrícula fina de 200 por 200 cuadros y se conserva un punto en cada cuadro que contenga alguno. La forma de la nube y todos los puntos aislados se mantienen, y los puntos conservados muestran sus valores reales. Una línea bajo el gráfico dice entonces, por ejemplo, "Mostrando 8,412 de 25,300 puntos". Los índices y los archivos usan siempre todas las celdas.

**Descargar gráfico**, bajo cada tarjeta, guarda el gráfico como imagen PNG, con todos los puntos, el título, la línea 1:1 y los índices: úsalo en informes.

Archivos de salida
^^^^^^^^^^^^^^^^^^

Cada ejecución escribe sus archivos en su propia carpeta dentro de la carpeta del proyecto: ``evaluation``, luego una carpeta con el nombre de la verdad y luego una carpeta con el nombre de la ejecución.

.. list-table::
    :header-rows: 1
    :widths: 42 58

    *   -   Archivo
        -   Contenido
    *   -   ``indices_all.csv``
        -   La tabla de resultados: una línea por mapa y tamaño de celda, con los cuatro índices.
    *   -   ``defrate_cat_<map>_<dataset>.csv``
        -   La tabla de tasas de deforestación de un mapa contra la verdad, con las columnas descritas en `Qué escribe una ejecución <risk-inference-output_>`_.
    *   -   ``pred_obs_<map>_<dataset>_<cell size>.csv``
        -   Una línea por celda: ``cell``, ``nfor_obs`` y ``ndefor_obs`` (píxeles de bosque al inicio y de deforestación), ``nfor_obs_ha``, ``ndefor_obs_ha`` y ``ndefor_pred_ha`` (lo mismo y la predicción, en hectáreas).
    *   -   ``pred_obs_<map>_<dataset>_<cell size>.png``
        -   El gráfico de predicho frente a observado.
    *   -   ``indices_<map>_<dataset>_<cell size>.csv``
        -   Los índices de un mapa con un tamaño de celda.

Aquí ``<map>`` es la etiqueta de la columna ``model``. La ejecución más reciente sobre una verdad copia además sus archivos en la carpeta de la verdad, un nivel más arriba.

.. _risk-evaluation-delete:

Eliminar una evaluación
^^^^^^^^^^^^^^^^^^^^^^^

Selecciona **Eliminar** en la fila y luego confirma en el diálogo **¿Eliminar evaluación?**. La ejecución se quita del proyecto y su carpeta propia se borra. Las copias en la carpeta de la verdad permanecen. Las predicciones no se modifican. Esta acción no se puede deshacer.

Mensajes frecuentes
^^^^^^^^^^^^^^^^^^^

"Aún no hay variables armonizadas — completá los pasos anteriores primero."
    El proyecto no tiene ninguna capa armonizada que usar como verdad. Añade y armoniza la deforestación observada y la cobertura forestal del período de validación en `Variables <risk-variables_>`_ y `Armonización <risk-harmonization_>`_.

"Aún no hay predicciones disponibles — ejecutá inferencia primero."
    **Nueva evaluación** está deshabilitado porque al proyecto no le queda ninguna predicción. Crea una en `Inferencia <risk-inference_>`_.

"Select a truth (deforestation) variable." o "Select a forest-at-start variable."
    Completa **Verdad — deforestación observada** y **Bosque al inicio del período**.

"The forest-at-start layer must be a forest map, not the truth layer itself."
    Se eligió la misma capa en ambos campos. Elige la cobertura forestal al inicio del período en **Bosque al inicio del período**.

"The interval (years) could not be read from the truth variable's name: enter the number of years it covers."
    El nombre de la verdad no contiene dos años. Escribe la duración del período en **Intervalo (años)**.

"Interval (years) must be a whole number." o "Interval (years) must be a positive number."
    Escribe el número de años como un número entero mayor que cero.

"Enter at least one cell size (pixels).", "Cell size(s) must be whole numbers." o "Cell size(s) must be positive."
    Escribe los tamaños de celda como números enteros mayores que cero, separados por comas o espacios, por ejemplo ``100, 300, 1000``.

"Seleccioná al menos una métrica para mostrar."
    Conserva al menos un chip en **Métricas a mostrar**.

"Selected variable no longer exists in the project."
    Una capa elegida en el formulario se eliminó mientras el diálogo estaba abierto. Cierra el diálogo y empieza de nuevo.

"No hay índices almacenados para esta ejecución."
    No se pudo evaluar ninguno de los mapas. Comprueba que los rásteres de las predicciones siguen existiendo (muéstralos en el mapa en `Inferencia <risk-inference_>`_) y que las capas de verdad y de bosque son las correctas, y luego ejecuta la evaluación de nuevo.

"Gráfico interactivo no disponible — mostrando la imagen guardada."
    La tabla de celdas en la que se basa un gráfico ya no está en el disco, así que la tarjeta muestra el PNG guardado. Ejecuta la evaluación de nuevo para recuperar el gráfico interactivo.

"No se encontró el archivo de la figura: …"
    Ni la tabla de celdas ni la imagen de este mapa están en el disco, por ejemplo porque los archivos se movieron o se borraron a mano. Ejecuta la evaluación de nuevo.

.. _risk-tools:

Herramientas
------------

El panel **Herramientas** contiene las herramientas que están fuera del flujo de trabajo principal. Trabajan con los resultados de los pasos del flujo de trabajo y no los modifican. Por ahora el panel tiene una herramienta, **Asignación de deforestación**.

Para abrir el panel, selecciona **Herramientas** en el lado izquierdo de la ventana de la aplicación (consulta `La ventana de la aplicación <risk-window_>`_). El panel se abre como un diálogo sobre el mapa:

-   en su lado izquierdo, una columna estrecha tiene un icono por herramienta. Pasa el cursor sobre un icono para ver el nombre de la herramienta, y selecciónalo para abrirla;
-   en la parte superior, el nombre de la herramienta, una descripción de una línea y un botón de información que abre un resumen del método y sus referencias; y
-   debajo, la herramienta en sí.

El panel nunca está bloqueado, pero una herramienta necesita los resultados con los que trabaja: **Asignación de deforestación** necesita al menos una predicción.

.. shot: tools-panel | The Tools dialog of the demo project with the Deforestation allocation tool: the icon column on the left, the title with its information button and description, the New allocation button and the list with its one run, allocation_1, "ready", with its map icon. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/tools-panel.png
    :alt: El diálogo Herramientas con la herramienta Asignación de deforestación y dos ejecuciones de asignación

.. _risk-allocation:

Asignación de deforestación
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Un mapa de riesgo ordena los píxeles de bosque de una jurisdicción, pero no dice cuántas hectáreas se espera que pierda un área determinada. **Asignación de deforestación** responde a esa pregunta para un *área de proyecto* dentro de la jurisdicción: toma la deforestación esperada en toda la jurisdicción durante un período de pronóstico y la reparte entre los píxeles según su clase de riesgo. La suma sobre los píxeles del área de proyecto es la deforestación asignada al proyecto.

Cada *ejecución de asignación* necesita:

-   un mapa de riesgo: una de las predicciones del proyecto (consulta `Inferencia <risk-inference_>`_);
-   la *tabla de tasas de deforestación* de ese mapa de riesgo: una fila por clase de riesgo, con el número de píxeles de bosque y la tasa de deforestación de la clase;
-   los límites del área de proyecto;
-   la deforestación esperada en la jurisdicción, en hectáreas; y
-   la duración del período de pronóstico, en años.

Una ejecución devuelve dos cifras, la deforestación anual y la del período completo del área de proyecto, y opcionalmente un mapa de la densidad de deforestación.

La herramienta sigue el paso de asignación del complemento deforisk de QGIS (consulta `Método y fundamentos <risk-background_>`_).

La lista de ejecuciones
"""""""""""""""""""""""

Debajo de **Nueva asignación**, la lista **Asignación de deforestación** muestra las ejecuciones guardadas del proyecto y las ejecuciones en curso. Mientras el proyecto no tiene ninguna, la lista dice "Todavía no hay ejecuciones de asignación."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Columna
        -   Descripción
    *   -   **Nombre de la ejecución**
        -   El nombre de la ejecución. La línea de abajo indica la predicción que usó (modelo, ejecución y conjunto de datos), el período de pronóstico, la fecha de la ejecución y la deforestación asignada para el período completo (por ejemplo "GLM · glm_v1 — calibration · 4 años · 2026-11-26 · 1,249.6 ha").
    *   -   **Anual**
        -   La deforestación asignada al área de proyecto por año (por ejemplo "312.4 ha/año"). Una ejecución en curso muestra un guion.
    *   -   **Estado**
        -   "listo" para una ejecución guardada, "en ejecución" mientras la ejecución se calcula y "falló" cuando se detuvo por un error.

Los iconos del lado derecho de una fila dependen de su estado. Pasa el cursor sobre un icono para ver su nombre.

.. list-table::
    :header-rows: 1
    :widths: 22 18 60

    *   -   Acción
        -   Se muestra en
        -   Qué hace
    *   -   **Mostrar en el mapa** / **Quitar del mapa**
        -   Una ejecución guardada que escribió un mapa de densidad
        -   Añade el mapa de densidad de la ejecución al mapa, o lo quita. El icono se convierte en un reloj de arena mientras se prepara la capa.
    *   -   **Detalles**
        -   Una ejecución guardada
        -   Abre las entradas y los resultados de la ejecución (consulta `El diálogo Detalles <risk-allocation-details_>`_).
    *   -   **Eliminar**
        -   Una ejecución guardada
        -   Elimina la ejecución y sus archivos (consulta `Eliminar una ejecución <risk-allocation-delete_>`_).
    *   -   **Editar**
        -   Una ejecución fallida
        -   Vuelve a abrir el formulario con los valores de la ejecución fallida, para corregirlos y ejecutar de nuevo.
    *   -   **Descartar**
        -   Una ejecución fallida
        -   Quita la fila fallida de la lista. No se elimina nada: una ejecución fallida no tiene archivos.

Una ejecución fallida muestra su error en rojo debajo de la fila. Selecciona "detalles" al final de la línea para leer el mensaje completo. Una ejecución guardada también puede mostrar una línea en rojo: es una advertencia sobre el resultado (consulta `Mensajes frecuentes <risk-allocation-messages_>`_).

El mapa de densidad se dibuja del verde (densidad más baja) al rojo (densidad más alta) pasando por el amarillo, estirado entre el valor más bajo y el más alto del mapa. Su leyenda, **Densidad de deforestación (ha/píxel/año)**, muestra estos dos valores.

.. note::

    Las filas de las ejecuciones fallidas se conservan solo durante la sesión. Desaparecen cuando se abre otro proyecto o se reinicia la aplicación.

.. _risk-allocation-create:

Crear una ejecución de asignación
"""""""""""""""""""""""""""""""""

.. shot: tools-allocation-form | The Deforestation allocation form of the demo project, filled in: Run name "allocation_1", Risk map = "RF · rf_v1__validation__forest_tmf_2010 — validation", Deforestation-rate table = "Automatic — resolved from the prediction" with the hint "No saved table. Computed on run from the forest layer below and the period's deforestation map.", Forest at period start (rate table) = forest_tmf_2010, Project borders = District with Martinique, La Trinite and Gros-Morne selected and the hint "Boundary 116079 will be downloaded when the run starts.", Forest mask = forest_tmf_2020, Expected jurisdictional deforestation (ha) = 4000, Forecast period (years) = 10, Deforestation-density map = "Project borders only". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/tools-allocation-form.png
    :alt: El formulario Asignación de deforestación con todos los campos completados

Para crear una ejecución:

1.  Selecciona **Nueva asignación**.
2.  Revisa el **Nombre de la ejecución**.
3.  Selecciona el **Mapa de riesgo**.
4.  Revisa la línea bajo **Tabla de tasas de deforestación**: nombra la tabla que usará la ejecución. Cuando la tabla tenga que calcularse, selecciona la capa **Bosque al inicio del período (tabla de tasas)**.
5.  Selecciona los **Límites del proyecto**.
6.  Opcionalmente, selecciona una **Máscara de bosque**.
7.  Ingresa la **Deforestación jurisdiccional esperada (ha)** y el **Periodo de pronóstico (años)**.
8.  Opcionalmente, elige un **Mapa de densidad de deforestación**.
9.  Selecciona **Añadir**.

El formulario se comprueba al seleccionar **Añadir**. Cuando falta un valor o es incorrecto, un mensaje en rojo al pie del formulario indica cuál, y la ejecución no se inicia. En caso contrario, el diálogo se cierra, la ejecución aparece en la lista como "en ejecución" y una notificación de tarea dice "Asignando la deforestación de (nombre de la ejecución)". Cuando la ejecución termina, su fila pasa a "listo" y muestra sus cifras.

**Cancelar** cierra el formulario sin ejecutar.

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Opción
        -   Qué hace
    *   -   **Nombre de la ejecución**
        -   El nombre de la ejecución en la lista. El formulario sugiere ``allocation_1``, ``allocation_2`` y así sucesivamente. Obligatorio. Dos ejecuciones guardadas pueden tener el mismo nombre: una ejecución nunca reemplaza a otra. Solo se rechaza el nombre de una ejecución que sigue "en ejecución".
    *   -   **Mapa de riesgo**
        -   La predicción con la que se asignará. La lista contiene todas las predicciones del proyecto, mostradas como modelo, ejecución y conjunto de datos, incluidos los mapas de riesgo importados con **Importar predicción** en el paso `Inferencia <risk-inference_>`_. Obligatorio. Mientras el proyecto no tiene ninguna predicción, el formulario dice "Todavía no hay predicciones en este proyecto: ejecuta primero la inferencia (los mapas de riesgo externos se importan allí)."
    *   -   **Tabla de tasas de deforestación**
        -   De dónde viene la tabla de tasas: **Automática: resuelta a partir de la predicción** (el valor predeterminado) o **Archivo de tabla personalizado…** (consulta `La tabla de tasas de deforestación <risk-allocation-table_>`_). El icono de información dentro del campo explica las opciones.
    *   -   **Usar otra tabla…**
        -   Se muestra solo con **Archivo de tabla personalizado…**. Selecciona un archivo .csv en tu carpeta de SEPAL. Obligatorio en ese caso.
    *   -   **Bosque al inicio del período (tabla de tasas)**
        -   Se muestra solo cuando la ejecución va a calcular la tabla. Uno de los rásteres armonizados o derivados del proyecto: la cobertura forestal al inicio del período del conjunto de datos de la predicción. Obligatorio en ese caso. El formulario lo completa con, en este orden: la **Capa de máscara** con la que se hizo la predicción, la variable forestal de un modelo de referencia o de ventana móvil, o la primera capa de bosque de Hansen entre las características del conjunto de datos. Mientras está vacío, la ayuda dice "Elija una capa para calcular la tabla de tasas."
    *   -   **Límites del proyecto**
        -   Cómo se indica el área de proyecto (consulta la tabla siguiente). El valor predeterminado es **Archivo vectorial**. Obligatorio. La línea bajo el campo nombra lo que usará la ejecución, o dice "Aún no se ha seleccionado nada: la ejecución necesita un área de proyecto."
    *   -   **Máscara de bosque**
        -   Opcional. Uno de los rásteres armonizados o derivados del proyecto. Solo los píxeles donde este ráster es igual a 1 reciben deforestación. Déjalo vacío cuando el mapa de riesgo ya cubre solo bosque, como dice la ayuda: "El mapa de riesgo ya tiene aplicada la máscara de bosque". Cuando el proyecto no tiene ningún ráster de este tipo, el campo se reemplaza por "Este proyecto aún no tiene variables ráster procesadas."
    *   -   **Deforestación jurisdiccional esperada (ha)**
        -   La deforestación esperada en toda el área que cubre el mapa de riesgo durante todo el período de pronóstico, en hectáreas. Obligatorio, cero o más. La aplicación no estima esta cifra: proviene de tu línea de base jurisdiccional.
    *   -   **Periodo de pronóstico (años)**
        -   La duración del período de pronóstico. El valor predeterminado es 4. Debe ser mayor que cero y puede tener decimales.
    *   -   **Mapa de densidad de deforestación**
        -   **No generar** (el valor predeterminado) no escribe ningún mapa. **Solo los límites del proyecto** escribe el mapa de densidad sobre el área de proyecto. **Toda el área de interés** lo escribe sobre todo el mapa de riesgo, lo que da un archivo grande para un área grande a resolución fina.

Los límites del proyecto se pueden indicar de cinco maneras:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   **Límites del proyecto**
        -   Qué seleccionar
    *   -   **País**
        -   Un país. Su límite se descarga cuando se inicia la ejecución, y la ayuda dice "El límite (código) se descargará al iniciar la ejecución."
    *   -   **Región**
        -   Un país y luego una unidad administrativa de primer nivel.
    *   -   **Distrito**
        -   Un país, una unidad de primer nivel y luego una unidad de segundo nivel.
    *   -   **Archivo vectorial**
        -   Un archivo en tu carpeta de SEPAL, seleccionado en **Archivo vectorial de límites**: .gpkg, .shp, .geojson o .json.
    *   -   **Recurso de Earth Engine**
        -   Un recurso de tipo tabla de Google Earth Engine (GEE). Se usa el recurso completo, o solo las entidades que tienen un valor determinado en una columna: en ese caso son obligatorios tanto la columna como el valor. El recurso se descarga cuando se inicia la ejecución.

Sea cual sea el método, los límites deben ser polígonos con un sistema de referencia de coordenadas (CRS) y deben superponerse al mapa de riesgo. Pueden estar en cualquier CRS: la ejecución los reproyecta al mapa de riesgo. Al cambiar de método se borra lo que se había seleccionado con el anterior.

.. important::

    El mapa de riesgo debe estar en un CRS proyectado en metros, porque los píxeles se convierten a hectáreas. Un mapa de riesgo en grados se rechaza. La cuadrícula del proyecto se define en el paso `Armonización <risk-harmonization_>`_.

.. _risk-allocation-table:

La tabla de tasas de deforestación
""""""""""""""""""""""""""""""""""

La tabla de tasas es un archivo de valores separados por comas (CSV) con una fila por clase de riesgo. La asignación lee cuatro columnas:

::

    cat         risk class, a whole number above zero, one row per class
    nfor        number of forest pixels of the class at the start of the period
    rate_mod    relative deforestation rate of the class
    pixel_area  area of one pixel in hectares, the same on every row

Las tablas que escribe la aplicación tienen más columnas (``ndefor``, ``rate_obs``, ``rate_abs``, ``time_interval`` y ``defor_dens``), que la asignación no lee.

Con **Automática: resuelta a partir de la predicción**, la aplicación busca la tabla en este orden y toma la primera que encuentra:

1.  para un mapa de riesgo importado, la tabla de la ejecución más reciente del paso `Evaluación <risk-evaluation_>`_ que lo incluyó;
2.  la tabla guardada con la predicción, para una predicción de referencia o de ventana móvil;
3.  la tabla que está junto al ráster de una predicción de ventana móvil;
4.  para los demás modelos, la tabla calculada por una ejecución de asignación anterior sobre la misma predicción; y
5.  en caso contrario, la tabla se calcula cuando se inicia la ejecución.

La línea bajo el campo muestra el resultado en cuanto se selecciona un mapa de riesgo:

.. list-table::
    :header-rows: 1
    :widths: 40 60

    *   -   Bajo el campo
        -   Significado
    *   -   **tabla de la ejecución del modelo** y un nombre de archivo
        -   La tabla guardada con una predicción de referencia o de ventana móvil. Para una predicción de referencia, una advertencia añade: "This table's rates are the deforestation observed in the prediction's own period (the app applies the JNR benchmark without a model-period rate table). Override it if you have a calibration/historical table."
    *   -   **tabla junto al ráster** y un nombre de archivo
        -   La tabla encontrada junto a un ráster de ventana móvil.
    *   -   **tabla de la evaluación** y un nombre de archivo
        -   La tabla de un mapa de riesgo importado. Una línea debajo nombra la evaluación de la que proviene: "Rates from the evaluation against (truth) (date)."
    *   -   **tabla elegida por ti** y un nombre de archivo
        -   El archivo seleccionado con **Archivo de tabla personalizado…**.
    *   -   Solo un nombre de archivo
        -   Una tabla calculada por una ejecución anterior, que se reutiliza.
    *   -   "No hay tabla guardada. Se calculará al ejecutar a partir de la capa de bosque de abajo y del mapa de deforestación del período."
        -   La ejecución calcula la tabla. Aparece el campo **Bosque al inicio del período (tabla de tasas)**.
    *   -   Solo una advertencia
        -   No se puede encontrar ni calcular ninguna tabla. La advertencia indica el motivo (consulta `Mensajes frecuentes <risk-allocation-messages_>`_).

Una tabla calculada se construye a partir de tres rásteres: el mapa de riesgo, el objetivo del conjunto de datos de la predicción (la deforestación del período) y la capa de bosque al inicio del período. La duración del período se lee del nombre del objetivo, que debe contener dos años de cuatro dígitos (por ejemplo ``loss_forest_tmf_2001_2010``). La tabla se guarda junto al ráster de la predicción como ``defrate_cat_<model>_<dataset>.csv``, y las ejecuciones posteriores sobre la misma predicción la reutilizan.

Usa **Archivo de tabla personalizado…** para asignar con una tabla de otra ejecución o de otra herramienta, por ejemplo una tabla del período de calibración para un mapa de referencia. La tabla debe corresponder al mapa de riesgo: mismas clases y mismo tamaño de píxel.

.. _risk-allocation-compute:

Cómo se calculan las cifras
"""""""""""""""""""""""""""

La ejecución sigue estos pasos:

1.  Los límites se reproyectan al mapa de riesgo y el mapa de riesgo se recorta con ellos. Un píxel que los límites tocan se conserva.
2.  Los píxeles del área de proyecto se cuentan por clase de riesgo. Los píxeles con el valor 0 (sin datos) quedan fuera. Con una **Máscara de bosque**, los píxeles donde la máscara no es 1 también quedan fuera.
3.  Las tasas de la tabla se escalan para que, sobre todos los píxeles de bosque de la tabla, sumen la deforestación jurisdiccional esperada. Esto da a cada clase una *densidad de deforestación*: las hectáreas que se espera que pierda por año un píxel de esa clase.
4.  La cifra anual es la suma, sobre las clases, del número de píxeles del proyecto por la densidad de la clase. La cifra del período completo es la cifra anual por el período de pronóstico.

Con D la deforestación jurisdiccional esperada (ha), Y el período de pronóstico (años), A el área de píxel de la tabla (ha) e i una clase de riesgo:

::

    rho           = D / (A * sum_i(nfor_i * rate_mod_i))
    rate_abs_i    = rate_mod_i * rho
    defor_dens_i  = rate_abs_i * A / Y            (ha per pixel per year)

    annual  (ha/yr) = sum_i(count_i * defor_dens_i)
    entire  (ha)    = annual * Y

donde ``count_i`` es el número de píxeles del proyecto de la clase i. Una clase del área de proyecto que no está en la tabla recibe una densidad de cero, y la ejecución lo informa como una advertencia.

Cuando la aplicación calcula la tabla, las columnas provienen de los conteos por clase durante el período de T años:

::

    nfor_i      = pixels of class i that are forest at the start of the period
    ndefor_i    = pixels of class i deforested during the period
    rate_obs_i  = 1 - (1 - ndefor_i / nfor_i) ^ (1 / T)
    rate_mod_i  = ((i - 2) * 999999 / 65533 + 1) * 0.000001    (0 for class 1)

Un píxel cuenta como bosque al inicio cuando vale 1 en la capa de bosque o 1 en la capa de deforestación. ``rate_mod`` sube en línea recta de 0.000001 para la clase 2 a 1 para la clase 65535. En la tabla de una predicción de referencia, ``rate_mod`` es la parte de los píxeles de bosque de la clase deforestados en el período, ``ndefor / nfor``.

El mapa de densidad contiene, para cada píxel, la densidad de su clase en ha por píxel por año. Los píxeles que quedaron fuera del conteo no tienen datos (-9999).

.. _risk-allocation-details:

El diálogo Detalles
"""""""""""""""""""

.. shot: tools-allocation-details | The details dialog of the run allocation_1 of the demo project: the Inputs section (Risk map rf_v1__validation__forest_tmf_2010, Deforestation-rate table "computed from the dataset (forest at period start: forest_tmf_2010)", Project borders "District — …", Forest mask forest_tmf_2020, Expected jurisdictional deforestation (ha) 4000, Forecast period (years) 10) and the Results section (Annual 16.8 ha/yr, Entire period 168.5 ha, Output table, Created). Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/tools-allocation-details.png
    :alt: El diálogo de detalles de una ejecución de asignación con sus entradas y resultados

Selecciona **Detalles** en una ejecución guardada para leer qué usó y qué obtuvo. Allí no se puede cambiar nada. **Cerrar** cierra el diálogo.

.. list-table::
    :header-rows: 1
    :widths: 32 68

    *   -   Campo
        -   Contenido
    *   -   **Entradas**
        -
    *   -   **Mapa de riesgo**
        -   El nombre de la predicción, seguido de "(predicción)". Se conserva aunque la predicción se elimine después.
    *   -   **Tabla de tasas de deforestación**
        -   De dónde vino la tabla: **tabla de la ejecución del modelo**, **tabla junto al ráster**, **tabla de la evaluación**, **tabla elegida por ti** (con el nombre del archivo) o **calculada a partir del conjunto de datos** (con la capa de bosque usada, cuando esta ejecución calculó la tabla).
    *   -   **Límites del proyecto**
        -   El método (**País**, **Región**, **Distrito**, **Archivo vectorial** o **Recurso de Earth Engine**) y lo que se seleccionó: el código de la unidad administrativa, el nombre del archivo o el recurso.
    *   -   **Máscara de bosque**
        -   El nombre del archivo de la máscara, o "El mapa de riesgo ya tiene aplicada la máscara de bosque" cuando la ejecución no tenía ninguna.
    *   -   **Deforestación jurisdiccional esperada (ha)**
        -   Tal como se ingresó.
    *   -   **Periodo de pronóstico (años)**
        -   Tal como se ingresó.
    *   -   **Resultados**
        -
    *   -   **Anual**
        -   La deforestación asignada al área de proyecto por año, en ha/año.
    *   -   **Periodo completo**
        -   La cifra anual por el período de pronóstico, en ha.
    *   -   **Tabla de salida**
        -   La ruta de la tabla de resultados de la ejecución.
    *   -   **Creado**
        -   La fecha de la ejecución.

Las advertencias de la ejecución, si las hay, se enumeran en rojo en la parte inferior.

Archivos de salida
""""""""""""""""""

Cada ejecución tiene su propia carpeta en la carpeta del proyecto, ``allocation/<run name>_<run id>/``. El identificador de la ejecución lo añade la aplicación, de modo que dos ejecuciones con el mismo nombre nunca comparten carpeta. Los caracteres del nombre que no sean letras, dígitos, guiones y guiones bajos se reemplazan por guiones bajos.

.. list-table::
    :header-rows: 1
    :widths: 38 62

    *   -   Archivo
        -   Contenido
    *   -   ``defor_project.csv``
        -   El resultado: dos filas, anual y período completo.
    *   -   ``defrate_cat_forecast.csv``
        -   La tabla de tasas de la ejecución, con ``rate_abs`` y ``defor_dens`` calculados para el pronóstico.
    *   -   ``project_borders.gpkg``
        -   Los límites del proyecto tal como los usó la ejecución, sea cual sea el método.
    *   -   ``project_borders_repro.gpkg``
        -   Los mismos límites en el CRS del mapa de riesgo.
    *   -   ``project_riskmap.tif``
        -   El mapa de riesgo recortado con los límites del proyecto.
    *   -   ``project_mask.tif``
        -   La máscara de bosque sobre la cuadrícula del mapa de riesgo recortado. Se escribe solo con una **Máscara de bosque**.
    *   -   ``deforestation_density_map.tif``
        -   El mapa de densidad, en ha por píxel por año. Se escribe solo cuando se pidió un **Mapa de densidad de deforestación**.

``defor_project.csv`` tiene tres columnas:

::

    period,length (yr),deforestation (ha)
    annual,1,312.4
    entire,4,1249.6

Como la ejecución conserva su propia copia de los límites, sus resultados siguen siendo legibles aunque cambie el archivo o el recurso del que provinieron.

.. _risk-allocation-delete:

Eliminar una ejecución
""""""""""""""""""""""

Para eliminar una ejecución guardada:

1.  Selecciona **Eliminar** en su fila.
2.  En el diálogo **Eliminar ejecución de asignación**, confirma.

La ejecución sale del proyecto y su carpeta se borra, con la tabla de resultados y el mapa de densidad. Si el mapa de densidad está en el mapa, se quita. Esta acción no se puede deshacer.

La tabla de tasas calculada junto al ráster de una predicción no se borra con la ejecución: la siguiente ejecución sobre esa predicción la reutiliza.

.. _risk-allocation-messages:

Mensajes frecuentes
"""""""""""""""""""

En el formulario
################

"Give the allocation run a name."
    Ingresa un **Nombre de la ejecución**.

"Se está ejecutando una asignación llamada (nombre) — esperá a que termine o elegí otro nombre."
    Una ejecución con este nombre aún no ha terminado. Espera, o cambia el **Nombre de la ejecución**.

"Choose a risk map from the project's predictions."
    Selecciona un **Mapa de riesgo**.

"Choose the rate-table file, or switch back to automatic resolution."
    Está seleccionado **Archivo de tabla personalizado…** y no se eligió ningún archivo. Selecciona el archivo en **Usar otra tabla…**, o selecciona **Automática: resuelta a partir de la predicción**.

"The forecast period must be at least one year."
    El **Periodo de pronóstico (años)** está vacío, es cero o es negativo. Ingresa un valor mayor que cero.

"Expected jurisdictional deforestation cannot be negative (hectares)."
    La **Deforestación jurisdiccional esperada (ha)** está vacía o es negativa. Ingresa cero o más.

"Choose the project borders." / "Choose the project borders vector file." / "Choose the administrative area for the project borders." / "Choose the Earth Engine asset for the project borders."
    Los **Límites del proyecto** están incompletos: termina la selección del método elegido.

"Choose a value for the (column) filter on the borders asset."
    Hay una columna del recurso seleccionada sin valor. Selecciona el valor, o usa el recurso completo.

"The selected (rate table, mask, forest-at-start or project borders) file does not exist: (path)"
    El archivo se movió o se borró. Selecciona otro.

"Choose the forest layer at the start of the prediction's period: the rate table will be computed from it."
    Selecciona la capa **Bosque al inicio del período (tabla de tasas)**.

"The rate table cannot be computed: the dataset's target (name) has no start and end year in its name (e.g. 'forest_loss_2015_2020'), so the period length is unknown. Select a rate table manually."
    La duración del período se lee del nombre del objetivo. Selecciona **Archivo de tabla personalizado…** y elige una tabla.

"No rate table for moving-window prediction (name): expected (file) beside the raster. Re-run inference or select a table manually." o "No rate table recorded for JNR prediction (name). Re-run inference or select a table manually."
    Falta la tabla escrita con la predicción. Ejecuta de nuevo la predicción en el paso `Inferencia <risk-inference_>`_, o selecciona **Archivo de tabla personalizado…**.

"Evaluate this imported map first (it has no dataset to compute a rate table from), or select a rate table manually."
    Un mapa de riesgo importado obtiene su tabla del paso `Evaluación <risk-evaluation_>`_. Evalúa el mapa allí, o selecciona **Archivo de tabla personalizado…**.

En una ejecución fallida
########################

"Rate table is missing required column(s): …"
    La tabla necesita las columnas ``cat``, ``nfor``, ``rate_mod`` y ``pixel_area``. Los demás mensajes que empiezan por "Rate table" nombran la columna que hay que corregir: ``cat`` contiene números enteros mayores que cero sin duplicados; las demás columnas no contienen valores negativos ni faltantes; y ``pixel_area`` es igual en todas las filas.

"Rate table denominator sum(nfor * rate_mod) is zero: the table carries no deforestation risk, so no deforestation can be allocated."
    Todas las clases de la tabla tienen una tasa de cero o no tienen bosque. Usa otra tabla.

"Risk-map pixel area (…) does not match the rate table's pixel_area (…): the table belongs to a different raster."
    Las dos áreas difieren en más de un 1 %. Usa la tabla hecha para este mapa de riesgo.

"None of the project's risk classes appear in the rate table: the table does not belong to this risk map."
    Usa la tabla hecha para este mapa de riesgo.

"The risk map must use a projected, metre-based CRS: allocation converts pixel counts to hectares. Reproject it (e.g. to the local UTM zone) first."
    El mapa de riesgo está en grados. Usa una predicción hecha sobre una cuadrícula en metros.

"Could not crop the risk map to the project borders: they do not intersect the risk map." o "No eligible risk-map pixels inside the project borders: the borders do not intersect the risk map (or the mask removes every pixel)."
    El área de proyecto está fuera del mapa de riesgo, o la **Máscara de bosque** no tiene ningún píxel igual a 1 dentro de ella. Revisa los límites y la máscara.

"The selected project borders contain no features." / "The selected project borders have no CRS, so they cannot be reprojected onto the risk map." / "The selected project borders have no usable geometry: every feature is null or empty." / "The selected project borders mix real geometry with (n) null or empty feature(s). Fix the source data before running."
    Corrige el archivo o el recurso, luego selecciona **Editar** en la fila fallida y ejecuta de nuevo.

"The project borders must be polygons; got (types). A points or lines layer cannot crop a risk map."
    Selecciona una capa de polígonos.

"Could not fetch the boundary for administrative area (code)." o "The Earth Engine borders export produced no file."
    No se pudo descargar el límite. Selecciona **Editar** en la fila fallida y ejecuta de nuevo.

En una ejecución guardada
#########################

"(n) project pixel(s) (share) carry risk classes absent from the rate table (…); they were allocated zero deforestation."
    Algunas clases del área de proyecto no están en la tabla, por lo que las cifras son más bajas de lo que deberían. Comprueba que la tabla corresponde al mapa de riesgo. Para una predicción de referencia, una clase que no tenía bosque en el período de la tabla no tiene fila.

"No se pudo alternar el mapa de densidad de (nombre): (error)"
    El mapa de densidad no se pudo añadir al mapa ni quitar de él. El mensaje indica la causa.

.. _risk-background:

Método y fundamentos
--------------------

Este capítulo explica las ideas en las que se basan los pasos de la aplicación. Léelo una vez: los capítulos de los pasos remiten a él.

Qué es un mapa de riesgo de deforestación
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Un *mapa de riesgo de deforestación* da a cada píxel de bosque de un área un valor que ordena su probabilidad de ser deforestado: cuanto más alto el valor, mayor el riesgo. El mapa dice *dónde* es más probable la deforestación, no *cuánta* habrá. La cantidad viene de otra parte: de la deforestación observada en un período pasado (consulta `Validación sobre una cuadrícula gruesa <risk-background-validation_>`_) o de una cifra que da el usuario (consulta `Asignación <risk-background-allocation_>`_).

Los mapas de riesgo se usan en la Reducción de Emisiones por Deforestación y Degradación de los bosques (REDD+) para repartir la deforestación esperada en una jurisdicción entre las áreas que contiene. El Verified Carbon Standard (VCS) de Verra describe este uso en su marco Jurisdictional and Nested REDD+ (JNR), en la *JNR Risk Mapping Tool* y en la herramienta *VT0007 Unplanned Deforestation Allocation (UDef-A)*.

Un mapa se construye relacionando la deforestación pasada con lo que puede explicarla: la distancia al borde del bosque, a los caminos, a los ríos y a los poblados, la altitud, la pendiente, las áreas protegidas, etcétera. Cada modelo de la aplicación aprende esta relación sobre un período pasado y la aplica al bosque de una fecha posterior. El mismo enfoque mapea el riesgo de otros eventos (consulta `Eventos distintos de la deforestación <risk-background-events_>`_).

Períodos y años
^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/periods.gif
    :alt: Tres bosques en 2001, 2010 y 2020. Las pérdidas de 2001–2010 entrenan un modelo cuyo mapa de riesgo de 2010 se contrasta con las pérdidas de 2010–2020. Luego las pérdidas de ambos períodos entrenan un modelo cuyo mapa de riesgo de 2020 sirve para la asignación

El método trabaja con tres años, t1, t2 y t3, y cuatro períodos:

.. list-table::
    :header-rows: 1
    :widths: 18 18 64

    *   -   Período
        -   Años
        -   Uso
    *   -   Calibración
        -   t1 a t2
        -   Se entrena un modelo con la deforestación de este período.
    *   -   Validación
        -   t2 a t3
        -   El modelo entrenado en el período de calibración predice el riesgo en t2, y el mapa se compara con la deforestación observada en este período.
    *   -   Histórico
        -   t1 a t3
        -   Se entrena de nuevo un modelo con todo el período, para usar todos los datos.
    *   -   Pronóstico
        -   desde t3
        -   El modelo del período histórico predice el riesgo en t3. Este mapa es el que se usa para asignar la deforestación futura.

La aplicación no tiene campos para t1, t2 y t3. Los años son los elegidos para las capas, y un período es un *conjunto de datos*:

1.  En el paso `Variables <risk-variables_>`_, añade la cobertura forestal de cada uno de los tres años (2001, 2010 y 2020 en el proyecto de demostración). Añade las variables que cambian con el tiempo para los años necesarios.
2.  En el paso `Capas derivadas <risk-derived_>`_, genera una capa de pérdida de bosque por período a partir de dos años de bosque (por ejemplo ``loss_forest_tmf_2001_2010``), y las distancias al borde del bosque al inicio de cada período. Las capas de deforestación del catálogo de variables dan el mismo resultado en un solo paso.
3.  En el paso `Conjunto de datos <risk-dataset_>`_, crea un conjunto de datos por período: su objetivo es la capa de pérdida del período, y sus características son las capas al inicio del período. Un conjunto de datos hecho para predecir en una fecha posterior contiene las mismas características en esa fecha.
4.  En el paso `Entrenar <risk-train_>`_, entrena un modelo con el conjunto de datos del período de calibración. En el paso `Inferencia <risk-inference_>`_, aplícalo al conjunto de datos cuyas características están en t2. En el paso `Evaluación <risk-evaluation_>`_, compara el mapa con la pérdida del período de validación.
5.  Entrena de nuevo con el período histórico, predice en t3 y usa ese mapa en `Asignación de deforestación <risk-allocation_>`_.

.. note::

    La duración de un período se lee de los dos años del nombre de su capa de pérdida. Conserva ambos años en el nombre de un objetivo.

Los modelos
^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/models.gif
    :alt: A la izquierda, el modelo de referencia divide el bosque en franjas según la distancia al borde, cada una el doble de ancha que la anterior, hasta un umbral, y colorea cada franja según su tasa de eventos. A la derecha, una ventana se desliza sobre el bosque y colorea cada píxel según la proporción de eventos a su alrededor; una ventana más grande da un mapa más suave

La aplicación tiene cinco modelos, en dos grupos (consulta `Los modelos <risk-models_>`_ para ver sus opciones).

El primer grupo sigue el enfoque de mapeo de riesgo de la *JNR Risk Mapping Tool*, tal como lo implementa el paquete de Python riskmapjnr. Estos modelos usan solo las capas del conjunto de datos, sin muestra de puntos:

-   **Referencia (JNR)** supone que el riesgo disminuye con la distancia al borde del bosque. Un umbral de distancia es la distancia dentro de la cual ocurrió una parte elegida de la deforestación del período (99.5 % de forma predeterminada). El bosque dentro del umbral se divide en clases de distancia cuyos límites siguen una serie geométrica, y cada clase se divide a su vez por subjurisdicción. Cada una de estas clases recibe la tasa de deforestación observada en ella. Este mapa es la referencia con la que se comparan los demás modelos.
-   **Ventana móvil** da a cada píxel la tasa de deforestación observada a su alrededor, en una ventana cuadrada de un tamaño elegido. Cada tamaño de ventana da su propio mapa (5, 11 y 21 píxeles de forma predeterminada). Más allá del umbral de distancia, el riesgo se fija en la clase más baja.

El segundo grupo son los modelos estadísticos, que siguen el enfoque del paquete de Python forestatrisk: se extrae una muestra de puntos en el paso `Muestreo <risk-sampling_>`_, el modelo relaciona el objetivo con las características en esos puntos, y el modelo ajustado predice una probabilidad de deforestación para cada píxel:

-   **GLM (Regresión logística)** es una regresión logística: cada característica tiene un coeficiente, lo que hace que el modelo sea fácil de leer;
-   **Bosque aleatorio** es un conjunto de árboles de decisión, que maneja efectos no lineales e interacciones entre características; y
-   **iCAR (Espacial bayesiano)** es una regresión logística con un término más, un efecto espacial estimado sobre celdas cuadradas, que da cuenta de lo que las características no explican en cada parte del área. Se ajusta con forestatrisk y es el más lento de los tres.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/statistical.gif
    :alt: Los puntos de muestra leen su distancia al borde del bosque y caen en un gráfico como evento o no evento; una curva ajustada a ellos colorea cada píxel de bosque según su distancia; Random Forest ajusta escalones en lugar de una curva; iCAR añade un efecto espacial por celda cuadrada, que sube el riesgo donde hay más eventos de los que explica la distancia

Clases de riesgo
^^^^^^^^^^^^^^^^

Sea cual sea el modelo, un mapa de riesgo es un ráster de números enteros de 1 a 65535, donde 0 significa sin datos:

-   un modelo estadístico predice una probabilidad, que se reescala a las clases 1 a 65535;
-   un mapa de ventana móvil contiene la tasa local reescalada a las clases 2 a 65535, y la clase 1 para los píxeles sin riesgo;
-   un mapa de referencia contiene una clase por clase de distancia y subjurisdicción; y
-   un mapa de riesgo importado se lleva a la misma escala cuando se importa.

Una clase no dice nada por sí sola. Adquiere un significado con la *tabla de tasas de deforestación* del mapa, que da para cada clase el número de píxeles de bosque y una tasa de deforestación (consulta `La tabla de tasas de deforestación <risk-allocation-table_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/classes.gif
    :alt: Para cada clase de un mapa de riesgo, los píxeles de bosque y los píxeles deforestados del período se cuentan en una fila de la tabla de tasas, y su cociente da a la clase su tasa de deforestación; luego las tasas colorean el mapa, de la más baja a la más alta

.. _risk-background-validation:

Validación sobre una cuadrícula gruesa
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/validation.gif
    :alt: Una cuadrícula gruesa sobre el mapa de riesgo da a cada celda una cantidad predicha y una observada, y cada celda se convierte en un punto de un gráfico de predicho frente a observado alrededor de la línea 1:1

Un mapa de riesgo no se puede comprobar píxel por píxel: un píxel está deforestado o no, mientras que el mapa da un riesgo. El paso `Evaluación <risk-evaluation_>`_ compara áreas en su lugar:

1.  El área se divide en celdas cuadradas de un tamaño elegido en píxeles (300 de forma predeterminada). Se pueden pedir varios tamaños a la vez.
2.  La tabla de tasas del mapa se calcula sobre el período de validación, de modo que el mapa predice la misma deforestación total que la observada. Cada clase tiene entonces una densidad, en ha por píxel.
3.  En cada celda, la deforestación predicha es la suma de las densidades de sus píxeles, y la deforestación observada es el área de sus píxeles deforestados. Las celdas sin bosque al inicio del período quedan fuera.
4.  Las dos series se comparan con cuatro índices.

.. list-table::
    :header-rows: 1
    :widths: 18 82

    *   -   Índice
        -   Significado
    *   -   R²
        -   El cuadrado de la correlación entre la deforestación predicha y la observada. Cuanto más cerca de 1, mejor.
    *   -   MedAE
        -   El error absoluto mediano, en ha. Cuanto más bajo, mejor.
    *   -   RMSE
        -   La raíz del error cuadrático medio, en ha. Cuanto más bajo, mejor.
    *   -   wRMSE
        -   El RMSE con cada celda ponderada por su área de bosque, en ha. Cuanto más bajo, mejor.

Como primero se igualan los totales, estos índices miden qué tan bien ubica el mapa la deforestación, no cuánta predice. Compara los mapas con la misma verdad y el mismo tamaño de celda.

.. _risk-background-allocation:

Asignación
^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/allocation.gif
    :alt: Una cantidad total se reparte entre las clases de riesgo en proporción a la tasa por el número de píxeles y se distribuye sobre el mapa; luego se cuenta la parte que cae dentro de un polígono de proyecto

La asignación es el mismo cálculo orientado al futuro. Las tasas de la tabla se escalan para que sumen la deforestación esperada en la jurisdicción durante el período de pronóstico, que da el usuario. Cada clase tiene entonces una densidad en ha por píxel por año, y la deforestación de cualquier área dentro de la jurisdicción es la suma de las densidades de sus píxeles (consulta `Cómo se calculan las cifras <risk-allocation-compute_>`_). Este es el ajuste de cantidad descrito en *VT0007 Unplanned Deforestation Allocation (UDef-A)*, usado con el módulo VMD0055.

.. _risk-background-events:

Eventos distintos de la deforestación
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

La aplicación mapea el riesgo de cualquier evento dado como una capa binaria: 1 donde el evento ocurrió durante un período, 0 donde podría haber ocurrido y no ocurrió. La deforestación es el evento para el que se diseñó el método y el de los ejemplos, pero el mismo flujo de trabajo mapea el riesgo de degradación forestal, de tala selectiva o de incendios.

El `catálogo de variables <risk-variables-catalogue_>`_ ofrece estos objetivos además de las capas de deforestación:

.. list-table::
    :header-rows: 1
    :widths: 18 44 38

    *   -   Evento
        -   Capa objetivo
        -   Período en el nombre
    *   -   Degradación forestal
        -   **Degradación forestal (JRC TMF)**
        -   Sí: un **Año inicial** y un **Año final**.
    *   -   Tala selectiva
        -   **Tala selectiva (MapBiomas Brasil)**, para un AOI dentro de Brasil
        -   Sí con **En un período**; no con **Por año**.
    *   -   Incendios
        -   **Área quemada (MODIS / VIIRS)**, **Área quemada (MapBiomas)** o **Focos de fuego activo (MODIS / VIIRS / FIRMS)** con la medida **Cualquier detección (0/1)**
        -   No: la capa cubre un año o un mes.

Una capa propia también sirve, añadida como ráster categórico con 1 para el evento (consulta `Añadir tu propia variable <risk-variables-custom_>`_). **Pérdida — detección de cambios** y **Ganancia — detección de cambios** también generan un objetivo a partir de dos máscaras de presencia cualesquiera de lo mismo, por ejemplo una máscara de cobertura del suelo de MapBiomas en dos años (consulta `Capas derivadas <risk-derived_>`_). **Historial de fuego (MODIS)** e **Historial de fuego (MapBiomas)** son capas continuas que miran hacia atrás, antes del período: son características, no objetivos.

Qué se aplica a un objetivo así:

-   **GLM (Regresión logística)**, **Bosque aleatorio** e **iCAR (Espacial bayesiano)** aprenden cualquier objetivo binario a partir de cualquier característica.
-   **Referencia (JNR)** y **Ventana móvil** son modelos de cambio forestal. Necesitan una capa de bosque al inicio del período, su distancia al borde del bosque y un objetivo cuyo nombre contenga un año inicial y un año final. La aplicación acepta un objetivo de intervalo como **Degradación forestal (JRC TMF)**, con el bosque TMF del año inicial como capa de bosque. Rechaza un objetivo de un solo año, como un área quemada (consulta `Mensajes comunes <risk-train-messages_>`_).
-   `Evaluación <risk-evaluation_>`_ puntúa un mapa de cualquier evento. En **Bosque al inicio del período**, elige una capa 0/1 del área donde el evento podría ocurrir; para **Degradación forestal (JRC TMF)**, la aplicación propone el bosque TMF no perturbado del año inicial cuando el proyecto lo tiene. **Intervalo (años)** se lee del nombre de la verdad solo cuando contiene dos años: si no, escríbelo. Los nombres de los campos, los gráficos y las leyendas hablan de deforestación y de bosque sea cual sea el evento, y un mapa de riesgo se muestra con la leyenda **Riesgo de deforestación**.
-   **Asignación de deforestación** no se aplica: reparte un área esperada de deforestación entre los píxeles de bosque de cada clase de riesgo.

Para mapear el riesgo de otro evento:

1.  En `Variables <risk-variables_>`_, añade el objetivo de cada período (por ejemplo **Área quemada (MODIS / VIIRS)** para dos años), las características tal como eran al inicio de cada período y una capa 0/1 del área donde el evento puede ocurrir (por ejemplo una cobertura forestal o una máscara de cobertura del suelo).
2.  En `Armonización <risk-harmonization_>`_, pon todas las capas sobre una misma cuadrícula.
3.  En `Conjunto de datos <risk-dataset_>`_, crea un conjunto de datos por período, con el evento del período como objetivo.
4.  En `Muestreo <risk-sampling_>`_, extrae una muestra estratificada sobre el objetivo del primer período, enmascarada al área en riesgo.
5.  En `Entrenar <risk-train_>`_, entrena **GLM (Regresión logística)**, **Bosque aleatorio** o **iCAR (Espacial bayesiano)** con el primer conjunto de datos.
6.  En `Inferencia <risk-inference_>`_, aplica el modelo al conjunto de datos del período posterior, con el área en riesgo como **Capa de máscara**, y puntúa el mapa en `Evaluación <risk-evaluation_>`_ contra el evento de ese período.

Si vienes del complemento deforisk de QGIS
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Spatial Risk es el sucesor del complemento deforisk de QGIS. Los pasos son los mismos, en otros lugares:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   En el complemento
        -   En Spatial Risk
    *   -   Obtención de las variables
        -   `Área de interés <risk-aoi_>`_, `Variables <risk-variables_>`_, `Armonización <risk-harmonization_>`_ y `Capas derivadas <risk-derived_>`_
    *   -   Elección de los años
        -   Los años de las capas de bosque en `Variables <risk-variables_>`_, y luego un `conjunto de datos <risk-dataset_>`_ por período
    *   -   Modelo de referencia (benchmark)
        -   `Entrenar <risk-train_>`_ con **Referencia (JNR)**, y luego `Inferencia <risk-inference_>`_
    *   -   Modelos FAR: muestrear las observaciones
        -   `Muestreo <risk-sampling_>`_
    *   -   Modelos FAR: ajustar el modelo
        -   `Entrenar <risk-train_>`_ con **GLM (Regresión logística)**, **Bosque aleatorio** o **iCAR (Espacial bayesiano)**
    *   -   Modelos FAR: predecir
        -   `Inferencia <risk-inference_>`_
    *   -   Modelos MW
        -   `Entrenar <risk-train_>`_ con **Ventana móvil**, y luego `Inferencia <risk-inference_>`_
    *   -   Validación
        -   `Evaluación <risk-evaluation_>`_
    *   -   Asignación (un recuadro de la pestaña de validación)
        -   `Herramientas <risk-tools_>`_, **Asignación de deforestación**

En qué se diferencia:

-   Los datos provienen de GEE a través de SEPAL, y la aplicación se ejecuta en tu sesión de SEPAL.
-   Las variables provienen de un catálogo de capas predefinidas, cada una con sus propias opciones, y de tus propios datos: un ráster local, un archivo vectorial local o un recurso de imagen de GEE. Además de cobertura forestal, altitud, pendiente, áreas protegidas, ríos, caminos, poblados y subjurisdicciones, el catálogo tiene capas de clima, fuego, agua superficial y cobertura del suelo.
-   El objetivo puede ser un evento distinto de la deforestación, como la degradación forestal o los incendios (consulta `Eventos distintos de la deforestación <risk-background-events_>`_).
-   Los tres años no se fijan una sola vez para el proyecto. Un proyecto puede contener varios conjuntos de datos, diseños de muestreo, modelos, predicciones y evaluaciones, de modo que los períodos y los modelos se pueden comparar lado a lado.
-   La regresión logística y el Random Forest se ajustan con la biblioteca scikit-learn. El modelo iCAR se ajusta con forestatrisk.
-   Un mapa de riesgo elaborado fuera de la aplicación se puede importar en el paso `Inferencia <risk-inference_>`_, y luego evaluarse y usarse para la asignación como los demás.
-   Una evaluación compara varios mapas con una verdad elegida por el usuario, de modo que los mapas de distintos conjuntos de datos se comparan en igualdad de condiciones.
-   Algunos valores predeterminados difieren. Los tamaños de ventana móvil son 5, 11 y 21 píxeles, la celda de la cuadrícula de validación es de 300 píxeles y la celda de iCAR es de 10 km. Contrasta cada valor predeterminado con tu propio protocolo.
-   La tabla de tasas de una predicción de referencia contiene las tasas observadas en el período del conjunto de datos de la propia predicción. Para asignar con las tasas de otro período, indica esa tabla con **Archivo de tabla personalizado…**.
-   En la asignación, los límites del proyecto pueden ser un límite administrativo o un recurso de GEE, además de un archivo vectorial, y el mapa de densidad se puede limitar al área de proyecto.

.. _risk-use-case:

Caso de uso
-----------

Este caso de uso sigue a un analista de un programa jurisdiccional de REDD+ (reducción de emisiones por deforestación y degradación de los bosques), desde una aplicación vacía hasta un mapa de riesgo de deforestación validado y una asignación a un proyecto. La jurisdicción es Martinica, una isla de las Antillas Menores. Los datos de bosque son los de JRC Tropical Moist Forest (TMF), leídos en tres fechas: 2001, 2010 y 2020. El ejemplo sigue el tutorial "Get started" del complemento deforisk de QGIS, para que quienes usan el complemento puedan comparar los resultados de las dos herramientas.

El analista:

-   calibra cinco modelos con la deforestación de 2001 a 2010: el de referencia, un modelo de ventana móvil y los tres modelos estadísticos;
-   valida sus mapas de riesgo contra la deforestación de 2010 a 2020; y
-   asigna una deforestación jurisdiccional esperada a un área de proyecto con el mapa que obtuvo la mejor puntuación.

.. note::

    Una capa de bosque de un año dado es el bosque al 1 de enero de ese año. Por lo tanto, el período 2001 a 2010 contiene las pérdidas de los años calendario 2001 a 2009, y el período 2010 a 2020 las de 2010 a 2019. El tutorial del complemento empieza en 2000, pero la capa de bosque TMF de la aplicación empieza en 2001: el período de calibración es un año más corto.

.. note::

    Los valores que escribe el analista (nombres, umbrales, hectáreas, años) son ejemplos. Muestran cómo se usa la aplicación; no son una evaluación oficial de Martinica.

    Las cifras citadas en este caso de uso (tamaños, tiempos, puntuaciones y hectáreas) provienen de una ejecución de la aplicación del 27 de noviembre de 2026. Variarán ligeramente cuando se actualicen las fuentes de datos.

Configurar el proyecto
^^^^^^^^^^^^^^^^^^^^^^

1.  **Proyecto**: selecciona **Nuevo proyecto**, ingresa ``martinique`` en **Nombre del proyecto** y selecciona **Crear** (consulta `Proyecto <risk-project_>`_).
2.  **Área de interés**: en el paso `Área de interés <risk-aoi_>`_, elige el método **País/Provincia**, luego Martinica, y confirma la selección. Todos los pasos posteriores se recortan a este límite. La isla es pequeña, unos 1100 km², así que las descargas y las ejecuciones de los modelos son cortas.

Hasta que se selecciona un área, el paso siguiente está bloqueado con "Seleccioná primero un área de interés".

Añadir las variables
^^^^^^^^^^^^^^^^^^^^

En el paso `Variables <risk-variables_>`_, el analista añade diez capas predefinidas. Para cada una:

1.  Selecciona **Nueva variable**.
2.  Deja **Fuente** en **Predefinida** y elige la capa en **Variable**.
3.  Define los parámetros de la tabla siguiente y selecciona **Añadir**.

.. list-table::
    :header-rows: 1

    *   -   Variable
        -   Parámetros
        -   Nombre en el proyecto
        -   Se usa para
    *   -   **Cobertura forestal (JRC TMF)**
        -   **Año** 2001, **Definición de bosque** **Solo bosque no perturbado** (el valor predeterminado)
        -   ``forest_tmf`` (2001)
        -   Bosque al inicio del período de calibración
    *   -   **Cobertura forestal (JRC TMF)**
        -   **Año** 2010, misma definición
        -   ``forest_tmf`` (2010)
        -   Bosque al final de la calibración y al inicio de la validación
    *   -   **Cobertura forestal (JRC TMF)**
        -   **Año** 2020, misma definición
        -   ``forest_tmf`` (2020)
        -   Bosque al final del período de validación
    *   -   **Subjurisdicción (FAO GAUL)**
        -   Valores predeterminados (distritos)
        -   ``subj``
        -   Estratificación del modelo de referencia
    *   -   **Altitud (MDE)**
        -   Valores predeterminados
        -   ``altitude``
        -   Predictor de los modelos estadísticos
    *   -   **Pendiente (MDE)**
        -   Valores predeterminados
        -   ``slope``
        -   Predictor
    *   -   **Caminos (OSM / GRIP4)**
        -   Valores predeterminados
        -   ``roads``
        -   Fuente de la distancia a los caminos
    *   -   **Ríos (OSM)**
        -   Valores predeterminados
        -   ``rivers``
        -   Fuente de la distancia a los ríos
    *   -   **Pueblos / áreas urbanas (JRC GHSL)**
        -   **Año** 2010, la fecha entre los dos períodos; los demás parámetros por defecto
        -   ``towns`` (2010)
        -   Fuente de la distancia a los poblados
    *   -   **Áreas protegidas (WDPA)**
        -   Valores predeterminados
        -   ``protected_area``
        -   Predictor

Las tres capas de bosque deben compartir la misma definición de bosque: una definición distinta de la predeterminada forma parte del nombre de la variable, y los modelos buscan las capas por nombre.

Con **Solo bosque no perturbado**, el bosque que se degrada deja de ser bosque, así que las capas de pérdida que se generan más abajo cuentan la degradación además del desmonte. Para contar solo el desmonte, elige **Bosque no perturbado + degradado** para los tres años: las capas se llaman entonces ``forest_tmf_degraded``.

Las capas son capas de Earth Engine, así que cada fila empieza como una capa por descargar. El analista selecciona **Descargar 10 pendientes** y espera hasta que cada fila tiene su archivo.

En este ejemplo, las diez descargas tardan alrededor de un minuto.

.. shot: use-case-variables | The Variables step of the martinique project after the downloads: the source-variables list with the ten rows (forest_tmf for 2001, 2010 and 2020, subj, altitude, slope, roads, rivers, towns, protected_area), all downloaded, and forest_tmf (2010) shown on the map over Martinique with its legend. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/use-case-variables.png
    :alt: Las diez variables de origen del proyecto, descargadas, con la cobertura forestal de 2010 en el mapa

.. tip::

    **Deforestación (JRC TMF)**, en la misma lista, descarga la deforestación de un período en una sola capa. A diferencia de la capa de pérdida que este caso de uso genera a partir de dos capas de bosque en el paso Capas derivadas, no cuenta como pérdida la degradación por sí sola. Las capas de bosque se necesitan en ambos casos.

Armonizar sobre una misma cuadrícula
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

El paso `Armonización <risk-harmonization_>`_ está bloqueado con "Agregá al menos una variable primero" hasta que existe una variable. Lleva todas las capas a una misma cuadrícula:

1.  Selecciona la franja **REFERENCIA**, que dice "Sin definir — elegí un ráster y un CRS". Se abre el diálogo **Referencia y proyección**.
2.  En **Ráster de referencia**, elige ``forest_tmf_2001``: la capa de bosque es aquella cuyo detalle espacial más importa.
3.  En **EPSG**, ingresa ``EPSG:5490`` (RGAF09 / UTM zone 20N), la proyección del tutorial del complemento. El icono ⌖ sugeriría ``EPSG:32620``, la zona UTM WGS 84 de Martinica, que también funciona.
4.  Conserva el valor que la aplicación completa en **Resolución (m)**, el tamaño de píxel de la capa TMF (30 m).
5.  Selecciona **Fijar referencia**.
6.  Selecciona **Armonizar 10 pendientes** y espera hasta que cada fila diga "listo".

En este ejemplo, la cuadrícula mide 1797 por 1524 píxeles (unos 54 por 46 km), y la armonización de las diez capas tarda menos de un minuto.

.. shot: use-case-reference | The Reference & projection dialog of the Harmonization step, filled: Reference raster forest_tmf_2001, EPSG EPSG:5490, Resolution (m) 30, the Set reference button. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/use-case-reference.png
    :alt: El ráster de referencia, la proyección y la resolución de la cuadrícula de análisis

Derivar las entradas de los modelos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Los modelos necesitan tres tipos de capas que ninguna fuente proporciona directamente: la deforestación de cada período, la distancia al borde del bosque y las distancias a los caminos, a los ríos y a los poblados. El paso `Capas derivadas <risk-derived_>`_ las genera a partir de las capas armonizadas. Hasta entonces está bloqueado con "Armonizá las variables primero".

Para cada fila de la tabla, el analista selecciona **Nueva capa derivada**, elige la **Operación** y sus entradas, revisa el nombre que anuncia el diálogo y selecciona **Añadir**.

.. list-table::
    :header-rows: 1

    *   -   Operación
        -   Entradas
        -   Capa creada
    *   -   **Pérdida — detección de cambios**
        -   **Capa inicial** ``forest_tmf_2001``, **Capa final** ``forest_tmf_2010``
        -   ``loss_forest_tmf_2001_2010``
    *   -   **Pérdida — detección de cambios**
        -   **Capa inicial** ``forest_tmf_2010``, **Capa final** ``forest_tmf_2020``
        -   ``loss_forest_tmf_2010_2020``
    *   -   **Borde — distancia al borde de la máscara**
        -   **Variable armonizada** ``forest_tmf_2001``
        -   ``forest_tmf_edge`` (2001)
    *   -   **Borde — distancia al borde de la máscara**
        -   **Variable armonizada** ``forest_tmf_2010``
        -   ``forest_tmf_edge`` (2010)
    *   -   **Distancia — distancia a la máscara**
        -   **Variable armonizada** ``roads``
        -   ``roads_dist``
    *   -   **Distancia — distancia a la máscara**
        -   **Variable armonizada** ``rivers``
        -   ``rivers_dist``
    *   -   **Distancia — distancia a la máscara**
        -   **Variable armonizada** ``towns_2010``
        -   ``towns_dist`` (2010)

Cada capa aparece en la lista en cuanto se envía, con el estado "en ejecución" y luego "listo". Se pueden ejecutar varias al mismo tiempo.

En una capa de pérdida, 1 es bosque al inicio que ya no está al final, 0 es bosque que permaneció, y los píxeles que no eran bosque al inicio no tienen datos. Los dos años de su nombre son la forma en que el modelo de referencia y el de ventana móvil, y más tarde la evaluación, conocen la duración del período.

.. shot: use-case-derived | The Derived layers step with its seven rows ready (the two loss layers, forest_tmf_edge for 2001 and 2010, roads_dist, rivers_dist, towns_dist) and loss_forest_tmf_2001_2010 shown on the map, zoomed on a deforestation front so that stable forest and Forest loss are both visible, with the legend. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/use-case-derived.png
    :alt: Las siete capas derivadas y la pérdida de bosque de 2001 a 2010 en el mapa

Crear los dos conjuntos de datos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Un conjunto de datos nombra un objetivo y las características que lo explican. En el paso `Conjunto de datos <risk-dataset_>`_, el analista crea uno por período.

Calibración
"""""""""""

1.  Selecciona **Nuevo dataset**.
2.  En **Variable objetivo**, elige ``loss_forest_tmf_2001_2010``.
3.  En **Variables de características**, elige ``forest_tmf (2001)``, ``forest_tmf_edge (2001)``, ``subj``, ``altitude``, ``slope``, ``roads_dist``, ``rivers_dist``, ``towns_dist`` y ``protected_area``.
4.  Ingresa ``calibration`` en **Nombre del conjunto de datos** y selecciona **Añadir**.

Una capa que existe para varios años aparece una vez por año. Al elegir un año de una capa, sus demás años quedan en gris: un conjunto de datos contiene un año por variable. ``towns_dist`` existe para un solo año, así que aparece solo con su nombre.

La capa de bosque, la distancia al borde del bosque y las subjurisdicciones deben ser características: el modelo de referencia y el de ventana móvil eligen sus entradas entre las capas del conjunto de datos. Las máscaras originales ``roads``, ``rivers`` y ``towns`` se dejan fuera, porque sus capas de distancia contienen la información.

.. shot: use-case-dataset | The New dataset dialog filled for the calibration dataset: Target variable loss_forest_tmf_2001_2010, Feature variables with the nine chips (forest_tmf (2001), forest_tmf_edge (2001), subj, altitude, slope, roads_dist, rivers_dist, towns_dist, protected_area), Dataset name calibration. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/use-case-dataset.png
    :alt: El conjunto de datos de calibración: un objetivo y nueve características

Validación
""""""""""

1.  En la fila ``calibration``, selecciona **Duplicar**. El diálogo se abre con las mismas opciones.
2.  Cambia **Variable objetivo** a ``loss_forest_tmf_2010_2020``.
3.  En **Variables de características**, quita ``forest_tmf (2001)`` y ``forest_tmf_edge (2001)``, y elige las mismas dos capas para 2010.
4.  Ingresa ``validation`` en **Nombre del conjunto de datos** y selecciona **Añadir**.

Los dos conjuntos de datos contienen ahora características con los mismos nombres, tomadas al inicio de su propio período. Esto es lo que permite aplicar a uno un modelo entrenado con el otro.

Extraer la muestra de entrenamiento
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Los modelos estadísticos aprenden de puntos, no de todos los píxeles. En el paso `Muestreo <risk-sampling_>`_, el analista los extrae dentro del bosque de 2001, con tantos puntos deforestados como estables:

1.  Selecciona **Nuevo diseño de muestreo**.
2.  En **Diseño de muestreo**, elige "stratified".
3.  En **Ráster de estratos**, elige ``loss_forest_tmf_2001_2010``: sus dos valores, 0 y 1, son las dos clases.
4.  En **Variable de máscara (opcional)**, elige ``forest_tmf (2001)``.
5.  En **Asignación**, elige "deforisk", que extrae de cada clase el número de puntos solicitado.
6.  Conserva 10000 en **Número de muestras** y 1234 en **Semilla aleatoria** (en **Avanzado**), los valores del tutorial del complemento: la muestra contiene 10000 puntos por clase.
7.  Ingresa ``sample_2001_2010`` en **Nombre de la muestra** y selecciona **Añadir**.

El modelo de referencia y el de ventana móvil leen capas completas y no necesitan muestra.

Entrenar cinco modelos
^^^^^^^^^^^^^^^^^^^^^^

El paso `Entrenar <risk-train_>`_ está bloqueado con "Creá primero un conjunto de datos" hasta que existe un conjunto de datos. Martinica es pequeña, así que el analista entrena las cinco familias con el conjunto de datos ``calibration``. `Los modelos <risk-models_>`_ explica cada familia.

El modelo de referencia
"""""""""""""""""""""""

1.  Selecciona **Nuevo modelo** y elige **Referencia (JNR)** en **Modelo**.
2.  En **Conjunto de datos**, elige ``calibration``.
3.  En **Variables**, elige:

    -   **Variable de pérdida forestal**: ``loss_forest_tmf_2001_2010``;
    -   **Variable de borde del bosque**: ``forest_tmf_edge``;
    -   **Variable forestal**: ``forest_tmf``; y
    -   **Variable de subjurisdicción**: ``subj``.

4.  Conserva ``v1`` en **Nombre del modelo** y selecciona **Añadir**. El modelo se guarda como ``jnr_v1``.

.. shot: use-case-train-jnr | The New model dialog filled for the benchmark: Model Benchmark (JNR), Dataset calibration, the Variables section with Forest-loss variable loss_forest_tmf_2001_2010, Forest-edge variable forest_tmf_edge, Forest variable forest_tmf, Subjurisdiction variable subj, Model name v1 with its "Saved as" line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/use-case-train-jnr.png
    :alt: El formulario del modelo de referencia con sus cuatro capas elegidas

La ventana móvil
""""""""""""""""

El analista repite el procedimiento con **Ventana móvil** y las mismas tres capas (este modelo no tiene subjurisdicción). En **Parámetros avanzados**, **Tamaños de ventana (px, separados por coma)** se cambia de su valor predeterminado a ``11, 21``: el modelo, ``mw_v1``, producirá un mapa de riesgo por ventana.

Los modelos estadísticos
""""""""""""""""""""""""

La aplicación ofrece tres modelos estadísticos, y el analista los entrena todos con sus parámetros predeterminados. El procedimiento es el mismo para cada uno:

1.  Selecciona **Nuevo modelo** y elige **GLM (Regresión logística)**, **Bosque aleatorio** o **iCAR (Espacial bayesiano)**.
2.  En **Conjunto de datos**, elige ``calibration``; en **Muestra**, elige ``sample_2001_2010``.
3.  Abre **Parámetros avanzados**. **Fórmula del modelo** viene completada con el objetivo y todas las características del conjunto de datos. Borra el término ``C(forest_tmf)`` y el ``+`` que lo precede: la muestra se extrajo dentro del bosque, así que esta capa tiene el mismo valor en todos los puntos y no explica nada.
4.  Conserva ``v1`` en **Nombre del modelo** y selecciona **Añadir**. Los modelos se guardan como ``glm_v1``, ``rf_v1`` y ``icar_v1``.

**iCAR (Espacial bayesiano)** se ajusta por muestreo, con 4000 iteraciones de calentamiento y 4000 conservadas de forma predeterminada, y es el más lento de los cinco. Cada categoría de una característica categórica como ``subj`` aumenta su tiempo de entrenamiento; el diálogo advierte cuando prevé que el entrenamiento será lento.

Cada modelo aparece en la lista con el estado "en ejecución" y luego "listo". **Detalles** en una fila abre lo que aprendió el modelo, en su pestaña **Estadísticas**: para el modelo de referencia, la distancia al borde del bosque dentro de la cual ocurrió la mayor parte de la deforestación; para el GLM, el coeficiente de cada predictor; para el bosque aleatorio, la importancia de cada característica. Estas cifras describen el ajuste a los datos de calibración, no la exactitud del mapa.

En este ejemplo, el modelo de referencia, el modelo de ventana móvil, el GLM y el bosque aleatorio se entrenan cada uno en unos pocos segundos. El modelo iCAR conserva sus iteraciones predeterminadas; el diálogo advierte que podría tardar unos 12 min, sobre todo por las 34 categorías de ``subj``, y el entrenamiento tarda unos 14 minutos.

En la pestaña **Estadísticas**, el **Umbral de distancia (m)** del modelo de referencia es 330: el 99.54 % de la deforestación de 2001 a 2010 está a menos de 330 m del borde del bosque (el tutorial del complemento obtiene 240 m). El coeficiente más fuerte del GLM es el de ``forest_tmf_edge``, de alrededor de −4.8, seguido del de ``altitude`` (alrededor de −0.6) y del de ``slope`` (alrededor de −0.4). Los tres son negativos: el riesgo disminuye con la distancia al borde del bosque, con la altitud y con la pendiente. El bosque aleatorio también pone ``forest_tmf_edge`` en primer lugar en su **Importancia de las variables**.

Predecir los mapas de riesgo
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

El paso `Inferencia <risk-inference_>`_ aplica un modelo entrenado a un conjunto de datos. Hasta entonces está bloqueado con "Entrená primero un modelo". El analista hace ocho ejecuciones con **Nueva predicción**, una por modelo y conjunto de datos de la tabla:

.. list-table::
    :header-rows: 1

    *   -   **Modelo entrenado**
        -   **Conjunto de datos**
        -   Otros campos
        -   Mapas creados
    *   -   ``jnr_v1``
        -   ``calibration``
        -   Ninguno
        -   ``jnr_v1__calibration``
    *   -   ``mw_v1``
        -   ``calibration``
        -   **Tamaños de ventana**: las dos ventanas, ambas seleccionadas
        -   ``mw_v1__calibration_w11`` y ``_w21``
    *   -   ``glm_v1``, ``rf_v1`` y ``icar_v1``
        -   ``calibration``
        -   **Capa de máscara**: ``forest_tmf (2001)``
        -   ``glm_v1__calibration__forest_tmf_2001``, y lo mismo para ``rf_v1`` y ``icar_v1``
    *   -   ``glm_v1``, ``rf_v1`` y ``icar_v1``
        -   ``validation``
        -   **Capa de máscara**: ``forest_tmf (2010)``
        -   ``glm_v1__validation__forest_tmf_2010``, y lo mismo para ``rf_v1`` y ``icar_v1``

Para cada ejecución, el analista conserva el **Nombre de predicción** sugerido y selecciona **Añadir**. Los modelos estadísticos piden una máscara porque pueden predecir en todos los píxeles: el bosque al inicio del período limita el mapa a los píxeles que todavía pueden ser deforestados. **Capa de máscara** empieza vacía, porque la aplicación solo preselecciona una capa de bosque de Hansen.

.. note::

    Un modelo de referencia o de ventana móvil busca en el conjunto de datos, por nombre, la capa elegida como su **Variable de pérdida forestal**. El conjunto de datos ``validation`` no contiene ``loss_forest_tmf_2001_2010``, así que una ejecución de ``jnr_v1`` o ``mw_v1`` sobre él falla. Los modelos estadísticos solo necesitan sus características, que tienen los mismos nombres en ambos conjuntos de datos: son los que se aplican a los dos.

**Mostrar en el mapa** en una fila dibuja el mapa con la leyenda **Riesgo de deforestación**, de **Menor riesgo** a **Mayor riesgo**. Los nueve mapas tienen el mismo patrón general: el riesgo es más alto en el borde del bosque, a lo largo de los caminos y alrededor de las áreas ya desmontadas, y disminuye hacia el interior del bosque.

.. shot: use-case-risk-map | The Inference step with the eight prediction rows ready (mw_v1__calibration holds the two windows) and glm_v1__validation__forest_tmf_2010 shown on the map over the whole island, with the Deforestation risk legend (Lower risk to Higher risk). No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/use-case-risk-map.png
    :alt: Los nueve mapas de riesgo del proyecto y uno de ellos en el mapa de Martinica

Validar y elegir un modelo
^^^^^^^^^^^^^^^^^^^^^^^^^^

El paso `Evaluación <risk-evaluation_>`_ evalúa todos los mapas contra la misma deforestación observada. El analista usa el período de validación, que ningún modelo vio durante el entrenamiento:

1.  Selecciona **Nueva evaluación**.
2.  En **Verdad — deforestación observada**, elige ``loss_forest_tmf_2010_2020``. **Intervalo (años)** se completa con 10, leído de los dos años del nombre.
3.  En **Bosque al inicio del período**, elige ``forest_tmf (2010)``.
4.  Deja vacío **Mapas a evaluar (vacío = todos)**: se evalúan los nueve mapas.
5.  Ingresa ``50, 100`` en **Tamaño(s) de celda — cuadrícula gruesa (píxeles)**, las celdas pequeñas que convienen a una isla. Sobre una cuadrícula de 30 m, las celdas miden 1.5 km y 3 km de lado.
6.  Selecciona **Añadir**.

La ejecución aparece en la lista con su verdad y su número de mapas. **Detalles** en su fila abre los resultados en tres pestañas.

**Tabla** tiene una fila por mapa y tamaño de celda, con cuatro índices. MedAE, RMSE y wRMSE son errores, en hectáreas de deforestación por celda: cuanto más bajos, mejor. R² es el cuadrado de la correlación entre los valores predichos y observados entre celdas: cuanto más alto, mejor. El analista ordena los mapas por wRMSE, que pondera cada celda por su área de bosque, y usa R² para confirmar el orden.

En este ejemplo, la cuadrícula tiene 588 celdas de 50 píxeles (225 ha) y 169 celdas de 100 píxeles (900 ha). La tabla siguiente da los índices de los nueve mapas en ambos tamaños de celda, en hectáreas salvo R², del wRMSE más bajo al más alto:

.. list-table::
    :header-rows: 1

    *   -   Mapa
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

Los tres mapas ``validation`` tienen el wRMSE más bajo en ambos tamaños de celda, y ``rf_v1__validation__forest_tmf_2010`` ocupa el primer lugar. El modelo de referencia tiene el R² más alto en ambos tamaños. Los dos mapas de ventana móvil son los que peor puntúan, la ventana de 21 píxeles por delante de la de 11. El tutorial del complemento encuentra que iCAR es el mejor (R² 0.65 a 50 px); aquí los tres modelos estadísticos están cerca unos de otros.

**Gráficos** dibuja un gráfico por índice, con una barra por mapa, lo que hace visible el orden de un vistazo.

.. shot: use-case-evaluation | The evaluation dialog of the run whose truth is loss_forest_tmf_2010_2020, on the Table tab: the nine maps with MedAE, R², RMSE and wRMSE at cell sizes 50 and 100. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/use-case-evaluation.png
    :alt: Los índices de exactitud de los nueve mapas de riesgo contra la deforestación de 2010 a 2020

**Pred. vs obs.** grafica, para un mapa, la deforestación predicha en cada celda frente a la deforestación observada en ella. Con un buen mapa, los puntos se alinean a lo largo de la diagonal. Los puntos muy por encima de ella son celdas donde el mapa esperaba más deforestación de la que ocurrió; los puntos muy por debajo son celdas donde se abrió un nuevo frente que el mapa no previó.

.. shot: use-case-pred-obs | The same evaluation dialog on the Pred. vs obs. tab, Cell size (pixels) 50, with the chart of the best-ranked map, rf_v1__validation__forest_tmf_2010: Observed deforestation (ha) on the horizontal axis, Predicted deforestation (ha) on the vertical axis, one point per grid cell. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/use-case-pred-obs.png
    :alt: Deforestación predicha frente a observada por celda de la cuadrícula para el mejor mapa

Al leer la comparación, el analista tiene presentes tres cosas:

-   El modelo de referencia es la referencia. Un modelo solo justifica su trabajo adicional si supera claramente a ``jnr_v1__calibration``.
-   Los dos mapas de ventana móvil solo se diferencian por su ventana: el mejor de ellos indica qué tamaño de vecindad conviene a la isla.
-   Cada modelo estadístico tiene dos mapas, que responden a preguntas distintas. Los mapas ``calibration`` se generaron con el bosque de 2001, como los mapas de referencia y de ventana móvil, así que son los que hay que comparar con ellos. Los mapas ``validation`` usan el bosque de 2010 y muestran lo que dan los modelos con capas actualizadas.

.. tip::

    Una segunda evaluación con ``loss_forest_tmf_2001_2010``, ``forest_tmf (2001)`` y los mapas del conjunto de datos ``calibration`` muestra cómo se ajusta cada modelo al período con el que se entrenó. Un modelo que rinde mucho mejor allí que en el período de validación ha aprendido el pasado demasiado al detalle.

En este ejemplo, el analista se queda con ``rf_v1__validation__forest_tmf_2010``, el mapa con el wRMSE más bajo: 7.99 ha frente a 11.0 ha del modelo de referencia a 50 px, y 22.79 ha frente a 37.66 ha a 100 px. El modelo de referencia conserva el R² más alto (0.72 y 0.83, frente a 0.65 y 0.78). Parte de la ventaja del bosque aleatorio viene de sus capas actualizadas: con el bosque de 2001, el modelo de referencia supera a los tres mapas ``calibration`` de los modelos estadísticos en todos los índices.

Asignar deforestación a un proyecto
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

El programa espera 4000 ha de deforestación en la isla durante los próximos diez años (la cifra de ejemplo del tutorial del complemento). Un proyecto dentro de la isla necesita su parte. La herramienta `Asignación de deforestación <risk-allocation_>`_, en **Herramientas**, distribuye la cifra jurisdiccional sobre el mapa de riesgo y suma lo que cae dentro del proyecto:

1.  Abre **Herramientas**, luego **Asignación de deforestación**, y selecciona **Nueva asignación**.
2.  En **Mapa de riesgo**, elige el mapa seleccionado en la evaluación, aquí ``rf_v1__validation__forest_tmf_2010``.
3.  Deja **Tabla de tasas de deforestación** en **Automática: resuelta a partir de la predicción**. Para un mapa de referencia o de ventana móvil, se usa la tabla guardada con el mapa. Para un mapa GLM, de bosque aleatorio o iCAR, la tabla se calcula cuando se inicia la ejecución, y aparece **Bosque al inicio del período (tabla de tasas)**, completado con la máscara usada para la predicción: consérvala.
4.  En **Límites del proyecto**, elige **Distrito**, luego Martinica, su unidad de primer nivel La Trinite y el distrito Gros-Morne, que representa el área de proyecto. Un proyecto real usaría **Archivo vectorial** con su propio límite.
5.  En **Máscara de bosque**, elige ``forest_tmf (2020)``, para que solo cuente el bosque que sigue en pie en la fecha más reciente.
6.  Ingresa 4000 en **Deforestación jurisdiccional esperada (ha)** y 10 en **Periodo de pronóstico (años)**.
7.  En **Mapa de densidad de deforestación**, elige **Solo los límites del proyecto**.
8.  Conserva el **Nombre de la ejecución** sugerido y selecciona **Añadir**.

Cuando la ejecución está lista, su fila muestra la cifra **Anual**, en ha/año. **Detalles** añade la cifra **Periodo completo**, en ha: la deforestación esperada dentro del proyecto durante los diez años. **Mostrar mapa de densidad** dibuja el mapa de densidad, en hectáreas por píxel y por año, que muestra en qué parte del proyecto se espera la deforestación.

En este ejemplo, ``allocation_1`` asigna 16.8 ha/año a Gros-Morne, 168.5 ha en los diez años: alrededor del 4 % de las 4000 ha esperadas en la isla (el tutorial del complemento asigna 10.7 ha/año).

.. shot: use-case-allocation | The Deforestation allocation tool after the run: the allocation_1 row with its Annual figure, 16.8 ha/yr, and the density map of Gros-Morne shown on the map with its legend "Deforestation density (ha/pixel/year)". No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/es/img/use-case-allocation.png
    :alt: La ejecución de asignación y el mapa de densidad de deforestación del área de proyecto

.. important::

    La asignación distribuye la cifra que ingresó el analista: no pronostica cuánto bosque perderá la isla. Solo es tan buena como esa cifra y como el mapa de riesgo, y por eso el mapa se valida primero.

Próximos pasos
^^^^^^^^^^^^^^

A partir de aquí, el analista puede:

-   añadir predictores (fuego, clima) en `Variables <risk-variables_>`_, duplicar los conjuntos de datos con las nuevas características y entrenar de nuevo los modelos estadísticos, para ver si los índices mejoran;
-   seguir los períodos histórico y de pronóstico de `Método y fundamentos <risk-background_>`_ para hacer el mapa que usaría una asignación real;
-   evaluar con más tamaños de celda (por ejemplo 50, 100, 300) para comprobar que el orden se mantiene a otras escalas; y
-   seleccionar **Guardar** antes de cerrar la aplicación, y volver a abrir el proyecto más tarde desde `Proyecto <risk-project_>`_ para continuar.

.. _risk-references:

Referencias
-----------

Método y software:

-   Vieilledent G. 2021. forestatrisk: a Python package for modelling and forecasting deforestation in the tropics. Journal of Open Source Software 6(59): 2975. https://doi.org/10.21105/joss.02975
-   Vieilledent G. et al. 2023. Spatial scenario of tropical deforestation and carbon emissions for the 21st century. bioRxiv 485306. https://doi.org/10.1101/2022.03.22.485306
-   Paquete de Python forestatrisk: https://ecology.ghislainv.fr/forestatrisk
-   Paquete de Python riskmapjnr: https://ecology.ghislainv.fr/riskmapjnr
-   Complemento deforisk de QGIS: https://deforisk-qgis-plugin.org/ (código fuente: https://github.com/ghislainv/deforisk-qgis-plugin; https://doi.org/10.5281/zenodo.12593893)
-   Verra. 2021. JNR Risk Mapping Tool, v0.1 (draft).
-   Verra. 2024. VT0007 Unplanned Deforestation Allocation (UDef-A), v1.0.
-   Verra. VMD0055.

Fuentes de datos del catálogo de variables:

-   Cobertura forestal y deforestación: Hansen M.C. et al. 2013. High-resolution global maps of 21st-century forest cover change. Science 342(6160): 850-853. https://doi.org/10.1126/science.1244693. Hansen Global Forest Change: https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2025_v1_13
-   Cobertura forestal, deforestación y degradación: Vancutsem C. et al. 2021. Long-term (1990-2019) monitoring of forest cover changes in the humid tropics. Science Advances 7(10): eabe1603. https://doi.org/10.1126/sciadv.abe1603. JRC Tropical Moist Forest: https://developers.google.com/earth-engine/datasets/catalog/projects_JRC_TMF_v1_2024_AnnualChanges
-   Altitud y pendiente: NASA SRTM 30 m, https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003; Copernicus GLO-30, https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30 (© DLR e.V. 2010-2014 y © Airbus Defence and Space GmbH 2014-2018, proporcionado en el marco de COPERNICUS por la Unión Europea y la ESA); NASADEM, https://developers.google.com/earth-engine/datasets/catalog/NASA_NASADEM_HGT_001
-   Áreas protegidas: UNEP-WCMC e IUCN, Protected Planet. World Database on Protected Areas (WDPA), https://developers.google.com/earth-engine/datasets/catalog/WCMC_WDPA_current_polygons; WD-OECM, https://developers.google.com/earth-engine/datasets/catalog/WCMC_WDOECM_current_polygons
-   Ríos: OSM Water Layer, https://gee-community-catalog.org/projects/osm_water/
-   Caminos: OpenStreetMap, https://www.openstreetmap.org/; Meijer J.R. et al. 2018. Global patterns of current and future road infrastructure (GRIP4). Environmental Research Letters 13: 064006. https://doi.org/10.1088/1748-9326/aabd42 (PBL/GLOBIO, CC BY 4.0), https://gee-community-catalog.org/projects/grip/
-   Poblados: JRC Global Human Settlement Layer (GHSL), superficie construida, https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_BUILT_S; modelo de asentamientos (SMOD), https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_SMOD
-   Subjurisdicciones: FAO Global Administrative Unit Layers (GAUL), https://developers.google.com/earth-engine/datasets/catalog/FAO_GAUL_2015_level2
-   Precipitación, temperatura y rachas secas: Copernicus Climate Change Service, ERA5-Land Monthly Aggregates, https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR, y Daily Aggregates, https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR; Climate Hazards Center UCSB, CHIRPS Daily, https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY
-   Área quemada e historial de incendios: NASA LP DAAC, MODIS MCD64A1, https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MCD64A1; VIIRS VNP64A1, https://developers.google.com/earth-engine/datasets/catalog/NASA_VIIRS_002_VNP64A1
-   Incendios activos: NASA LP DAAC, MODIS MOD14A1 y MYD14A1, https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD14A1; VIIRS VNP14A1, https://developers.google.com/earth-engine/datasets/catalog/NASA_VIIRS_002_VNP14A1; NASA FIRMS, https://developers.google.com/earth-engine/datasets/catalog/FIRMS
-   Agua superficial: Pekel J.-F. et al. 2016. Nature 540: 418-422. JRC Global Surface Water v1.4, https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater
-   Cobertura del suelo, deforestación, fuego, tala y agua en Sudamérica: MapBiomas, CC-BY-SA 4.0, https://mapbiomas.org

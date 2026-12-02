Spatial Risk
============

*Map where forest-loss events are most likely to happen next.*

Spatial Risk is a SEPAL module for modelling the spatial risk of
deforestation, degradation, fire or any other forest event. It brings the input
layers onto one grid, builds calibration and validation datasets, trains
statistical, machine learning and benchmark models (GLM, random forest, iCAR,
moving window and JNR), predicts risk maps, evaluates them and allocates
expected loss.

📚 **User guide**: https://docs.sepal.io/en/latest/modules/dwn/spatial_risk.html

Use it on SEPAL
---------------

Nothing to install: open **Spatial Risk** from the SEPAL apps. The app runs on
the environment SEPAL builds from ``sepal_environment.yml``. Layers from Google
Earth Engine need a Google account connected to your SEPAL account.

Run it locally (development)
----------------------------

The local app uses the same environment as SEPAL, ``sepal_environment.yml``,
installed with `micromamba <https://mamba.readthedocs.io/en/latest/user_guide/micromamba.html>`_
because the geospatial stack (GDAL) is best installed from conda-forge.

.. code-block:: bash

    git clone https://github.com/sepal-contrib/spatial-risk-module.git
    cd spatial-risk-module

    # Install micromamba (to ~/.local/bin), once
    mkdir -p ~/.local/bin
    curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xvj -C ~/.local --strip-components=1 bin/micromamba
    ~/.local/bin/micromamba shell init -s bash -r ~/micromamba
    exec bash

    # Create the app environment (named spatial-risk)
    micromamba create -f sepal_environment.yml -y

    # Start the app as SEPAL serves it (voila inside jupyter-server) ...
    micromamba run -n spatial-risk ./run_ui.sh        # http://127.0.0.1:8911
    # ... or as a plain Solara app, with hot reload
    micromamba run -n spatial-risk ./run_solara.sh    # http://127.0.0.1:8910

Both scripts read an optional ``.env`` file in the module folder and point
GDAL's temporary files to a writable folder.

Notebooks and GPU stack
~~~~~~~~~~~~~~~~~~~~~~~

The notebooks in ``notebooks/`` (start with
``notebooks/1.variables_factory.ipynb``) use a larger environment,
``environment.yml``, which adds the RAPIDS GPU stack (``cudf``, ``cuml``,
``dask-cuda``) and geemap:

.. code-block:: bash

    # Strict channel priority is required so RAPIDS resolves correctly
    micromamba config set channel_priority strict
    micromamba create -f environment.yml -y

    # Fork-preserving / CIRAD pip packages, without their dependencies
    micromamba run -n spatial-risk pip install --no-deps \
        "geemap==0.36.0" \
        "forestatrisk>=1.3.2" "riskmapjnr>=1.3.2" "geefcc>=0.1.6" "pywdpa>=0.1.6"

    # Register the Jupyter kernel
    micromamba run -n spatial-risk python -m ipykernel install --user \
        --name spatial-risk --display-name "Python (spatial-risk)"

In VS Code / Jupyter, select the **"Python (spatial-risk)"** kernel.

.. note::

    Both files create an environment named ``spatial-risk``. To keep both,
    add ``-n <other-name>`` to one of the ``micromamba create`` commands.

Contributing
------------

Run the tests with ``micromamba run -n spatial-risk python -m pytest`` from
the module folder. Before committing, install the hooks with
``pre-commit install``.

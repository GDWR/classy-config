Load Your Config
================

ClassyConfig makes loading your config simple:

.. code-block:: python

    from classy_config import register_config

    register_config(filepath="config.toml")

The default loader recognizes TOML, JSON, dotenv, and YAML (``.yaml`` or ``.yml``) files.
Instead of TOML, you can register a YAML file. A YAML configuration must have a mapping with string keys at the root. For example:

.. code-block:: yaml

    app:
      name: example

.. code-block:: python

    register_config(filepath="config.yaml")

Now that you have registered your config, any usage of ``ConfigValue``
will be resolved from the registered config file:

.. code-block:: python

    from classy_config import ConfigValue

    app_name = ConfigValue("app.name", str)

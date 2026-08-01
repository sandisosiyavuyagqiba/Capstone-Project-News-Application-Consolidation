"""Sphinx configuration for the Django News Application."""

import os
import sys

import django

sys.path.insert(0, os.path.abspath(".."))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "news_project.settings")
os.environ.setdefault("USE_SQLITE", "True")
django.setup()

project = "News Application"
copyright = "2026, Sandiso Gqiba"
author = "Sandiso Gqiba"
release = "1.0.0"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.viewcode",
    "sphinx.ext.napoleon",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "alabaster"
html_static_path = ["_static"]

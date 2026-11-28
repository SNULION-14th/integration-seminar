import importlib

import pytest

MODULES = [
    "database",
    "dependencies",
    "lifespan",
    "main",
    "models",
    "routes.items",
    "routes.search",
    "schemas",
    "search_service",
    "settings",
]


@pytest.mark.parametrize("module_name", MODULES)
def test_import_module(module_name):
    """API modules import without raising side-effect errors."""
    importlib.import_module(module_name)

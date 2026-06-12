# plugin-registry

A lightweight, zero-config plugin registry for Python projects, driven entirely by [entry points](https://packaging.python.org/en/latest/specifications/entry-points/). Drop it into any project and get a fully extensible plugin system — no manual registration, no fragile import hacks, no configuration files.

---

## How it works

`plugin-registry` scans your installed packages for entry points that match the pattern:

```
<namespace>.<category>
```

Any installed package that declares entry points under your namespace is automatically discovered and made available through the registry. Your core application never needs to know about plugins ahead of time.

---

## Installation

Install directly from Git into your project:

```bash
pip install git+https://github.com/gehrigwilcox/python-plugin-system.git
```

Or pin a specific version (recommended):

```bash
pip install git+https://github.com/gehrigwilcox/python-plugin-system.git@v1.0.0
```

Or declare it as a dependency in your `pyproject.toml`:

```toml
[project]
dependencies = [
    "plugin-registry @ git+https://github.com/gehrigwilcox/python-plugin-system.git@v1.0.0"
]
```

---

## Project setup

### Recommended layout (`src` layout)

```
my_project/
├── pyproject.toml
└── src/
    └── my_project/
        ├── __init__.py
        ├── main.py
        └── plugins/
            └── defaults.py
```

### `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=61", "wheel"]
build-backend = "setuptools.backends.legacy:build"

[project]
name = "my_project"
version = "0.1.0"
requires-python = ">=3.8"
dependencies = [
    "plugin-registry @ git+https://github.com/gehrigwilcox/python-plugin-system.git@v1.0.0"
]

[tool.setuptools.packages.find]
where = ["src"]

# Register your own built-in plugins under your namespace
[project.entry-points."my_project.models"]
transformer = "my_project.plugins.defaults:TransformerModel"

[project.entry-points."my_project.optimizers"]
adam = "my_project.plugins.defaults:AdamOptimizer"
```

### `src/my_project/__init__.py`

Create the registry singleton once, here. The namespace is automatically inferred from the package name:

```python
from plugin_registry import make_registry

registry = make_registry()
```

### Using the registry anywhere in your project

```python
from my_project import registry

# Get a specific plugin by category and key
model = registry.get("models", "transformer")

# Check if a plugin exists before fetching it
if registry.has("optimizers", "adam"):
    optimizer = registry.get("optimizers", "adam")

# Get all registered plugins in a category
all_models = registry.all("models")  # -> {"transformer": <TransformerModel>, ...}

# Register a plugin manually (useful for testing)
registry.register("models", "mock", MockModel())
```

---

## API reference

### `make_registry(namespace=None) -> PluginRegistry`

Factory function. Creates a `PluginRegistry` instance.

- If `namespace` is omitted, it is automatically inferred from the calling module's package name (e.g. calling from `my_project/__init__.py` sets the namespace to `"my_project"`).
- If auto-inference is not possible (e.g. running from `__main__`), pass the namespace explicitly: `make_registry("my_project")`.

### `PluginRegistry`

| Method | Description |
|---|---|
| `get(category, key)` | Returns the plugin instance. Raises `LookupError` with a helpful message if not found. |
| `has(category, key)` | Returns `True` if the plugin is registered, `False` otherwise. |
| `all(category)` | Returns a `dict` of all plugins registered under a category. |
| `register(category, key, plugin)` | Manually registers a plugin instance. Useful in tests. |

Plugin loading is **lazy** — a category's entry points are only scanned the first time that category is accessed.

### `instantiate_plugin(...)` and `create_plugin(...)`

Use these helpers when your application wants registry lookup plus consistent class/callable/instance materialization in one place.

```python
from plugin_registry import create_plugin, instantiate_plugin

plugin = registry.get("models", "transformer")
model_class = instantiate_plugin(
    plugin,
    category="models",
    key="transformer",
    args=(),
    kwargs={},
).__class__

model = create_plugin(
    "models",
    "transformer",
    hidden_size=256,
    plugin_registry=registry,
)
```

---

## Writing a third-party plugin

Anyone can extend your project without modifying its source. All they need to do is declare entry points under your namespace in their own `pyproject.toml`:

### `third_party_plugin/pyproject.toml`

```toml
[project]
name = "my_project_cnn"
version = "0.1.0"

[project.entry-points."my_project.models"]
cnn = "my_project_cnn.models:CNNModel"
```

### `third_party_plugin/src/my_project_cnn/models.py`

```python
class CNNModel:
    def run(self, data):
        ...
```

After installing the plugin package:

```bash
pip install git+https://github.com/someone/my_project_cnn.git
```

It is immediately available through the registry — no changes to your core project required:

```python
model = registry.get("models", "cnn")  # just works
```

---

## Testing with manual registration

Use `registry.register()` to inject fakes or mocks without touching entry points:

```python
def test_trainer_uses_model():
    from my_project import registry

    class FakeModel:
        def run(self, data):
            return {"result": "fake"}

    registry.register("models", "fake", FakeModel())
    model = registry.get("models", "fake")
    assert model.run({}) == {"result": "fake"}
```

---

## Error messages

When a plugin is not found, `registry.get()` raises a descriptive `LookupError`:

```
LookupError: No plugin registered in '[my_project.models]' for key 'mamba'.
Available: ['transformer'].
Try: pip install my_project-models-mamba
```

---

## Why entry points?

Entry points are a first-class Python packaging standard. They are:

- **Declarative** — plugins are registered in `pyproject.toml`, not in code
- **Install-time** — discovery is based on what's installed, not what's imported
- **Decoupled** — your core project has zero knowledge of third-party plugins
- **Standard** — the same mechanism used by pytest plugins, Flask extensions, and many other major Python ecosystems

---

## Requirements

- Python 3.8+
- `importlib.metadata` (stdlib, no extra dependencies)
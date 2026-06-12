from importlib.metadata import entry_points
import inspect
from typing import Any

class PluginRegistry:
    """
    A generic multi-category plugin registry driven entirely by entry points.

    Any package can register plugins into any category by declaring:
        [project.entry-points."<namespace>.<category>"]
        <key> = "my.module:MyClass"
    """

    def __init__(self, namespace: str):
        self._namespace = namespace
        self._loaded: set[str] = set()
        self._plugins: dict[str, dict[str, Any]] = {}

    def _materialize_plugin(self, plugin_obj: Any) -> Any:
        """
        Materialize an entry-point target into a usable plugin object.

        - Classes with a no-arg constructor are instantiated for convenience.
        - Classes that require/configure constructor args are returned as classes.
        - Non-class targets are returned unchanged.
        """
        if not inspect.isclass(plugin_obj):
            return plugin_obj

        try:
            signature = inspect.signature(plugin_obj)
        except (TypeError, ValueError):
            return plugin_obj

        for param in signature.parameters.values():
            if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
                continue
            if param.default is inspect.Parameter.empty:
                return plugin_obj

        return plugin_obj()

    def _ensure_loaded(self, category: str):
        if category in self._loaded:
            return
        group = f"{self._namespace}.{category}"
        self._plugins.setdefault(category, {})
        for ep in entry_points(group=group):
            loaded = ep.load()
            self._plugins[category][ep.name] = self._materialize_plugin(loaded)
        self._loaded.add(category)

    def get(self, category: str, key: str) -> Any:
        self._ensure_loaded(category)
        plugins = self._plugins.get(category, {})
        if key not in plugins:
            available = list(plugins)
            raise LookupError(
                f"No plugin registered in '[{self._namespace}.{category}]' "
                f"for key '{key}'. "
                f"Available: {available}. "
                f"Try: pip install {self._namespace}-{category}-{key.lstrip('.')}"
            )
        return plugins[key]

    def has(self, category: str, key: str) -> bool:
        self._ensure_loaded(category)
        return key in self._plugins.get(category, {})

    def all(self, category: str) -> dict[str, Any]:
        self._ensure_loaded(category)
        return dict(self._plugins.get(category, {}))

    def register(self, category: str, key: str, plugin: Any):
        """Manual registration - useful for testing or one-off custom plugins."""
        self._ensure_loaded(category)
        self._plugins.setdefault(category, {})[key] = plugin


def make_registry(namespace: str | None = None) -> PluginRegistry:
    """
    Factory that creates a PluginRegistry.

    Pass namespace explicitly, or let it be inferred from the calling
    package's importlib metadata (the package that contains __main__ or
    the top-level __init__.py).

    Usage in your project's __init__.py:
        from plugin_registry import make_registry
        registry = make_registry()   # infers namespace from your package name
    """
    if namespace is not None:
        return PluginRegistry(namespace)

    # Auto-detect: walk up the caller's package name
    import inspect
    frame = inspect.stack()[1]
    caller_module = frame[0].f_globals.get("__name__", "")
    # e.g. "my_project.core.something" -> "my_project"
    namespace = caller_module.split(".")[0]

    if not namespace or namespace == "__main__":
        raise ValueError(
            "Could not infer namespace from calling module. "
            "Pass namespace explicitly: make_registry('my_project')"
        )

    return PluginRegistry(namespace)

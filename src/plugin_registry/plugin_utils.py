import inspect
from typing import Any


def instantiate_plugin(plugin: Any, *, category: str, key: str, args: tuple[Any, ...], kwargs: dict[str, Any]) -> Any:
    """Instantiate or call a plugin target consistently across categories.

    The plugin registry can return classes, callables, or pre-built instances.
    This helper keeps constructor/call semantics consistent in one place.
    """

    if inspect.isclass(plugin):
        return plugin(*args, **kwargs)

    if callable(plugin):
        return plugin(*args, **kwargs)

    if args or kwargs:
        raise TypeError(
            f"Plugin '{category}/{key}' is not callable and cannot accept constructor args."
        )

    return plugin


def create_plugin(
    category: str,
    key: str,
    *args: Any,
    plugin_registry: Any,
    **kwargs: Any,
) -> Any:
    """Look up and instantiate a plugin by category and key."""

    plugin = plugin_registry.get(category, key)
    return instantiate_plugin(
        plugin,
        category=category,
        key=key,
        args=args,
        kwargs=kwargs,
    )
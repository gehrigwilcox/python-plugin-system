from plugin_registry.plugin_utils import create_plugin


class _DummyRegistry:
    def __init__(self, plugin):
        self._plugin = plugin

    def get(self, category, key):
        assert category == "data_sources"
        assert key == "lake"
        return self._plugin


def test_create_plugin_instantiates_class_plugin() -> None:
    class _Lake:
        def __init__(self, uri):
            self.uri = uri

    instance = create_plugin(
        "data_sources",
        "lake",
        "file:///tmp/lake",
        plugin_registry=_DummyRegistry(_Lake),
    )
    assert isinstance(instance, _Lake)
    assert instance.uri == "file:///tmp/lake"


def test_create_plugin_calls_function_plugin() -> None:
    def _factory(uri):
        return {"uri": uri}

    instance = create_plugin(
        "data_sources",
        "lake",
        "file:///tmp/lake",
        plugin_registry=_DummyRegistry(_factory),
    )
    assert instance == {"uri": "file:///tmp/lake"}


def test_create_plugin_rejects_args_for_non_callable_plugin() -> None:
    try:
        create_plugin(
            "data_sources",
            "lake",
            "file:///tmp/lake",
            plugin_registry=_DummyRegistry(object()),
        )
    except TypeError as exc:
        assert "not callable" in str(exc)
    else:
        raise AssertionError("Expected TypeError for non-callable plugin")
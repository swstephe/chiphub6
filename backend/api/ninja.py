from ninja import Router as NinjaRouter


class Router(NinjaRouter):
    """Ninja Router that serializes response schemas with field aliases (camelCase).

    ``Contract`` already accepts camelCase input via ``alias_generator`` /
    ``populate_by_name``. Ninja still defaults response dumping to
    ``by_alias=False``, so we flip that default here.
    """

    def add_api_operation(self, *args, **kwargs):
        # Ninja passes by_alias=None explicitly; treat that as "use aliases".
        if kwargs.get("by_alias") is None:
            kwargs["by_alias"] = True
        return super().add_api_operation(*args, **kwargs)

from dataclasses import asdict, fields, is_dataclass
from importlib import import_module
from typing import Any, TypeVar

T = TypeVar("T")


class ObjectMapperFacade:
    def __init__(self) -> None:
        self._module = self._load_object_mapper_module()

    @staticmethod
    def _load_object_mapper_module() -> Any | None:
        for module_name in ("object_mapper", "objectmapper"):
            try:
                return import_module(module_name)
            except ModuleNotFoundError:
                continue
        return None

    def map(self, source: Any, target_type: type[T]) -> T:
        external = self._map_with_external_library(source, target_type)
        if external is not None:
            return external

        source_data = self._to_dict(source)
        if is_dataclass(target_type):
            target_fields = {field.name for field in fields(target_type)}
            payload = {
                key: value for key, value in source_data.items() if key in target_fields
            }
            return target_type(**payload)

        return target_type(**source_data)

    def _map_with_external_library(self, source: Any, target_type: type[T]) -> T | None:
        if self._module is None:
            return None

        if callable(getattr(self._module, "map", None)):
            try:
                mapped = self._module.map(source, target_type)
                if isinstance(mapped, target_type):
                    return mapped
            except Exception:
                return None

        mapper_class = getattr(self._module, "ObjectMapper", None)
        if mapper_class is None:
            return None

        try:
            mapper = mapper_class()
        except Exception:
            return None

        for method_name in ("map", "to_object"):
            method = getattr(mapper, method_name, None)
            if callable(method):
                try:
                    mapped = method(source, target_type)
                    if isinstance(mapped, target_type):
                        return mapped
                except Exception:
                    continue
        return None

    @staticmethod
    def _to_dict(source: Any) -> dict[str, Any]:
        if isinstance(source, dict):
            return source
        if is_dataclass(source) and not isinstance(source, type):
            return asdict(source)
        if hasattr(source, "model_dump"):
            dumped = source.model_dump()
            if isinstance(dumped, dict):
                return {str(key): value for key, value in dumped.items()}
            raise TypeError(
                "Cannot map source type with model_dump() that does not return a dict"
            )
        if hasattr(source, "__dict__"):
            attributes = source.__dict__
            if isinstance(attributes, dict):
                return {str(key): value for key, value in attributes.items()}
            raise TypeError(
                "Cannot map source type with __dict__ that is not dict-like"
            )
        raise TypeError(f"Cannot map source type: {type(source)!r}")

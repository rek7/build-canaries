"""Generator registry and discovery."""
from typing import Optional

from .generator import BaseGenerator


class GeneratorRegistry:
    """Registry of all available generators."""

    _generators: dict[str, type[BaseGenerator]] = {}
    _by_category: dict[str, list[type[BaseGenerator]]] = {}
    _by_tag: dict[str, list[type[BaseGenerator]]] = {}

    @classmethod
    def register(cls, generator_class: type[BaseGenerator]) -> type[BaseGenerator]:
        """
        Register a generator class.

        Use as decorator:
            @GeneratorRegistry.register
            class MyGenerator(BaseGenerator):
                ...
        """
        gen_id = f"{generator_class.category}-{generator_class.name}"
        cls._generators[gen_id] = generator_class

        # Index by category
        if generator_class.category not in cls._by_category:
            cls._by_category[generator_class.category] = []
        cls._by_category[generator_class.category].append(generator_class)

        # Index by tags
        for tag in generator_class.tags:
            if tag not in cls._by_tag:
                cls._by_tag[tag] = []
            cls._by_tag[tag].append(generator_class)

        return generator_class

    @classmethod
    def get(cls, gen_id: str) -> Optional[type[BaseGenerator]]:
        """Get generator by ID."""
        return cls._generators.get(gen_id)

    @classmethod
    def get_all(cls) -> list[type[BaseGenerator]]:
        """Get all registered generators."""
        return list(cls._generators.values())

    @classmethod
    def get_by_category(cls, category: str) -> list[type[BaseGenerator]]:
        """Get generators by category."""
        return cls._by_category.get(category, [])

    @classmethod
    def get_by_tag(cls, tag: str) -> list[type[BaseGenerator]]:
        """Get generators by tag."""
        return cls._by_tag.get(tag, [])

    @classmethod
    def get_categories(cls) -> list[str]:
        """Get all categories."""
        return list(cls._by_category.keys())

    @classmethod
    def get_tags(cls) -> list[str]:
        """Get all tags."""
        return list(cls._by_tag.keys())


# Convenience decorator
register = GeneratorRegistry.register

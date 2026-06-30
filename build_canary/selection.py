"""Generator output selection and conflict resolution.

This module contains the logic used by the CLI to decide which files to keep
when multiple generators would write the same path.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .beacon import BeaconConfig
from .generator import BaseGenerator, GeneratedFile


@dataclass(frozen=True)
class SelectedFile:
    """A generated file annotated with its source generator."""

    generator_id: str
    generator_tags: tuple[str, ...]
    file: GeneratedFile

    @property
    def is_combined(self) -> bool:
        return "combined" in self.generator_tags


@dataclass(frozen=True)
class SelectionSummary:
    """Summary of what was kept vs skipped."""

    combined_paths: frozenset[str]
    skipped_files_due_to_combined: int
    skipped_generators_due_to_combined: int
    conflicts: dict[str, tuple[str, ...]]


def select_files_with_combined_precedence(
    generator_classes: Sequence[type[BaseGenerator]],
    beacon: BeaconConfig,
) -> tuple[list[SelectedFile], SelectionSummary]:
    """
    Generate files from generator classes while preferring combined payloads.

    Rules:
    - If any generator tagged "combined" outputs a path, non-combined generators
      are prevented from outputting that same path.
    - Non-conflicting files from non-combined generators are still included.
    """
    selected: list[SelectedFile] = []
    sources_by_path: dict[str, list[str]] = {}

    # Pre-generate combined payload files to know which paths are claimed.
    combined_paths: set[str] = set()
    combined_files_by_class: dict[type[BaseGenerator], tuple[str, tuple[str, ...], list[GeneratedFile]]] = {}
    for gen_class in generator_classes:
        if "combined" not in gen_class.tags:
            continue
        gen = gen_class(beacon=beacon)
        files = gen.generate()
        tags = tuple(gen.tags)
        combined_files_by_class[gen_class] = (gen.id, tags, files)
        combined_paths.update(f.path for f in files)

    skipped_files = 0
    skipped_generators = 0

    for gen_class in generator_classes:
        if gen_class in combined_files_by_class:
            gen_id, tags, files = combined_files_by_class[gen_class]
            if files:
                for f in files:
                    selected.append(SelectedFile(gen_id, tags, f))
                    sources_by_path.setdefault(f.path, []).append(gen_id)
            continue

        gen = gen_class(beacon=beacon)
        gen_id = gen.id
        tags = tuple(gen.tags)
        files = gen.generate()

        # If combined payloads exist, suppress any overlapping paths.
        if combined_paths:
            kept: list[GeneratedFile] = []
            for f in files:
                if f.path in combined_paths:
                    skipped_files += 1
                else:
                    kept.append(f)
            files = kept

        if not files:
            # This generator produced only files that were claimed by combined payloads.
            skipped_generators += 1
            continue

        for f in files:
            selected.append(SelectedFile(gen_id, tags, f))
            sources_by_path.setdefault(f.path, []).append(gen_id)

    # Ensure a single file per path (no overwrites). If any conflicts remain after
    # combined suppression, prefer the last generator encountered (deterministic
    # given generator ordering).
    by_path: dict[str, SelectedFile] = {}
    for item in selected:
        by_path[item.file.path] = item

    conflicts = {
        path: tuple(sources)
        for path, sources in sources_by_path.items()
        if len(sources) > 1
    }

    summary = SelectionSummary(
        combined_paths=frozenset(combined_paths),
        skipped_files_due_to_combined=skipped_files,
        skipped_generators_due_to_combined=skipped_generators,
        conflicts=conflicts,
    )
    return list(by_path.values()), summary

"""Comprehensive tests for all payload generators."""
import json
import re

import pytest
import yaml

from build_canary import BeaconConfig, GeneratorRegistry, load_generators
from build_canary.generator import BaseGenerator, GeneratedFile, MultiFileGenerator, SymlinkGenerator
from build_canary.selection import select_files_with_combined_precedence


# Load all generators before tests run
load_generators()


# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def beacon():
    """Create a test beacon config."""
    return BeaconConfig(
        base_domain="test.oast.fun",
        run_id="testrun1",
    )


@pytest.fixture
def all_generators():
    """Get all registered generator classes."""
    return GeneratorRegistry.get_all()


# =============================================================================
# Generator Contract Tests
# =============================================================================


class TestGeneratorContract:
    """Test that all generators fulfill the base contract."""

    def test_generators_are_registered(self, all_generators):
        """Verify generators are registered."""
        assert len(all_generators) > 0, "No generators registered"

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_generator_has_required_attributes(self, gen_class):
        """Each generator must have required class attributes."""
        assert gen_class.category, f"{gen_class.__name__} missing category"
        assert gen_class.name, f"{gen_class.__name__} missing name"
        assert gen_class.description, f"{gen_class.__name__} missing description"
        assert isinstance(gen_class.tags, list), f"{gen_class.__name__} tags must be a list"
        assert len(gen_class.tags) > 0, f"{gen_class.__name__} must have at least one tag"

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_generator_instantiates(self, gen_class, beacon):
        """Each generator must instantiate without errors."""
        gen = gen_class(beacon)
        assert gen is not None
        assert gen.beacon == beacon

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_generator_id_format(self, gen_class, beacon):
        """Generator ID must be category-name format."""
        gen = gen_class(beacon)
        expected_id = f"{gen_class.category}-{gen_class.name}"
        assert gen.id == expected_id

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_generator_trigger_command(self, gen_class, beacon):
        """Each generator must return a non-empty trigger command."""
        gen = gen_class(beacon)
        trigger = gen.trigger_command()
        assert isinstance(trigger, str), f"{gen.id} trigger_command must return str"
        assert len(trigger) > 0, f"{gen.id} trigger_command must not be empty"

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_generator_generates_output(self, gen_class, beacon):
        """Each generator must produce output."""
        gen = gen_class(beacon)
        files = gen.generate()
        assert isinstance(files, list), f"{gen.id} generate() must return a list"
        assert len(files) > 0, f"{gen.id} must generate at least one file"

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_generator_output_is_generated_file(self, gen_class, beacon):
        """All output must be GeneratedFile instances."""
        gen = gen_class(beacon)
        files = gen.generate()
        for f in files:
            assert isinstance(f, GeneratedFile), f"{gen.id} must generate GeneratedFile instances"

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_generator_output_has_path(self, gen_class, beacon):
        """All generated files must have a path."""
        gen = gen_class(beacon)
        files = gen.generate()
        for f in files:
            assert f.path, f"{gen.id} generated file must have a path"
            assert isinstance(f.path, str), f"{gen.id} file path must be a string"

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_generator_to_dict(self, gen_class, beacon):
        """to_dict() must return valid metadata."""
        gen = gen_class(beacon)
        d = gen.to_dict()
        assert "id" in d
        assert "category" in d
        assert "name" in d
        assert "description" in d
        assert "tags" in d
        assert "trigger_command" in d
        assert "beacon_url" in d


# =============================================================================
# Symlink Generator Tests
# =============================================================================


class TestSymlinkGenerators:
    """Tests specific to symlink generators."""

    @pytest.fixture
    def symlink_generators(self):
        """Get all symlink generator classes."""
        return [g for g in GeneratorRegistry.get_all() if issubclass(g, SymlinkGenerator)]

    def test_symlink_generators_exist(self, symlink_generators):
        """Verify symlink generators are registered."""
        assert len(symlink_generators) > 0, "No symlink generators found"

    @pytest.mark.parametrize(
        "gen_class",
        [g for g in GeneratorRegistry.get_all() if issubclass(g, SymlinkGenerator)],
        ids=lambda g: f"{g.category}-{g.name}",
    )
    def test_symlink_has_target(self, gen_class, beacon):
        """Symlink generators must have a symlink_target."""
        gen = gen_class(beacon)
        files = gen.generate()
        for f in files:
            if f.is_symlink:
                assert f.symlink_target, f"{gen.id} symlink must have a target"

    @pytest.mark.parametrize(
        "gen_class",
        [g for g in GeneratorRegistry.get_all() if issubclass(g, SymlinkGenerator)],
        ids=lambda g: f"{g.category}-{g.name}",
    )
    def test_symlink_target_is_absolute(self, gen_class, beacon):
        """Symlink targets should be absolute paths."""
        gen = gen_class(beacon)
        files = gen.generate()
        for f in files:
            if f.is_symlink:
                assert f.symlink_target.startswith("/"), f"{gen.id} symlink target should be absolute path"


# =============================================================================
# Multi-File Generator Tests
# =============================================================================


class TestMultiFileGenerators:
    """Tests specific to multi-file generators."""

    @pytest.fixture
    def multifile_generators(self):
        """Get all multi-file generator classes."""
        return [g for g in GeneratorRegistry.get_all() if issubclass(g, MultiFileGenerator)]

    @pytest.mark.parametrize(
        "gen_class",
        [g for g in GeneratorRegistry.get_all() if issubclass(g, MultiFileGenerator)],
        ids=lambda g: f"{g.category}-{g.name}",
    )
    def test_multifile_generates_multiple(self, gen_class, beacon):
        """Multi-file generators typically produce multiple files."""
        gen = gen_class(beacon)
        files = gen.generate()
        # Note: some may produce 1 file, which is still valid
        assert len(files) >= 1, f"{gen.id} should generate at least one file"


# =============================================================================
# Beacon URL Tests
# =============================================================================


class TestBeaconUrls:
    """Test that beacon URLs are properly generated and included."""

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_beacon_url_format(self, gen_class, beacon):
        """Beacon URLs must have correct format."""
        gen = gen_class(beacon)
        url = gen.beacon_url
        assert url.startswith("http://"), f"{gen.id} beacon URL should start with http://"
        assert "test.oast.fun" in url, f"{gen.id} beacon URL should contain base domain"
        assert "testrun1" in url, f"{gen.id} beacon URL should contain run ID"

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_beacon_dns_format(self, gen_class, beacon):
        """Beacon DNS must not have scheme prefix."""
        gen = gen_class(beacon)
        dns = gen.beacon_dns
        assert not dns.startswith("http"), f"{gen.id} beacon DNS should not have scheme"
        assert "test.oast.fun" in dns, f"{gen.id} beacon DNS should contain base domain"

    # Generators that don't embed beacon URLs directly (they trigger via other mechanisms)
    INDIRECT_BEACON_GENERATORS = {
        "pytest-ini",      # Config file, beacon is in conftest.py
        "asdf-tool-versions",  # Version file, triggers plugin installs
        "asdf-asdfrc",     # Config file for asdf behavior
    }

    @pytest.mark.parametrize(
        "gen_class",
        [
            g
            for g in GeneratorRegistry.get_all()
            if not issubclass(g, SymlinkGenerator)
            and f"{g.category}-{g.name}" not in {
                "pytest-ini", "asdf-tool-versions", "asdf-asdfrc"
            }
        ],
        ids=lambda g: f"{g.category}-{g.name}",
    )
    def test_beacon_in_content(self, gen_class, beacon):
        """Non-symlink generators should include beacon in content."""
        gen = gen_class(beacon)
        files = gen.generate()
        combined_content = "".join(f.content for f in files if not f.is_symlink)
        # Check for beacon domain or run ID in content
        assert (
            "test.oast.fun" in combined_content or "testrun1" in combined_content
        ), f"{gen.id} should include beacon reference in generated content"

    @pytest.mark.parametrize(
        "gen_id",
        ["pytest-ini", "asdf-tool-versions", "asdf-asdfrc"],
    )
    def test_indirect_beacon_generators_documented(self, gen_id, beacon):
        """Generators without direct beacons should have clear trigger documentation."""
        gen_class = GeneratorRegistry.get(gen_id)
        assert gen_class is not None, f"{gen_id} should be registered"
        gen = gen_class(beacon)
        trigger = gen.trigger_command()
        assert len(trigger) > 0, f"{gen_id} must document how it triggers"


# =============================================================================
# File Format Validation Tests
# =============================================================================


class TestFileFormatValidation:
    """Validate that generated files have correct syntax."""

    def _get_generators_by_extension(self, ext):
        """Get generators that output files with given extension."""
        generators = []
        beacon = BeaconConfig(base_domain="test.oast.fun", run_id="test1234")
        for gen_class in GeneratorRegistry.get_all():
            gen = gen_class(beacon)
            files = gen.generate()
            for f in files:
                if f.path.endswith(ext) and not f.is_symlink:
                    generators.append((gen_class, f.path))
        return generators

    @pytest.mark.parametrize(
        "gen_class",
        [g for g in GeneratorRegistry.get_all() if g.output_file.endswith(".json")],
        ids=lambda g: f"{g.category}-{g.name}",
    )
    def test_json_files_are_valid(self, gen_class, beacon):
        """JSON files must parse without errors."""
        gen = gen_class(beacon)
        files = gen.generate()
        for f in files:
            if f.path.endswith(".json") and not f.is_symlink and f.content.strip():
                try:
                    json.loads(f.content)
                except json.JSONDecodeError as e:
                    pytest.fail(f"{gen.id} generated invalid JSON in {f.path}: {e}")

    @pytest.mark.parametrize(
        "gen_class",
        [
            g
            for g in GeneratorRegistry.get_all()
            if g.output_file.endswith((".yml", ".yaml"))
            and "github" not in g.category  # GitHub actions use special syntax
        ],
        ids=lambda g: f"{g.category}-{g.name}",
    )
    def test_yaml_files_are_valid(self, gen_class, beacon):
        """YAML files must parse without errors."""
        gen = gen_class(beacon)
        files = gen.generate()
        for f in files:
            if f.path.endswith((".yml", ".yaml")) and not f.is_symlink and f.content.strip():
                try:
                    yaml.safe_load(f.content)
                except yaml.YAMLError as e:
                    pytest.fail(f"{gen.id} generated invalid YAML in {f.path}: {e}")


# =============================================================================
# Semantic Validation Tests
# =============================================================================


class TestSemanticValidation:
    """Validate that generated payloads are structurally sane."""

    @pytest.mark.parametrize("gen_class", GeneratorRegistry.get_all(), ids=lambda g: f"{g.category}-{g.name}")
    def test_no_beacon_domain_git_suffix(self, gen_class, beacon):
        """Beacon domains should not accidentally end up as '<domain>.git'."""
        gen = gen_class(beacon)
        files = gen.generate()
        bad = f"{beacon.base_domain}.git"
        for f in files:
            if f.is_symlink or not f.content:
                continue
            assert bad not in f.content, f"{gen.id} contains suspicious host '{bad}' in {f.path}"


# =============================================================================
# Registry Tests
# =============================================================================


class TestRegistry:
    """Test the generator registry."""

    def test_get_all_returns_list(self):
        """get_all() should return a list."""
        generators = GeneratorRegistry.get_all()
        assert isinstance(generators, list)

    def test_get_by_id(self, beacon):
        """Can retrieve generator by ID."""
        gen_class = GeneratorRegistry.get("npm-preinstall")
        if gen_class:
            assert gen_class.category == "npm"
            assert gen_class.name == "preinstall"

    def test_get_nonexistent_returns_none(self):
        """Getting nonexistent ID returns None."""
        gen_class = GeneratorRegistry.get("nonexistent-generator")
        assert gen_class is None

    def test_get_categories(self):
        """Categories should be available."""
        categories = GeneratorRegistry.get_categories()
        assert isinstance(categories, list)
        assert len(categories) > 0
        assert "npm" in categories

    def test_get_tags(self):
        """Tags should be available."""
        tags = GeneratorRegistry.get_tags()
        assert isinstance(tags, list)
        assert len(tags) > 0
        assert "rce" in tags

    def test_get_by_category(self):
        """Can filter generators by category."""
        npm_generators = GeneratorRegistry.get_by_category("npm")
        assert len(npm_generators) > 0
        for gen in npm_generators:
            assert gen.category == "npm"

    def test_get_by_tag(self):
        """Can filter generators by tag."""
        rce_generators = GeneratorRegistry.get_by_tag("rce")
        assert len(rce_generators) > 0
        for gen in rce_generators:
            assert "rce" in gen.tags

    def test_unique_ids(self, all_generators):
        """All generator IDs should be unique."""
        ids = [f"{g.category}-{g.name}" for g in all_generators]
        assert len(ids) == len(set(ids)), "Duplicate generator IDs found"


# =============================================================================
# Conflict Detection Tests
# =============================================================================


class TestConflictDetection:
    """Test for file path conflicts between generators."""

    def test_detect_output_conflicts(self, all_generators, beacon):
        """Identify generators that output to the same path."""
        path_to_generators = {}
        for gen_class in all_generators:
            gen = gen_class(beacon)
            files = gen.generate()
            for f in files:
                if f.path not in path_to_generators:
                    path_to_generators[f.path] = []
                path_to_generators[f.path].append(gen.id)

        # Report conflicts (not a failure, just informational)
        conflicts = {path: gens for path, gens in path_to_generators.items() if len(gens) > 1}
        if conflicts:
            # This is expected - many generators write to same paths
            # Just verify we can detect them
            assert len(conflicts) > 0

    def test_no_same_category_conflicts_without_combined(self, all_generators, beacon):
        """Non-combined payloads in the same category should not conflict without a combined payload.

        If two non-combined payloads in the same category write to the same file,
        there should be a combined payload in that category that covers the same path.
        Otherwise, one payload will be silently dropped.

        Conflicts between different categories are allowed (e.g., npm and ai both
        writing to package.json) as users pick one ecosystem.
        """
        # Build map of path -> [(gen_id, category, is_combined)]
        path_to_generators = {}
        for gen_class in all_generators:
            gen = gen_class(beacon)
            is_combined = "combined" in gen_class.tags
            files = gen.generate()
            for f in files:
                if f.path not in path_to_generators:
                    path_to_generators[f.path] = []
                path_to_generators[f.path].append((gen.id, gen_class.category, is_combined))

        # Find paths where multiple non-combined payloads from the same category conflict
        # AND no combined payload from that category covers the path
        errors = []
        for path, generators in path_to_generators.items():
            # Group by category
            category_combined = {}  # category -> has_combined
            category_payloads = {}  # category -> [non_combined_payloads]

            for gen_id, category, is_combined in generators:
                if is_combined:
                    category_combined[category] = True
                else:
                    if category not in category_payloads:
                        category_payloads[category] = []
                    category_payloads[category].append(gen_id)

            # Check for same-category conflicts without a combined payload
            for category, payloads in category_payloads.items():
                if len(payloads) > 1 and not category_combined.get(category, False):
                    errors.append(f"  {path} ({category}): {', '.join(payloads)}")

        assert not errors, (
            f"Found same-category conflicts without a combined payload:\n" + "\n".join(errors) +
            "\n\nFix by creating a combined payload that covers this path."
        )

    def test_combined_payloads_have_combined_tag(self, all_generators, beacon):
        """Combined payloads should have 'combined' tag."""
        for gen_class in all_generators:
            if "combined" in gen_class.name.lower():
                assert "combined" in gen_class.tags, f"{gen_class.category}-{gen_class.name} should have 'combined' tag"


# =============================================================================
# Combined Selection Tests
# =============================================================================


class TestCombinedSelection:
    """Tests for combined payload precedence behavior."""

    def test_combined_precedence_preserves_unique_files(self, all_generators, beacon):
        """Combined payloads should only suppress conflicting paths, not whole generators."""
        selected, summary = select_files_with_combined_precedence(all_generators, beacon)
        kept_paths = {s.file.path for s in selected}
        combined_paths = set(summary.combined_paths)

        # Identify generators that would have been excluded entirely by the old logic,
        # and ensure their non-conflicting files are still present.
        for gen_class in all_generators:
            if "combined" in gen_class.tags:
                continue
            gen = gen_class(beacon)
            paths = [f.path for f in gen.generate()]
            if not any(p in combined_paths for p in paths):
                continue
            unique_paths = [p for p in paths if p not in combined_paths]
            for p in unique_paths:
                assert p in kept_paths, f"{gen.id} unique file {p} was dropped by combined precedence"

        # Sanity: selection should yield a single file per path.
        assert len(kept_paths) == len(selected), "Combined selection should not have duplicate output paths"

    def test_combined_precedence_preserves_beacon_coverage(self, all_generators, beacon):
        """Combined selection should not drop beacon hostnames present in individual payloads."""
        selected, _summary = select_files_with_combined_precedence(all_generators, beacon)

        # Extract beacon hostnames of the form "<prefix>-<run_id>.<base_domain>" from content.
        host_re = re.compile(
            r"[a-z0-9][a-z0-9-]*-" + re.escape(beacon.run_id) + r"\." + re.escape(beacon.base_domain)
        )

        selected_text = "".join(s.file.content for s in selected if not s.file.is_symlink)
        selected_hosts = set(host_re.findall(selected_text))

        all_hosts: set[str] = set()
        for gen_class in all_generators:
            gen = gen_class(beacon)
            text = "".join(f.content for f in gen.generate() if not f.is_symlink)
            all_hosts.update(host_re.findall(text))

        missing = all_hosts - selected_hosts
        assert not missing, f"Missing beacon hosts in combined selection: {sorted(missing)[:10]}"


# =============================================================================
# Template Rendering Tests
# =============================================================================


class TestTemplateRendering:
    """Test that all templates render correctly."""

    @pytest.mark.parametrize(
        "gen_class",
        [g for g in GeneratorRegistry.get_all() if g.template],
        ids=lambda g: f"{g.category}-{g.name}",
    )
    def test_template_renders_without_error(self, gen_class, beacon):
        """Templates must render without Jinja2 errors."""
        gen = gen_class(beacon)
        # This will raise if template has errors
        files = gen.generate()
        assert len(files) > 0


# =============================================================================
# Edge Case Tests
# =============================================================================


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_beacon_with_special_characters(self):
        """Beacon with special domain should work."""
        beacon = BeaconConfig(base_domain="sub.domain.test.fun", run_id="abc12345")
        for gen_class in GeneratorRegistry.get_all()[:5]:  # Test first 5 for speed
            gen = gen_class(beacon)
            files = gen.generate()
            assert len(files) > 0

    def test_beacon_with_custom_command(self):
        """Custom command template should work."""
        beacon = BeaconConfig(
            base_domain="test.fun",
            run_id="test1234",
            command="wget -q {url}",
        )
        for gen_class in GeneratorRegistry.get_all()[:5]:
            gen = gen_class(beacon)
            cmd = gen.beacon_command
            assert "wget" in cmd or "test.fun" in cmd

    def test_beacon_with_different_schemes(self):
        """Different URL schemes should work."""
        for scheme in ["http", "https", "gopher"]:
            beacon = BeaconConfig(base_domain="test.fun", run_id="test1234", scheme=scheme)
            gen_class = GeneratorRegistry.get_all()[0]
            gen = gen_class(beacon)
            assert gen.beacon_url.startswith(f"{scheme}://")


# =============================================================================
# Generator Count Sanity Tests
# =============================================================================


class TestGeneratorCounts:
    """Sanity checks on generator counts."""

    def test_minimum_generator_count(self, all_generators):
        """Should have a reasonable number of generators."""
        assert len(all_generators) >= 50, "Expected at least 50 generators"

    def test_minimum_categories(self):
        """Should have multiple categories."""
        categories = GeneratorRegistry.get_categories()
        assert len(categories) >= 10, "Expected at least 10 categories"

    def test_minimum_tags(self):
        """Should have multiple tags."""
        tags = GeneratorRegistry.get_tags()
        assert len(tags) >= 5, "Expected at least 5 tags"

    def test_rce_payloads_exist(self):
        """Should have RCE payloads."""
        rce_generators = GeneratorRegistry.get_by_tag("rce")
        assert len(rce_generators) >= 10, "Expected at least 10 RCE payloads"

    def test_ssrf_payloads_exist(self):
        """Should have SSRF payloads."""
        ssrf_generators = GeneratorRegistry.get_by_tag("ssrf")
        assert len(ssrf_generators) >= 1, "Expected at least 1 SSRF payload"

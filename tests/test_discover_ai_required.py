"""Tests for AI-backed discovery behavior."""

import asyncio
import sys
import types

import pytest

import build_canary.discover as discover_module
from build_canary.discover import (
    DeduplicatedTools,
    DiscoveredTools,
    ToolCoverage,
    _crawl_parallel,
    _deduplicate_tools,
    _extract_tools_single_async,
    _filter_target_candidates,
    _is_target_candidate,
    _append_to_full_noconflicts_preset,
    _ensure_generator_import,
    _payload_ids_from_generator_file,
    _sources_for_tool,
    _strong_model_kwargs,
    describe_missing_payload_impact,
    describe_missing_payload_poc,
    extract_tools_parallel,
    find_missing_payloads,
)


class FakeCrawlResult:
    def __init__(self, markdown: str, links: list[str] | None = None):
        self.success = True
        self.markdown = markdown
        self.links = {
            "internal": [{"href": link} for link in links or []],
        }
        self.error_message = ""


class FakeCrawler:
    def __init__(self, pages: dict[str, FakeCrawlResult]):
        self.pages = pages

    async def arun(self, url, config):
        return self.pages[url]


class FakeStructuredExtractionLLM:
    async def ainvoke(self, prompt):
        assert "In the reasoning field" in prompt
        return DiscoveredTools(
            extracted=["npm"],
            predicted=["Docker", "gitignore"],
            reasoning=[
                "package.json identifies npm package processing.",
                "Dockerfile identifies Docker build-context processing.",
            ],
        )


class FakeExtractionLLM:
    def with_structured_output(self, schema):
        assert schema is DiscoveredTools
        return FakeStructuredExtractionLLM()


class SlowStructuredExtractionLLM:
    async def ainvoke(self, prompt):
        await asyncio.sleep(1)
        return DiscoveredTools(extracted=["npm"], predicted=[], reasoning=[])


class SlowExtractionLLM:
    def with_structured_output(self, schema):
        assert schema is DiscoveredTools
        return SlowStructuredExtractionLLM()


class FakeStructuredDedupLLM:
    def invoke(self, prompt):
        assert "In the reasoning field" in prompt
        return DeduplicatedTools(
            tools=["npm", "Docker"],
            reasoning=[
                "npm / package.json normalized to npm.",
                "Docker build context processing normalized to Docker.",
            ],
        )


class FakeDedupLLM:
    def with_structured_output(self, schema):
        assert schema is DeduplicatedTools
        return FakeStructuredDedupLLM()


class FakeStructuredCoverageLLM:
    def invoke(self, prompt):
        assert "In the reasoning field" in prompt
        assert "tools and import surfaces" in prompt
        return ToolCoverage(
            covered=["npm"],
            missing=["CycloneDX SBOM import"],
            reasoning=[
                "npm matched package-npm payload.",
                "CycloneDX SBOM import has no dedicated payload.",
            ],
        )


class FakeChatOpenAI:
    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def with_structured_output(self, schema):
        assert schema is ToolCoverage
        return FakeStructuredCoverageLLM()


class FakeGenerator:
    category = "package"
    name = "npm"
    description = "npm lifecycle payload"
    tags = ["rce"]
    output_file = "package.json"

    def __init__(self, beacon):
        pass

    def trigger_command(self):
        return "npm install"


def test_crawl_parallel_fetches_every_url_past_concurrency_limit():
    start_url = "http://example.test/docs"
    child_urls = [f"http://example.test/docs/page-{index}" for index in range(25)]
    pages = {
        start_url: FakeCrawlResult("docs home", child_urls),
        **{
            child_url: FakeCrawlResult(f"body for {child_url}")
            for child_url in child_urls
        },
    }

    documents = asyncio.run(
        _crawl_parallel(
            FakeCrawler(pages),
            run_config=None,
            start_url=start_url,
            base_domain="example.test",
            max_depth=1,
            max_concurrent=5,
        )
    )

    crawled_urls = [url for url, _markdown in documents]
    assert crawled_urls == [start_url, *child_urls]


def test_extract_tools_parallel_requires_openai_credentials(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_ADMIN_KEY", raising=False)

    documents = [
        (
            "http://example.test/docs",
            """
            Repository details include package.json, pyproject.toml, Gemfile,
            go.mod, Dockerfile, Terraform modules, Chart.yaml, .github/workflows,
            .semgrep.yaml, sonar-project.properties, .rubocop.yml, trivy.yaml,
            OpenTofu projects, CloudFormation templates, Ansible playbooks,
            Packer templates, Conftest policy checks, and CycloneDX SBOMs.
            """,
        )
    ]

    with pytest.raises(RuntimeError, match="OpenAI credentials are required"):
        extract_tools_parallel(documents)


def test_extract_tools_parallel_source_mode_requires_openai_credentials(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_ADMIN_KEY", raising=False)

    documents = [
        ("http://example.test/docs/code", "Code analysis uses Semgrep and CodeQL."),
        ("http://example.test/docs/deps", "Dependency inventory reads package.json."),
    ]

    with pytest.raises(RuntimeError, match="OpenAI credentials are required"):
        extract_tools_parallel(documents, include_sources=True)


def test_source_lookup_handles_normalized_tool_names():
    source_map = {
        "npm (package.json)": {"http://example.test/docs/node"},
        "Gradle (build.gradle)": {"http://example.test/docs/java"},
        "Jenkinsfile -> Jenkins": {"http://example.test/docs/ci"},
        "Git repository importer/clone": {"http://example.test/docs/quickstart"},
        "GitHub Actions": {"http://example.test/docs/actions"},
        "SBOM formats (CycloneDX/SPDX - SBOM import/processing)": {
            "http://example.test/docs/sbom"
        },
    }

    assert _sources_for_tool("npm", source_map) == ["http://example.test/docs/node"]
    assert _sources_for_tool("Gradle", source_map) == ["http://example.test/docs/java"]
    assert _sources_for_tool("Jenkins", source_map) == ["http://example.test/docs/ci"]
    assert _sources_for_tool("Git", source_map) == ["http://example.test/docs/quickstart"]
    assert _sources_for_tool("CycloneDX SBOM import", source_map) == [
        "http://example.test/docs/sbom"
    ]


def test_non_target_repository_metadata_is_filtered():
    assert not _is_target_candidate("gitignore")
    assert not _is_target_candidate(".gitignore")
    assert not _is_target_candidate("Git (inferred from .gitignore)")
    assert not _is_target_candidate("README")
    assert not _is_target_candidate("SBOM formats")
    assert not _is_target_candidate("SBOM import")
    assert _is_target_candidate("Git")
    assert _is_target_candidate("Git LFS")
    assert _is_target_candidate("CycloneDX SBOM import")

    assert _filter_target_candidates(
        [
            "gitignore",
            "Git (inferred from .gitignore)",
            "Git",
            "Git LFS",
            "CycloneDX SBOM import",
            "README",
            "Ansible Galaxy",
            "Ansible Galaxy role/collection fetch",
            "AWS CloudFormation",
            "hadolint",
            "Markdown renderer",
            "OpenAPI/Swagger import",
            "SBOM formats",
            "SBOM import",
        ]
    ) == [
        "Git",
        "Git LFS",
        "CycloneDX SBOM import",
        "Ansible",
        "CloudFormation",
        "Hadolint",
    ]


def test_debug_extraction_prints_reasoning_and_filtered_candidates(capsys):
    counter = {"done": 0, "total": 1}

    url, extracted, predicted = asyncio.run(
        _extract_tools_single_async(
            "Repository processing reads package.json, Dockerfile, and .gitignore.",
            "http://example.test/docs",
            FakeExtractionLLM(),
            counter,
            debug=True,
        )
    )

    output = capsys.readouterr().out
    assert url == "http://example.test/docs"
    assert extracted == ["npm"]
    assert predicted == ["Docker"]
    assert "1 direct, 1 inferred" in output
    assert ("artifact/" + "format" + "-implied") not in output
    assert "reasoning:" in output
    assert "package.json identifies npm package processing." in output
    assert "Dockerfile identifies Docker build-context processing." in output
    assert "filtered: gitignore" in output


def test_extraction_timeout_skips_page(monkeypatch, capsys):
    monkeypatch.setattr(discover_module, "EXTRACTION_TIMEOUT_SECONDS", 0.01)
    counter = {"done": 0, "total": 1}

    url, extracted, predicted = asyncio.run(
        _extract_tools_single_async(
            "Slow page",
            "http://example.test/docs/slow",
            SlowExtractionLLM(),
            counter,
            debug=False,
        )
    )

    output = capsys.readouterr().out
    assert url == "http://example.test/docs/slow"
    assert extracted == []
    assert predicted == []
    assert "Timeout: http://example.test/docs/slow (skipping this page)" in output


def test_debug_deduplication_prints_reasoning(capsys):
    tools = ["npm / package.json", "Docker build context processing"]

    deduped = _deduplicate_tools(tools, FakeDedupLLM(), debug=True)

    output = capsys.readouterr().out
    assert deduped == ["npm", "Docker"]
    assert "Deduplication reasoning:" in output
    assert "npm / package.json normalized to npm." in output
    assert "Raw names not present after normalization" in output


def test_debug_coverage_prints_reasoning(monkeypatch, capsys):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setitem(
        sys.modules,
        "langchain_openai",
        types.SimpleNamespace(ChatOpenAI=FakeChatOpenAI),
    )
    monkeypatch.setattr(
        discover_module.GeneratorRegistry,
        "get_all",
        staticmethod(lambda: [FakeGenerator]),
    )

    covered, missing = find_missing_payloads(
        ["npm", "CycloneDX SBOM import"], strong_model="gpt-5.5", debug=True
    )

    output = capsys.readouterr().out
    assert covered == ["npm"]
    assert missing == ["CycloneDX SBOM import"]
    assert "Coverage reasoning:" in output
    assert "npm matched package-npm payload." in output
    assert "CycloneDX SBOM import has no dedicated payload." in output


def test_missing_payload_impact_describes_tool_category():
    assert describe_missing_payload_impact("CycloneDX SBOM import") == "SSRF / blind SSRF"
    assert describe_missing_payload_impact("TeamCity") == "RCE"
    assert describe_missing_payload_impact("Terragrunt") == "RCE / SSRF"
    assert describe_missing_payload_impact("Kubernetes") == "blind SSRF / registry callback"
    assert describe_missing_payload_impact("Docker/OCI image parsing") == "RCE / SSRF"
    assert describe_missing_payload_impact("Rollup") == "RCE"
    assert describe_missing_payload_impact("UnknownTool") == "unknown"


def test_missing_payload_poc_is_concrete_and_category_specific():
    tools = [
        "CycloneDX SBOM import",
        "SPDX SBOM import",
        "TeamCity",
        "Terragrunt",
        "Kubernetes",
        "Docker Compose",
        "Docker/OCI image parsing",
        "Rollup",
        "UnknownTool",
    ]

    for tool in tools:
        poc = describe_missing_payload_poc(tool)
        assert len(poc) >= 2
        assert poc[0].startswith("need: ")
        assert any(line.startswith("trigger: ") for line in poc)
        assert all(len(line) <= 170 for line in poc)

    cyclonedx_poc = describe_missing_payload_poc("CycloneDX SBOM import")
    assert "bom.json" in cyclonedx_poc[0]
    assert "externalReferences" in cyclonedx_poc[0]
    assert 'curl -sS -X POST "$DT/api/v1/bom"' in cyclonedx_poc[1]
    spdx_poc = describe_missing_payload_poc("SPDX SBOM import")
    assert "sbom.spdx.json" in spdx_poc[0]
    assert "externalDocumentRefs" in spdx_poc[0]
    assert 'curl -sS -X POST "$SBOM_API"' in spdx_poc[1]
    assert ".teamcity/settings.kts" in describe_missing_payload_poc("TeamCity")[0]
    assert "TeamCity build" in describe_missing_payload_poc("TeamCity")[1]
    assert "before_hook" in describe_missing_payload_poc("Terragrunt")[0]
    assert "main.tf" in describe_missing_payload_poc("Terragrunt")[0]
    assert "terragrunt plan" in describe_missing_payload_poc("Terragrunt")[1]
    assert "pod.yaml" in describe_missing_payload_poc("Kubernetes")[0]
    assert "kubectl apply" in describe_missing_payload_poc("Kubernetes")[1]
    assert "docker-compose.yml" in describe_missing_payload_poc("Docker Compose")[0]
    assert "docker compose up" in describe_missing_payload_poc("Docker Compose")[1]
    assert "Dockerfile" in describe_missing_payload_poc("Docker/OCI image parsing")[0]
    assert "Makefile" in describe_missing_payload_poc("Rollup")[0]
    assert "tool-specific file" in describe_missing_payload_poc("UnknownTool")[0]
    assert "docker build" in describe_missing_payload_poc("Docker/OCI image parsing")[1]
    assert "make" in describe_missing_payload_poc("Rollup")[1]


def test_generated_payload_id_is_added_to_full_noconflicts_preset(tmp_path):
    generator = tmp_path / "terragrunt.py"
    generator.write_text(
        """
from build_canary.registry import register
from build_canary.generator import BaseGenerator

@register
class TerragruntBeforeHook(BaseGenerator):
    category = "terragrunt"
    name = "before-hook"
""".strip()
    )
    assert _payload_ids_from_generator_file(generator) == ["terragrunt-before-hook"]

    preset = tmp_path / "presets" / "full-noconflicts.yaml"
    preset.parent.mkdir()
    preset.write_text("name: full-noconflicts\npayloads:\n  - terraform-external\n")

    assert _append_to_full_noconflicts_preset(tmp_path, "terragrunt-before-hook")
    assert "  - terragrunt-before-hook\n" in preset.read_text()
    assert not _append_to_full_noconflicts_preset(tmp_path, "terragrunt-before-hook")
    assert _append_to_full_noconflicts_preset(tmp_path, "cyclonedx-sbom-import")
    assert preset.read_text().count("  # Discovered payloads") == 1


def test_generated_module_import_is_registered_once(tmp_path):
    init_file = tmp_path / "build_canary" / "generators" / "__init__.py"
    init_file.parent.mkdir(parents=True)
    init_file.write_text("from . import terraform\n")

    assert _ensure_generator_import(tmp_path, "terragrunt")
    assert "from . import terragrunt\n" in init_file.read_text()
    assert not _ensure_generator_import(tmp_path, "terragrunt")
    assert _ensure_generator_import(tmp_path, "cyclonedx_sbom_import")
    assert init_file.read_text().count("# Discovered generators") == 1


def test_gpt_55_strong_model_kwargs_use_high_reasoning():
    assert _strong_model_kwargs("gpt-5.5") == {
        "model": "gpt-5.5",
        "reasoning_effort": "high",
    }
    assert _strong_model_kwargs("openai:gpt-5.5-2026-06-01") == {
        "model": "openai:gpt-5.5-2026-06-01",
        "reasoning_effort": "high",
    }
    assert _strong_model_kwargs("gpt-5-mini") == {"model": "gpt-5-mini"}


def test_find_missing_payloads_requires_openai_credentials(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_ADMIN_KEY", raising=False)

    with pytest.raises(RuntimeError, match="OpenAI credentials are required"):
        find_missing_payloads(["npm", "Terraform", "OpenTofu", "Definitely Missing Tool"])

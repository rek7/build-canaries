"""
Generator modules.

All generators are automatically registered when imported.
"""

# Package Managers
from . import npm
from . import yarn
from . import pip
from . import pipenv
from . import poetry
from . import composer
from . import rubygems
from . import cargo
from . import go
from . import maven
from . import gradle
from . import nuget
from . import pnpm
from . import bun
from . import deno
from . import conan
from . import conda

# Build Systems
from . import make
from . import cmake
from . import bazel
from . import rake
from . import dotnet
from . import ant
from . import meson
from . import scons

# Task Runners
from . import just
from . import taskfile
from . import dagger
from . import gulp

# CI/CD
from . import github_actions
from . import gitlab_ci
from . import jenkins
from . import circleci
from . import travis
from . import atlantis
from . import bitbucket
from . import azure_devops
from . import aws_codebuild
from . import google_cloudbuild
from . import drone
from . import tekton

# IaC
from . import terraform
from . import pulumi
from . import serverless
from . import ansible
from . import vagrant
from . import packer
from . import cloudformation

# Linters
from . import eslint
from . import rubocop
from . import checkov

# Security Scanners - SAST
from . import semgrep
from . import sonarqube
from . import codeql
from . import snyk
from . import bandit
from . import brakeman

# Security Scanners - Secret Scanners
from . import gitleaks
from . import trufflehog
from . import detect_secrets

# Security Scanners - SCA / Dependency
from . import dependabot
from . import renovate
from . import dependency_check

# Security Scanners - SBOM
from . import spdx_sbom

# Security Scanners - Container
from . import trivy
from . import grype
from . import hadolint

# Security Scanners - IaC
from . import tfsec
from . import kics
from . import terrascan

# Security Scanners - Kubernetes
from . import kubelinter
from . import polaris
from . import kubescape

# Security Scanners - Policy Engines
from . import conftest
from . import opa

# Security Scanners - DAST
from . import nuclei

# Security Scanners - Additional (auto-load configs only)
from . import bearer
from . import horusec
from . import safety
from . import anchore  # Contains syft and grype payloads
from . import npm_audit  # Contains yarn-audit (Berry)

# Testing Frameworks
from . import jest
from . import pytest
from . import vitest

# Git
from . import git_hooks
from . import git_config
from . import git_embedded_bare_repo
from . import git_lfs
from . import git_submodules

# Pre-commit
from . import precommit
from . import husky

# Environment
from . import env_files
from . import envrc

# Version Managers
from . import asdf
from . import mise

# Editors/IDEs
from . import vscode
from . import jetbrains

# Containers
from . import docker
from . import devcontainer

# Cloud Dev
from . import gitpod

# Exfiltration
from . import symlinks
from . import readme

# Honeytokens
from . import honeytokens

# AI/Prompt Injection
from . import prompt_injection
from . import cursor
from . import claude_code
from . import copilot
from . import aider
from . import codex

# Mobile Development
from . import cocoapods
from . import fastlane

# Documentation Generators
from . import sphinx
from . import mkdocs
from . import mintlify

# JS Bundlers
from . import webpack
from . import vite
from . import rollup
from . import esbuild
from . import parcel

# Frontend Frameworks
from . import nextjs
from . import nuxt
from . import gatsby
from . import astro
from . import sveltekit

# Monorepo Tools
from . import turborepo
from . import nx
from . import lerna

# Container Orchestration
from . import helm
from . import tilt
from . import skaffold
from . import kustomize_manifests

# Database Tools
from . import prisma
from . import knex

# Git Hooks Tools
from . import lefthook
from . import lint_staged
from . import commitlint

# Release Tools
from . import semantic_release
from . import prettier
from . import storybook

# LSP
from . import lsp

# JVM Languages
from . import scala
from . import groovy
from . import kotlin

# Other Languages
from . import typescript
from . import javascript
from . import elixir
from . import apex
from . import swift
from . import objectivec

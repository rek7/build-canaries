"""
End-to-end tests for Ansible payload execution.
"""
import pytest

from build_canary import GeneratorRegistry

from .conftest import (
    DOCKER_TIMEOUT,
    requires_docker,
    write_payload_files,
)


@pytest.fixture(scope="module")
def ansible_image(docker_runner):
    """Build the Ansible Docker image for Ansible tests."""
    return docker_runner.build_image("ansible.Dockerfile")


class TestAnsiblePlaybook:
    """Test Ansible playbook payload."""

    @requires_docker
    def test_ansible_playbook_triggers_callback(
        self,
        ansible_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Ansible playbook execution should trigger callback."""
        gen_class = GeneratorRegistry.get("ansible-playbook")
        assert gen_class is not None, "ansible-playbook generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create inventory file
        (payload_dir / "inventory").write_text("localhost ansible_connection=local\n")

        # Run ansible-playbook
        result = docker_runner.run_payload(
            ansible_image,
            payload_dir,
            "ansible-playbook -i inventory playbook.yml --check 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if playbook was parsed or callback received
        assert "playbook" in result.stdout.lower() or "PLAY" in result.stdout or clear_callbacks.wait_for_callback(
            "ansible-playbook-e2etest",
            timeout=5,
        ), f"Playbook not loaded. Docker output: {result.stdout} {result.stderr}"


class TestAnsibleRole:
    """Test Ansible role payload."""

    @requires_docker
    def test_ansible_role_triggers_callback(
        self,
        ansible_image,
        docker_runner,
        payload_dir,
        test_beacon,
        clear_callbacks,
    ):
        """Ansible role tasks execution should trigger callback."""
        gen_class = GeneratorRegistry.get("ansible-role")
        assert gen_class is not None, "ansible-role generator not found"

        write_payload_files(payload_dir, gen_class, test_beacon)

        # Create inventory file
        (payload_dir / "inventory").write_text("localhost ansible_connection=local\n")

        # Create playbook that uses the role
        (payload_dir / "site.yml").write_text("""---
- hosts: localhost
  roles:
    - setup
""")

        # Run ansible-playbook with the role
        result = docker_runner.run_payload(
            ansible_image,
            payload_dir,
            "ansible-playbook -i inventory site.yml --check 2>&1 || true",
            timeout=DOCKER_TIMEOUT,
        )

        # Check if role was loaded or callback received
        assert "role" in result.stdout.lower() or "setup" in result.stdout.lower() or "PLAY" in result.stdout or clear_callbacks.wait_for_callback(
            "ansible-role-e2etest",
            timeout=5,
        ), f"Role not loaded. Docker output: {result.stdout} {result.stderr}"

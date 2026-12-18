"""Verify the additional APT policy without changing the host."""
import os
from pathlib import Path
import shutil
import subprocess

import pytest


@pytest.mark.skipif(not shutil.which("apt-config"), reason="requires APT")
def test_security_only(tmp_path):
    files = Path(__file__).resolve().parents[2] / "roles/unattended_updates/files"
    config = tmp_path / "apt.conf"
    config.write_text(
        'Unattended-Upgrade::Automatic-Reboot "true";\n'
        'Unattended-Upgrade::Allowed-Origins { "bad:stable"; };\n'
        'Unattended-Upgrade::Origins-Pattern { "origin=Docker"; };\n'
        + (files / "security-bootstrap.conf").read_text().replace(
            "/etc/apt/security-only.conf", str(files / "security-only.conf")
        )
    )
    output = subprocess.check_output(
        ["apt-config", "dump"], env=dict(os.environ, APT_CONFIG=str(config)), text=True
    )
    origins = [line for line in output.splitlines() if line.startswith(
        ("Unattended-Upgrade::Origins-Pattern::", "Unattended-Upgrade::Allowed-Origins::")
    )]
    assert len(origins) == 1 and "label=Debian-Security" in origins[0]
    assert 'Unattended-Upgrade::Automatic-Reboot "false";' in output

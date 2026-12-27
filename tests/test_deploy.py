"""Test deployment configuration rendering."""

import shutil
import subprocess
from pathlib import Path

import pytest

REPOSITORY = Path(__file__).resolve().parents[1]


@pytest.fixture
def mock_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Mock environment variables for Alder configuration."""
    monkeypatch.setenv("ALDER_TITLE", "Alder")
    monkeypatch.setenv("ALDER_HOST", "127.0.0.1")
    monkeypatch.setenv("ALDER_PORT", "8080")
    monkeypatch.setenv("ALDER_LOG_LEVEL", "INFO")
    monkeypatch.setenv("ALDER_LOG_FORMAT", "text")


@pytest.mark.parametrize(
    ("services", "expected_units", "has_nginx"),
    [
        pytest.param("web", ["alder-web.service"], True, id="web"),
        pytest.param(
            "scheduler",
            ["alder-scheduler.service"],
            False,
            id="scheduler",
        ),
        pytest.param(
            "web scheduler",
            ["alder-web.service", "alder-scheduler.service"],
            True,
            id="both",
        ),
    ],
)
def test_configure_renders_selected_services(
    mock_env: None,
    tmp_path: Path,
    services: str,
    expected_units: list[str],
    has_nginx: bool,
) -> None:
    """Render selected units and nginx only for a web host."""
    build_dir = tmp_path / "build"
    config_dir = tmp_path / "etc" / "alder"
    subprocess.run(  # noqa: S603
        [  # noqa: S607
            "make",
            "--no-print-directory",
            "-f",
            str(REPOSITORY / "Makefile"),
            "configure",
            f"BUILD_DIR={build_dir}",
            f"ALDER_SERVICES={services}",
            f"ALDER_CONFIG={config_dir}",
            "ALDER_SERVER_NAME=alder.test",
        ],
        cwd=REPOSITORY,
        check=True,
    )

    rendered_units = sorted(
        path.name for path in build_dir.glob("alder-*.service")
    )
    assert rendered_units == sorted(expected_units)
    assert (build_dir / "alder.env").read_text().splitlines() == [
        "ALDER_TITLE=Alder",
        "ALDER_HOST=127.0.0.1",
        "ALDER_PORT=8080",
        "ALDER_LOG_LEVEL=INFO",
        "ALDER_LOG_FORMAT=text",
    ]
    assert (build_dir / "alder.nginx").exists() is has_nginx
    for unit in build_dir.glob("alder-*.service"):
        service = unit.stem.removeprefix("alder-")
        assert f"python -m alder.{service}" in unit.read_text()
        assert f"EnvironmentFile={config_dir}/alder.env" in unit.read_text()
        assert (
            f"EnvironmentFile=-{config_dir}/alder.secrets" in unit.read_text()
        )


def test_configure_rejects_unknown_service(
    mock_env: None, tmp_path: Path
) -> None:
    """Reject typos rather than silently deploying no service."""
    result = subprocess.run(  # noqa: S603
        [  # noqa: S607
            "make",
            "--no-print-directory",
            "-f",
            str(REPOSITORY / "Makefile"),
            "configure",
            f"BUILD_DIR={tmp_path / 'build'}",
            "ALDER_SERVICES=worker",
        ],
        cwd=REPOSITORY,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "Unknown Alder service: worker" in result.stdout


def test_configure_renders_title_and_ipv6_host(
    mock_env: None, tmp_path: Path
) -> None:
    """Render special title characters and bracket IPv6 only in nginx."""
    build_dir = tmp_path / "build"
    title = r"R&D | O'Brien \ archive"
    subprocess.run(  # noqa: S603
        [  # noqa: S607
            "make",
            "--no-print-directory",
            "configure",
            f"BUILD_DIR={build_dir}",
            f"ALDER_TITLE={title}",
            "ALDER_SERVICES=web",
            "ALDER_HOST=::1",
            "ALDER_SERVER_NAME=alder.test",
        ],
        cwd=REPOSITORY,
        check=True,
    )

    env = (build_dir / "alder.env").read_text()
    nginx = (build_dir / "alder.nginx").read_text()
    assert f"ALDER_TITLE={title}\n" in env
    assert "ALDER_HOST=::1\n" in env
    assert "proxy_pass http://[::1]:8080;" in nginx


def test_local_example_overrides_server_name(
    mock_env: None, tmp_path: Path
) -> None:
    """The documented local configuration enables the example nginx site."""
    shutil.copytree(REPOSITORY / "deploy", tmp_path / "deploy")
    shutil.copyfile(
        tmp_path / "deploy" / "local.mk.example",
        tmp_path / "deploy" / "local.mk",
    )
    subprocess.run(  # noqa: S603
        [  # noqa: S607
            "make",
            "--no-print-directory",
            "-f",
            str(REPOSITORY / "Makefile"),
            "configure",
            "ALDER_SERVICES=web",
        ],
        cwd=tmp_path,
        check=True,
    )

    nginx = (tmp_path / "build" / "deploy" / "alder.nginx").read_text()
    assert "server_name alder.example.com;" in nginx

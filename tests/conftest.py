import pytest


@pytest.fixture(autouse=True)
def _isolate_cwd_from_the_real_nmea2log_ini(tmp_path, monkeypatch):
    """Every test runs with its cwd pointed at an empty tmp directory, never this project's own
    directory. ``config.DEFAULT_CONFIG_PATH`` resolves "nmea2log.ini" relative to the current
    working directory, so without this, any test that builds an argparse namespace (via
    ``build_arg_parser()``/``main()``) picks up this project's own real ``nmea2log.ini`` as
    config defaults -- including its real, complete ``[upload]`` settings and real SFTP credentials.

    Found in practice: a test with a fixed, deterministic single-trip fixture (see
    ``_run_with_one_trip`` in test_cli.py) that didn't isolate its cwd silently uploaded that
    fixture to the live production site every time it ran, overwriting the real 15-trip logbook
    -- with no trace in ``nmea2log.log`` either, since that log path is also cwd-relative and so
    went to the tmp test directory instead. Looked exactly like a mysteriously reappearing
    "empty" trips list with no apparent cause; took a while to trace back to "every time the test
    suite runs" being the actual trigger.

    A test that specifically wants to exercise config-file loading from a real-looking directory
    still works fine: it just passes its own path explicitly (e.g. ``load_config(config_path)``,
    ``main(["--config", str(config_path), ...])``) rather than relying on an implicit cwd
    lookup."""
    monkeypatch.chdir(tmp_path)


@pytest.fixture(autouse=True)
def _forget_the_last_w2k2_host(monkeypatch):
    """w2k2_download remembers the W2K-2 it used last for as long as the process lives; a test must not start with the
    one an earlier test used (monkeypatch puts the value from before back afterwards)."""
    monkeypatch.setattr("nmea2log.w2k2_download._last_host", None)


@pytest.fixture(autouse=True)
def _no_data_log_check_on_a_w2k2_candidate(monkeypatch):
    """connect_to_w2k2() asks a host that accepted the login for its list of data logs too; the tests that put a fake
    session or a fake login in its place have nothing to ask. test_w2k2_download.py has the tests of that check."""
    monkeypatch.setattr("nmea2log.w2k2_download._check_data_logs", lambda session: None)


@pytest.fixture(autouse=True)
def _no_connection_to_the_outside_world(monkeypatch):
    """A test that reaches a real host (weather, geocoding, a W2K-2, the upload) is slow, fails offline, and sends test
    data to a service that has nothing to do with it. Connections to this machine stay possible; anything else fails
    the test, which then has to pass the --no-weather/--no-marine/--no-geocode options or stub the call."""
    import socket

    real_connect = socket.socket.connect
    refused: list = []

    def guarded_connect(self, address):
        host = address[0] if isinstance(address, tuple) else None
        if isinstance(host, str) and host not in ("127.0.0.1", "::1", "localhost"):
            refused.append(host)
            raise ConnectionRefusedError(f"a test tried to connect to {host}")
        return real_connect(self, address)

    monkeypatch.setattr(socket.socket, "connect", guarded_connect)
    yield
    # The code under test may catch the refusal and carry on; the test still fails.
    assert not refused, f"a test tried to connect to {sorted(set(refused))}; stub the call or switch the feature off"


@pytest.fixture
def log_lines():
    """Every line nmea2log.log.log() emits while the test runs (capsys can't see them: log()
    binds sys.stdout as a default argument at import time)."""
    from nmea2log.log import set_log_sink

    lines: list = []
    set_log_sink(lines.append)
    yield lines
    set_log_sink(None)

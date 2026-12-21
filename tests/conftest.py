"""Shared fixtures for the browser tests."""
import pytest
from dash.testing.application_runners import ThreadedRunner


@pytest.fixture
def dash_thread_server():
    """Dash's own fixture, with the browser sent to the address the server is on.

    Dash starts the test server on 127.0.0.1 and sends the browser to
    http://localhost:<port>. Chrome tries [::1] first for every new connection;
    nobody listens there, so the connect is refused and it falls back to IPv4.
    But the port (58050 and up) sits inside the ephemeral range, and when the
    source port the kernel hands that IPv6 connect happens to be the same
    number, the socket connects to itself (a TCP simultaneous open). Chrome
    sends its GET, reads the same bytes back, and reports
    net::ERR_INVALID_HTTP_RESPONSE for a request the server never saw: one
    asset in a few thousand, enough to fail a suite that asserts a clean
    console about once in twenty runs. macOS hands out source ports in order,
    so walking the counter to just below the port reproduces it at will.

    With the listening address in the URL there is always a listener at the
    other end, and no connect can meet itself.
    """
    with ThreadedRunner() as runner:
        runner.host = "127.0.0.1"
        yield runner

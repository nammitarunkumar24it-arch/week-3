"""Unit tests for custom agent tools and agent construction."""
import json
from unittest.mock import MagicMock, patch

from agent import build_agent
from tools.utilities import calculate, get_current_time
from tools.weather import get_weather


def _mock_response(payload: dict) -> MagicMock:
    mock = MagicMock()
    mock.json.return_value = payload
    return mock


@patch("tools.weather.requests.get")
def test_get_weather_success(mock_get: MagicMock) -> None:
    mock_get.side_effect = [
        _mock_response({"results": [{"name": "Pune", "latitude": 18.5, "longitude": 73.9}]}),
        _mock_response({"current": {"temperature_2m": 25}}),
    ]
    out = json.loads(get_weather("Pune", days=20))
    assert out["current"]["temperature_2m"] == 25
    assert mock_get.call_args.kwargs["params"]["forecast_days"] == 7


@patch("tools.weather.requests.get")
def test_get_weather_unknown_city(mock_get: MagicMock) -> None:
    mock_get.return_value = _mock_response({})
    out = json.loads(get_weather("Nowhere"))
    assert "error" in out


def test_calculate_valid() -> None:
    out = json.loads(calculate("12 * (4 + 5) / 3"))
    assert out["result"] == 36


def test_calculate_rejects_unsafe_code() -> None:
    out = json.loads(calculate("__import__('os').system('echo hi')"))
    assert "error" in out


def test_get_current_time_valid() -> None:
    out = json.loads(get_current_time("UTC"))
    assert out["timezone"] == "UTC"
    assert "iso" in out


def test_get_current_time_invalid() -> None:
    out = json.loads(get_current_time("Invalid/Zone"))
    assert "error" in out


def test_build_agent_registers_all_tools(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key")
    agent = build_agent()
    assert agent.name == "Task3 Tool Assistant"
    assert len(agent.tools) == 4

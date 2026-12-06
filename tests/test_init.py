"""Tests for the Ecocito integration setup."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_DOMAIN, CONF_PASSWORD, CONF_USERNAME
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ecocito.const import DOMAIN
from custom_components.ecocito.errors import (
    CannotConnectError,
    EcocitoError,
    InvalidAuthenticationError,
)

_DATA = {
    CONF_DOMAIN: "test.ecocito.com",
    CONF_USERNAME: "user@test.com",
    CONF_PASSWORD: "password123",
}


@pytest.mark.parametrize(
    ("method", "error", "state"),
    [
        ("authenticate", CannotConnectError("down"), ConfigEntryState.SETUP_RETRY),
        ("authenticate", EcocitoError("HTTP 500"), ConfigEntryState.SETUP_RETRY),
        (
            "authenticate",
            InvalidAuthenticationError("bad credentials"),
            ConfigEntryState.SETUP_ERROR,
        ),
        (
            "get_collection_types",
            CannotConnectError("down"),
            ConfigEntryState.SETUP_RETRY,
        ),
        (
            "get_addresses",
            EcocitoError("Max retries reached"),
            ConfigEntryState.SETUP_RETRY,
        ),
        ("authenticate", TimeoutError(), ConfigEntryState.SETUP_RETRY),
    ],
)
@pytest.mark.usefixtures("enable_custom_integrations")
async def test_setup_errors(
    hass: object,
    mock_client: MagicMock,
    method: str,
    error: Exception,
    state: ConfigEntryState,
) -> None:
    """Ecocito being unreachable at startup retries the setup later."""
    setattr(mock_client, method, AsyncMock(side_effect=error))
    entry = MockConfigEntry(domain=DOMAIN, data=_DATA)
    entry.add_to_hass(hass)

    with patch("custom_components.ecocito.EcocitoClient", return_value=mock_client):
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    assert entry.state is state

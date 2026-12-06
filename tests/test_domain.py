"""Tests for the validation of the Ecocito domain."""

from __future__ import annotations

import pytest
from homeassistant import config_entries
from homeassistant.const import CONF_DOMAIN, CONF_PASSWORD, CONF_USERNAME
from homeassistant.data_entry_flow import FlowResultType

from custom_components.ecocito.client import EcocitoClient
from custom_components.ecocito.const import DOMAIN
from custom_components.ecocito.errors import InvalidDomainError

_INVALID_DOMAINS = [
    "a/b",
    "16909060/x",
    "[2001:db8::1]/x",
    "localhost:8443/",
    "x@evil",
    "evil#",
    "",
]


@pytest.mark.parametrize("domain", ["69", "69.ecocito.com", " 69 ", "Sitom-Nord"])
async def test_valid_domain(domain: str) -> None:
    """A plain Ecocito label, with or without .ecocito.com, is accepted."""
    EcocitoClient(domain, "user@test.com", "password123")


@pytest.mark.parametrize("domain", _INVALID_DOMAINS)
async def test_invalid_domain(domain: str) -> None:
    """Anything that could point the requests to another host is refused."""
    with pytest.raises(InvalidDomainError):
        EcocitoClient(domain, "user@test.com", "password123")


@pytest.mark.parametrize("domain", ["a/b", "[2001:db8::1]/x"])
@pytest.mark.usefixtures("enable_custom_integrations")
async def test_config_flow_invalid_domain(hass: object, domain: str) -> None:
    """The config flow shows an error on the domain field, without any request."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_DOMAIN: domain,
            CONF_USERNAME: "user@test.com",
            CONF_PASSWORD: "password123",
        },
    )

    assert result["type"] == FlowResultType.FORM
    assert result["errors"] == {CONF_DOMAIN: "invalid_domain"}

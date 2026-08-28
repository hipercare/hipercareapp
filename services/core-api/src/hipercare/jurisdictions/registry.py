from __future__ import annotations

from dataclasses import dataclass


class UnsupportedCountryPack(ValueError):
    """Raised when a deployment requests an unregistered country-pack version."""


@dataclass(frozen=True, slots=True)
class CountryPack:
    jurisdiction_code: str
    version: str
    display_name: str
    status: str


US_FOUNDATION = CountryPack(
    jurisdiction_code="us",
    version="foundation-1",
    display_name="United States",
    status="foundation-only",
)
BO_FOUNDATION = CountryPack(
    jurisdiction_code="bo",
    version="foundation-1",
    display_name="Bolivia",
    status="foundation-only",
)

COUNTRY_PACKS: dict[tuple[str, str], CountryPack] = {
    (pack.jurisdiction_code, pack.version): pack for pack in (US_FOUNDATION, BO_FOUNDATION)
}


def resolve_country_pack(jurisdiction_code: str, version: str) -> CountryPack:
    """Resolve an exact pack; never fall back to a nearby country or version."""
    try:
        return COUNTRY_PACKS[(jurisdiction_code, version)]
    except KeyError as exc:
        raise UnsupportedCountryPack(
            f"Unsupported country pack: {jurisdiction_code or '<missing>'}/{version or '<missing>'}"
        ) from exc

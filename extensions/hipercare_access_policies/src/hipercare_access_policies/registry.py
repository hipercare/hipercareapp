"""Private, exact-version policy registry. Intentionally empty until a use case exists."""

from types import MappingProxyType

from ehrfire_access.policy import PolicyPack

POLICY_PACKS = MappingProxyType({})

# Deliberately separate from the empty runtime registry. Not a jurisdiction pack.
SYNTHETIC_PACKS = MappingProxyType(
    {("synthetic-read", "1.0.0"): PolicyPack("synthetic-read", "1.0.0")}
)

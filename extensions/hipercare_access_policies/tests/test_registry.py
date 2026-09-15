import pytest
from hipercare_access_policies.registry import POLICY_PACKS


def test_no_policy_pack_is_implicitly_approved():
    assert not POLICY_PACKS
    with pytest.raises(TypeError):
        POLICY_PACKS["us"] = "unapproved"

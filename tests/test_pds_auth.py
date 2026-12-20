from shared.pds_auth import hash_password, verify_password


def test_password_hash_round_trip():
    encoded = hash_password("test-password")
    assert verify_password("test-password", encoded)
    assert not verify_password("wrong-password", encoded)


def test_password_hash_is_salted():
    first = hash_password("same-password")
    second = hash_password("same-password")
    assert first != second

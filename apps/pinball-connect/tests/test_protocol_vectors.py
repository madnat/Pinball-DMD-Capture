from protocol.check_vectors import check


def test_draft_vectors():
    assert check() == 16

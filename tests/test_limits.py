from reviewer.limits import check_limit


def test_allows_up_to_the_limit_then_blocks():
    times: list[float] = []
    assert check_limit(times, now=0, limit=2) == (True, 0)
    assert check_limit(times, now=10, limit=2) == (True, 0)
    allowed, minutes = check_limit(times, now=20, limit=2)
    assert not allowed
    assert minutes == 60


def test_old_requests_expire_after_an_hour():
    times = [0.0, 10.0]
    assert check_limit(times, now=3601, limit=2)[0]

calls = {"setup": 0, "teardown": 0}


class TestCount:
    def setup_method(self):
        calls["setup"] += 1

    def teardown_method(self):
        calls["teardown"] += 1

    def test_one(self): pass
    def test_two(self): pass
    def test_three(self): pass
    def test_four(self): pass
    def test_five(self): pass


def test_zz_counts_after_class():
    assert calls == {"setup": 5, "teardown": 5}

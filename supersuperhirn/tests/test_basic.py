import unittest


class MyTestCase(unittest.TestCase):
    def test_something(self):
        assert 1 + 1 == 2


class MyTestCase2(unittest.TestCase):
    def test_sub(self):
        assert 1 - 1 == 0


if __name__ == "__main__":
    unittest.main()

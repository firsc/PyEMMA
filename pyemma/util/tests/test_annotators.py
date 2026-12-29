import unittest
import warnings

from pyemma.util.annotators import deprecated
from pyemma.util.exceptions import PyEMMA_DeprecationWarning


@deprecated('Use something else.')
def old_function():
    pass


class TestDeprecated(unittest.TestCase):

    def test_warning_points_to_caller(self):
        with warnings.catch_warnings(record=True) as record:
            warnings.simplefilter('always')
            old_function()
        self.assertEqual(len(record), 1)
        self.assertIs(record[0].category, PyEMMA_DeprecationWarning)
        self.assertEqual(record[0].filename, __file__)
        self.assertIn(__file__, str(record[0].message))


if __name__ == '__main__':
    unittest.main()

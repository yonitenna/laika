import os
import tempfile
import unittest

from laika.rinex_file import RINEXFile


class TestRinexFile(unittest.TestCase):
  def test_blank_satellite_system_is_gps(self):
    lines = ["     2.11           OBSERVATION DATA    G (GPS)             RINEX VERSION / TYPE",
             "     1    C1                                                # / TYPES OF OBSERV",
             "                                                            END OF HEADER",
             " 24  5  1  0  0  0.0000000  0  2  5 17",
             "  22000000.000",
             "  23000000.000"]
    with tempfile.TemporaryDirectory() as folder:
      path = os.path.join(folder, 'test.24o')
      with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')
      data = RINEXFile(path).data
    self.assertEqual({sat: obs['C1'].tolist() for sat, obs in data.items()}, {'05': [22e6], '17': [23e6]})


if __name__ == "__main__":
  unittest.main()

import os
import tempfile
import unittest

from laika.rinex_file import RINEXFile


HEADER = ["     2.11           OBSERVATION DATA    G (GPS)             RINEX VERSION / TYPE",
          "     1    C1                                                # / TYPES OF OBSERV",
          "                                                            END OF HEADER"]


def read_rinex(lines):
  with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, 'test.24o')
    with open(path, 'w') as f:
      f.write('\n'.join(HEADER + lines) + '\n')
    data = RINEXFile(path).data
  return {sat: obs['C1'].tolist() for sat, obs in data.items()}


class TestRinexFile(unittest.TestCase):
  def test_blank_satellite_system_is_gps(self):
    data = read_rinex([" 24  5  1  0  0  0.0000000  0  2  5 17",
                       "  22000000.000",
                       "  23000000.000"])
    self.assertEqual(data, {'05': [22e6], '17': [23e6]})

  def test_consecutive_events(self):
    event = [" 24  5  1  0  0 15.0000000  4  1",
             "        1.0000        0.0000        0.0000                  ANTENNA: DELTA H/E/N"]
    data = read_rinex([" 24  5  1  0  0  0.0000000  0  1G05",
                       "  22000000.000",
                       *event, *event,
                       " 24  5  1  0  0 30.0000000  0  1G05",
                       "  23000000.000"])
    self.assertEqual(data, {'05': [22e6, 23e6]})


if __name__ == "__main__":
  unittest.main()

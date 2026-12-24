import unittest

import numpy as np

from laika import AstroDog
from laika.dgps import DGPSDelay
from laika.gps_time import GPSTime
from laika.lib.coordinates import LocalCoord, geodetic2ecef


class TestDgps(unittest.TestCase):
  def test_delay_per_signal(self):
    time = GPSTime(2312, 259200.)
    pos = geodetic2ecef([40., -100., 0.])
    sat_pos = LocalCoord.from_ecef(pos).ned2ecef([1e7, 0., -2e7])
    dog = AstroDog(auto_update=False, dgps=True)
    dog.get_sat_info = lambda prn, time: [sat_pos]
    delays = {'C1C': {'G05': np.array([10.])}, 'C2P': {'G05': np.array([14.])}}
    dog.dgps_delays.append(DGPSDelay('test', pos, delays, [time], 1e5))
    self.assertEqual(dog.get_delay('G05', time, pos, signal='C1C'), 10.)
    self.assertEqual(dog.get_delay('G05', time, pos, signal='C2P'), 14.)
    self.assertIsNone(dog.get_delay('G05', time, pos, signal='C5C'))


if __name__ == "__main__":
  unittest.main()

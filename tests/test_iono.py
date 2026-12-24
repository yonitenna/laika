import unittest

import numpy as np

from laika.constants import GPS_L1
from laika.gps_time import GPSTime
from laika.iono import IPP_ALT, IonexMap, get_slant_delay
from laika.lib.coordinates import LocalCoord, geodetic2ecef


def get_map_lines(hour, get_tec):
  lines = [f"  2024     5     1    {hour:2d}     0     0"]
  for lat in np.arange(87.5, -87.6, -2.5):
    lines.append(f"  {lat:6.1f}-180.0 180.0   5.0 450.0".ljust(60) + "LAT/LON1/LON2/DLON/H")
    row = [f"{get_tec(lat, lon):5d}" for lon in range(-180, 181, 5)]
    lines += ["".join(row[i:i + 16]) for i in range(0, len(row), 16)]
  return lines


class TestIono(unittest.TestCase):
  def setUp(self):
    self.rcv_pos = geodetic2ecef([40., -100., 0.])
    self.time = GPSTime(2312, 259200.)

  def test_slant_delay(self):
    # sin(z') = 6371 / (6371 + 506.7) * sin(0.9782 * z)
    for el, factor in ((90, 1.), (30, 1.636), (15, 2.171)):
      delay = get_slant_delay(self.rcv_pos, 0., np.radians(el), None, self.time, GPS_L1, 1.)
      np.testing.assert_allclose(delay, factor, rtol=0, atol=2e-3)

  def test_pierce_point(self):
    ionex = IonexMap(-1, get_map_lines(0, lambda lat, lon: 100), get_map_lines(1, lambda lat, lon: 100))
    pierce_points = []
    ionex.get_TEC = lambda pos, time: pierce_points.append(pos) or 100.
    el = np.radians(20)
    sat_pos = LocalCoord.from_ecef(self.rcv_pos).ned2ecef(24e6 * np.array([np.cos(el), 0., -np.sin(el)]))
    ionex.get_delay(self.rcv_pos, 0., el, sat_pos, self.time, GPS_L1)
    self.assertLess(abs(np.linalg.norm(geodetic2ecef(pierce_points[0])) - IPP_ALT), 5e3)

  def test_tec_on_grid_point(self):
    ionex = IonexMap(-1, get_map_lines(0, lambda lat, lon: 100), get_map_lines(1, lambda lat, lon: 200))
    for pos in ((40., -100.), (40.1, -100.1)):
      np.testing.assert_allclose(ionex.get_TEC(pos, self.time + 900), 125.)


if __name__ == "__main__":
  unittest.main()

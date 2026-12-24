import unittest

import numpy as np

from laika.constants import SPEED_OF_LIGHT
from laika.gps_time import GPSTime
from laika.helpers import ConstellationId
from laika.raw_gnss import GNSSMeasurement


class MockDog:
  t0 = GPSTime(2312, 259200.)
  clock_err = 5e-4
  vel = np.array([1000., 3000., -2000.])

  def get_pos(self, time):
    return np.array([20e6, 10e6, 14e6]) + (time - self.t0) * self.vel

  def get_sat_info(self, prn, time):
    return self.get_pos(time), self.vel, self.clock_err, 0., None


class TestRawGnss(unittest.TestCase):
  def test_sat_pos_at_transmit_time(self):
    dog = MockDog()
    travel_time = 0.075
    pseudorange = SPEED_OF_LIGHT * (travel_time - dog.clock_err)
    meas = GNSSMeasurement(ConstellationId.GPS, 1, dog.t0.week, dog.t0.tow, {'C1C': pseudorange}, {'C1C': 1.})
    self.assertTrue(meas.process(dog))
    np.testing.assert_allclose(meas.sat_pos, dog.get_pos(dog.t0 - travel_time), rtol=0, atol=1e-3)


if __name__ == "__main__":
  unittest.main()

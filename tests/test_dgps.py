import unittest

import numpy as np

from laika import AstroDog
from laika.dgps import DGPSDelay
from laika.gps_time import GPSTime
from laika.helpers import ConstellationId
from laika.lib.coordinates import LocalCoord, geodetic2ecef
from laika.opt import pr_residual
from laika.raw_gnss import GNSSMeasurement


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

  def test_residual_with_missing_signal(self):
    measurements = []
    for sv_id, observables in ((5, {'C1C': 2.2e7, 'C2P': 2.2e7}), (7, {'C1C': 2.2e7, 'C2P': np.nan})):
      meas = GNSSMeasurement(ConstellationId.GPS, sv_id, 2312, 259200., observables, {})
      meas.sat_pos, meas.sat_clock_err, meas.processed = np.array([2e7, 1e7, 1.4e7]), 0., True
      measurements.append(meas)
    residuals, gradients = pr_residual(measurements, signal='C2P')([0, 0, 0, 0, 0])
    self.assertEqual(np.isnan(residuals).tolist(), [False, True])
    self.assertEqual(gradients.shape, (2, 5))


if __name__ == "__main__":
  unittest.main()

from types import SimpleNamespace
import unittest

import numpy as np

from laika.constants import SPEED_OF_LIGHT
from laika.raw_gnss import read_rinex_obs


class TestRinexObs(unittest.TestCase):
  def test_doppler_is_pseudorange_rate(self):
    range_rate = 500.
    # Nmea id: (L1 frequency, L2 frequency), G05 and R02 (channel -4)
    freqs = {'05': (1575.42e6, 1227.60e6), '66': (1599.75e6, 1244.25e6)}
    epochs = np.array(['2024-05-01T00:00:00'], dtype='datetime64[us]')
    data = {sat: {'C1': np.array([2.2e7]), 'Epochs': epochs,
                  'D1': np.array([-range_rate * f1 / SPEED_OF_LIGHT]),
                  'D2': np.array([-range_rate * f2 / SPEED_OF_LIGHT])} for sat, (f1, f2) in freqs.items()}
    measurements, = read_rinex_obs(SimpleNamespace(data=data))
    self.assertEqual([m.prn for m in measurements], ['G05', 'R02'])
    for m in measurements:
      np.testing.assert_allclose([m.observables['D1C'], m.observables['D2C']], range_rate, rtol=0, atol=1e-6)


if __name__ == "__main__":
  unittest.main()

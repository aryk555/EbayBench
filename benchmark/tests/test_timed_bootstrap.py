import sys
from pathlib import Path
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis import SellerBootstrap


class TimedBootstrap(unittest.TestCase):
    def test_unequal_cluster_sizes_resample_the_denominator(self):
        keys = [{"stratum": "standard", "seller": seller} for seller in ("a", "b", "b", "b")]
        hit = np.array([0, 1, 1, 1])
        sampler = SellerBootstrap(keys, np.ones(4), 10000, 24306)
        result = sampler.estimate(hit, np.ones(4, dtype=bool))
        self.assertEqual(result["difference_pp"], 75)
        self.assertEqual(result["bootstrap_95_pp"], [0, 100])

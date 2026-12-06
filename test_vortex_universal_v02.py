"""Independent integration regression for additive Vortex V0.2."""
import json
import unittest
from fractions import Fraction
from pathlib import Path
import polybrutus_vortex_universal as v

ROOT=Path(__file__).resolve().parent

class UniversalRegression(unittest.TestCase):
    def test_candidate_selftest(self):
        v.selftest()

    def test_historical_series(self):
        nodes=[json.loads(x) for x in (ROOT/'registry/nodes.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
        series=[n for n in nodes if n['family_id']=='polybrutus-infinity:regular:n7:hyperprism']
        self.assertEqual(len(series),998)
        self.assertEqual({n['target_dimension'] for n in series},set(range(3,1001)))
        for n in series:
            d=n['target_dimension']; m=n['extensions']['metrics']
            a=v.product_face_count([7,7,1],d-2,0)
            self.assertEqual(a,m['vertices'])
            self.assertEqual(a*(a-1)//2,m['pairs'])
            self.assertEqual(Fraction(m['sum_squared_distances']),a*a*(d-1))

    def test_universal_d1000(self):
        r=v.generate('universal',1000,mesh_path=ROOT/'examples/cube.json')['metrics']
        self.assertEqual(len(r['f_vector']),1000)
        self.assertEqual(r['vertices'],2**1000)
        self.assertTrue(r['euler_check'])

    def test_omega_billion(self):
        r=v.generate('omega',10**9)['metrics']
        self.assertEqual(r['vertices'],1000000005)
        self.assertEqual(r['pairs'],500000004500000010)

if __name__=='__main__':
    unittest.main(verbosity=2)

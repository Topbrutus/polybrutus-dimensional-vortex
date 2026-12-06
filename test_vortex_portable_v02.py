"""V0.2 schema, exact symbolic bridges, and isolation regressions."""
import copy
import itertools
import json
import unittest
from fractions import Fraction
from pathlib import Path
import jsonschema
import polybrutus_vortex_universal as v
import polybrutus_vortex_product_bridge as b

class PortableContract(unittest.TestCase):
    def test_schema_and_all_families(self):
        jsonschema.Draft202012Validator.check_schema(json.loads(b.SCHEMA.read_text(encoding="utf-8")))
        for family,d,kw in [("cube",1,{}),("cube",10**9,{}),("polygon_product",2,{}),
            ("polygon_product",10**9,{}),("infinity",1000,{"height":"2"}),
            ("universal",3,{"mesh_path":v.ROOT/"examples/cube.json"}),("omega",10**9,{})]:
            self.assertTrue(b.validate_family(v.generate(family,d,**kw)))

    def test_portable_sources(self):
        self.assertEqual(v.OMEGA.parent,v.ROOT)
        for name in ("polybrutus_infinity.py","polybrutus_universal.py","polybrutus_omega_generate.py","omega_certificate.json"):
            self.assertTrue((v.ROOT/name).is_file())

    def test_hash_and_identity_tampering(self):
        r=v.generate("cube",3)
        r["metrics"]["interval_count"]=99
        with self.assertRaises(ValueError): b.validate_family(r)
        r=v.generate("cube",3)
        r["object_id"]="obj-"+"0"*64
        r["descriptor_sha256"]=v.digest({k:x for k,x in r.items() if k!="descriptor_sha256"})
        with self.assertRaises(ValueError): b.validate_family(r)

    def test_exact_cube_distances_and_inverse(self):
        h=Fraction(3,2)
        for a in range(1,5):
            for z in range(a+1,7):
                r=b.product_bridge("cube",a,z,height=str(h))
                self.assertTrue(b.verify_bridge(r))
                pts=list(itertools.product((0,h),repeat=a))
                for x,y in itertools.combinations(pts,2):
                    fx=x+(0,)*(z-a); fy=y+(0,)*(z-a)
                    self.assertEqual(sum((i-j)**2 for i,j in zip(x,y)),sum((i-j)**2 for i,j in zip(fx,fy)))
                    self.assertEqual(fx[:a],x)
                self.assertEqual(r["target_vertex_coverage"]["denominator_power_of_two"],z-a)

    def test_polygon_symbolic_billion(self):
        r=b.product_bridge("polygon_product",2,10**9,sides=7)
        self.assertTrue(b.verify_bridge(r))
        self.assertEqual(r["added_axes"],999999998)
        self.assertEqual(r["inverse_scope"],"IMAGE_ONLY")

    def test_bridge_tampering(self):
        r=b.product_bridge("cube",1,7)
        r["target_vertex_coverage"]["denominator_power_of_two"]=2
        r["descriptor_sha256"]=v.digest({k:x for k,x in r.items() if k!="descriptor_sha256"})
        with self.assertRaises(ValueError): b.verify_bridge(r)

    def test_reject_invalid_and_omega_height(self):
        for family,a,z in [("cube",0,2),("cube",3,2),("cube",True,3),("polygon_product",1,2),("omega",7,8)]:
            with self.assertRaises(ValueError): b.product_bridge(family,a,z)
        with self.assertRaises(ValueError): v.generate("omega",7,height="2")

if __name__=="__main__":
    unittest.main(verbosity=2)


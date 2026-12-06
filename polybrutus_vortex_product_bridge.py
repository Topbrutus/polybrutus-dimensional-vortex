"""Exact symbolic inclusion for two product families; no enumeration or registry mutation."""
import argparse
import json
from pathlib import Path
from polybrutus_vortex_universal import generate, digest, source

SCHEMA = Path(__file__).with_name("VORTEX_FAMILY_CONTRACT_V0.2.json")

def validate_family(record):
    import jsonschema
    schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(record)
    d=record["intrinsic_dimension"]
    if record["schema"]!="polybrutus-vortex-family-v0.2" or not d==record["ambient_dimension"]==record["target_dimension"]:
        raise ValueError("Invalid generated dimension fields")
    unsigned={k:v for k,v in record.items() if k!="descriptor_sha256"}
    if digest(unsigned)!=record["descriptor_sha256"]:
        raise ValueError("Descriptor hash mismatch")
    identity={"family":record["family"],"dimension":d,"parameters":record["parameters"]}
    if "obj-"+digest(identity)!=record["object_id"]:
        raise ValueError("Object identity mismatch")
    return True

def product_bridge(family, a, b, *, sides=7, height="1"):
    if family not in ("cube","polygon_product") or type(a) is not int or type(b) is not int or b<=a:
        raise ValueError("Require a supported product family and increasing integer dimensions")
    first=generate(family,a,sides=sides,height=height)
    last=generate(family,b,sides=sides,height=height)
    validate_family(first)
    validate_family(last)
    if first["parameters"]!=last["parameters"]:
        raise ValueError("Product parameters must agree")
    result={"schema":"polybrutus-vortex-product-bridge-v0.2","family":family,
        "source_object_id":first["object_id"],"target_object_id":last["object_id"],
        "source_dimension":a,"target_dimension":b,"parameters":first["parameters"],
        "added_axes":b-a,"forward":"append_zero_bits","reverse":"drop_added_bits_on_image",
        "metric_residual_squared":"0","source_coverage":"1",
        "target_vertex_coverage":{"numerator":1,"denominator_power_of_two":b-a},
        "inverse_scope":"IMAGE_ONLY","status":"PROVEN_BY_CONSTRUCTION",
        "source_refs":[source(Path(__file__)),source(SCHEMA),*first["source_refs"]]}
    result["descriptor_sha256"]=digest(result)
    return result

def verify_bridge(record):
    import jsonschema
    schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(record)
    p=record["parameters"]
    expected=product_bridge(record["family"],record["source_dimension"],record["target_dimension"],
        sides=p.get("sides",7),height=p["interval_length"])
    if expected!=record:
        raise ValueError("Bridge does not match deterministic construction")
    return True

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("family",choices=("cube","polygon_product"))
    p.add_argument("source_dimension",type=int)
    p.add_argument("target_dimension",type=int)
    p.add_argument("--sides",type=int,default=7)
    p.add_argument("--height",default="1")
    a=p.parse_args()
    r=product_bridge(a.family,a.source_dimension,a.target_dimension,sides=a.sides,height=a.height)
    verify_bridge(r)
    print(json.dumps(r,indent=2))

#!/usr/bin/env python3
"""Structural gate only. Not physical, legal or independent acceptance."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATIONS = {"requires", "observes", "operates_on", "uses_skill", "verified_by",
             "guarded_by", "resource_mutex", "condition", "recovery", "candidate"}
REQUIRED = {"record_id", "node_id", "author", "base_commit", "question", "upstreams",
            "candidate", "relations", "contract", "experiment", "evidence_level",
            "limitations", "risks", "next_step", "supersedes"}
CONTRACT = {"inputs", "outputs", "units_frames", "preconditions", "postconditions", "failure_modes"}
EXPERIMENT = {"status", "environment", "command", "result", "artifacts"}
def require(condition, message):
    if not condition:
        raise ValueError(message)
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
def validate_record(d, path, ids):
    require(isinstance(d, dict) and REQUIRED <= d.keys(), "missing fields")
    require(d["node_id"] in ids and path.parent.name == d["node_id"], "unknown or mismatched node")
    require(re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-z0-9][a-z0-9-]{2,79}", d["record_id"]) is not None
            and path.stem == d["record_id"], "invalid record ID/path")
    require(re.fullmatch(r"[a-f0-9]{40}", d["base_commit"]) is not None, "invalid base commit")
    for k in ("author", "question", "candidate", "next_step"):
        require(isinstance(d[k], str) and bool(d[k].strip()) and "REPLACE" not in d[k], "missing " + k)
    for k in ("upstreams", "relations", "limitations", "risks", "supersedes"):
        require(isinstance(d[k], list), "expected list: " + k)
    for u in d["upstreams"]:
        require(isinstance(u, dict) and {"url", "revision", "license_status"} <= u.keys(), "invalid upstream")
        require(isinstance(u["url"], str) and u["url"].startswith(("https://", "http://")), "invalid source URL")
    for r in d["relations"]:
        require(isinstance(r, dict) and {"type", "target", "verified"} <= r.keys(), "invalid relation")
        require(r["type"] in RELATIONS and r["target"] in ids and type(r["verified"]) is bool, "invalid relation value")
        require(r["type"] != "requires" or r["verified"], "unverified hard dependency; use candidate")
    require(isinstance(d["contract"], dict) and CONTRACT <= d["contract"].keys(), "missing contract fields")
    e = d["experiment"]
    require(isinstance(e, dict) and EXPERIMENT <= e.keys(), "missing experiment fields")
    require(e["status"] in ("NOT_RUN", "PASS", "FAIL", "PARTIAL"), "invalid experiment status")
    require(isinstance(e["artifacts"], list), "artifacts must be list")
    require(d["evidence_level"] in ["R" + str(i) for i in range(9)], "invalid evidence level")
    level = int(d["evidence_level"][1:])
    if level >= 3:
        require(e["status"] != "NOT_RUN" and bool(e["artifacts"]), "R3+ requires executed evidence")
    if level >= 1:
        require(bool(d["upstreams"]) or bool(e["artifacts"]), "missing evidence source")
def main():
    p = ROOT / "dictionary/public-v3.2-index.json"
    raw = p.read_bytes()
    blob = hashlib.sha1(("blob " + str(len(raw)) + "\0").encode() + raw).hexdigest()
    require(blob == "070212c9bfde816f01c3f6dc8e10e1732541a501", "frozen public index changed; separate governance migration required")
    data = json.loads(raw)
    ids = {n["code"] for n in data["nodes"]}
    require(len(data["nodes"]) == len(ids) == 382, "wrong node count")
    require({k: sum(x.startswith(k) for x in ids) for k in "ABCD"} == {"A":184,"B":66,"C":76,"D":56}, "wrong root counts")
    require(len(data["groups"]) == 54 and len({x[:2] for x in ids}) == 25, "wrong group/domain counts")
    all_refs = [x for g in data["groups"] for x in g["entry"]]
    require(len(all_refs) == 382 and set(all_refs) == ids, "group coverage mismatch")
    seen = set()
    records = list((ROOT / "research/contributions").glob("*/*.json"))
    for file in records:
        try:
            d = read(file)
            validate_record(d, file, ids)
            require(d["record_id"] not in seen, "duplicate record id")
            seen.add(d["record_id"])
        except Exception as e:
            raise ValueError(str(file) + ": " + str(e)) from e
    # Frozen physical vocabulary. Keep historical versions verifiable.
    physical_dir = ROOT / "dictionary/physical/v1"
    lock_bytes = (physical_dir / "lock.json").read_bytes().replace(b"\r\n",b"\n")
    require(hashlib.sha256(lock_bytes).hexdigest() == "750d1fc78042ebf7691fd19e5d5e4207fd31f94eaed77f72ec219a8af9fbefcf","PHY/1.0.0 lock changed")
    # Check source as data. A pull request must not supply its own verifier.
    phy = json.loads(lock_bytes)
    for name, expected in phy["sha256"].items():
        data = (physical_dir / name).read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(data).hexdigest() == expected, "Frozen PHY file changed: " + name)
    frozen_joint = {
        "dictionary/joint/v1/README.md": "8ca5bd0fd5e9dcc91d8efca10954edb306fedef1bbc0b3b0d5d174b87b5319d9",
        "dictionary/joint/v1/demo.json": "05e48804552886848eb53b7823c32c448556027c82897a52aa0602378e986a60",
        "dictionary/joint/v1/joint.py": "50f34213a92657d6c3f734dfbd1a9d9b424631b6bcdc44d688d72f3943c0636c",
        "dictionary/joint/v1/test_joint.py": "e8cf9b872aef9f11b42e44d05627b0220da318f30b8d6a29b7bf47bb7905eaaa",
        "research/workspace/DEAA/nm-dict/v1/manifest.json": "b3ba2522d84b2d434099d479435219ff0c9518365eb57a61f370c7247fd699f4",
        "research/workspace/DEAA/nm-dict/v1/nmdict.py": "874929a55ed1916835e270f2f7bd9280434cd882e621bb831d83b995e7e91d3d",
        "research/workspace/DEAA/nm-dict/v1/registry.txt": "f6ebbe2abb332443b10caa076983f7b477de00f555b2d6ca8cd43d4a8712a35c",
        "research/workspace/DEAA/nm-dict/v1/test_nm.py": "8ad8f7c31d3247a13c1ea337b00e0f3be278fe2570967f27cdae9bc68325f478"
    }
    for path, expected in frozen_joint.items():
        payload = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(payload).hexdigest() == expected, "NM or joint v1 changed: " + path)
    scene_files = {
        "dictionary/scene/v1/README.md": "dbd78353621a12201774aedc1458d523dca896130354747f03bde3f8f0e747f9",
        "dictionary/scene/v1/bench.py": "464f76214c9c984efa2f8b25b948664176f3f0afe517b162b0c2156bbfc2f61c",
        "dictionary/scene/v1/cases.tsv": "c3903992b96cb8709cd2cd9ad48e81183d30cdca8bb23acbe03dbe890ad37554",
        "dictionary/scene/v1/export.py": "131d9fe0912d4686a14eb9863090554e775a98cfbc02196534e7718fe6ced2a0",
        "dictionary/scene/v1/result.json": "2ef2c5517a6c9c5ede922d637d81837a5156ea25b25a0f0cb0d579e0071409ba",
        "dictionary/scene/v1/scene.py": "c48dce36427f128606294201cad041c845f0e7167f25f70f5fb956a7096db71f",
        "dictionary/scene/v1/test_scene.py": "c8e34b98d02e9988f7d85cd4b0c4236264b442be02534e19e770de3234bcabd7"
    }
    for path, expected in scene_files.items():
        payload = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        require(hashlib.sha256(payload).hexdigest() == expected, "Scene v1 changed: " + path)
    print("Scene v1 integrity OK")
    print("NM + PHY joint v1 integrity OK")
    print("PHY_OK: 1.0.0, 90 types. No action authorized.")
    print(f"STRUCTURE_OK: {len(ids)} frozen IDs; {len(records)} contribution records. No physical acceptance implied.")
if __name__ == "__main__":
    main()

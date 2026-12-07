import json
import os
import subprocess
import tempfile
import urllib.request

base = "http://127.0.0.1:8080"
td = tempfile.mkdtemp()


def curl_json(args, out_name):
    out = td + "/" + out_name
    subprocess.check_call(["curl.exe", "-s", *args, "-o", out])
    return json.load(open(out, encoding="utf-8"))


curves = json.load(urllib.request.urlopen(base + "/api/custom/curves"))
assert len(curves) >= 3
print("curves", [c["id"] for c in curves])

for curve_id in ("toy97", "toy83", "toy251"):
    bob = curl_json(
        ["-X", "POST", base + "/api/custom/generate-keys", "-F", f"curve_id={curve_id}"],
        f"bob_{curve_id}.json",
    )
    alice = curl_json(
        ["-X", "POST", base + "/api/custom/generate-keys", "-F", f"curve_id={curve_id}"],
        f"alice_{curve_id}.json",
    )
    tries = 0
    while alice["private_key"] == bob["private_key"] and tries < 20:
        alice = curl_json(
            ["-X", "POST", base + "/api/custom/generate-keys", "-F", f"curve_id={curve_id}"],
            f"alice_{curve_id}.json",
        )
        tries += 1
    assert alice["private_key"] != bob["private_key"]

    enc = curl_json(
        [
            "-X",
            "POST",
            base + "/api/custom/encrypt",
            "-F",
            "message=hej Bob",
            "-F",
            f"pub_x={bob['public_key']['x']}",
            "-F",
            f"pub_y={bob['public_key']['y']}",
            "-F",
            f"curve_id={curve_id}",
        ],
        f"enc_{curve_id}.json",
    )
    if enc.get("error"):
        raise AssertionError(enc["error"])
    assert "steps" in enc and len(enc["steps"]) == 3

    ok = curl_json(
        [
            "-X",
            "POST",
            base + "/api/custom/decrypt",
            "-F",
            f"c1_x={enc['C1']['x']}",
            "-F",
            f"c1_y={enc['C1']['y']}",
            "-F",
            f"ciphertext={enc['ciphertext']}",
            "-F",
            f"private_key={bob['private_key']}",
            "-F",
            f"curve_id={curve_id}",
        ],
        f"dec_ok_{curve_id}.json",
    )
    assert ok.get("ok") is True, ok
    assert ok["plaintext"] == "hej Bob", ok

    bad_path = td + f"/dec_bad_{curve_id}.json"
    subprocess.run(
        [
            "curl.exe",
            "-s",
            "-o",
            bad_path,
            "-X",
            "POST",
            base + "/api/custom/decrypt",
            "-F",
            f"c1_x={enc['C1']['x']}",
            "-F",
            f"c1_y={enc['C1']['y']}",
            "-F",
            f"ciphertext={enc['ciphertext']}",
            "-F",
            f"private_key={alice['private_key']}",
            "-F",
            f"curve_id={curve_id}",
        ],
        check=True,
    )
    bad_body = json.loads(open(bad_path, "rb").read().decode("utf-8", errors="replace"))
    assert bad_body.get("ok") is False, bad_body
    print(f"OK {curve_id}: encrypt/decrypt + negative key test")

print("CUSTOM ECC ALL OK")

"""Download the PEER task datasets used by experiment peer-mtl-v3.

URLs and md5 checksums are taken from the torchdrug dataset modules
(torchdrug/datasets/*.py, master branch), which is where TorchProtein
fetches them from at runtime. We download them directly so that nothing
depends on installing torchdrug, which requires Python 3.7/3.8 and
PyTorch 1.8.

Usage:  python src/download_data.py [--only NAME ...]
Writes: data/<name>/  (extracted archive)
        data/manifest.json  (url, md5, sha256, size, extracted files)
"""

import argparse
import hashlib
import json
import tarfile
import urllib.request
import zipfile
from pathlib import Path

S3 = "https://miladeepgraphlearningproteindata.s3.us-east-2.amazonaws.com"
SONGLAB = "http://s3.amazonaws.com/songlabdata/proteindata/data_pytorch"

DATASETS = {
    "beta_lactamase": {
        "url": f"{S3}/peerdata/beta_lactamase.tar.gz",
        "md5": "65766a3969cc0e94b101d4063d204ba4",
        "role": "center",
        "target": "scaled_effect1",
    },
    "subcellular_localization": {
        "url": f"{S3}/peerdata/subcellular_localization.tar.gz",
        "md5": "37cb6138b8d4603512530458b7c8a77d",
        "role": "center",
        "target": "localization",
    },
    "binary_localization": {
        "url": f"{S3}/peerdata/subcellular_localization_2.tar.gz",
        "md5": "5d2309bf1c0c2aed450102578e434f4e",
        "role": "center",
        "target": "localization",
    },
    "yeast_ppi": {
        "url": f"{S3}/ppidata/yeast_ppi.zip",
        "md5": "3993b02c3080d74996cddf6fe798b1e8",
        "role": "center",
        "target": "interaction",
    },
    "human_ppi": {
        "url": f"{S3}/ppidata/human_ppi.zip",
        "md5": "89885545ebc2c11d774c342910230e20",
        "role": "center",
        "target": "interaction",
    },
    "fold": {
        "url": f"{SONGLAB}/remote_homology.tar.gz",
        "md5": "1d687bdeb9e3866f77504d6079eed00a",
        "role": "center",
        "target": "fold_label",
    },
    "proteinnet": {
        # torchdrug's URL ({S3}/data/proteinnet.tar.gz, md5
        # ab44ab201b1570c0171a2bba9eb4d389) now returns HTTP 403. We fall back
        # to the TAPE/songlab copy, which is the upstream source torchdrug
        # repackaged. Its md5 is NOT the one torchdrug records, so it is
        # recorded here as observed and must be reported as a deviation.
        "url": f"{SONGLAB}/proteinnet.tar.gz",
        "md5": None,
        "role": "auxiliary_cont",
        "target": "tertiary",
    },
    "secondary_structure": {
        "url": f"{SONGLAB}/secondary_structure.tar.gz",
        "md5": "2f61e8e09c215c032ef5bc8b910c8e97",
        "role": "auxiliary_ssp",
        "target": "ss3",
    },
}

DATA = Path(__file__).resolve().parent.parent / "data"


def digests(path):
    md5, sha = hashlib.md5(), hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            md5.update(chunk)
            sha.update(chunk)
    return md5.hexdigest(), sha.hexdigest()


def fetch(name, spec):
    DATA.mkdir(parents=True, exist_ok=True)
    archive = DATA / Path(spec["url"]).name
    if not archive.exists():
        print(f"  downloading {spec['url']}")
        urllib.request.urlretrieve(spec["url"], archive)
    size = archive.stat().st_size
    md5, sha = digests(archive)
    if spec["md5"] is None:
        print(f"  {size / 1048576:.1f} MB  md5 {md5} (no reference checksum - DEVIATION)")
    else:
        ok = md5 == spec["md5"]
        print(f"  {size / 1048576:.1f} MB  md5 {'OK' if ok else 'MISMATCH'}")
        if not ok:
            raise SystemExit(f"md5 mismatch for {name}: got {md5}, expected {spec['md5']}")

    out = DATA / name
    out.mkdir(exist_ok=True)
    if archive.suffix == ".zip":
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(out)
    else:
        with tarfile.open(archive) as tf:
            tf.extractall(out, filter="data")
    files = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    print(f"  extracted {len(files)} files")
    return {"url": spec["url"], "md5": md5, "sha256": sha, "bytes": size,
            "role": spec["role"], "target": spec["target"], "files": files}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()

    manifest_path = DATA / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}

    for name, spec in DATASETS.items():
        if args.only and name not in args.only:
            continue
        print(f"{name}:")
        manifest[name] = fetch(name, spec)
        manifest_path.write_text(json.dumps(manifest, indent=2))

    print(f"\nmanifest written to {manifest_path}")


if __name__ == "__main__":
    main()

"""List published surfaces and volumes of the eligible scrolls that are not in the known list.

Usage: python docs/validation/surface_watch.py MESHES_CLONE [--update]
MESHES_CLONE is a git clone of https://github.com/pscamillo/vesuvius-eligible-meshes (no checkout needed). Official
segments and volumes are listed anonymously from the open data bucket. Nothing is read from them: only names.
--update rewrites surfaces_connues.txt with what is published now.
"""

import argparse
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

# First Letters eligible scrolls on 23 December 2026; check https://scrollprize.org/prizes before relying on it.
SCROLLS = ("0125 0175A 0175B 0191 0257 0268 0483A 0483B 0490A 0490B 0800 0813 0826 1203 1218 1545").split()
BUCKET = "https://vesuvius-challenge-open-data.s3.amazonaws.com/"
KNOWN = Path(__file__).with_name("surfaces_connues.txt")
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def folders(prefix, get=fetch):
    """Names of the folders directly under a bucket prefix, across all listing pages."""
    found, token = [], None
    while True:
        query = {"list-type": "2", "delimiter": "/", "prefix": prefix}
        if token:
            query["continuation-token"] = token
        root = ET.fromstring(get(BUCKET + "?" + urllib.parse.urlencode(query)))
        found += [p.text[len(prefix):].rstrip("/") for p in root.iterfind(f"{NS}CommonPrefixes/{NS}Prefix")]
        if root.findtext(f"{NS}IsTruncated") != "true":
            return found
        token = root.findtext(f"{NS}NextContinuationToken")


def segments(scroll, get=fetch):
    """Official segment names of a scroll, including those grouped under ``raw/``."""
    base = f"PHerc{scroll}/segments/"
    for name in folders(base, get):
        if name == "raw":
            yield from (f"raw/{sub}" for sub in folders(f"{base}raw/", get))
        else:
            yield name


def community(clone):
    """``meshes/SCROLL/NAME`` folders of the mesh repository, for eligible scrolls."""
    paths = subprocess.run(["git", "-C", str(clone), "ls-tree", "-r", "--name-only", "HEAD", "meshes"],
                           check=True, capture_output=True, text=True).stdout.splitlines()
    wanted = {f"PHerc{s}" for s in SCROLLS}
    return {f"community/{parts[1]}/{parts[2]}" for parts in (p.split("/") for p in paths)
            if len(parts) > 3 and parts[1] in wanted}


def published(clone, get=fetch):
    official = {f"official/PHerc{s}/{name}" for s in SCROLLS for name in segments(s, get)}
    volumes = {f"volume/PHerc{s}/{name}" for s in SCROLLS for name in folders(f"PHerc{s}/volumes/", get)}
    return community(clone) | official | volumes


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("meshes", type=Path)
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args()
    now = published(args.meshes)
    known = set(KNOWN.read_text().split()) if KNOWN.exists() else set()
    if args.update:
        KNOWN.write_text("".join(f"{name}\n" for name in sorted(now)))
    for name in sorted(now - known):
        print(name)
    print(f"{len(now)} published, {len(now - known)} new, {len(known - now)} gone", file=sys.stderr)


if __name__ == "__main__":
    main()

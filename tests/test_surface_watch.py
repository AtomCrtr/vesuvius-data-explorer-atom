import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "surface_watch", Path(__file__).parents[1] / "docs" / "validation" / "surface_watch.py")
watch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(watch)


def listing(prefix, names, token=None):
    body = "".join(f"<CommonPrefixes><Prefix>{prefix}{n}/</Prefix></CommonPrefixes>" for n in names)
    more = f"<IsTruncated>true</IsTruncated><NextContinuationToken>{token}</NextContinuationToken>" if token else ""
    return f'<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">{body}{more}</ListBucketResult>'.encode()


def test_segments_follow_pages_and_the_raw_folder():
    def get(url):
        if "segments%2Fraw%2F" in url:
            return listing("PHerc1203/segments/raw/", ["c"])
        if "continuation-token=next" in url:
            return listing("PHerc1203/segments/", ["raw"])
        return listing("PHerc1203/segments/", ["a"], token="next")

    assert list(watch.segments("1203", get)) == ["a", "raw/c"]

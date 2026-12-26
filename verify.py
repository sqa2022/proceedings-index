"""Exercise the miner's actual query parameters and citation paths without an account."""
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from datetime import datetime, timezone
import argparse
import json
import time
import yaml

config = yaml.safe_load(Path(__file__).with_name("miner.yaml").read_text(encoding="utf-8"))
endpoint, = config["endpoints"]
intent, = config["semantics"]["supported_intents"]
mapping = config["intent_mapping"][intent]


def url(terms):
    if not terms.strip():
        raise ValueError("Missing citation or search terms")
    assert mapping["endpoint"] == endpoint["path"]
    params = {}
    for key, spec in mapping["input"].items():
        params[endpoint["param_map"].get(key, key)] = (
            terms if spec["from"] == "query" else spec["value"])
    return config["base_url"] + endpoint["external_path"] + "?" + urlencode(params)


def read(data, path):
    for field in path.split("."):
        data = data[int(field)] if field.isdigit() else data[field]
    return data


def extract(data):
    paths = mapping["output"]
    count = read(data, paths["total_matches"]["path"])
    title_path = paths["paper_titles"]["path"].split("[].")
    doi_path = paths["dois"]["path"].split("[].")
    assert title_path[0] == doi_path[0]
    items = read(data, title_path[0])
    assert 0 <= len(items) <= min(count, mapping["input"]["rows"]["value"])
    pairs = []
    for record in items:
        # Never zip two independently filtered sequences of titles and DOIs.
        title = read(record, title_path[1])
        doi = read(record, doi_path[1])
        if not title.strip() or not doi.startswith("10.") or "/" not in doi:
            raise ValueError("Malformed citation")
        pairs.append({"title": title, "doi": doi, "type": record.get("type"),
                      "venue": record.get("container-title", []),
                      "date": record.get("issued", {}).get("date-parts")})
    return count, pairs


def demo(query):
    started = time.monotonic()
    req = Request(url(query), headers={"User-Agent": "ProceedingsIndex/2.0 (https://github.com/sqa2022/proceedings-index)"})
    with urlopen(req, timeout=25) as response:
        data = json.load(response)
    count, matches = extract(data)
    return dict(query=query, request=req.full_url, retrieved=datetime.now(timezone.utc).isoformat(),
                elapsed_ms=round(1000 * (time.monotonic()-started)), total_matches=count, hits=matches)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("queries", nargs="+")
    for i, query in enumerate(parser.parse_args().queries):
        if i:
            time.sleep(2)
        try:
            print(json.dumps(demo(query)), flush=True)
        except HTTPError as e:
            if e.code == 429:
                raise SystemExit("Crossref rate limit reached. Wait before retrying.") from e
            raise

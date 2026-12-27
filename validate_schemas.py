"""Optional online check against the published Microsoft schemas. Requires jsonschema."""

from functools import lru_cache
from urllib.request import urlopen
from pathlib import Path
import json
from concurrent.futures import ThreadPoolExecutor
import jsonschema
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7


@lru_cache(None)
def fetch(url):
    if not url.startswith("https://developer.microsoft.com/json-schemas/"):
        raise ValueError(url)
    with urlopen(url, timeout=25) as response:
        schema = json.load(response)
    schema.setdefault("$id", url)
    return Resource.from_contents(schema, default_specification=DRAFT7)


def check(path):
    instance = json.loads(path.read_text())
    if "$schema" not in instance:
        return
    url = instance["$schema"]
    schema = fetch(url).contents
    registry = Registry(retrieve=fetch)
    jsonschema.validators.validator_for(schema)(schema, registry=registry).validate(
        instance
    )
    print("OK", path.name)


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        list(
            pool.map(
                check,
                [
                    p
                    for p in Path(__file__).parent.joinpath("PowerBI").rglob("*")
                    if p.is_file() and p.suffix in (".pbip", ".pbir", ".pbism", ".json")
                ],
            )
        )

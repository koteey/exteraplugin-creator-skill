"""Static checks only. Never import plugin code."""
import argparse
import ast
import json
import re
import sys
import zipfile
from pathlib import Path
import yaml


def check(ok, message):
    if not ok:
        raise ValueError(message)


def safe_path(name):
    check(isinstance(name, str) and name and "\\" not in name and ":" not in name
          and not set(name.removesuffix("/").split("/")) & {"", ".", ".."}, f"unsafe path: {name!r}")


def unique(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, f"duplicate key: {key}")
        result[key] = value
    return result


class Loader(yaml.SafeLoader):
    pass


Loader.add_constructor("tag:yaml.org,2002:map", lambda loader, node: unique(loader.construct_pairs(node)))


def invalid_number(value):
    raise ValueError(value)


def parse(name, data):
    text = data.decode("utf-8-sig")
    if name.endswith((".plugin", ".py")):
        tree = ast.parse(text, name, feature_version=(3, 11))
        compile(tree, name, "exec")
        return tree
    if name.endswith(".json"):
        return json.loads(text, object_pairs_hook=unique, parse_constant=invalid_number)
    return yaml.load(text, Loader=Loader)


def metadata(data, elyx):
    if isinstance(data, ast.Module):
        values = {}
        for node in data.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id.strip("_") in ("id", "name", "version", "app_version", "sdk_version"):
                        if elyx or target.id.startswith("__") and target.id.endswith("__"):
                            values[target.id.strip("_")] = ast.literal_eval(node.value)
        data = values
    check(isinstance(data, dict), "metadata must be a mapping")
    pattern = r"[A-Za-z0-9_]{2,32}" if elyx else r"[A-Za-z][A-Za-z0-9_-]{1,31}"
    check(isinstance(data.get("id"), str) and re.fullmatch(pattern, data["id"]), "invalid or missing id")
    check(isinstance(data.get("name"), str) and data["name"].strip(), "missing name")
    for key in ("version", "app_version", "sdk_version"):
        check(key not in data or isinstance(data[key], str), f"quote {key}")


def validate(path):
    if path.suffix == ".plugin":
        metadata(parse(path.name, path.read_bytes()), False)
        return
    check(path.suffix == ".elyx", "expected .elyx or .plugin")
    with zipfile.ZipFile(path) as archive:
        names = set()
        docs = {}
        total = 0
        for item in archive.infolist():
            n = item.filename
            safe_path(n)
            check(n not in names, f"duplicate: {n}")
            names.add(n)
            check(item.external_attr >> 28 != 10, f"symlink: {n}")
            if n.endswith((".py", ".json", ".yaml", ".yml")):
                total += item.file_size
                check(total <= 32*1024**2, "static analysis limit: 32 MiB of code/config")
                try:
                    docs[n] = parse(n, archive.read(item))
                except Exception as exc:
                    raise ValueError(f"{n}: {exc}") from exc
    refs = names & {"refmap.yml", "refmap.yaml", "refmap.json"}
    check(len(refs) == 1, "expected one root refmap")
    ref = docs[refs.pop()]
    check(isinstance(ref, dict), "invalid refmap")
    main = ref.get("main", "main.py")
    check(main in docs and main.endswith(".py"), f"missing entry: {main}")
    meta = ref.get("metainfo") or next((f for f in ("metainfo.yaml","metainfo.yml","metainfo.json") if f in docs), None)
    check(meta in docs, f"missing metainfo: {meta}")
    metadata(docs[meta], True)
    for key in ("assets", "wheels", "strings"):
        if key not in ref:
            continue
        value = ref[key]
        safe_path(value)
        if key == "strings" and value in docs:
            continue
        prefix = value.rstrip("/") + "/"
        check(prefix in names, f"missing directory entry: {prefix}")
        if key == "strings":
            catalogs = {}
            for n, data in docs.items():
                if n.startswith(prefix) and isinstance(data, dict):
                    stem = Path(n).stem
                    catalogs[stem.split("_")[-1] if "_" in stem else "en"] = data
            if catalogs:
                check({"ru", "en"} <= catalogs.keys(), "skill default requires ru and en catalogs")
                diff = catalogs["ru"].keys() ^ catalogs["en"].keys()
                check(not diff, f"locale keys differ: {diff}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    failed = False
    for path in parser.parse_args().files:
        try:
            validate(path)
            print("OK", path)
        except Exception as exc:
            failed = True
            print("ERROR", path, exc, file=sys.stderr)
    sys.exit(int(failed))

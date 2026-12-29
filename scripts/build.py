"""Package a dedicated release directory or single Python source."""
import argparse
import tempfile
import zipfile
from pathlib import Path
from validate import validate

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
src, out = args.source.resolve(), args.output.resolve()
if src == out or src in out.parents:
    parser.error("keep output outside source")
out.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
    target = Path(tmp) / out.name
    if src.is_file() and src.suffix in (".py", ".plugin") and out.suffix == ".plugin":
        target.write_bytes(src.read_bytes())
    elif src.is_dir() and out.suffix == ".elyx":
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for file in sorted(src.rglob("*")):
                rel = file.relative_to(src)
                if any(p.startswith(".") or p in {"build","dist","__pycache__","venv"} for p in rel.parts):
                    continue
                if file.is_symlink() or not file.resolve().is_relative_to(src):
                    parser.error(f"linked path: {rel}")
                if file.suffix.lower() in {".log",".pyc",".elyx",".plugin",".pem",".key",".p12",".jks"}:
                    continue
                z.write(file, rel.as_posix())
    else:
        parser.error("use source.py output.plugin or directory output.elyx")
    validate(target)
    target.replace(out)
    print("OK", out)

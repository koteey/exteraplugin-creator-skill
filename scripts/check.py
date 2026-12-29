"""Offline preflight with bundled Pyflakes 4.1.0. No imports from the project."""
import argparse
import ast
import sys
import zipfile
from pathlib import Path
from pyflakes.checker import Checker
from validate import parse, validate, safe_path


def sources(path):
    if path.is_dir():
        for f in sorted(path.rglob("*")):
            if any(p.startswith(".") or p in {"venv", "__pycache__", "build", "dist", "node_modules"}
                   for p in f.relative_to(path).parts):
                continue
            if f.is_file() and f.resolve().is_relative_to(path.resolve()) and f.suffix in EXT:
                yield str(f), f.read_bytes()
    elif path.suffix == ".elyx":
        with zipfile.ZipFile(path) as archive:
            total = 0
            for item in archive.infolist():
                safe_path(item.filename)
                if Path(item.filename).suffix in EXT:
                    total += item.file_size
                    if total > 32*1024**2:
                        raise ValueError("превышен лимит 32 МиБ")
                    yield item.filename, archive.read(item)
    elif path.suffix in EXT:
        yield str(path), path.read_bytes()


EXT = {".plugin", ".py", ".yml", ".yaml", ".json"}
FATAL = {"UndefinedName", "UndefinedLocal", "UndefinedExport", "DuplicateArgument",
         "ReturnOutsideFunction", "ContinueOutsideLoop", "BreakOutsideLoop",
         "TwoStarredExpressions", "StringDotFormatInvalidFormat", "PercentFormatInvalidFormat"}


def inspect_source(name, raw):
    tree = parse(name, raw)
    if not isinstance(tree, ast.Module):
        return 0, 0
    errors = warnings = 0
    for msg in sorted(Checker(tree, filename=name).messages, key=lambda m: (m.lineno, m.col)):
        kind = type(msg).__name__
        fatal = kind in FATAL
        errors += int(fatal)
        warnings += int(not fatal)
        print("Ошибка" if fatal else "Предупреждение", kind, msg)
    for cls in (node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)):
        hooks = set()
        for func in cls.body:
            if isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)) and func.name.startswith("on_"):
                if func.name in hooks:
                    print(f"Ошибка {name}:{func.lineno}: повторный метод {cls.name}.{func.name}")
                    errors += 1
                hooks.add(func.name)
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description="Проверка Python, конфигов и пакетов exteraGram")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--strict", action="store_true", help="считать предупреждения ошибками")
    args = parser.parse_args()
    count = errors = warnings = 0
    for path in args.paths:
        before = count
        bad_parse = False
        try:
            for name, raw in sources(path):
                count += 1
                try:
                    e, w = inspect_source(name, raw)
                    errors += e
                    warnings += w
                except Exception as exc:
                    bad_parse = True
                    errors += 1
                    if isinstance(exc, SyntaxError):
                        print(f"Ошибка {name}:{exc.lineno}:{exc.offset}: {exc.msg}")
                    else:
                        print(f"Ошибка {name}: {exc}")
            if count == before:
                raise ValueError("нет поддерживаемых файлов")
            if not bad_parse and path.is_file() and path.suffix in {".plugin", ".elyx"}:
                validate(path)
        except Exception as exc:
            errors += 1
            print(f"Ошибка {path}: {exc}")
    print(f"Файлов: {count}, ошибок: {errors}, предупреждений: {warnings}")
    return int(bool(errors or (args.strict and warnings)))


if __name__ == "__main__":
    sys.exit(main())

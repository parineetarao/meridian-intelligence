import ast
from pathlib import Path

from services.countries import pair

BACKEND = Path(__file__).resolve().parent.parent


def _key(node):
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "pair":
        return pair(*[a.value for a in node.args])
    if isinstance(node, ast.Constant):
        return node.value
    return None


def test_no_duplicate_keys_in_any_dict_or_set():
    duplicates = []
    for path in BACKEND.rglob("*.py"):
        if "tests" in path.parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8-sig"))):
            keys = node.keys if isinstance(node, ast.Dict) else node.elts if isinstance(node, ast.Set) else []
            seen = set()
            for k in keys:
                key = _key(k)
                if key is not None and key in seen:
                    duplicates.append(f"{path.name}:{k.lineno}")
                seen.add(key)
    assert duplicates == []

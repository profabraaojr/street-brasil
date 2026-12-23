#!/usr/bin/env python3
"""Ferramentas de ativos do STREET BRASIL (somente biblioteca padrao).

  sb_tools.py verify       estrutura e arquivos essenciais; ponteiros LFS nao baixados
  sb_tools.py names        nomes fora do padrao (--apply renomeia; sem isso so simula)
  sb_tools.py organize     move ativos de uma pasta de entrada por extensao (--apply)
  sb_tools.py duplicates   arquivos com conteudo identico (SHA-256)
  sb_tools.py report       inventario por tipo e tamanho
"""
import argparse
import hashlib
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSET_DIRS = ("Assets", "Blender", "Project/Content")
ESSENTIAL = ["README.md", ".gitignore", ".gitattributes", "Project/StreetBrasil.uproject",
             "Project/Config/DefaultEngine.ini", "Project/Source/StreetBrasil/StreetBrasil.Build.cs",
             "Blender/Templates/automotive_template.blend",
             "Blender/Exports/Test/SM_Test_Calibration.fbx",
             "Scripts/Blender/sb_common.py", "Documentation/Testing/VALIDATION_REPORT.md"]
# extensao -> (prefixos aceitos, pasta de destino ao organizar)
TYPES = {".fbx": (("SM_", "SK_"), "Blender/Exports"),
         ".png": (("T_",), "Assets/Textures"), ".tga": (("T_",), "Assets/Textures"),
         ".exr": (("T_",), "Assets/Textures"), ".wav": (("A_",), "Assets/Audio")}


def files(dirs=ASSET_DIRS):
    for d in dirs:
        yield from (p for p in (ROOT / d).rglob("*") if p.is_file() and p.name != ".gitkeep")


def clean(name):
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9_]+", "_", ascii_name)).strip("_")


def suggested(path):
    rule = TYPES.get(path.suffix.lower())
    if not rule or "previews" in path.parts:
        return None
    stem = clean(path.stem)
    if not stem.startswith(rule[0]):
        stem = rule[0][0] + stem
    name = stem + path.suffix.lower()
    return None if name == path.name else path.with_name(name)


def cmd_verify(_):
    missing = [p for p in ESSENTIAL if not (ROOT / p).exists()]
    pointers = [p for p in files() if p.stat().st_size < 200
                and p.read_bytes().startswith(b"version https://git-lfs")]
    for p in missing:
        print("ausente:", p)
    for p in pointers:
        print("LFS nao baixado (rode git lfs pull):", p.relative_to(ROOT))
    print(f"essenciais: {len(ESSENTIAL) - len(missing)}/{len(ESSENTIAL)}")
    return 1 if missing or pointers else 0


def cmd_names(args):
    changes = [(p, suggested(p)) for p in files() if suggested(p)]
    for old, new in changes:
        print(f"{old.relative_to(ROOT)} -> {new.name}")
        if args.apply:
            if new.exists():
                print("  destino ja existe; mantido")
            else:
                old.rename(new)
    print(f"{len(changes)} nome(s) fora do padrao" + ("" if args.apply else " (simulacao)"))
    return 0


def cmd_organize(args):
    for p in sorted(args.inbox.rglob("*")):
        rule = TYPES.get(p.suffix.lower())
        if not (p.is_file() and rule):
            continue
        dest = ROOT / rule[1] / p.name
        print(f"{p} -> {dest.relative_to(ROOT)}" + ("  (ja existe; mantido)" if dest.exists() else ""))
        if args.apply and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            p.rename(dest)
    return 0


def cmd_duplicates(_):
    seen = {}
    for p in files():
        seen.setdefault(hashlib.sha256(p.read_bytes()).hexdigest(), []).append(p)
    groups = [g for g in seen.values() if len(g) > 1]
    for g in groups:
        print(" = ".join(str(p.relative_to(ROOT)) for p in g))
    print(f"{len(groups)} grupo(s) de arquivos identicos")
    return 0


def cmd_report(_):
    totals = {}
    for p in files():
        n, size = totals.get(p.suffix.lower(), (0, 0))
        totals[p.suffix.lower()] = (n + 1, size + p.stat().st_size)
    for ext, (n, size) in sorted(totals.items(), key=lambda kv: -kv[1][1]):
        print(f"{ext or '(sem)':8} {n:5} arquivos {size / 1e6:8.2f} MB")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify")
    sub.add_parser("names").add_argument("--apply", action="store_true")
    organize = sub.add_parser("organize")
    organize.add_argument("inbox", type=Path)
    organize.add_argument("--apply", action="store_true")
    sub.add_parser("duplicates")
    sub.add_parser("report")
    args = parser.parse_args()
    sys.exit(globals()[f"cmd_{args.cmd}"](args))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Unit & package verification tests for gizlet/openbryo-nv (Python 3.9+ stdlib)."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import pack  # noqa: E402


def match_detect_rules(root: Path, rules: list[dict]) -> list[tuple[int, Path]]:
    hits: list[tuple[int, Path]] = []
    for cand in [root, *root.rglob("*")]:
        if not cand.is_dir():
            continue
        rel_depth = 0 if cand == root else len(cand.relative_to(root).parts)
        if rel_depth > 5:
            continue
        for idx, rule in enumerate(rules):
            dirs = [d.casefold() for d in rule.get("dirs", [])]
            if dirs and cand.name.casefold() not in dirs:
                continue
            files = rule.get("files", [])
            if not all((cand / f).is_file() for f in files):
                continue
            ok = True
            for chk in rule.get("checks", []):
                fp = cand / chk["file"]
                sz = fp.stat().st_size
                if "min_bytes" in chk and sz < chk["min_bytes"]:
                    ok = False
                    break
                if "equals" in chk:
                    raw = fp.read_bytes()
                    off = chk.get("offset", 0)
                    want = chk["equals"].encode("utf-8")
                    if raw[off : off + len(want)] != want:
                        ok = False
                        break
            if ok:
                mount_src = cand / rule["root"] if "root" in rule else cand
                hits.append((idx, mount_src))
                break
    return hits


def verify_gzl(gzl_path: Path) -> None:
    with zipfile.ZipFile(gzl_path, "r") as zf:
        names = set(zf.namelist())
        assert names == {"CHECKSUMS", "NOTICE.md", "icon.png", "manifest.json"}, f"Unexpected entries: {names}"
        for info in zf.infolist():
            assert info.file_size < (1 << 32), f"ZIP64 entry: {info.filename}"
            assert not info.filename.startswith("Data/") and info.filename != "Data"

        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        assert manifest["schema"] == 5
        assert manifest["kind"] == "app"
        assert manifest["id"] == "io.gizlet.openbryo-nv"
        assert manifest["category"] == "game"
        assert manifest["platform"] == "port"
        assert manifest["runner"] == "github.com/gizlet/openbryo"
        assert manifest["entry"] == "Data/.openbryo/pack.json"
        assert manifest["icon"] == "icon.png"
        assert "hosted" not in manifest
        assert "subcategories" not in manifest

        assets = manifest["assets"]
        assert len(assets) == 1
        a = assets[0]
        assert a["name"] == "gamedata"
        assert a["mount"] == "Data"
        assert a["kind"] == "dir"
        assert a["download"] is False
        assert a["required"] is True
        assert "size" not in a and "sha256" not in a
        assert len(a["detect"]) == 3

        chk_lines = zf.read("CHECKSUMS").decode("utf-8").strip().splitlines()
        assert len(chk_lines) == 3
        for line in chk_lines:
            digest, rel = line.split("  ", 1)
            got = hashlib.sha256(zf.read(rel)).hexdigest()
            assert got == digest, f"CHECKSUMS mismatch for {rel}"


class TestOpenBryoNvPackaging(unittest.TestCase):
    GZL_PATH: Path | None = None

    def test_gizlet_toml_valid(self) -> None:
        doc = pack.load_toml(REPO_ROOT / "gizlet.toml")
        pack.validate_gizlet_toml(doc, REPO_ROOT)

    def test_controller_guide(self) -> None:
        doc = pack.load_toml(REPO_ROOT / "gizlet.toml")
        controls = {c['button']: c for c in doc['controls']}
        for button, expected in {
            'l': ('L1', 'L2', 'L3'), 'r': ('R1', 'R2', 'R3'),
            'dpad': ('ammo', 'weapons'), 'select': ('quests', 'Select + Start'),
            'start': ('save', 'wait'),
        }.items():
            for token in expected:
                self.assertIn(token, controls[button]['action'])
            for lang in ('zh-CN', 'zh-TW'):
                self.assertTrue(controls[button]['actions'][lang].strip())
        self.assertNotIn('move', controls['dpad']['action'].lower())
        self.assertIn('退出', controls['select']['actions']['zh-CN'])
        self.assertIn('R2 开火', controls['r']['actions']['zh-CN'])
        self.assertIn('L2 瞄准', controls['l']['actions']['zh-CN'])

    def test_pack_roundtrip_and_determinism(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d1 = Path(td) / "a"
            d2 = Path(td) / "b"
            p1 = pack.write_gzl(REPO_ROOT, d1)[0]
            p2 = pack.write_gzl(REPO_ROOT, d2)[0]
            self.assertEqual(p1.read_bytes(), p2.read_bytes())
            verify_gzl(p1)

    def test_detect_packed_standalone_and_raw_installs(self) -> None:
        doc = pack.load_toml(REPO_ROOT / "gizlet.toml")
        rules = doc["assets"][0]["detect"]
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            # 1. Packed standalone (like TF2 ports/fallout-new-vegas)
            p_packed = td / "ports/fallout-new-vegas/.openbryo"
            p_packed.mkdir(parents=True)
            (p_packed / "pack.json").write_text("{}", encoding="utf-8")
            (p_packed / "index.obidx").write_bytes(b"OBIDX")
            hits = match_detect_rules(td / "ports", rules)
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0][0], 0)
            self.assertEqual(hits[0][1], td / "ports/fallout-new-vegas")

            # 2. Full Steam install (Fallout New Vegas/Data/FalloutNV.esm)
            p_steam = td / "steam/Fallout New Vegas/Data"
            p_steam.mkdir(parents=True)
            (p_steam / "FalloutNV.esm").write_bytes(b"TES4" + b"\x00" * 1_000_000)
            hits2 = match_detect_rules(td / "steam", rules)
            self.assertEqual(len(hits2), 1)
            self.assertEqual(hits2[0][0], 1)
            self.assertEqual(hits2[0][1], p_steam)

            # 3. Bare Data copied to fnv/
            p_bare = td / "bare/fnv"
            p_bare.mkdir(parents=True)
            (p_bare / "FalloutNV.esm").write_bytes(b"TES4" + b"\x00" * 1_000_000)
            hits3 = match_detect_rules(td / "bare", rules)
            self.assertEqual(len(hits3), 1)
            self.assertEqual(hits3[0][0], 2)
            self.assertEqual(hits3[0][1], p_bare)

    def test_optional_gzl_artifact(self) -> None:
        if self.GZL_PATH is not None:
            verify_gzl(self.GZL_PATH)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gzl", type=Path, default=None)
    args, rest = ap.parse_known_args()
    TestOpenBryoNvPackaging.GZL_PATH = args.gzl
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestOpenBryoNvPackaging)
    res = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())

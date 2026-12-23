#!/usr/bin/env python3
"""Validate sound_theme.script against script_sound.ltx and NPC snd_config.

Read-only check.  Catches the class of mistakes that otherwise fail silently
at runtime:

  * theme has no matching _rnd/_seq/_single section in script_sound.ltx
  * a themed section has malformed rows / duplicate keys
  * _seq and _single share one into_id and must not both exist for a theme
  * prefetch_voice_prefixes diverges from <snd_config> in character XMLs
  * orphaned themed sections are reported as warnings for review
  * animation sound references (state_mgr_animation_list) point at missing themes
  * config snd/snd_* fields point at missing themes or ph_snd_themes keys

Run from any directory:

    python OLR/tools/scripts_audit/validate_sound_themes.py
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import GAMEDATA, SCRIPTS, read_text  # noqa: E402

THEME_SECTION_SUFFIXES = ("_rnd", "_seq", "_single")
TYPES_RE = re.compile(r"\btypes\s*=\s*\{")
NESTED_THEME_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\{\s*min_snd")


def parse_sound_theme_table(path: Path) -> tuple[dict[str, list[str]], dict[str, str], list[str], list[str]]:
    text, _ = read_text(path)
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^theme\s*=\s*\{\s*$", line):
            start = i
            break
    if start is None:
        raise RuntimeError(f"cannot find theme table in {path}")

    entries: dict[str, list[str]] = {}
    current: str | None = None
    for line in lines[start + 1 :]:
        if re.match(r"^\}\s*$", line):
            break
        m = re.match(r"^\t([A-Za-z_][A-Za-z0-9_]*)\s*=\s*\{", line)
        if m:
            current = m.group(1)
            entries[current] = [line]
            continue
        if current is not None:
            entries[current].append(line)

    leaf: dict[str, str] = {}
    errors: list[str] = []
    for name, block in entries.items():
        block_text = "\n".join(block)
        if TYPES_RE.search(block_text):
            nested = NESTED_THEME_RE.findall(block_text)
            if not nested:
                errors.append(f"theme container {name!r} has types but no min_snd leaf keys")
            for leaf_name in nested:
                leaf[leaf_name] = name
        else:
            leaf[name] = name

    prefetch: list[str] = []
    m = re.search(r"local\s+prefetch_voice_prefixes\s*=\s*\{(.*?)\n\}", text, re.S)
    if m:
        for s in re.findall(r'"([^"]+)"', m.group(1)):
            prefetch.append(s.replace("\\\\", "\\").lower())
    else:
        errors.append("prefetch_voice_prefixes table not found in sound_theme.script")

    return entries, leaf, prefetch, errors


def parse_script_sound(path: Path):
    text, _ = read_text(path)
    sections: dict[str, dict] = {}
    current: str | None = None
    errors: list[str] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith(";"):
            continue
        m = re.match(r"^\s*\[([^\]]+)\]", line)
        if m:
            current = m.group(1).strip()
            sections.setdefault(current, {"rows": [], "dups": []})
            continue
        if current is None:
            errors.append(f"script_sound.ltx:{lineno}: content outside section: {stripped!r}")
            continue
        if "=" not in line:
            errors.append(f"script_sound.ltx:{lineno}: line without '=': {stripped!r}")
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        sec = sections[current]
        for prev_lineno, prev_value in sec["rows"]:
            if prev_value[0] == key:
                sec["dups"].append((lineno, key, prev_lineno, value))
        sec["rows"].append((lineno, (key, value)))
    return sections, errors


def collect_xml_prefixes() -> set[str]:
    prefixes: set[str] = set()
    cfg = GAMEDATA / "config"
    if not cfg.exists():
        return prefixes
    for path in cfg.rglob("*.xml"):
        text, _ = read_text(path)
        for m in re.finditer(r"<snd_config>\s*([^<]+?)\s*</snd_config>", text):
            p = m.group(1).strip().replace("/", "\\").lower()
            if p and not p.endswith("\\"):
                p += "\\"
            prefixes.add(p)
    return prefixes


def collect_ph_themes(theme_path: Path) -> set[str]:
    text, _ = read_text(theme_path)
    result: set[str] = set()
    for line in text.splitlines():
        if line.lstrip().startswith("--"):
            continue
        for m in re.finditer(r"""ph_snd_themes\[\s*["']([^"']+)["']\s*\]""", line):
            result.add(m.group(1))
    return result


def check_animation_theme_refs(theme_names: set[str]) -> list[str]:
    path = SCRIPTS / "state_mgr_animation_list.script"
    if not path.exists():
        return []
    text, _ = read_text(path)
    errors: list[str] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        code = line.split("--", 1)[0]
        for m in re.finditer(r'\{\s*s\s*=\s*"([^"]+)"\s*\}', code):
            value = m.group(1)
            if value not in theme_names:
                errors.append(
                    f"state_mgr_animation_list.script:{lineno}: sound action references unknown theme {value!r}"
                )
        for m in re.finditer(r'\binto_music\s*=\s*"([^"]+)"', code):
            value = m.group(1)
            if value not in theme_names:
                errors.append(
                    f"state_mgr_animation_list.script:{lineno}: into_music references unknown theme {value!r}"
                )
    return errors


def check_config_sound_refs(theme_names: set[str], ph_themes: set[str]) -> list[str]:
    cfg = GAMEDATA / "config"
    if not cfg.exists():
        return []
    errors: list[str] = []
    door_gate_fields = {"snd_init", "snd_open_start", "snd_close_start", "snd_close_stop"}
    for path in sorted(cfg.rglob("*.ltx")):
        text, _ = read_text(path)
        section: str | None = None
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if not stripped or stripped.startswith(";"):
                continue
            m = re.match(r"^\[([^\]]+)\]", stripped)
            if m:
                section = m.group(1).strip().split(":", 1)[0].strip()
                continue
            if section is None or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.split(";", 1)[0].strip()
            if not value:
                continue
            rel = path.relative_to(GAMEDATA)
            if key == "snd":
                if section.startswith(("ph_sound", "ph_idle")):
                    if value not in ph_themes:
                        errors.append(
                            f"{rel}:{lineno}: [{section}] snd={value!r} is not in ph_snd_themes"
                        )
                elif section.startswith("remark"):
                    if value not in theme_names:
                        errors.append(
                            f"{rel}:{lineno}: [{section}] snd={value!r} is not a registered theme"
                        )
            elif section.startswith(("ph_door", "ph_gate")) and key in door_gate_fields:
                if value not in ph_themes:
                    errors.append(
                        f"{rel}:{lineno}: [{section}] {key}={value!r} is not in ph_snd_themes"
                    )
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = ap.parse_args()

    theme_path = SCRIPTS / "sound_theme.script"
    sound_path = GAMEDATA / "config" / "misc" / "script_sound.ltx"
    if not theme_path.exists() or not sound_path.exists():
        print(f"FAIL: missing {theme_path} or {sound_path}")
        return 1

    entries, leaf_themes, prefetch_prefixes, parse_errors = parse_sound_theme_table(theme_path)
    sections, ltx_errors = parse_script_sound(sound_path)
    errors = list(parse_errors) + list(ltx_errors)
    warnings: list[str] = []

    for name in sorted(leaf_themes):
        present = [s for s in THEME_SECTION_SUFFIXES if name + s in sections]
        if not present:
            errors.append(f"theme {name!r} has no matching section ({name}_rnd/_seq/_single)")
        if "_seq" in present and "_single" in present:
            errors.append(f"theme {name!r} has both _seq and _single; they share into_id")
        if "_rnd" in present and "_seq" in present:
            warnings.append(f"theme {name!r} has both _rnd and _seq (seq takes priority in play_sound)")

    for sec_name, sec in sections.items():
        suffix = next((s for s in THEME_SECTION_SUFFIXES if sec_name.endswith(s)), None)
        if suffix is None:
            continue
        base = sec_name[: -len(suffix)]
        if base not in leaf_themes:
            warnings.append(f"orphan themed section [{sec_name}] (no active theme key {base!r})")
            continue
        for lineno, key, prev_lineno, value in sec["dups"]:
            errors.append(
                f"script_sound.ltx:{lineno}: duplicate key {key!r} in [{sec_name}] "
                f"(first at line {prev_lineno}, value {value!r})"
            )
        for lineno, (key, value) in sec["rows"]:
            if not re.match(r"^[01],\s*\S", value):
                errors.append(
                    f"script_sound.ltx:{lineno}: malformed themed row in [{sec_name}] "
                    f"{key!r} = {value!r} (expected 0,path or 1,path)"
                )

    xml_prefixes = collect_xml_prefixes()
    prefetch_set = set(prefetch_prefixes)
    for p in sorted(xml_prefixes - prefetch_set):
        errors.append(f"prefetch_voice_prefixes is missing XML snd_config prefix {p!r}")
    for p in sorted(prefetch_set - xml_prefixes):
        warnings.append(f"prefetch_voice_prefixes has unused prefix {p!r}")

    theme_names = set(entries) | set(leaf_themes)
    ph_themes = collect_ph_themes(theme_path)
    errors.extend(check_animation_theme_refs(theme_names))
    errors.extend(check_config_sound_refs(theme_names, ph_themes))

    print(
        f"sound themes: top-level={len(entries)} leaf={len(leaf_themes)} "
        f"sections={len(sections)} ph={len(ph_themes)} xml_prefixes={len(xml_prefixes)}"
    )
    if warnings:
        print(f"WARNINGS: {len(warnings)}")
        for w in warnings:
            print("  WARN", w)
    if errors:
        print(f"ERRORS: {len(errors)}")
        for e in errors:
            print("  FAIL", e)
        if args.strict or errors:
            return 1
    if args.strict and warnings:
        return 1
    print("OK: sound themes match script_sound.ltx and voice-prefix prefetch list")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Parsea partidas descomprimidas del mod Multiplayer de RimWorld (world/ y maps/)
para extraer los colonos (Pawn) de una facción específica (por defecto, la de
"elamigos"), ignorando bloques largos en Base64 o datos binarios internos.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

# Bytes de control no válidos en XML 1.0 (permite \t, \n, \r).
INVALID_XML_BYTES_RE = re.compile(rb"[\x00-\x08\x0b\x0c\x0e-\x1f]")

# Etiquetas conocidas de RimWorld con datos comprimidos en Base64 (zlib/deflate).
COMPRESSED_TAG_RE = re.compile(
    r"<([A-Za-z0-9_]*(?:Deflate|Base64))(?:\s[^>]*)?>.*?</\1>",
    re.DOTALL,
)

# Heurística genérica para cualquier bloque hoja largo que parezca Base64/binario
# (sin espacios ni '<', y compuesto mayoritariamente por alfabeto Base64).
BASE64_CHAR_RE = re.compile(r"^[A-Za-z0-9+/=_\r\n]+$")
LEAF_TAG_RE = re.compile(
    r"<([A-Za-z0-9_]+)(?:\s[^>]*)?>([^<]{512,})</\1>",
    re.DOTALL,
)

# Clases de hediff consideradas prótesis, implantes, biónicos o mejoras.
BIONIC_CLASSES = {
    "Hediff_AddedPart",
    "Hediff_Implant",
    "Hediff_Mechlink",
    "Hediff_Psylink",
    "Hediff_Level",
}

# Clases de hediff que representan daño o estado transitorio (no biónicos).
IGNORED_HEDIFF_CLASSES = {
    "Hediff_Injury",
    "Hediff_MissingPart",
    "Hediff_Addiction",
    "Hediff_ChemicalDependency",
    "HediffWithComps",
}

PASSION_LABELS = {
    "Minor": "Minor (*)",
    "Major": "Major (**)",
}


def normalize_text(value: str) -> str:
    """Normaliza texto para comparaciones insensibles a tildes, espacios y mayúsculas."""
    normalized = unicodedata.normalize("NFKD", value or "")
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]", "", ascii_only.lower())


def clean_xml_bytes(raw: bytes, min_b64_len: int = 512) -> tuple[str, dict[str, int]]:
    """Elimina bytes binarios, bloques *Deflate/*Base64 y cadenas Base64 largas.

    Devuelve el texto XML limpio y un diccionario con estadísticas de lo ignorado.
    """
    stats = {"binary_bytes_removed": 0, "compressed_tags_skipped": 0, "b64_tags_skipped": 0}

    cleaned_bytes, n_ctrl = INVALID_XML_BYTES_RE.subn(b"", raw)
    stats["binary_bytes_removed"] = n_ctrl

    # Recorta posibles encabezados o colas binarias fuera de la raíz XML.
    first_lt = cleaned_bytes.find(b"<")
    last_gt = cleaned_bytes.rfind(b">")
    if first_lt > 0:
        stats["binary_bytes_removed"] += first_lt
        cleaned_bytes = cleaned_bytes[first_lt:]
        last_gt = cleaned_bytes.rfind(b">")
    if last_gt != -1 and last_gt < len(cleaned_bytes) - 1:
        stats["binary_bytes_removed"] += len(cleaned_bytes) - 1 - last_gt
        cleaned_bytes = cleaned_bytes[: last_gt + 1]

    text = cleaned_bytes.decode("utf-8-sig", errors="ignore")

    def replace_compressed(match: re.Match[str]) -> str:
        stats["compressed_tags_skipped"] += 1
        tag = match.group(1)
        return f"<{tag}/>"

    text = COMPRESSED_TAG_RE.sub(replace_compressed, text)

    def replace_long_b64(match: re.Match[str]) -> str:
        tag, content = match.group(1), match.group(2)
        if len(content) >= min_b64_len and BASE64_CHAR_RE.match(content):
            stats["b64_tags_skipped"] += 1
            return f"<{tag}/>"
        return match.group(0)

    text = LEAF_TAG_RE.sub(replace_long_b64, text)
    return text, stats


def load_xml_file(path: Path, min_b64_len: int = 512) -> tuple[ET.Element, dict[str, int]]:
    """Lee un archivo *_save, limpia datos binarios/Base64 y devuelve su raíz XML."""
    raw = path.read_bytes()
    cleaned_text, stats = clean_xml_bytes(raw, min_b64_len=min_b64_len)
    root = ET.fromstring(cleaned_text)
    return root, stats


def discover_save_files(root_dir: Path) -> list[Path]:
    """Localiza los archivos tipo *_save dentro de world/ y maps/."""
    files: list[Path] = []
    for folder in ("world", "maps"):
        subdir = root_dir / folder
        if not subdir.is_dir():
            continue
        for candidate in sorted(subdir.iterdir()):
            if candidate.is_file() and candidate.name.endswith("_save"):
                files.append(candidate)
    return files


def extract_factions(world_root: ET.Element) -> list[dict[str, str]]:
    """Extrae la lista de facciones desde world/000_save."""
    factions: list[dict[str, str]] = []
    for li in world_root.findall(".//allFactions/li"):
        load_id = li.findtext("loadID")
        if load_id is None:
            continue
        factions.append(
            {
                "ref": f"Faction_{load_id}",
                "loadID": load_id,
                "def": li.findtext("def") or "",
                "name": li.findtext("name") or "",
                "leader": li.findtext("leader") or "",
            }
        )
    return factions


def resolve_target_faction(
    factions: list[dict[str, str]], query: str
) -> dict[str, str] | None:
    """Resuelve la facción por ID ('Faction_19' o '19') o por nombre parcial ('elamigos')."""
    q_norm = normalize_text(query)

    # 1. Coincidencia exacta por referencia o loadID.
    for fac in factions:
        if query.strip() in (fac["ref"], fac["loadID"]):
            return fac
        if normalize_text(fac["ref"]) == q_norm:
            return fac

    # 2. Coincidencia exacta o parcial por nombre normalizado.
    for fac in factions:
        if normalize_text(fac["name"]) == q_norm:
            return fac
    for fac in factions:
        if q_norm and q_norm in normalize_text(fac["name"]):
            return fac

    return None


def extract_ideo_roles(world_root: ET.Element) -> dict[str, list[str]]:
    """Mapea Thing_<id> -> lista de roles de ideología asignados."""
    role_map: dict[str, list[str]] = {}
    for ideo in world_root.findall(".//ideos/li"):
        ideo_name = ideo.findtext("name") or "Ideología"
        for precept in ideo.findall("./precepts/li"):
            pdef = precept.findtext("def") or ""
            if "Role" not in pdef:
                continue
            pname = precept.findtext("name") or pdef
            xml_blob = ET.tostring(precept, encoding="unicode")
            for ref in set(re.findall(r"Thing_[A-Za-z0-9_]+", xml_blob)):
                role_map.setdefault(ref, []).append(f"{pname} ({ideo_name})")
    return role_map


def extract_settlement_info(world_root: ET.Element) -> dict[str, dict[str, str]]:
    """Mapea WorldObject_<id> -> metadatos de asentamiento."""
    result: dict[str, dict[str, str]] = {}
    for wo in world_root.findall(".//worldObjects/worldObjects/li"):
        wo_id = wo.findtext("ID")
        if not wo_id:
            continue
        result[f"WorldObject_{wo_id}"] = {
            "def": wo.findtext("def") or "",
            "name": wo.findtext("name") or "",
            "faction": wo.findtext("faction") or "",
        }
    return result


def parse_name(pawn: ET.Element) -> tuple[str, str]:
    """Devuelve (nombre_completo, apodo)."""
    name_el = pawn.find("name")
    if name_el is None:
        return (pawn.findtext("id") or "Sin nombre", "")
    first = (name_el.findtext("first") or "").strip()
    nick = (name_el.findtext("nick") or "").strip()
    last = (name_el.findtext("last") or "").strip()

    parts: list[str] = []
    if first:
        parts.append(first)
    if nick and nick != first and nick != last:
        parts.append(f'"{nick}"')
    if last:
        parts.append(last)
    full = " ".join(parts).strip() or nick or (pawn.findtext("id") or "Sin nombre")
    return full, nick


def parse_items(container: ET.Element | None) -> list[dict[str, Any]]:
    """Extrae armas o piezas de armadura/ropa desde innerList/li."""
    if container is None:
        return []
    items: list[dict[str, Any]] = []
    for item in container.findall("li"):
        item_def = item.findtext("def")
        if not item_def:
            continue
        entry: dict[str, Any] = {"def": item_def}
        stuff = item.findtext("stuff")
        quality = item.findtext("quality")
        health = item.findtext("health")
        if stuff:
            entry["stuff"] = stuff
        if quality:
            entry["quality"] = quality
        if health:
            entry["health"] = int(health) if health.isdigit() else health
        items.append(entry)
    return items


def parse_skills(pawn: ET.Element) -> list[dict[str, Any]]:
    """Extrae habilidades, nivel y pasión."""
    skills: list[dict[str, Any]] = []
    for sk in pawn.findall("./skills/skills/li"):
        sdef = sk.findtext("def")
        if not sdef:
            continue
        level_raw = sk.findtext("level")
        level = int(level_raw) if level_raw and level_raw.isdigit() else 0
        passion = sk.findtext("passion") or "None"
        skills.append(
            {
                "def": sdef,
                "level": level,
                "passion": passion,
            }
        )
    return skills


def parse_traits(pawn: ET.Element) -> list[dict[str, Any]]:
    """Extrae rasgos (traits) y grado si aplica."""
    traits: list[dict[str, Any]] = []
    for tr in pawn.findall("./story/traits/allTraits/li"):
        tdef = tr.findtext("def")
        if not tdef:
            continue
        degree_raw = tr.findtext("degree")
        degree = int(degree_raw) if degree_raw and degree_raw.lstrip("-").isdigit() else 0
        traits.append({"def": tdef, "degree": degree})
    return traits


def parse_hediffs(pawn: ET.Element) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Separa los hediffs relevantes en (biónicos/implantes, poderes_de_hediff)."""
    bionics: list[dict[str, Any]] = []
    hediff_powers: list[dict[str, Any]] = []

    for h in pawn.findall("./healthTracker/hediffSet/hediffs/li"):
        hclass = h.attrib.get("Class", "")
        hdef = h.findtext("def")
        if not hdef:
            continue

        part_idx = h.findtext("part/index")
        level_raw = h.findtext("level")
        level = int(level_raw) if level_raw and level_raw.isdigit() else None

        if hclass in BIONIC_CLASSES:
            entry: dict[str, Any] = {"def": hdef, "class": hclass}
            if level is not None:
                entry["level"] = level
            if part_idx is not None:
                entry["part_index"] = int(part_idx) if part_idx.isdigit() else part_idx
            bionics.append(entry)

            if hclass == "Hediff_Psylink":
                lvl_txt = f"Nivel {level}" if level is not None else "activo"
                hediff_powers.append({"type": "Psylink", "def": hdef, "detail": lvl_txt})
            elif hclass == "Hediff_Mechlink":
                hediff_powers.append({"type": "Mechlink", "def": hdef, "detail": "Mecanitor"})
        elif hdef in ("Ghoul", "Regeneration"):
            hediff_powers.append({"type": "AnomalyHediff", "def": hdef, "detail": ""})
        elif hclass not in IGNORED_HEDIFF_CLASSES:
            # No incluir enfermedades/lesiones comunes como biónicos; se ignoran.
            continue

    return bionics, hediff_powers


def parse_powers(pawn: ET.Element, hediff_powers: list[dict[str, Any]]) -> dict[str, Any]:
    """Agrupa habilidades/psicompoderes, permisos, psylink/mechlink, genes y creepjoiner."""
    abilities: list[dict[str, str]] = []
    for ab in pawn.findall("./abilities/abilities/li"):
        adef = ab.findtext("def")
        if adef:
            aclass = ab.attrib.get("Class", "Ability")
            abilities.append({"def": adef, "class": aclass})

    for ab in pawn.findall("./royalty/abilities/li"):
        adef = ab.findtext("def")
        if adef and not any(x["def"] == adef for x in abilities):
            abilities.append({"def": adef, "class": "RoyaltyAbility"})

    permits = [
        p.findtext("def") or ""
        for p in pawn.findall("./royalty/permits/li")
        if p.findtext("def")
    ]

    creepjoiner_info: dict[str, str] = {}
    cj = pawn.find("creepjoiner")
    if cj is not None and cj.attrib.get("IsNull") != "True":
        for field in ("form", "benefit", "downside", "rejection", "aggressive"):
            val = cj.findtext(field)
            if val:
                creepjoiner_info[field] = val

    xenotype = pawn.findtext("./genes/xenotype") or ""
    xenogenes = [
        g.findtext("def") or ""
        for g in pawn.findall("./genes/xenogenes/li")
        if g.findtext("def")
    ]

    return {
        "abilities": abilities,
        "royalty_permits": permits,
        "special_hediffs": hediff_powers,
        "creepjoiner": creepjoiner_info,
        "xenotype": xenotype,
        "xenogenes": xenogenes,
    }


def parse_pawn(
    pawn: ET.Element,
    source_file: str,
    location_label: str,
    status: str,
    ideo_roles: dict[str, list[str]],
    leader_ref: str,
) -> dict[str, Any]:
    """Construye el diccionario completo de información de un Pawn."""
    pawn_id = pawn.findtext("id") or ""
    thing_ref = f"Thing_{pawn_id}" if pawn_id else ""
    full_name, nick = parse_name(pawn)
    kind_def = pawn.findtext("kindDef") or ""
    pawn_def = pawn.findtext("def") or ""

    quest_tags = [q.text for q in pawn.findall("./questTags/li") if q.text]
    is_refugee = kind_def == "Refugee" and any("lodger" in t.lower() for t in quest_tags)

    custom_title = pawn.findtext("./story/title") or ""
    childhood = pawn.findtext("./story/childhood") or ""
    adulthood = pawn.findtext("./story/adulthood") or ""

    royalty_titles = [
        {
            "def": t.findtext("def") or "",
            "faction": t.findtext("faction") or "",
        }
        for t in pawn.findall("./royalty/titles/li")
        if t.findtext("def")
    ]

    assigned_ideo_roles = ideo_roles.get(thing_ref, [])
    is_faction_leader = bool(thing_ref and thing_ref == leader_ref)

    bionics, hediff_powers = parse_hediffs(pawn)
    powers = parse_powers(pawn, hediff_powers)

    role_parts: list[str] = []
    if is_faction_leader:
        role_parts.append("Líder de facción")
    if custom_title:
        role_parts.append(custom_title)
    if assigned_ideo_roles:
        role_parts.extend(assigned_ideo_roles)
    for rt in royalty_titles:
        role_parts.append(f"Realeza: {rt['def']}")
    if is_refugee:
        role_parts.append("Refugiado temporal (misión)")

    return {
        "id": pawn_id,
        "name": full_name,
        "nick": nick,
        "def": pawn_def,
        "kindDef": kind_def,
        "status": status,
        "is_refugee": is_refugee,
        "source_file": source_file,
        "location": location_label,
        "role": {
            "summary": " | ".join(role_parts) if role_parts else "(sin título asignado)",
            "custom_title": custom_title,
            "is_faction_leader": is_faction_leader,
            "ideo_roles": assigned_ideo_roles,
            "royalty_titles": royalty_titles,
            "childhood": childhood,
            "adulthood": adulthood,
        },
        "skills": parse_skills(pawn),
        "weapons": parse_items(pawn.find("./equipment/equipment/innerList")),
        "armor": parse_items(pawn.find("./apparel/wornApparel/innerList")),
        "powers": powers,
        "traits": parse_traits(pawn),
        "bionics": bionics,
        "quest_tags": quest_tags,
    }


def extract_pawns_from_map(
    map_root: ET.Element,
    source_file: str,
    target_faction_ref: str,
    ideo_roles: dict[str, list[str]],
    leader_ref: str,
    settlements: dict[str, dict[str, str]],
    include_non_human: bool,
) -> list[dict[str, Any]]:
    """Extrae los pawns de la facción objetivo desde un archivo maps/*_save."""
    map_uid = map_root.findtext("uniqueID") or "?"
    parent_ref = map_root.findtext("mapInfo/parent") or ""
    parent_info = settlements.get(parent_ref, {})
    location = f"Mapa {map_uid}"
    if parent_info.get("name"):
        location += f" ({parent_info['name']})"
    elif parent_ref:
        location += f" ({parent_ref})"

    found: list[dict[str, Any]] = []
    for elem in map_root.iter("thing"):
        if elem.attrib.get("Class") != "Pawn":
            continue
        if elem.findtext("faction") != target_faction_ref:
            continue
        pdef = elem.findtext("def") or ""
        if not include_non_human and pdef not in ("Human", "CreepJoiner"):
            continue
        found.append(
            parse_pawn(
                elem,
                source_file=source_file,
                location_label=location,
                status="En mapa",
                ideo_roles=ideo_roles,
                leader_ref=leader_ref,
            )
        )
    return found


def extract_pawns_from_world(
    world_root: ET.Element,
    source_file: str,
    target_faction_ref: str,
    ideo_roles: dict[str, list[str]],
    leader_ref: str,
    include_non_human: bool,
) -> list[dict[str, Any]]:
    """Extrae pawns de la facción objetivo en <worldPawns> (vivos, mothballed, muertos)."""
    sections = (
        ("pawnsAlive", "Mundo (vivo)"),
        ("pawnsMothballed", "Mundo (en espera/mothballed)"),
        ("pawnsDead", "Fallecido"),
    )
    found: list[dict[str, Any]] = []
    for section_tag, status_label in sections:
        container = world_root.find(f".//worldPawns/{section_tag}")
        if container is None:
            continue
        for elem in container.findall("li"):
            if elem.findtext("faction") != target_faction_ref:
                continue
            pdef = elem.findtext("def") or ""
            if not include_non_human and pdef not in ("Human", "CreepJoiner"):
                continue
            found.append(
                parse_pawn(
                    elem,
                    source_file=source_file,
                    location_label=f"world:{section_tag}",
                    status=status_label,
                    ideo_roles=ideo_roles,
                    leader_ref=leader_ref,
                )
            )
    return found


def format_item(item: dict[str, Any]) -> str:
    """Formatea un arma o pieza de ropa en texto breve."""
    extras: list[str] = []
    if item.get("stuff"):
        extras.append(item["stuff"])
    if item.get("quality"):
        extras.append(item["quality"])
    if item.get("health") is not None:
        extras.append(f"HP:{item['health']}")
    return f"{item['def']} ({', '.join(extras)})" if extras else item["def"]


def format_powers(powers: dict[str, Any]) -> str:
    """Formatea poderes, habilidades, psicompoderes, creepjoiner y xenotipo."""
    parts: list[str] = []
    if powers.get("xenotype") and powers["xenotype"] != "Baseliner":
        parts.append(f"Xenotipo: {powers['xenotype']}")
    if powers.get("xenogenes"):
        parts.append("Xenogenes: " + ", ".join(powers["xenogenes"]))
    for sh in powers.get("special_hediffs", []):
        detail = f" ({sh['detail']})" if sh.get("detail") else ""
        parts.append(f"{sh['def']}{detail}")
    for ab in powers.get("abilities", []):
        prefix = "Psycast" if ab["class"] == "Psycast" else ab["class"]
        parts.append(f"[{prefix}] {ab['def']}")
    if powers.get("royalty_permits"):
        parts.append("Permisos: " + ", ".join(powers["royalty_permits"]))
    cj = powers.get("creepjoiner") or {}
    if cj:
        cj_txt = ", ".join(f"{k}={v}" for k, v in cj.items() if k in ("form", "benefit", "downside"))
        if cj_txt:
            parts.append(f"CreepJoiner({cj_txt})")
    return "; ".join(parts) if parts else "Ninguno"


def format_bionics(bionics: list[dict[str, Any]]) -> str:
    """Formatea la lista de biónicos, prótesis e implantes."""
    if not bionics:
        return "Ninguno"
    chunks: list[str] = []
    for b in bionics:
        meta: list[str] = []
        if b.get("level") is not None:
            meta.append(f"nv.{b['level']}")
        if b.get("part_index") is not None:
            meta.append(f"parte #{b['part_index']}")
        chunks.append(f"{b['def']} ({', '.join(meta)})" if meta else b["def"])
    return ", ".join(chunks)


def format_traits(traits: list[dict[str, Any]]) -> str:
    if not traits:
        return "Ninguno"
    out: list[str] = []
    for t in traits:
        if t.get("degree"):
            out.append(f"{t['def']} ({t['degree']:+d})")
        else:
            out.append(t["def"])
    return ", ".join(out)


def format_skills_compact(skills: list[dict[str, Any]]) -> str:
    if not skills:
        return "Sin datos"
    parts: list[str] = []
    for s in skills:
        star = ""
        if s["passion"] == "Minor":
            star = "*"
        elif s["passion"] == "Major":
            star = "**"
        parts.append(f"{s['def']}:{s['level']}{star}")
    return " | ".join(parts)


def print_report(faction: dict[str, str], pawns: list[dict[str, Any]], stats: dict[str, int]) -> None:
    """Imprime un informe legible en consola."""
    print(f"Facción: {faction['name']} ({faction['ref']}, def={faction['def']})")
    print(
        "Limpieza aplicada: "
        f"{stats['compressed_tags_skipped']} etiquetas *Deflate/*Base64 ignoradas, "
        f"{stats['b64_tags_skipped']} bloques Base64 largos ignorados, "
        f"{stats['binary_bytes_removed']} bytes binarios eliminados."
    )
    print(f"Total de pawns encontrados: {len(pawns)}\n")

    colonists = [p for p in pawns if p["status"] == "En mapa" and not p["is_refugee"]]
    refugees = [p for p in pawns if p["status"] == "En mapa" and p["is_refugee"]]
    world_others = [p for p in pawns if p["status"] != "En mapa"]

    def dump_group(title: str, group: list[dict[str, Any]]) -> None:
        if not group:
            return
        print(f"=== {title} ({len(group)}) ===")
        for p in group:
            print(f"\n[{p['id']}] {p['name']} — {p['location']}")
            print(f"  Rol:        {p['role']['summary']}")
            print(
                f"  Trasfondo:  infancia={p['role']['childhood'] or '-'} | "
                f"adultez={p['role']['adulthood'] or '-'}"
            )
            print(f"  Habilidades:{' '}{format_skills_compact(p['skills'])}")
            weapons_txt = ", ".join(format_item(w) for w in p["weapons"]) or "Ninguna"
            armor_txt = ", ".join(format_item(a) for a in p["armor"]) or "Ninguna"
            print(f"  Armas:      {weapons_txt}")
            print(f"  Armadura:   {armor_txt}")
            print(f"  Poderes:    {format_powers(p['powers'])}")
            print(f"  Rasgos:     {format_traits(p['traits'])}")
            print(f"  Biónicos:   {format_bionics(p['bionics'])}")
        print()

    dump_group("COLONOS ACTIVOS", colonists)
    dump_group("REFUGIADOS TEMPORALES DE MISIÓN", refugees)
    dump_group("WORLD PAWNS (FUERA DE MAPA / FALLECIDOS)", world_others)


def write_csv(path: Path, pawns: list[dict[str, Any]]) -> None:
    """Exporta los colonos a CSV con columnas planas."""
    fieldnames = [
        "id",
        "name",
        "status",
        "is_refugee",
        "location",
        "source_file",
        "role",
        "childhood",
        "adulthood",
        "skills",
        "weapons",
        "armor",
        "powers",
        "traits",
        "bionics",
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for p in pawns:
            writer.writerow(
                {
                    "id": p["id"],
                    "name": p["name"],
                    "status": p["status"],
                    "is_refugee": p["is_refugee"],
                    "location": p["location"],
                    "source_file": p["source_file"],
                    "role": p["role"]["summary"],
                    "childhood": p["role"]["childhood"],
                    "adulthood": p["role"]["adulthood"],
                    "skills": format_skills_compact(p["skills"]),
                    "weapons": "; ".join(format_item(w) for w in p["weapons"]),
                    "armor": "; ".join(format_item(a) for a in p["armor"]),
                    "powers": format_powers(p["powers"]),
                    "traits": format_traits(p["traits"]),
                    "bionics": format_bionics(p["bionics"]),
                }
            )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Recorre world/ y maps/ de una partida Multiplayer de RimWorld y extrae "
            "los datos de los colonos (Pawn) de la facción indicada."
        )
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Carpeta raíz donde están world/ y maps/ (por defecto: carpeta del script).",
    )
    parser.add_argument(
        "--faction",
        default="elamigos",
        help="Nombre parcial o ID de facción (ej. 'elamigos' o 'Faction_19').",
    )
    parser.add_argument(
        "--include-world",
        action="store_true",
        help="Incluye también pawns fuera de mapa (pawnsAlive, pawnsMothballed, pawnsDead).",
    )
    parser.add_argument(
        "--include-refugees",
        action="store_true",
        default=True,
        help="Incluye refugiados temporales de misiones (.lodgers) asignados a la facción.",
    )
    parser.add_argument(
        "--no-refugees",
        action="store_false",
        dest="include_refugees",
        help="Excluye refugiados temporales de misiones (.lodgers).",
    )
    parser.add_argument(
        "--include-non-human",
        action="store_true",
        help="Incluye también animales, mecánicos y dríadas de la facción.",
    )
    parser.add_argument(
        "--min-b64-len",
        type=int,
        default=512,
        help="Longitud mínima para ignorar un bloque de texto estilo Base64.",
    )
    parser.add_argument(
        "--json",
        type=Path,
        default=None,
        help="Ruta opcional para guardar el resultado en JSON.",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=None,
        help="Ruta opcional para guardar el resultado en CSV.",
    )
    args = parser.parse_args()

    save_files = discover_save_files(args.root)
    if not save_files:
        print(f"No se encontraron archivos *_save en {args.root / 'world'} ni {args.root / 'maps'}.", file=sys.stderr)
        return 1

    world_files = [f for f in save_files if f.parent.name == "world"]
    map_files = [f for f in save_files if f.parent.name == "maps"]

    if not world_files:
        print("No se encontró ningún archivo *_save en world/ para resolver la facción.", file=sys.stderr)
        return 1

    total_stats = {"binary_bytes_removed": 0, "compressed_tags_skipped": 0, "b64_tags_skipped": 0}

    def merge_stats(st: dict[str, int]) -> None:
        for k, v in st.items():
            total_stats[k] += v

    world_root, w_stats = load_xml_file(world_files[0], min_b64_len=args.min_b64_len)
    merge_stats(w_stats)

    factions = extract_factions(world_root)
    target_faction = resolve_target_faction(factions, args.faction)
    if target_faction is None:
        print(f"No se encontró ninguna facción que coincida con '{args.faction}'.", file=sys.stderr)
        print("Facciones disponibles:", file=sys.stderr)
        for f in factions:
            print(f"  {f['ref']:<12} | {f['def']:<24} | {f['name']}", file=sys.stderr)
        return 1

    ideo_roles = extract_ideo_roles(world_root)
    settlements = extract_settlement_info(world_root)
    leader_ref = target_faction.get("leader", "")

    all_pawns: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for mf in map_files:
        mroot, m_stats = load_xml_file(mf, min_b64_len=args.min_b64_len)
        merge_stats(m_stats)
        rel = str(mf.relative_to(args.root)).replace("\\", "/")
        for p in extract_pawns_from_map(
            mroot,
            source_file=rel,
            target_faction_ref=target_faction["ref"],
            ideo_roles=ideo_roles,
            leader_ref=leader_ref,
            settlements=settlements,
            include_non_human=args.include_non_human,
        ):
            if not args.include_refugees and p["is_refugee"]:
                continue
            if p["id"] and p["id"] in seen_ids:
                continue
            if p["id"]:
                seen_ids.add(p["id"])
            all_pawns.append(p)

    if args.include_world:
        for wf in world_files:
            if wf == world_files[0]:
                wroot = world_root
            else:
                wroot, extra_stats = load_xml_file(wf, min_b64_len=args.min_b64_len)
                merge_stats(extra_stats)
            rel = str(wf.relative_to(args.root)).replace("\\", "/")
            for p in extract_pawns_from_world(
                wroot,
                source_file=rel,
                target_faction_ref=target_faction["ref"],
                ideo_roles=ideo_roles,
                leader_ref=leader_ref,
                include_non_human=args.include_non_human,
            ):
                if p["id"] and p["id"] in seen_ids:
                    continue
                if p["id"]:
                    seen_ids.add(p["id"])
                all_pawns.append(p)

    print_report(target_faction, all_pawns, total_stats)

    if args.json:
        payload = {
            "faction": target_faction,
            "cleaning_stats": total_stats,
            "pawn_count": len(all_pawns),
            "pawns": all_pawns,
        }
        args.json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"JSON guardado en: {args.json}")

    if args.csv:
        write_csv(args.csv, all_pawns)
        print(f"CSV guardado en: {args.csv}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

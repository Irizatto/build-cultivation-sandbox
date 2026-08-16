from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any


PRIVATE_KEYS = {"secret", "secrets", "gm_truth", "private_agenda", "hidden_goal", "hidden_risk", "internal_reasoning"}
TECHNIQUE_REQUIRED = {
    "stable_id",
    "origin",
    "theory",
    "mechanism",
    "prerequisites",
    "resource_cost",
    "limitations",
    "bottleneck",
    "compatibility",
    "ownership",
    "transmission_rights",
    "variants",
    "can_evolve",
}
REQUIRED_GATES = {
    "stable_geography",
    "canon_preservation",
    "reference_integrity",
    "public_private_firewall",
    "quiet_life",
    "offscreen_agency",
    "closed_retreat_delta",
    "original_path",
    "deterministic_replay",
    "save_reload_equivalence",
    "context_load_unload",
    "long_term_power_distribution",
}


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def walk(value: Any):
    yield value
    if isinstance(value, dict):
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def contains_private(value: Any) -> str | None:
    for node in walk(value):
        if isinstance(node, dict):
            for key in node:
                if key.casefold() in PRIVATE_KEYS:
                    return key
    return None


def actor_rows(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, dict) and isinstance(payload.get("actors"), dict):
        return [row for row in payload["actors"].values() if isinstance(row, dict)]
    if isinstance(payload, dict) and isinstance(payload.get("actors"), list):
        return [row for row in payload["actors"] if isinstance(row, dict)]
    return []


def technique_rows(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, dict) and isinstance(payload.get("techniques"), list):
        return [row for row in payload["techniques"] if isinstance(row, dict)]
    if isinstance(payload, list):
        return [row for row in payload if isinstance(row, dict) and ("mechanism" in row or "theory" in row)]
    return []


def validate(package: Path) -> dict[str, Any]:
    errors: list[str] = []
    incomplete: list[str] = []
    warnings: list[str] = []
    parsed: dict[Path, Any] = {}
    for path in package.rglob("*.json"):
        try:
            parsed[path] = read_json(path)
        except Exception as error:
            errors.append(f"invalid JSON {path.relative_to(package)}: {error}")

    manifest = parsed.get(package / "manifest.json", {})
    profile_candidates = [
        package / "01_Domain" / "domain_profile.json",
        package / "01_Core_Rules" / "cultivation_domain_profile.json",
    ]
    profile = next((parsed[path] for path in profile_candidates if path in parsed), None)
    if not isinstance(profile, dict):
        incomplete.append("cultivation domain profile missing")
        profile = {}
    elif profile.get("domain_id") != "cultivation_xianxia":
        errors.append(f"unexpected domain_id: {profile.get('domain_id')!r}")
    if profile.get("crossover_policy") == "forbidden" and profile.get("secondary_domains"):
        errors.append("secondary domains declared while crossover is forbidden")

    actor_count = 0
    public_actor_ids: set[str] = set()
    story_actor_ids: set[str] = set()
    for path, payload in parsed.items():
        name = path.name.casefold()
        rows = actor_rows(payload)
        if not rows:
            continue
        ids = [str(row.get("stable_id") or row.get("id") or "") for row in rows]
        names = [str(row.get("name") or "") for row in rows]
        duplicate_ids = [value for value, count in Counter(ids).items() if value and count > 1]
        duplicate_names = [value for value, count in Counter(names).items() if value and count > 1]
        if duplicate_ids:
            errors.append(f"duplicate actor IDs in {path.relative_to(package)}: {duplicate_ids[:20]}")
        if duplicate_names:
            errors.append(f"duplicate actor names in {path.relative_to(package)}: {duplicate_names[:20]}")
        if "public" in name:
            actor_count = max(actor_count, len(rows))
            public_actor_ids.update(value for value in ids if value)
            leaked = contains_private(payload)
            if leaked:
                errors.append(f"private key {leaked!r} in public actor registry {path.relative_to(package)}")
        if "story" in name:
            story_actor_ids.update(value for value in ids if value)

    if story_actor_ids - public_actor_ids:
        warnings.append(f"story actors missing public identities: {sorted(story_actor_ids - public_actor_ids)[:20]}")

    declared = manifest.get("declared_counts", {}) if isinstance(manifest, dict) else {}
    expected_actors = declared.get("formal_actors") if isinstance(declared, dict) else None
    if isinstance(expected_actors, int) and expected_actors != actor_count:
        errors.append(f"formal actor count mismatch: declared={expected_actors} discovered={actor_count}")

    technique_count = 0
    for path, payload in parsed.items():
        for row in technique_rows(payload):
            technique_count += 1
            missing = sorted(TECHNIQUE_REQUIRED - set(row))
            if missing:
                errors.append(f"technique {row.get('stable_id', path.name)} missing fields: {missing}")

    forbidden = profile.get("forbidden_vocabulary", []) if isinstance(profile, dict) else []
    roots = ["02_Player", "02_Player_Persona", "03_Context", "03_World_Lorebook", "04_Actors", "04_Geography", "05_Organizations", "05_Cultivation_System", "06_Locations", "06_Technique_Lorebook", "07_Factions", "07_Mechanics", "08_NPC_System", "09_Economy", "10_Encounter_Engine", "11_World_State", "12_Memory_System", "13_Rumor_Knowledge_System", "14_Sect_Governance", "15_Generational_System", "16_System_Module", "17_Openings"]
    for dirname in roots:
        root = package / dirname
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or path.name.endswith("schema.json") or path.suffix.lower() not in {".json", ".md", ".txt", ".yaml", ".yml"}:
                continue
            text = path.read_text(encoding="utf-8", errors="replace").casefold()
            for term in forbidden:
                if isinstance(term, str) and term and term.casefold() in text:
                    errors.append(f"unrelated domain vocabulary {term!r} in {path.relative_to(package)}")
                    break

    for path, payload in parsed.items():
        if "public_packet" in path.as_posix().casefold() or "public_packets" in path.as_posix().casefold():
            leaked = contains_private(payload)
            if leaked:
                errors.append(f"private key {leaked!r} in public context {path.relative_to(package)}")

    result_candidates = [package / "12_Tests" / "test_results.json", package / "18_Test_Scenarios" / "test_results.json"]
    results = next((parsed[path] for path in result_candidates if path in parsed), None)
    passed: set[str] = set()
    if isinstance(results, dict) and isinstance(results.get("gates"), dict):
        passed = {key for key, value in results["gates"].items() if value in {True, "pass", "passed"}}
    missing_gates = sorted(REQUIRED_GATES - passed)
    if missing_gates:
        incomplete.append(f"cultivation test gates not passed: {missing_gates}")

    validated = isinstance(manifest, dict) and manifest.get("validated_release") is True
    if validated and (manifest.get("pending_gates") or incomplete):
        errors.append("manifest claims validated release while cultivation gates remain pending")
    if not validated:
        incomplete.append("manifest does not claim a validated release")

    status = "fail" if errors else ("incomplete" if incomplete else "pass")
    return {
        "status": status,
        "package": str(package),
        "formal_actor_count": actor_count,
        "technique_count": technique_count,
        "errors": errors,
        "warnings": warnings,
        "incomplete": sorted(set(incomplete)),
    }


def valid_fixture(root: Path) -> None:
    profile = json.loads((Path(__file__).resolve().parents[1] / "assets" / "cultivation_domain_profile.json").read_text(encoding="utf-8"))
    write_json(root / "01_Domain" / "domain_profile.json", profile)
    write_json(root / "manifest.json", {"validated_release": True, "pending_gates": [], "declared_counts": {"formal_actors": 1}})
    write_json(root / "08_NPC_System" / "npc_public_registry.json", {"actors": {"ACT_001": {"stable_id": "ACT_001", "name": "Test Actor"}}})
    write_json(
        root / "06_Technique_Lorebook" / "techniques.json",
        {"techniques": [{
            "stable_id": "TEC_001", "origin": "local", "theory": "cycle", "mechanism": "practice",
            "prerequisites": [], "resource_cost": [], "limitations": [], "bottleneck": "time",
            "compatibility": [], "ownership": "private", "transmission_rights": "restricted",
            "variants": [], "can_evolve": True
        }]},
    )
    write_json(root / "12_Tests" / "test_results.json", {"gates": {gate: "pass" for gate in REQUIRED_GATES}})


def self_test() -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="cultivation-validator-") as temp:
        good = Path(temp) / "good"
        valid_fixture(good)
        good_status = validate(good)["status"]

        duplicate = Path(temp) / "duplicate"
        shutil.copytree(good, duplicate)
        payload = read_json(duplicate / "08_NPC_System" / "npc_public_registry.json")
        payload["actors"]["ACT_002"] = {"stable_id": "ACT_001", "name": "Other"}
        write_json(duplicate / "08_NPC_System" / "npc_public_registry.json", payload)

        private_leak = Path(temp) / "private-leak"
        shutil.copytree(good, private_leak)
        payload = read_json(private_leak / "08_NPC_System" / "npc_public_registry.json")
        payload["actors"]["ACT_001"]["secret"] = "hidden"
        write_json(private_leak / "08_NPC_System" / "npc_public_registry.json", payload)

        domain_leak = Path(temp) / "domain-leak"
        shutil.copytree(good, domain_leak)
        (domain_leak / "03_World_Lorebook").mkdir(parents=True, exist_ok=True)
        (domain_leak / "03_World_Lorebook" / "bad.txt").write_text("pick-ban", encoding="utf-8")

        mutations = {
            "duplicate_actor": validate(duplicate)["status"],
            "private_leak": validate(private_leak)["status"],
            "domain_leak": validate(domain_leak)["status"],
        }
        ok = good_status == "pass" and all(status == "fail" for status in mutations.values())
        return {"status": "pass" if ok else "fail", "good_fixture": good_status, "mutations": mutations}


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a cultivation domain package")
    parser.add_argument("--package", type=Path)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        report = self_test()
        print(json.dumps(report, ensure_ascii=False, indent=2))
        raise SystemExit(0 if report["status"] == "pass" else 1)
    if not args.package:
        parser.error("--package is required unless --self-test is used")
    package = args.package.resolve()
    if not package.is_dir():
        raise SystemExit(f"Package directory not found: {package}")
    report = validate(package)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    failed = report["status"] == "fail" or (args.strict and report["status"] != "pass")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()

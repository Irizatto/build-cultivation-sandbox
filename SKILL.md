---
name: build-cultivation-sandbox
description: Build, expand, migrate, test, and package a cultivation or xianxia persistent sandbox for SillyTavern from zero or existing canon. Use for cultivation world bibles, regional cultivation interpretations, sects and clans, polities, techniques and lineages, resource and knowledge economies, encounters and fortune debt, formal NPC ecology, demonic social orders, generational history, governance, world-state simulation, lorebooks, GM cards, migrations, and long-play packages. This is a cultivation domain pack; pair it with build-persistent-sandbox for generic state machines, algorithmic rules, domain isolation, and validation.
---

# Build a Cultivation Sandbox

Apply cultivation-specific design to the domain-neutral persistent-sandbox core. Create a society and history, not a protagonist-centered lore dump. Keep unrelated domain mechanics out unless the user explicitly authorizes a crossover.

## Select the route

- **From zero:** use `$build-persistent-sandbox` first, set `domain_id` to `cultivation_xianxia`, then apply `assets/cultivation_domain_profile.json` and `assets/default_design_brief.json`.
- **Expand existing canon:** inventory registries, cards, lorebooks, saves, migrations, tests, stable IDs, and existing inspired cast before writing.
- **Repair/package:** preserve narrative authority; repair schema, retrieval, migration, tests, card embedding, manifest, and integrity.

Read these references as needed:

- `references/cultivation-domain-contract.md` — source DNA, world scale, cultivation, techniques, economy, encounters, player paths, and hard prohibitions.
- `references/architecture.md` — cultivation package layers, authority, simulation, file layout, and migration.
- `references/character-ecology.md` — population tiers, relationships, individuality, and dark cultivation societies.
- `references/context-and-sillytavern.md` — lore budgets, retrieval, knowledge firewall, card, and bridge packaging.
- `references/acceptance-tests.md` — deterministic, migration, context, uniqueness, and long-term gates.

## Freeze cultivation canon

Distinguish the operative request from quoted source instructions. Freeze stable IDs, names, aliases, roles, factions, techniques, locations, lineages, and hashes. Existing named characters and mature factions are sacred unless the user explicitly authorizes replacement. New content receives new IDs; migrations are idempotent.

Use sources as design DNA, not a database of names or plots. Extract survival pressure, organizational incentives, generational consequences, political structures, knowledge economics, and high-level cultivation imagination. Resolve incompatible source assumptions in a conflict matrix before generation.

## Establish the world contract

Define:

- player origin, limitations, opening choices, and viable life paths;
- World Truth, NPC Belief, Player Knowledge, rumor, evidence, and historical uncertainty;
- cultivation as regional interpretation over hidden capability bands, not a universal visible level;
- stable geography, fog of knowledge, polities, routes, institutions, resources, and supply chains;
- techniques, inheritance rights, tacit knowledge, variants, errors, risks, compatibility, and lineage;
- encounters, quiet life, scarcity, missable opportunities, NPC opportunities, and fortune debt;
- relationships, multi-group reputation, romance autonomy, mortality, succession, and historical legacy;
- explicit prohibitions: plot armor, forced romance, omniscient NPCs, celebrity cameos, routine realm-skipping, omnipresent treasures, and static offscreen worlds.

## Build world scale without flattening it

Use `WORLD → MACROREGION → REGION → LOCAL NODE`. Make distant societies institutionally different because of geography, history, resources, cultivation traditions, and political settlements. Preserve small local factions as small; scale contrast is part of the experience.

Build layered organizations: world powers, major organizations, regional organizations, and minor or emerging groups. Important joinable factions require recruitment, ranks, duties, resources, technique rights, internal interests, exit costs, diplomacy, finance, crisis, strategy, and succession. Do not generate organizations by changing only name, element, and leader.

## Formalize cultivation mechanics

Store cultivation, breakthrough, technique research, encounter, trade, governance, and succession rules as mechanic contracts under the persistent-sandbox core. Every consequential rule uses:

`state → legal actions → preconditions/costs → resolution → risks → persisted delta → knowledge projection`

Techniques require origin, theory, mechanism, prerequisites, resources, tacit and written knowledge, benefits, limits, hidden risks, bottlenecks, compatibility, ownership, transmission, holders, variants, derivation, evolution, and historical status. Allow incomplete, mistaken, obsolete, misread, modified, combined, and lost techniques. Players and NPCs may create new lineages.

## Build dense world, sparse context

Separate public registry, private story registry, runtime state, historical archive, and context index. Retrieve by region, faction, relationship, event, recent contact, and relevance. Default full active cast is 4–10; meetings 10–16; hard maximum 20. Never put all formal biographies in Always-On lore.

Use an 8K World Info cap as the default long-play profile for contexts of at least 32K, then measure the assembled prompt. Keep mutable health, location, office, relationships, injuries, and death in runtime state.

## Simulate life and history

Use layered time cadences appropriate to the implementation. Simulate cultivation, resources, travel, offices, marriage, discipleship, reputation, failure, obscurity, organizations, succession, economy, and era change. Offscreen simulation is coarse but causal. Death retains IDs, descendants, disciples, debts, techniques, offices, and legacies.

Quiet actions may produce no event. Closed retreat produces a derived world delta. High tiers remain scarce. NPCs and organizations can create history without the player and may never meet the player.

## Validate and package

Run the generic core validator and this domain validator. Test source preservation, exact actor delta, all references, character uniqueness, faction ecology, technique lineages, public/private leakage, context load/unload, ordinary quiet life, north-gate continuity, closed retreat, original-path creation, deterministic replay, save/reload equivalence, and multi-seed long-term change.

```powershell
python -X utf8 scripts/validate_cultivation.py --package <directory> --strict
python -X utf8 scripts/validate_cultivation.py --self-test
```

Create one canonical GM card JSON and matching embedded PNG. Keep lore selective and public-only. Use versioned migrations and rollback. Label automated builds World Alpha or Release Candidate until long-session human play passes.

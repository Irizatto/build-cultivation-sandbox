# build-cultivation-sandbox

Cultivation/xianxia domain pack for building long-running, domain-isolated SillyTavern sandboxes. It covers regional cultivation interpretations, sects and clans, techniques and lineages, resource and knowledge economies, encounters, NPC ecology, demonic societies, governance, generations, history, and selective context.

Use it together with the domain-neutral core: [build-persistent-sandbox](https://github.com/Irizatto/build-persistent-sandbox).

## Use

Invoke `$build-persistent-sandbox` with `$build-cultivation-sandbox`, set `domain_id` to `cultivation_xianxia`, and keep `secondary_domains` empty unless a crossover is explicit.

Validate a package:

```powershell
python -X utf8 scripts/validate_cultivation.py --package <directory> --strict
python -X utf8 scripts/validate_cultivation.py --self-test
```

The pack deliberately does not introduce unrelated competitive-draft vocabulary into cultivation content.

## Layout

- `SKILL.md` — domain skill entry point
- `agents/openai.yaml` — UI metadata
- `assets/` — cultivation profile and design brief
- `references/` — domain contract, architecture, ecology, context, and acceptance tests
- `scripts/` — scaffold and cultivation validation tools

## License

MIT

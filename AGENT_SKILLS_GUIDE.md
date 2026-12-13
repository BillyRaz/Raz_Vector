# AGENT SKILLS GUIDE

The `skills/` directory contains two production skills. They are **not documentation
for humans** — they are operating instructions that an agent loads before doing work.
Installing them is what makes an agent behave like a studio illustrator instead of a
random SVG generator.

| Skill | Use when the task is | Engine |
|---|---|---|
| `raz-art-production` | stock vector illustration, decorative/seamless patterns, premium vector with gradients/lighting/materials, seamless PBR textures, VFX sprites & flipbooks, motion graphics, commercial packaging | Vector Studio V1 + V2 |
| `raz-game-art-production` | RPG item icons, ability icons, shop/currency art, modular HUD bars, 9-slice UI kits, themed design systems, sprite atlases, Unity 6 import packages | Game Art Studio |

They are deliberately separate. Loading both is fine; loading the wrong one wastes
context and produces the wrong output flavour.

---

## 1. What a skill contains

```
skills/raz-art-production/
├── SKILL.md                              # entry point, YAML frontmatter + workflow
├── references/
│   ├── architecture_and_apis.md           # Scene/Style/Color/Gradient/Light/Material APIs
│   ├── cli_and_workflows.md               # full CLI surface + stock/motion workflows
│   ├── unity_and_vfx.md                   # Unity export, 9-slice, textures, VFX
│   └── qa_troubleshooting_rollback.md     # quality gates, recovery
└── examples/example_workflows.json

skills/raz-game-art-production/
├── SKILL.md
├── references/
│   ├── cli_and_generators.md
│   ├── rendering_profiles_and_materials.md
│   ├── unity_atlas_and_hud.md
│   └── qa_and_recovery.md
```

The frontmatter `name` **must** equal the directory name. `description` is what the
harness matches against the user's request, so it is written as a trigger, not a summary.

`SKILL.md` is intentionally short and points at `references/*` for progressive
disclosure: the agent reads only the file it needs, keeping context small.

---

## 2. Install — OpenCode

OpenCode discovers skills from the user-level skills directory. The verified layout on
this machine is `~/.agents/skills/<name>/SKILL.md`.

```bash
cd Raz_Vector
bash scripts/install_skills.sh                 # -> ~/.agents/skills
# or explicitly:
bash scripts/install_skills.sh ~/.agents/skills
```

The script backs up any existing skill of the same name (`<name>.bak.<timestamp>`)
before copying, so it never silently overwrites a working installation.

Project-local alternative (keeps the skill scoped to this repo):

```bash
mkdir -p .agents/skills
cp -R skills/raz-art-production skills/raz-game-art-production .agents/skills/
```

Restart or reload the harness afterwards, then confirm the skill appears in the
available-skills list and can be invoked by name.

### Symlink instead of copy (recommended while iterating)

```bash
ln -sfn "$PWD/skills/raz-art-production"       ~/.agents/skills/raz-art-production
ln -sfn "$PWD/skills/raz-game-art-production"  ~/.agents/skills/raz-game-art-production
```

Edits to the repo are then live for the agent — useful when you are tuning prompts or
adding generators, dangerous if you forget you are editing production instructions.

## 3. Install — other harnesses

The package is plain Markdown plus YAML frontmatter, so any harness that supports
directory-based skills works. The only requirements are:

1. Directory name == frontmatter `name`.
2. `SKILL.md` at the root of that directory.
3. Relative links (`references/...`) resolve inside the skill directory.

Common locations:

| Harness | Typical path |
|---|---|
| OpenCode / `~/.agents` convention | `~/.agents/skills/` |
| Claude Code | `~/.claude/skills/` |
| Codex-style project agents | `<project>/.agents/skills/` |

If your harness needs a registry entry or index file, point it at `SKILL.md`; do not
duplicate the body into a second file — drift between copies is the fastest way to get
an agent following stale instructions.

## 4. Also install the root manual

Skills describe *workflows*. `AGENTS.md` at the repository root describes *the rules of
the studio* — engine selection, hard constraints, art-direction principles, portability
rules. Give the agent both:

```bash
# OpenCode user-level memory file
cp AGENTS.md ~/.config/opencode/AGENTS.md      # or append a pointer to it
```

Or, for a project-scoped setup, keep `AGENTS.md` in the repo root and open the agent
with the repository as its working directory. That is the intended usage: the agent
reads `AGENTS.md`, then loads the relevant skill, then reads one reference file.

## 5. Using the skills well

**Trigger discipline.** Ask for the outcome, not the tool: "make a gothic inventory icon
for a cursed dagger" routes to `raz-game-art-production`; "make a 15 MP emerald art deco
stock vector with gold gradients" routes to `raz-art-production`.

**Force the loop.** The skills encode a `doctor → list → generate → validate → LOOK`
cycle. If an agent skips the visual inspection step, tell it explicitly:
"open the PNG and critique it before exporting."

**Keep the sample gate.** For commercial work, instruct: "stop at 24 assets and show me
the contact sheet." `docs/standards/ARTISTIC_ACCEPTANCE_GATE.md` makes this a hard rule,
and the V2 code enforces it.

**Give art direction, not adjectives.** "Emerald and gold, low-key lighting from upper
left, heavy guilloché ornament, 12 MP" is actionable. "Make it beautiful" is not.

## 6. Extending the skills

When you add a generator, palette, theme or profile, update the skill in the same change:

1. Add the capability to the engine (`generators/`, `palettes/`, `engine/themes.py`, ...).
2. Update the matching `references/*.md` with the exact command/API and one example.
3. Keep `SKILL.md` short — new detail belongs in references.
4. Re-run the engine test suite; capability-count assertions in
   `tests/test_migration.py` and the engines' own tests will catch stale counts.

## 7. Verifying an installation

```bash
python3 tests/test_migration.py -k Skill      # frontmatter + reference links resolve
bash scripts/install_skills.sh ~/.agents/skills
ls ~/.agents/skills | grep raz-
```

Then ask the agent: *"Which engine would you use for a seamless stone texture with a
normal map, and what command?"* A correctly installed skill answers `V2`,
`raz_art.py build-texture`. An uninstalled one guesses.

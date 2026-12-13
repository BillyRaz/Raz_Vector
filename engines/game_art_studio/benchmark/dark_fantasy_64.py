"""First Artistic Benchmark — 64-Asset Dark Fantasy RPG Pack.

Exact Section 12 Composition (64 base asset designs):
- 12 Inventory Item Icons
- 12 Ability Icons (+ separate cooldown & locked overlays)
-  8 Shop & Currency Icons
-  6 Modular Resource Bars (with separated track/fill/mask/caps/frame/damage/segments/ornament/glow layers)
-  8 Menu Button Designs (each with 6 interaction states: normal/hover/pressed/selected/disabled/focused)
-  6 Panels & Frames (with 9-slice borders)
-  6 Inventory & Equipment Slots
-  6 Navigation & Interaction Icons

Supports two-stage gated production:
- Stage 1 (`samples`): 14 representative samples across all 8 categories + contact sheets + multi-size readability strips
- Stage 2 (`full`): All 64 base designs + states + layers + multi-res + packed atlases + Unity export package + QA report
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from engine.atlas import AtlasSpriteInput, pack_sprite_atlas
from engine.contact_sheet import generate_game_contact_sheet, generate_size_readability_sheet
from engine.renderer import RenderConfig, export_multi_resolution_sprite, render_scene_sprite
from engine.themes import GameTheme, get_theme
from engine.unity_export import export_unity_game_package
from engine.validator import validate_game_sprite, validate_multi_res_bundle
from engine.v2_bridge import GAME_ENGINE_VERSION
from generators.abilities import build_ability_icon, build_cooldown_overlay, build_locked_overlay
from generators.bars import build_modular_bar
from generators.items import build_item_icon
from generators.shop import build_shop_icon
from generators.ui_components import INTERACTION_STATES, build_ui_component


BENCHMARK_CATALOG: list[dict[str, Any]] = [
    # --- 12 Inventory Item Icons ---
    {"id": "item_01_obsidian_greatsword", "cat": "items", "sample": True, "kind": "sword", "material": "steel", "accent": "crimson", "rarity": "epic"},
    {"id": "item_02_war_battleaxe", "cat": "items", "sample": False, "kind": "axe", "material": "iron", "accent": "gold", "rarity": "rare"},
    {"id": "item_03_shadow_dagger", "cat": "items", "sample": False, "kind": "dagger", "material": "obsidian", "accent": "amethyst", "rarity": "epic"},
    {"id": "item_04_kite_shield", "cat": "items", "sample": True, "kind": "shield", "material": "iron", "accent": "crimson", "rarity": "rare"},
    {"id": "item_05_recurve_warbow", "cat": "items", "sample": False, "kind": "bow", "material": "wood", "accent": "emerald", "rarity": "uncommon"},
    {"id": "item_06_arcane_staff", "cat": "items", "sample": False, "kind": "staff", "material": "wood", "accent": "sapphire", "rarity": "legendary"},
    {"id": "item_07_knight_greathelm", "cat": "items", "sample": False, "kind": "helmet", "material": "steel", "accent": "crimson", "rarity": "rare"},
    {"id": "item_08_plate_cuirass", "cat": "items", "sample": False, "kind": "armor", "material": "steel", "accent": "gold", "rarity": "epic"},
    {"id": "item_09_signet_ring", "cat": "items", "sample": False, "kind": "ring", "material": "gold", "accent": "crimson", "rarity": "legendary"},
    {"id": "item_10_crimson_potion", "cat": "items", "sample": True, "kind": "potion", "material": None, "accent": "crimson", "rarity": "common", "variant": 0},
    {"id": "item_11_grimoire_spellbook", "cat": "items", "sample": False, "kind": "spellbook", "material": "#4E1B2B", "accent": "amethyst", "rarity": "epic"},
    {"id": "item_12_skeleton_key", "cat": "items", "sample": False, "kind": "key", "material": "gold", "accent": "emerald", "rarity": "rare"},

    # --- 12 Ability Icons ---
    {"id": "ability_01_inferno_fire", "cat": "abilities", "sample": True, "kind": "fire"},
    {"id": "ability_02_glacial_lance", "cat": "abilities", "sample": True, "kind": "ice"},
    {"id": "ability_03_storm_bolt", "cat": "abilities", "sample": False, "kind": "lightning"},
    {"id": "ability_04_venom_blight", "cat": "abilities", "sample": False, "kind": "poison"},
    {"id": "ability_05_tectonic_quake", "cat": "abilities", "sample": False, "kind": "earth"},
    {"id": "ability_06_celestial_smite", "cat": "abilities", "sample": False, "kind": "holy"},
    {"id": "ability_07_void_eclipse", "cat": "abilities", "sample": True, "kind": "dark"},
    {"id": "ability_08_cleave_strike", "cat": "abilities", "sample": False, "kind": "physical"},
    {"id": "ability_09_execution_crit", "cat": "abilities", "sample": False, "kind": "critical"},
    {"id": "ability_10_vital_mend", "cat": "abilities", "sample": False, "kind": "healing"},
    {"id": "ability_11_aegis_ward", "cat": "abilities", "sample": False, "kind": "shielding"},
    {"id": "ability_12_shadow_summon", "cat": "abilities", "sample": False, "kind": "summoning"},

    # --- 8 Shop & Currency Icons ---
    {"id": "shop_01_gold_coin", "cat": "shop", "sample": False, "kind": "coin_single"},
    {"id": "shop_02_coin_stack", "cat": "shop", "sample": True, "kind": "coin_stack"},
    {"id": "shop_03_currency_pile", "cat": "shop", "sample": False, "kind": "currency_pile"},
    {"id": "shop_04_gem_bundle_small", "cat": "shop", "sample": False, "kind": "gem_bundle_small"},
    {"id": "shop_05_gem_bundle_large", "cat": "shop", "sample": False, "kind": "gem_bundle_large"},
    {"id": "shop_06_chest_wood", "cat": "shop", "sample": False, "kind": "treasure_chest_wood"},
    {"id": "shop_07_chest_ornate", "cat": "shop", "sample": True, "kind": "treasure_chest_ornate"},
    {"id": "shop_08_sale_medallion", "cat": "shop", "sample": False, "kind": "sale_badge"},

    # --- 6 Modular Resource Bars ---
    {"id": "bar_01_health_horiz", "cat": "bars", "sample": True, "kind": "health", "orientation": "horizontal"},
    {"id": "bar_02_mana_horiz", "cat": "bars", "sample": False, "kind": "mana", "orientation": "horizontal"},
    {"id": "bar_03_stamina_horiz", "cat": "bars", "sample": False, "kind": "stamina", "orientation": "horizontal"},
    {"id": "bar_04_experience_horiz", "cat": "bars", "sample": False, "kind": "experience", "orientation": "horizontal"},
    {"id": "bar_05_boss_health", "cat": "bars", "sample": True, "kind": "boss_health", "orientation": "horizontal"},
    {"id": "bar_06_mana_circular", "cat": "bars", "sample": False, "kind": "mana", "orientation": "circular"},

    # --- 8 Menu Button Designs (each generates all 6 interaction states) ---
    {"id": "btn_01_primary_crimson", "cat": "buttons", "sample": True, "kind": "primary_button", "accent": "#B82834"},
    {"id": "btn_02_secondary_iron", "cat": "buttons", "sample": False, "kind": "secondary_button", "accent": None},
    {"id": "btn_03_main_menu_cta", "cat": "buttons", "sample": False, "kind": "menu_button", "accent": "#9A2230"},
    {"id": "btn_04_confirm_emerald", "cat": "buttons", "sample": False, "kind": "primary_button", "accent": "#2E8A52"},
    {"id": "btn_05_small_icon_btn", "cat": "buttons", "sample": False, "kind": "small_icon_button", "accent": None},
    {"id": "btn_06_circular_action", "cat": "buttons", "sample": False, "kind": "circular_button", "accent": "#2B6CB0"},
    {"id": "btn_07_category_tab", "cat": "buttons", "sample": False, "kind": "tab", "accent": None},
    {"id": "btn_08_dropdown_select", "cat": "buttons", "sample": False, "kind": "dropdown", "accent": None},

    # --- 6 Panels & Frames ---
    {"id": "panel_01_dialog_main", "cat": "panels", "sample": True, "kind": "dialog_panel"},
    {"id": "panel_02_tooltip_box", "cat": "panels", "sample": False, "kind": "tooltip"},
    {"id": "panel_03_menu_frame", "cat": "panels", "sample": False, "kind": "menu_frame"},
    {"id": "panel_04_gothic_corner", "cat": "panels", "sample": False, "kind": "decorative_corner"},
    {"id": "panel_05_ornate_divider", "cat": "panels", "sample": False, "kind": "divider"},
    {"id": "panel_06_notify_badge", "cat": "panels", "sample": False, "kind": "notification_badge"},

    # --- 6 Inventory & Equipment Slots ---
    {"id": "slot_01_inventory_common", "cat": "slots", "sample": True, "kind": "inventory_slot", "rarity": "common", "sil": None},
    {"id": "slot_02_inventory_legendary", "cat": "slots", "sample": False, "kind": "inventory_slot", "rarity": "legendary", "sil": None},
    {"id": "slot_03_equip_weapon", "cat": "slots", "sample": False, "kind": "equipment_slot", "rarity": "rare", "sil": "weapon"},
    {"id": "slot_04_equip_shield", "cat": "slots", "sample": False, "kind": "equipment_slot", "rarity": "epic", "sil": "shield"},
    {"id": "slot_05_equip_helmet", "cat": "slots", "sample": False, "kind": "equipment_slot", "rarity": "uncommon", "sil": "helmet"},
    {"id": "slot_06_ability_hotbar", "cat": "slots", "sample": False, "kind": "ability_slot", "rarity": "rare", "sil": None},

    # --- 6 Navigation & Interaction Icons ---
    {"id": "nav_01_arrow_right", "cat": "navigation", "sample": True, "kind": "nav_arrow", "direction": "right"},
    {"id": "nav_02_arrow_left", "cat": "navigation", "sample": False, "kind": "nav_arrow", "direction": "left"},
    {"id": "nav_03_close_glyph", "cat": "navigation", "sample": False, "kind": "close_icon"},
    {"id": "nav_04_settings_gear", "cat": "navigation", "sample": False, "kind": "settings_icon"},
    {"id": "nav_05_info_emblem", "cat": "navigation", "sample": False, "kind": "info_icon"},
    {"id": "nav_06_loading_ring", "cat": "navigation", "sample": False, "kind": "loading_indicator"},
]


def run_benchmark(
    out_root: str | Path,
    *,
    theme_id: str = "dark_fantasy_gothic",
    stage: str = "full",  # "samples" (14) | "full" (64)
    resume: bool = True,
) -> dict[str, Any]:
    """Execute Stage 1 (14 samples) or Stage 2 (full 64-asset benchmark + atlases + Unity export)."""
    t0 = time.perf_counter()
    th = get_theme(theme_id)
    root = Path(out_root)
    sprites_dir = root / "sprites"
    previews_dir = root / "previews"
    atlases_dir = root / "atlases"
    reports_dir = root / "reports"
    unity_dir = root / "unity_package"
    for d in (sprites_dir, previews_dir, atlases_dir, reports_dir):
        d.mkdir(parents=True, exist_ok=True)

    ckpt_path = reports_dir / f"benchmark_{stage}_checkpoint.json"
    ckpt: dict[str, Any] = {}
    if resume and ckpt_path.is_file():
        ckpt = json.loads(ckpt_path.read_text(encoding="utf-8"))

    targets = [e for e in BENCHMARK_CATALOG if e["sample"]] if stage == "samples" else list(BENCHMARK_CATALOG)

    qa_results: list[dict[str, Any]] = []
    contact_items: list[tuple[str, str, Path]] = []
    readability_items: list[tuple[str, dict[str, Path]]] = []
    unity_entries: list[dict[str, Any]] = []
    icon_atlas_inputs: list[AtlasSpriteInput] = []
    ui_atlas_inputs: list[AtlasSpriteInput] = []

    for entry in targets:
        aid = entry["id"]
        cat = entry["cat"]
        cat_dir = sprites_dir / cat
        cat_dir.mkdir(parents=True, exist_ok=True)

        if cat == "items":
            sc = build_item_icon(
                entry["kind"], th,
                material=entry.get("material"),
                accent=entry.get("accent"),
                rarity=entry.get("rarity", "common"),
                variant=entry.get("variant", 0),
                title=aid,
            )
            paths = export_multi_resolution_sprite(sc, cat_dir, aid, sizes=(256, 128, 64, 48, 32), supersample=2)
            qa = validate_multi_res_bundle(paths)
            qa_results.append({"id": aid, "category": cat, "status": qa["status"], "details": qa})
            contact_items.append((aid, f"item / {entry['rarity']}", paths["256"]))
            if entry["sample"]:
                readability_items.append((aid, paths))
            icon_atlas_inputs.append(AtlasSpriteInput(aid, paths["128"], category="items"))
            unity_entries.append({"id": aid, "source_png": str(paths["256"]), "category": "Items", "purpose": "icon", "pixels_per_unit": 100})

        elif cat == "abilities":
            sc = build_ability_icon(entry["kind"], th, title=aid)
            paths = export_multi_resolution_sprite(sc, cat_dir, aid, sizes=(256, 128, 64, 48, 32), supersample=2)
            qa = validate_multi_res_bundle(paths)
            qa_results.append({"id": aid, "category": cat, "status": qa["status"], "details": qa})
            contact_items.append((aid, "ability", paths["256"]))
            if entry["sample"]:
                readability_items.append((aid, paths))
            icon_atlas_inputs.append(AtlasSpriteInput(aid, paths["128"], category="abilities"))
            unity_entries.append({"id": aid, "source_png": str(paths["256"]), "category": "Abilities", "purpose": "icon", "pixels_per_unit": 100})

        elif cat == "shop":
            sc = build_shop_icon(entry["kind"], th, title=aid)
            paths = export_multi_resolution_sprite(sc, cat_dir, aid, sizes=(256, 128, 64, 48, 32), supersample=2)
            qa = validate_multi_res_bundle(paths)
            qa_results.append({"id": aid, "category": cat, "status": qa["status"], "details": qa})
            contact_items.append((aid, "shop / economy", paths["256"]))
            if entry["sample"]:
                readability_items.append((aid, paths))
            icon_atlas_inputs.append(AtlasSpriteInput(aid, paths["128"], category="shop"))
            unity_entries.append({"id": aid, "source_png": str(paths["256"]), "category": "Shop", "purpose": "icon", "pixels_per_unit": 100})

        elif cat == "bars":
            bundle = build_modular_bar(entry["kind"], th, orientation=entry.get("orientation", "horizontal"))
            bar_dir = cat_dir / aid
            bar_dir.mkdir(parents=True, exist_ok=True)
            comp_png = None
            for lname, lscene in bundle.layers.items():
                lw, lh = int(lscene.width), int(lscene.height)
                out_p = bar_dir / f"{aid}_{lname}.png"
                render_scene_sprite(lscene, out_p, RenderConfig(width=lw, height=lh, supersample=2))
                if lname == "composite_preview":
                    comp_png = out_p
                else:
                    unity_entries.append({
                        "id": f"{aid}_{lname}",
                        "source_png": str(out_p),
                        "category": f"Bars/{aid}",
                        "purpose": "linear_mask" if lname == "mask" else "bar_layer",
                        "srgb": lname != "mask",
                        "nine_slice_border": list(bundle.nine_slice_border) if lname in ("track", "frame") else [0, 0, 0, 0],
                    })
            qa = validate_game_sprite(comp_png, expect_transparent=True)
            qa_results.append({"id": aid, "category": cat, "status": qa["status"], "layer_count": len(bundle.layers), "details": qa})
            contact_items.append((aid, f"bar ({bundle.orientation}, {len(bundle.layers)-1} layers)", comp_png))
            ui_atlas_inputs.append(AtlasSpriteInput(f"{aid}_preview", comp_png, category="bars"))

        elif cat == "buttons":
            btn_dir = cat_dir / aid
            btn_dir.mkdir(parents=True, exist_ok=True)
            normal_png = None
            for st in INTERACTION_STATES:
                res = build_ui_component(entry["kind"], th, state=st, variant_accent=entry.get("accent"))
                out_p = btn_dir / f"{aid}_{st}.png"
                render_scene_sprite(res.scene, out_p, RenderConfig(width=res.width, height=res.height, supersample=2))
                if st == "normal":
                    normal_png = out_p
                    qa = validate_game_sprite(out_p, expect_transparent=True, nine_slice_border=res.nine_slice_border)
                    qa_results.append({"id": aid, "category": cat, "status": qa["status"], "states": len(INTERACTION_STATES), "nine_slice": list(res.nine_slice_border), "details": qa})
                    contact_items.append((aid, f"button (6 states)", out_p))
                    ui_atlas_inputs.append(AtlasSpriteInput(aid, out_p, nine_slice_border=res.nine_slice_border, category="buttons"))
                unity_entries.append({
                    "id": f"{aid}_{st}",
                    "source_png": str(out_p),
                    "category": f"UI/Buttons/{aid}",
                    "purpose": "ui_9slice" if any(res.nine_slice_border) else "sprite",
                    "nine_slice_border": list(res.nine_slice_border),
                })

        elif cat == "panels":
            res = build_ui_component(entry["kind"], th, state="normal")
            out_p = cat_dir / f"{aid}.png"
            render_scene_sprite(res.scene, out_p, RenderConfig(width=res.width, height=res.height, supersample=2))
            qa = validate_game_sprite(out_p, expect_transparent=True, nine_slice_border=res.nine_slice_border)
            qa_results.append({"id": aid, "category": cat, "status": qa["status"], "nine_slice": list(res.nine_slice_border), "details": qa})
            contact_items.append((aid, f"panel 9-slice {list(res.nine_slice_border)}", out_p))
            ui_atlas_inputs.append(AtlasSpriteInput(aid, out_p, nine_slice_border=res.nine_slice_border, category="panels"))
            unity_entries.append({
                "id": aid,
                "source_png": str(out_p),
                "category": "UI/Panels",
                "purpose": "ui_9slice" if any(res.nine_slice_border) else "sprite",
                "nine_slice_border": list(res.nine_slice_border),
            })

        elif cat == "slots":
            res = build_ui_component(entry["kind"], th, state="normal", rarity=entry.get("rarity", "common"), slot_silhouette=entry.get("sil"))
            out_p = cat_dir / f"{aid}.png"
            render_scene_sprite(res.scene, out_p, RenderConfig(width=res.width, height=res.height, supersample=2))
            # Also export selected/hover highlight variant
            res_sel = build_ui_component(entry["kind"], th, state="selected", rarity=entry.get("rarity", "common"), slot_silhouette=entry.get("sil"))
            out_sel = cat_dir / f"{aid}_selected.png"
            render_scene_sprite(res_sel.scene, out_sel, RenderConfig(width=res_sel.width, height=res_sel.height, supersample=2))

            qa = validate_game_sprite(out_p, expect_transparent=True, nine_slice_border=res.nine_slice_border)
            qa_results.append({"id": aid, "category": cat, "status": qa["status"], "rarity": entry.get("rarity", "common"), "details": qa})
            contact_items.append((aid, f"slot / {entry.get('rarity', 'common')}", out_p))
            ui_atlas_inputs.append(AtlasSpriteInput(aid, out_p, nine_slice_border=res.nine_slice_border, category="slots"))
            unity_entries.append({"id": aid, "source_png": str(out_p), "category": "UI/Slots", "purpose": "ui_9slice", "nine_slice_border": list(res.nine_slice_border)})
            unity_entries.append({"id": f"{aid}_selected", "source_png": str(out_sel), "category": "UI/Slots", "purpose": "ui_9slice", "nine_slice_border": list(res.nine_slice_border)})

        elif cat == "navigation":
            res = build_ui_component(entry["kind"], th, state="normal", direction=entry.get("direction", "right"))
            paths = export_multi_resolution_sprite(res.scene, cat_dir, aid, sizes=(160, 64, 48, 32), supersample=2)
            qa = validate_multi_res_bundle(paths)
            qa_results.append({"id": aid, "category": cat, "status": qa["status"], "details": qa})
            contact_items.append((aid, "navigation", paths["160"]))
            icon_atlas_inputs.append(AtlasSpriteInput(aid, paths["64"], category="navigation"))
            unity_entries.append({"id": aid, "source_png": str(paths["160"]), "category": "UI/Navigation", "purpose": "icon"})

        ckpt[aid] = "done"

    # Also export separate ability cooldown & locked overlays in full stage
    if stage == "full":
        ov_dir = sprites_dir / "abilities"
        cd_p = render_scene_sprite(build_cooldown_overlay(0.65), ov_dir / "overlay_cooldown_sweep.png", RenderConfig(width=256, height=256, supersample=2))
        lk_p = render_scene_sprite(build_locked_overlay(th), ov_dir / "overlay_locked_state.png", RenderConfig(width=256, height=256, supersample=2))
        unity_entries.append({"id": "overlay_cooldown_sweep", "source_png": str(cd_p), "category": "Abilities/Overlays", "purpose": "sprite"})
        unity_entries.append({"id": "overlay_locked_state", "source_png": str(lk_p), "category": "Abilities/Overlays", "purpose": "sprite"})

    ckpt_path.write_text(json.dumps(ckpt, indent=2), encoding="utf-8")

    # Contact Sheets
    sheets: list[str] = []
    if stage == "samples":
        sh = generate_game_contact_sheet(
            contact_items,
            previews_dir / "stage1_14_samples_contact_sheet.png",
            title="RAZ GAME ART STUDIO — STAGE 1 BENCHMARK SAMPLES (14 ASSETS)",
            subtitle="Dark Fantasy Gothic | Multi-BG (Checker / Light 64px / Slate 64px / Dark 32px)",
            cols=4,
        )
        sheets.append(str(sh))
        if readability_items:
            rs = generate_size_readability_sheet(
                readability_items,
                previews_dir / "stage1_readability_256_to_32px.png",
            )
            sheets.append(str(rs))
    else:
        # Per-category contact sheets for crisp visual inspection
        by_cat: dict[str, list[tuple[str, str, Path]]] = {}
        for item in contact_items:
            cat_key = item[0].split("_")[0]
            by_cat.setdefault(cat_key, []).append(item)
        for ckey, citems in by_cat.items():
            sh = generate_game_contact_sheet(
                citems,
                previews_dir / f"contact_sheet_{ckey}.png",
                title=f"RAZ GAME ART STUDIO — DARK FANTASY BENCHMARK ({ckey.upper()})",
                subtitle=f"{len(citems)} base designs | Multi-BG & Gameplay-Size QA",
                cols=4 if len(citems) >= 4 else len(citems),
            )
            sheets.append(str(sh))
        # Master overview sheet (all 64)
        master_sh = generate_game_contact_sheet(
            contact_items,
            previews_dir / "benchmark_64_master_contact_sheet.png",
            title="RAZ GAME ART STUDIO — 64-ASSET DARK FANTASY RPG BENCHMARK",
            subtitle="All 64 Base Designs | Multi-Background & 32px Readability Strip",
            cols=8,
            cell_w=300,
            cell_h=280,
        )
        sheets.append(str(master_sh))
        if readability_items:
            rs = generate_size_readability_sheet(
                readability_items,
                previews_dir / "benchmark_readability_256_to_32px.png",
            )
            sheets.append(str(rs))

    # Pack Sprite Atlases + Unity Export (in full stage)
    atlas_reports: list[dict[str, Any]] = []
    unity_report: dict[str, Any] | None = None
    if stage == "full":
        if icon_atlas_inputs:
            a1 = pack_sprite_atlas(
                icon_atlas_inputs,
                atlases_dir / "dark_fantasy_icons_atlas.png",
                atlases_dir / "dark_fantasy_icons_atlas.json",
                padding=4, extrude=1, max_size=2048, atlas_name="DarkFantasy_Icons_Atlas",
            )
            atlas_reports.append(a1)
        if ui_atlas_inputs:
            a2 = pack_sprite_atlas(
                ui_atlas_inputs,
                atlases_dir / "dark_fantasy_ui_atlas.png",
                atlases_dir / "dark_fantasy_ui_atlas.json",
                padding=6, extrude=1, max_size=2048, atlas_name="DarkFantasy_UI_Atlas",
            )
            atlas_reports.append(a2)

        atlas_paths = [
            atlases_dir / "dark_fantasy_icons_atlas.png",
            atlases_dir / "dark_fantasy_icons_atlas.json",
            atlases_dir / "dark_fantasy_ui_atlas.png",
            atlases_dir / "dark_fantasy_ui_atlas.json",
        ]
        unity_report = export_unity_game_package(
            unity_dir, th, unity_entries, atlas_files=atlas_paths, engine_version=GAME_ENGINE_VERSION
        )

    elapsed = round(time.perf_counter() - t0, 2)
    pass_cnt = sum(1 for q in qa_results if q["status"] == "PASS")
    warn_cnt = sum(1 for q in qa_results if q["status"] == "WARN")
    fail_cnt = sum(1 for q in qa_results if q["status"] == "FAIL")

    summary = {
        "engine_version": GAME_ENGINE_VERSION,
        "stage": stage,
        "theme_id": th.id,
        "base_assets_count": len(targets),
        "unity_exported_sprites": len(unity_entries),
        "qa_pass": pass_cnt,
        "qa_warn": warn_cnt,
        "qa_fail": fail_cnt,
        "elapsed_seconds": elapsed,
        "contact_sheets": sheets,
        "atlases": atlas_reports,
        "unity_export": unity_report,
        "qa_results": qa_results,
    }
    report_file = reports_dir / f"benchmark_{stage}_report.json"
    report_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    summary["report_path"] = str(report_file)
    return summary

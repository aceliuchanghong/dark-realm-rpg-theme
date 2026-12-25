# Dark Realm RPG (`v2.2.0`)

Retro dark pixel-art RPG UI theme plugin for **Google Antigravity**, inspired by Zelda-style elemental overworlds (*The Blighted Seal — Age of the Obsidian Dragon*).

复古暗黑像素风 RPG **Antigravity** 主题插件：包含四大元素圣域（火 / 森 / 雷 / 水）、多种族角色与怪兽、互联地脉，以及罕见触发的 **6 幕「四方联军总攻魔王」** 剧情演出。

## Features / 特色内容

- **Dark RPG Palette & Syntax Highlighting**: Low-glare obsidian background (`#0d0f17`), parchment foreground (`#e4dfd5`), torchlight amber primary (`#d98a3c`), and WCAG AA-verified alchemy/gemstone syntax colors.
- **Four Elemental Realms + Obsidian Dragon Spire**:
  - **Cinderpeak Caldera (火)**: Dwarf Master Smith, Dwarf Shieldbearer, Forge Hall, lava river, and Magma Monster.
  - **Elderwood Canopy (森)**: Elven Archer, Elven Elder Druid, bioluminescent World Tree, Forest Fairies, and Goblin Raider.
  - **Stormspire Highland (雷 & 勇者营地)**: The Hero, Companion Cleric, Thunder Tower, War Tent, and Skeleton Warrior.
  - **Moonlake Sanctum (水)**: Tide Guardian, Tide Singer, twin waterfalls, Tide Crystal, Bubble Wisps, and Void Jellyfish.
  - **Obsidian Dragon Spire**: Abyssal Black Dragon + Shadow Imps + 4 Elemental Seal Sockets fed by glowing leylines, plus a touring Radiant Spirit Messenger.
- **Rare 6-Act Grand Convergence Boss Battle (`163s` Home / `179s` Chat)**:
  - Normal autonomous regional patrols suddenly awaken: all 4 leylines ignite → face-to-face Elder/Companion farewells & blessing rings → road march & central Seal Plaza rally → Dragon dark breath blocked by Tide Guardian's curved Water Barrier Dome → Elemental Blade Infusion → Hero airborne jumping Crescent Cross-Slash + Fire waves & Spirit Arrows → sequential golden seal chains & staggered victory hops.
- **Reduced Motion Friendly**: Both animated SVGs respect `@media (prefers-reduced-motion: reduce)`.
- **Zero-Interaction Secure SVGs**: All animations run in pure CSS `@keyframes` inside `<svg>` (no scripts, no external URLs).

## Install / Migrate to Another Computer

### Windows (PowerShell)

```powershell
git clone https://github.com/aceliuchanghong/dark-realm-rpg-theme.git "$env:USERPROFILE\.gemini\config\plugins\dark-realm-rpg-theme"
```

### macOS / Linux

```bash
git clone https://github.com/aceliuchanghong/dark-realm-rpg-theme.git ~/.gemini/config/plugins/dark-realm-rpg-theme
```

### Apply in Antigravity

1. Open the plugin under **Plugins / Customizations** → **Dark Realm RPG** (refresh or restart Antigravity if the directory was just cloned).
2. Click **Apply** on the **Dark Realm RPG** card under **Themes**.
3. Open **New chat** (Home) or any conversation to preview both animated maps (`~13s` initial preview trigger for the Grand Convergence event).
4. Switch or revert anytime under **Settings > Appearance > Preset**.

## Regenerating the SVG Assets

Requires Python 3 (stdlib only, no third-party packages):

```bash
# Regenerate assets/logo.svg, assets/home-map.svg, assets/chat-map.svg
python scripts/generate_rpg_theme_svgs.py

# Optionally also export 2x PNG snapshots for visual inspection
python scripts/generate_rpg_theme_svgs.py --preview ./previews
```

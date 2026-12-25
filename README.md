# Dark Realm RPG (`v2.3.0`)

Paired **Dark & Light (Daylight)** retro pixel-art RPG UI theme plugin for **Google Antigravity**, inspired by Zelda-style elemental overworlds (*The Blighted Seal — Age of the Obsidian Dragon*).

双模式（**暗夜地牢 Dark + 日光远征 Light**）复古像素风 RPG **Antigravity** 主题插件：在两套模式下共享同一个 preset 名称 **`Dark Realm RPG`**，切换深浅色时自动匹配对应的配色与像素动态地图。包含四大元素圣域（火 / 森 / 雷 / 水）、多种族角色与怪兽、互联地脉，以及罕见触发的 **6 幕「四方联军总攻魔王」** 剧情演出。

## Features / 特色内容

- **Paired Dark & Light Mode (`mode: "dark"` + `mode: "light"`)**:
  - **Dark (`themes/dark-realm-rpg.json`)**: Obsidian night base (`#0d0f17`), parchment foreground (`#e4dfd5`), torchlight amber primary (`#d98a3c`), and abyssal animated maps (`home-map.svg`, `chat-map.svg`).
  - **Light / Daylight (`themes/dark-realm-rpg-light.json`)**: Warm sunlit parchment base (`#f5f0e4`), deep slate-ink foreground (`#1f2433`), burnished amber primary (`#9c5616`), WCAG AA-verified syntax colors, and bright sunlit Zelda-style overworld maps (`home-map-light.svg`, `chat-map-light.svg`) where the Obsidian Dragon Spire looms as the lone dark curse beneath a sunlit sky.
- **Four Elemental Realms + Obsidian Dragon Spire**:
  - **Cinderpeak Caldera (火)**: Dwarf Master Smith, Dwarf Shieldbearer, Forge Hall, lava river, and Magma Monster.
  - **Elderwood Canopy (森)**: Elven Archer, Elven Elder Druid, bioluminescent World Tree, Forest Fairies, and Goblin Raider.
  - **Stormspire Highland (雷 & 勇者营地)**: The Hero, Companion Cleric, Thunder Tower, War Tent, and Skeleton Warrior.
  - **Moonlake Sanctum (水)**: Tide Guardian, Tide Singer, twin waterfalls, Tide Crystal, Bubble Wisps, and Void Jellyfish.
  - **Obsidian Dragon Spire**: Abyssal Black Dragon + Shadow Imps + 4 Elemental Seal Sockets fed by glowing leylines, plus a touring Radiant Spirit Messenger.
- **Rare 6-Act Grand Convergence Boss Battle (`163s` Home / `179s` Chat)**:
  - Normal autonomous regional patrols suddenly awaken: all 4 leylines ignite → face-to-face Elder/Companion farewells & blessing rings → road march & central Seal Plaza rally → Dragon dark breath blocked by Tide Guardian's curved Water Barrier Dome → Elemental Blade Infusion → Hero airborne jumping Crescent Cross-Slash + Fire waves & Spirit Arrows → sequential golden seal chains & staggered victory hops.
- **Reduced Motion Friendly**: All animated SVGs respect `@media (prefers-reduced-motion: reduce)`.
- **Zero-Interaction Secure SVGs**: All animations run in pure CSS `@keyframes` inside `<svg>` (no scripts, no external URLs).

## Install / Migrate / Update

### First-time Clone

- **Windows (PowerShell)**:
  ```powershell
  git clone https://github.com/aceliuchanghong/dark-realm-rpg-theme.git "$env:USERPROFILE\.gemini\config\plugins\dark-realm-rpg-theme"
  ```
- **macOS / Linux**:
  ```bash
  git clone https://github.com/aceliuchanghong/dark-realm-rpg-theme.git ~/.gemini/config/plugins/dark-realm-rpg-theme
  ```

### Update on Another Computer

```bash
git -C ~/.gemini/config/plugins/dark-realm-rpg-theme pull
```
*(On Windows PowerShell: `git -C "$env:USERPROFILE\.gemini\config\plugins\dark-realm-rpg-theme" pull`)*

### Apply in Antigravity

1. Open the plugin under **Plugins / Customizations** → **Dark Realm RPG** (refresh or restart Antigravity if just cloned/updated).
2. Switch between **Dark** and **Light** appearance in Antigravity, and click **Apply** on **Dark Realm RPG** (or select it under **Settings > Appearance > Preset**).
3. Open **New chat** (Home) or any conversation to preview both animated maps (`~13s` initial preview trigger for the Grand Convergence event).

## Regenerating the SVG Assets

Requires Python 3 (stdlib only, no third-party packages):

```bash
# Regenerate all 5 SVGs (logo + dark/light home & chat maps)
python scripts/generate_rpg_theme_svgs.py

# Optionally also export 2x PNG snapshots for visual inspection
python scripts/generate_rpg_theme_svgs.py --preview ./previews
```

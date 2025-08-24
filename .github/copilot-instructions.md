# Game Asset Management System - Copilot Instructions

## Project Overview
This is a game asset management system focused on maintaining consistent naming conventions and organizational structure for game development assets. The system enforces strict naming patterns and metadata requirements across images, audio, and other game assets.

## Critical Knowledge

### Asset Naming Convention (MANDATORY)
**Always** reference `../game_asset_conventions.md` before creating, renaming, or organizing any assets.

**Pattern:** `[category]_[subcategory]_[descriptor]_[variant]_[size]_[version].[extension]`
**Example:** `ui_button_start_hover_large_v02.png`

### Category Prefixes & Folder Mapping
```
ui_     → /Images/UI/          char_   → /Images/Characters/
env_    → /Images/Environments/ fx_     → /Images/Effects/
item_   → /Images/Items/       tex_    → /Images/Textures/
mus_    → /Audio/Music/        sfx_    → /Audio/SFX/
vo_     → /Audio/Voice/        loop_   → /Audio/Loops/
```

### Key Validation Rules
1. **snake_case only** - no CamelCase, spaces, or special characters
2. **64 character max** filename length
3. **Category prefix** must match folder location
4. **Version numbers** use zero-padded format: `v01`, `v02`, etc.
5. **File extensions** must match approved lists in conventions

## Development Workflow

### Asset Creation Process
1. **Read conventions first:** Always check `../game_asset_conventions.md`
2. **Validate naming:** Use pattern `[category]_[subcategory]_[descriptor]_[variant]_[size]_[version].[ext]`
3. **Check folder placement:** Ensure category prefix matches destination folder
4. **Generate metadata:** Follow JSON schema in conventions document

### VS Code Configuration
- **File nesting enabled:** Related asset versions group together automatically
- **Excluded folders:** Archive/, *.psd, *.temp files hidden by default
- **File associations:** `.asset-guidelines.yaml` recognized as YAML

### Tasks Available
```bash
# Validate all asset names against conventions
Ctrl+Shift+P → Tasks: Run Task → "Validate Asset Names"
```

## Asset-Specific Patterns

### Image Assets
- **UI elements:** PNG format, power-of-2 dimensions preferred
- **Size indicators:** `_xs`, `_sm`, `_md`, `_lg`, `_xl` based on pixel dimensions
- **State variants:** `_idle`, `_active`, `_hover`, `_disabled`
- **Animation sequences:** `char_player_run_01_08.png` (frame 1 of 8)

### Audio Assets
- **Music:** OGG Vorbis, 192kbps minimum → `/Audio/Music/`
- **SFX:** WAV for editing, OGG for final → `/Audio/SFX/`
- **Voice:** WAV 44.1kHz, 16-bit → `/Audio/Voice/`
- **Loops:** Perfect loop points required → `/Audio/Loops/`

## Common Mistakes to Avoid
- ❌ `StartButton.png` (CamelCase)
- ❌ `ui button hover.png` (spaces)
- ❌ `char_player_v1.2.png` (dots in version)
- ❌ Placing `ui_*` files outside `/Images/UI/` hierarchy

## Quick Reference Files
- `../game_asset_conventions.md` - Complete naming & tagging rules
- `.asset-guidelines.yaml` - LLM context and folder mappings
- `AI_VS_CODE.code-workspace` - VS Code settings and tasks

## When Working with Assets
1. **Always validate** against naming conventions before committing
2. **Check folder structure** matches category prefix
3. **Include proper metadata** following JSON schemas
4. **Use version control** - increment versions with significant changes
5. **Archive old versions** to `/Archive/` subfolders when replacing

Remember: This system prioritizes consistency and discoverability. When in doubt, follow the established patterns in `../game_asset_conventions.md`.

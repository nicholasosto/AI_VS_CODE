# Asset Validation Scripts

## validate_assets.py

Validates all game assets against the naming conventions defined in `../game_asset_conventions.md`.

### Usage

```bash
# Validate all assets in the project
python scripts/validate_assets.py

# Validate assets in a specific directory
python scripts/validate_assets.py /path/to/assets

# Run via VS Code Task
Ctrl+Shift+P → Tasks: Run Task → "Validate Asset Names"
```

### What it checks

1. **Filename Conventions**
   - snake_case formatting
   - Maximum 64 character length
   - Proper naming pattern: `[category]_[subcategory]_[descriptor]_[variant]_[size]_[version].[ext]`
   - Valid version numbering (`v01`, `v02`, etc.)

2. **Folder Placement**
   - Files are in correct folders based on category prefix
   - `ui_*` files → `/Images/UI/`
   - `char_*` files → `/Images/Characters/`
   - `sfx_*` files → `/Audio/SFX/`
   - etc.

3. **File Extensions**
   - Images: `.png`, `.jpg`, `.jpeg`, `.tga`, `.psd`
   - Audio: `.wav`, `.ogg`, `.mp3`, `.flac`
   - Video: `.mp4`, `.mov`, `.avi`

### Output

- Console output with detailed validation results
- JSON report saved as `asset_validation_report.json`
- Exit code 0 for success, 1 for validation failures

### Examples

✅ **Valid filenames:**
- `ui_button_start_hover_lg_v02.png`
- `char_player_idle_v01.png`
- `sfx_footstep_grass_v01.wav`

❌ **Invalid filenames:**
- `StartButton.png` (CamelCase)
- `ui button hover.png` (spaces)
- `char_player_v1.2.png` (dots in version)

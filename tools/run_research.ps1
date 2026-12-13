param(
    [string]$Config = (Join-Path $PSScriptRoot 'local\research-config.json'),
    [switch]$ReuseBuild,
    [switch]$WaitForAnimationReport,
    [switch]$UseExistingAssets
)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $Config)) {
    throw "Missing local config. See research/START_HERE.md: $Config"
}
$researchConfig = Get-Content -LiteralPath $Config -Raw | ConvertFrom-Json
foreach ($field in 'python','image','dolphin_tool','zig','ld_lld') {
    if (-not (Test-Path -LiteralPath $researchConfig.$field -PathType Leaf)) {
        throw "Missing $field executable or input: $($researchConfig.$field)"
    }
}
if ($UseExistingAssets) {
    & $researchConfig.python -c 'import json,sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from dol import Dol;from ppc_harness import ROOT;d=Dol(ROOT/"baserom.dol");m=json.loads((ROOT/"game/manifest.json").read_text());assert m["sha1"]==d.sha1 and Path(m["source_image"]).resolve()==Path(sys.argv[2]).resolve();print("Verified existing original DOL and source-image manifest")' $PSScriptRoot $researchConfig.image
    if ($LASTEXITCODE -ne 0) { throw 'Existing original executable or source-image manifest is invalid' }
} else {
    & $researchConfig.python (Join-Path $PSScriptRoot 'setup_local.py') --image $researchConfig.image --dolphin-tool $researchConfig.dolphin_tool
    if ($LASTEXITCODE -ne 0) { throw 'Executable extraction/verification failed' }
}
$nativeCorePath = Join-Path $PSScriptRoot '..\build\pc\wotw_core.exe'
if ($ReuseBuild) {
    & $researchConfig.python -c 'import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from native_pc import validate_native_build;validate_native_build(Path(sys.argv[2]))' $PSScriptRoot $nativeCorePath
    if ($LASTEXITCODE -ne 0) { throw 'Existing native build is stale or missing' }
} else {
    & $researchConfig.python (Join-Path $PSScriptRoot 'build_pc_core.py') --zig $researchConfig.zig
    if ($LASTEXITCODE -ne 0) { throw 'Native Windows core build failed' }
}
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_rng.py') --zig $researchConfig.zig --ld-lld $researchConfig.ld_lld --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'RNG differential verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_events.py') --zig $researchConfig.zig --ld-lld $researchConfig.ld_lld --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Event-manager differential verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_asset_paths.py') --zig $researchConfig.zig --ld-lld $researchConfig.ld_lld --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Asset-path differential verification failed' }
$assetPreparation = @((Join-Path $PSScriptRoot 'prepare_pc_assets.py'), '--image', $researchConfig.image, '--dolphin-tool', $researchConfig.dolphin_tool, '--native-exe', $nativeCorePath, '--zig', $researchConfig.zig)
if ($UseExistingAssets) { $assetPreparation += '--existing-assets' }
& $researchConfig.python @assetPreparation
if ($LASTEXITCODE -ne 0) { throw 'Native PC asset inspection failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_textures.py') --zig $researchConfig.zig --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native texture decoding or Windows preview verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_fonts.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native font layout or Windows text preview verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_frontend.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native localization or frontend label verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_menu_navigation.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native menu navigation verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_mode_menu.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native mode entry/activation verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_options_menu.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Options logic/rendering verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_fight_settings.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Fight Settings entry/process/rendering verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_audio_menu.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Audio entry/process/volume/rendering verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_quick_match.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Quick match setup verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_quick_selection.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Quick selection-control verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_quick_widgets.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Quick widget-input verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_quick_characters.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Quick character/costume verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_quick_frames.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Quick selection-frame verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_level_selection.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Quick arena selection verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_level_art.py') --native-exe $nativeCorePath --zig $researchConfig.zig
if ($LASTEXITCODE -ne 0) { throw 'Native illustrated level artwork verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_kitchen.py') --native-exe $nativeCorePath --zig $researchConfig.zig
if ($LASTEXITCODE -ne 0) { throw 'Native kitchen geometry/rendering verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_all_arenas.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native all-arena integration verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_beach.py') --native-exe $nativeCorePath --zig $researchConfig.zig
if ($LASTEXITCODE -ne 0) { throw 'Native beach geometry/texture verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_character_models.py') --native-exe $nativeCorePath --zig $researchConfig.zig
if ($LASTEXITCODE -ne 0) { throw 'Native Tom/Jerry model verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_idle_animation.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native default-idle animation verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'check_verified_report.py') --native-exe $nativeCorePath --report (Join-Path $PSScriptRoot '..\build\pc\character-animation-verification.json')
if ($WaitForAnimationReport -and $LASTEXITCODE -ne 0) {
    Write-Output 'Waiting for the independent all-clip verification report to match this build.'
    for ($animationWait = 0; $animationWait -lt 1800 -and $LASTEXITCODE -ne 0; $animationWait++) {
        Start-Sleep -Seconds 1
        & $researchConfig.python (Join-Path $PSScriptRoot 'check_verified_report.py') --native-exe $nativeCorePath --report (Join-Path $PSScriptRoot '..\build\pc\character-animation-verification.json')
    }
    if ($LASTEXITCODE -ne 0) { throw 'Independent all-clip verification is missing or stale after waiting' }
}
if ($LASTEXITCODE -eq 0) {
    Write-Output 'All-character animation verification is current for this executable, source and assets.'
} else {
    & $researchConfig.python (Join-Path $PSScriptRoot 'verify_character_animations.py') --native-exe $nativeCorePath
    if ($LASTEXITCODE -ne 0) { throw 'Native all-character animation verification failed' }
}
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_character_scale.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native character scale verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_player_motion.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native player locomotion verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_player_jump.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native player jump verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_player_belly.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native player second-jump/belly-flop verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_player_punch.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native player punch verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_player_berserk.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native player berserk verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_battle_hud.py') --native-exe $nativeCorePath --zig $researchConfig.zig
if ($LASTEXITCODE -ne 0) { throw 'Native battle HUD verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_quick_screen.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native Quick Game presentation/input verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_player_combat.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native attack geometry/gates verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_player_damage.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native damage/reaction verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_pause_menu.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native pause menu verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_combat_integration.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native combat/pause integration verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_game_audio.py') --native-exe $nativeCorePath --zig $researchConfig.zig
if ($LASTEXITCODE -ne 0) { throw 'Native original music verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_pc_settings.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native PC preference persistence verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_gamepad.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native controller input verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'verify_player_markers.py') --native-exe $nativeCorePath
if ($LASTEXITCODE -ne 0) { throw 'Native original player marker verification failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'summarize_combat_build.py')
if ($LASTEXITCODE -ne 0) { throw 'Current combat/pause/music reports are missing or stale' }
& $researchConfig.python (Join-Path $PSScriptRoot 'analyze_startup.py')
if ($LASTEXITCODE -ne 0) { throw 'Startup dependency analysis failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'disassemble_rng.py')
if ($LASTEXITCODE -ne 0) { throw 'Disassembly failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'disassemble_events.py')
if ($LASTEXITCODE -ne 0) { throw 'Event-manager disassembly failed' }
& $researchConfig.python (Join-Path $PSScriptRoot 'research_status.py')
if ($LASTEXITCODE -ne 0) { throw 'Research status validation failed' }

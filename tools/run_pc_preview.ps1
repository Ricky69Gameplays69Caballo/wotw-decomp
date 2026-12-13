param(
    [ValidateSet('Background','Fonts','Characters','MenuArt','Text','MenuText','QuickGame','Kitchen','Haunted','Scrap','Ship','Cabin','Banquet','Beach','Building','Lab','WildWest','Boxing','Market','Hell')]
    [string]$View = 'Background',
    [string]$Config = (Join-Path $PSScriptRoot 'local\research-config.json')
)
$ErrorActionPreference = 'Stop'
$repoPath = Split-Path -Parent $PSScriptRoot
$researchConfig = Get-Content -LiteralPath $Config -Raw | ConvertFrom-Json
$executable = Join-Path $repoPath 'build\pc\wotw_core.exe'
$assetRoot = Join-Path $repoPath 'game\assets\files'
$manifestPath=Join-Path $repoPath 'build\pc\build.json'
if(Test-Path -LiteralPath $manifestPath){
    $previewManifest=Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    if($previewManifest.status -eq 'compiled_runtime_blocked'){
        throw ('Windows Application Control blocked this compiled preview. An approved signing/policy setup is needed before its self-test and launch can run. File: '+$executable)
    }
}
# Validate this build without recompiling while another viewer is open.
& $researchConfig.python -c 'import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from native_pc import validate_native_build;validate_native_build(Path(sys.argv[2]))' $PSScriptRoot $executable
if ($LASTEXITCODE -ne 0) { throw 'Native build is missing or stale. Run tools/run_research.ps1 first.' }
switch ($View) {
    'Background' { $logical = 'GFX\FE\BG1.PS2'; $index = 1 }
    'Fonts'      { $logical = 'GFX\SFX\FONT.PS2'; $index = 1 }
    'Characters' { $logical = 'GFX\FE\FE.PS2'; $index = 3 }
    'MenuArt'    { $logical = 'GFX\FE\FE.PS2'; $index = 35 }
}
$arenaViews=@('Kitchen','Haunted','Scrap','Ship','Cabin','Banquet','Beach','Building','Lab','WildWest','Boxing','Market','Hell')
if ($arenaViews -contains $View) {
    $arguments = @('--view-arena', ('"' + $assetRoot + '"'), $View)
    $controls = 'Arena: F toggles player control/browser. Player: G fills the berserk meter (preview helper); Q activates its original startup and timed red-light mode. Y punches (timed taps chain up to three punches), hold WASD to run, Shift to walk, Space to jump; release and press Space again for air jump, then B for belly flop. H toggles the battle HUD. P/Esc opens Resume/Restart/Exit; arrows and Enter choose. Tab switches Tom/Jerry, I resets actors. Browser: J/K Tom clips, N/M Jerry clips, WASD camera pan, Space pauses. Arrows orbit, +/- zoom, R camera reset, Esc closes in the browser. Punch/flop contact, damage, hurt reactions and defeat clips are enabled. Original music loops. Full collision and match rules remain in progress.'
} elseif ($View -eq 'QuickGame') {
    $arguments = @('--view-quick-game', ('"' + $assetRoot + '"'))
    $controls = 'Arrows: cursor. Enter/A: cycle forward. Y: backward. Space: arena picker; Enter selects a 3D arena; U in the level picker toggles access to all 13 maps. Map: F player control/browser, G fills meter (preview), Q activates berserk, Y punch/timed combo, WASD run, Shift walk, Space jump; release and press Space again for air jump, then B belly flop. H HUD, P/Esc pause menu (Resume/Restart/Return), Tab Tom/Jerry, I reset. Browser: J/K Tom clips, N/M Jerry clips; WASD pans camera, Space pauses. Arrows orbit, +/- zoom, R camera reset. Backspace: back; B also goes back in menus/browser. Esc closes in menus/browser. Hits reduce health and trigger original hurt/defeat clips; original music follows menus/arenas. Full match play remains in progress.'
} elseif ($View -eq 'MenuText') {
    $arguments = @('--view-menu-text', ('"' + $assetRoot + '"'))
    $controls = 'Use Up/Down and Enter to open QUICK GAME or OPTIONS. In Quick Game, arrows move, Enter/A cycles forward, Y backward, Space starts, and B goes back. Match play is still being ported.'
} elseif ($View -eq 'Text') {
    $arguments = @('--view-font-preview', ('"' + $assetRoot + '"'))
    $controls = 'Use Esc to close.'
} else {
    $arguments = @('--view-texture', ('"' + $assetRoot + '"'), $logical, [string]$index)
    $controls = 'Use Left/Right to browse and Esc to close.'
}
if ($arenaViews -contains $View -or $View -eq 'QuickGame' -or $View -eq 'MenuText') {
    $controls += ' XInput pad: stick move/cursor, A select/jump, X punch, B back/flop, Y berserk, Start start/pause, LB actor, LT walk. Release controls after changing screens. Confirmed preferences persist between launches.'
}
$previewProcess = Start-Process -FilePath $executable -ArgumentList $arguments -WorkingDirectory $repoPath -WindowStyle Hidden -PassThru
Write-Output "Native $View viewer started (process $($previewProcess.Id)). $controls"

$ErrorActionPreference = 'Stop'
$base   = Split-Path -Parent $MyInvocation.MyCommand.Path
$root   = Split-Path -Parent $base
if (-not (Test-Path (Join-Path $root 'Cliente\data\things\860\Tibia.dat'))) {
  foreach ($c in @('C:\OT_Gabbana', 'D:\OT_Gabbana', (Join-Path $env:USERPROFILE 'Desktop\OT_Gabbana'))) { if (Test-Path (Join-Path $c 'Cliente\data\things\860\Tibia.dat')) { $root = $c; break } }
}
if (-not (Test-Path (Join-Path $root 'Cliente\data\things\860\Tibia.dat'))) { Write-Host 'Nao achei a pasta do OT Gabbana (C:\OT_Gabbana). Coloque a pasta NeonCity_v__V__ dentro dela e rode de novo.'; exit 1 }
Write-Host ('Pasta do jogo: ' + $root)
$bk     = Join-Path $root 'Backup_NeonCity'
$pairs = @(
  @("$bk\Tibia.dat", (Join-Path $root 'Cliente\data\things\860\Tibia.dat')),
  @("$bk\Tibia.spr", (Join-Path $root 'Cliente\data\things\860\Tibia.spr')),
  @("$bk\items.otb", (Join-Path $root 'Servidor\data\items\items.otb')),
  @("$bk\items.xml", (Join-Path $root 'Servidor\data\items\items.xml')),
  @((Join-Path $root 'Servidor\data\world\Styller_antes_da_neon.otbm'), (Join-Path $root 'Servidor\data\world\Styller.otbm')))
foreach ($p in $pairs) { if (Test-Path $p[0]) { Copy-Item $p[0] $p[1] -Force; Write-Host ('Restaurado: ' + $p[1]) } }
$srv = Join-Path $root 'Servidor'; $pk = Join-Path $base 'servidor'
$enc1 = [Text.Encoding]::GetEncoding(28591)
foreach ($x in @('data\world\styller-spawn.xml', 'data\actions\actions.xml', 'data\globalevents\globalevents.xml')) {
  $file = Join-Path $srv $x
  if (Test-Path $file) {
    $s = $enc1.GetString([IO.File]::ReadAllBytes($file))
    $n = [regex]::Replace($s, '\r?\n?[ \t]*<!-- NEON CITY INICIO -->[\s\S]*?<!-- NEON CITY FIM -->\r?\n?', "`r`n")
    if ($n -ne $s) { [IO.File]::WriteAllBytes($file, $enc1.GetBytes($n)); Write-Host ('Bloco da Neon City removido: ' + $file) }
  }
}
if (Test-Path (Join-Path $pk 'arquivos.txt')) {
  foreach ($f in (Get-Content (Join-Path $pk 'arquivos.txt') | Where-Object { $_.Trim() -ne '' })) {
    $p = Join-Path $srv $f; if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force }
  }
  Write-Host 'NPCs e scripts da Neon City removidos.'
}
Remove-Item -LiteralPath (Join-Path $bk 'versao_instalada.txt') -Force -ErrorAction SilentlyContinue
Write-Host 'Tudo voltou ao original.'

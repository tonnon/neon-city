$ErrorActionPreference = 'Stop'
$base   = Split-Path -Parent $MyInvocation.MyCommand.Path
# confere o kit ANTES de mexer em qualquer coisa (quem roda o molde kit\_modelo ou uma copia incompleta cai aqui)
$falta = @('Tibia.dat', 'novos_sprites.bin', 'items.otb', 'novos_itens.xml', 'neon_area.bin', 'neon_town.bin', 'servidor\arquivos.txt', 'servidor\neon_spawns.xml', 'servidor\neon_actions.xml', 'servidor\neon_globalevents.xml') | Where-Object { -not (Test-Path (Join-Path $base $_)) }
if ($falta) {
  Write-Host ''
  Write-Host 'Esta pasta nao e o kit completo da Neon City. Nada foi alterado.'
  Write-Host ('Faltam: ' + ($falta -join ', '))
  Write-Host 'Use a pasta NeonCity_v(numero) inteira (extraia o .zip antes) e rode o INSTALAR.cmd de dentro dela.'
  exit 1
}
$root   = Split-Path -Parent $base
if (-not (Test-Path (Join-Path $root 'Cliente\data\things\860\Tibia.dat'))) {
  foreach ($c in @('C:\OT_Gabbana', 'D:\OT_Gabbana', (Join-Path $env:USERPROFILE 'Desktop\OT_Gabbana'))) { if (Test-Path (Join-Path $c 'Cliente\data\things\860\Tibia.dat')) { $root = $c; break } }
}
if (-not (Test-Path (Join-Path $root 'Cliente\data\things\860\Tibia.dat'))) { Write-Host 'Nao achei a pasta do OT Gabbana (C:\OT_Gabbana). Coloque a pasta NeonCity_v__V__ dentro dela e rode de novo.'; exit 1 }
Write-Host ('Neon City v__V__ - pasta do jogo: ' + $root)
$things = Join-Path $root 'Cliente\data\things\860'
$items  = Join-Path $root 'Servidor\data\items'
$world  = Join-Path $root 'Servidor\data\world'
$bk     = Join-Path $root 'Backup_NeonCity'
$DAT_OLD = '59690EA83CAFEF1822B9920898E9206C26DFC4C6EB0EB5CFB8DF45AF4872146B'; $OTB_OLD = 'BACB27F1E38BA1588356D06F2C27E6D062B266C92220A766E7AAF2DA3B44873F'
function Get-Sha($p) { (Get-FileHash $p -Algorithm SHA256).Hash }

if (Get-Process -Name 'OT_Gabbana','otclient_dx','otclient_gl' -ErrorAction SilentlyContinue) { Write-Host 'Feche o servidor e o cliente do jogo antes de instalar.'; exit 1 }
New-Item -ItemType Directory -Force -Path $bk | Out-Null
$verFile = Join-Path $bk 'versao_instalada.txt'
if (Test-Path $verFile) { Write-Host ('Versao instalada antes: v' + (Get-Content $verFile -TotalCount 1) + '  ->  agora: v__V__') } else { Write-Host 'Primeira instalacao da Neon City (v__V__).' }

# devolve o caminho do arquivo ORIGINAL (no backup), criando o backup se o atual ainda for o original
function Get-Original($cur, $name, $hash) {
  $b = Join-Path $bk $name
  if (Test-Path $b) {
    if ((Get-Sha $b) -ne $hash) { throw "O backup $name nao e o original. Nada foi alterado." }
    return $b
  }
  if ((Get-Sha $cur) -ne $hash) { throw "Seu $name e diferente do original do pacote e nao ha backup. Nada foi alterado." }
  Copy-Item $cur $b
  return $b
}

function Get-SprCount($path) {
  $fs = [IO.File]::OpenRead($path)
  try { $br = New-Object IO.BinaryReader($fs); [void]$br.ReadUInt32(); return $br.ReadUInt32() } finally { $fs.Close() }
}
function Write-NewSpr($src, $dst, $blobPath) {
  $blob = [IO.File]::ReadAllBytes($blobPath)
  $oldCount = [BitConverter]::ToUInt32($blob, 0); $add = [BitConverter]::ToUInt32($blob, 4)
  $fs = [IO.File]::OpenRead($src)
  try {
    $br = New-Object IO.BinaryReader($fs)
    $sig = $br.ReadUInt32(); $cnt = $br.ReadUInt32()
    if ($cnt -ne $oldCount) { return "Quantidade de sprites inesperada: $cnt" }
    $raw = $br.ReadBytes([int](4 * $cnt))
    $headEnd = 8 + 4 * [int64]$cnt; $dataLen = $fs.Length - $headEnd; $shift = [uint32](4 * $add)
    $offs = New-Object 'uint32[]' $cnt
    [Buffer]::BlockCopy($raw, 0, $offs, 0, $raw.Length)
    for ($i = 0; $i -lt $cnt; $i++) { if ($offs[$i] -ne 0) { $offs[$i] = $offs[$i] + $shift } }
    $out = [IO.File]::Create($dst)
    try {
      $bw = New-Object IO.BinaryWriter($out)
      $bw.Write([uint32]$sig); $bw.Write([uint32]($cnt + $add))
      $newRaw = New-Object 'byte[]' $raw.Length
      [Buffer]::BlockCopy($offs, 0, $newRaw, 0, $raw.Length)
      $bw.Write($newRaw)
      $pos = $headEnd + $shift + $dataLen; $p = 8
      for ($k = 0; $k -lt $add; $k++) { $ln = [BitConverter]::ToInt32($blob, $p); $bw.Write([uint32]$pos); $pos += $ln; $p += 4 + $ln }
      $bw.Flush()
      $fs.Position = $headEnd; $fs.CopyTo($out)
      $p = 8
      for ($k = 0; $k -lt $add; $k++) { $ln = [BitConverter]::ToInt32($blob, $p); $out.Write($blob, $p + 4, $ln); $p += 4 + $ln }
    } finally { $out.Close() }
  } finally { $fs.Close() }
  return 'ok'
}


$enc1 = [Text.Encoding]::GetEncoding(28591)
function Strip-Block($s) { return [regex]::Replace($s, '\r?\n?[ \t]*<!-- NEON CITY INICIO -->[\s\S]*?<!-- NEON CITY FIM -->\r?\n?', "`r`n") }
function Put-Block($file, $closeTag, $blockFile) {
  if (-not (Test-Path $file)) { throw "Arquivo nao encontrado: $file" }
  $b = Join-Path $bk ((Split-Path $file -Leaf) + '.original')
  if (-not (Test-Path $b)) { Copy-Item $file $b }
  $s = Strip-Block ($enc1.GetString([IO.File]::ReadAllBytes($file)))
  $blk = $enc1.GetString([IO.File]::ReadAllBytes($blockFile))
  $i = $s.LastIndexOf($closeTag)
  if ($i -lt 0) { throw "Nao achei $closeTag em $file" }
  $s = $s.Substring(0, $i).TrimEnd() + "`r`n<!-- NEON CITY INICIO -->`r`n" + $blk + "<!-- NEON CITY FIM -->`r`n" + $s.Substring($i)
  [IO.File]::WriteAllBytes($file, $enc1.GetBytes($s))
}
try {
  # 1. Tibia.dat
  $dat = Join-Path $things 'Tibia.dat'
  $null = Get-Original $dat 'Tibia.dat' $DAT_OLD
  Copy-Item (Join-Path $base 'Tibia.dat') $dat -Force
  Write-Host '[1/9] Tibia.dat atualizado.'

  # 2. Tibia.spr (sempre refeito a partir do original)
  $spr = Join-Path $things 'Tibia.spr'; $blob = Join-Path $base 'novos_sprites.bin'
  $bb = [IO.File]::ReadAllBytes($blob); $old = [BitConverter]::ToUInt32($bb, 0); $bb = $null
  $sb = Join-Path $bk 'Tibia.spr'
  if (-not (Test-Path $sb)) {
    if ((Get-SprCount $spr) -ne $old) { throw 'Seu Tibia.spr nao e o original e nao ha backup. Nada foi alterado.' }
    Write-Host '[2/9] Copiando o Tibia.spr original para o backup (arquivo grande)...'
    Copy-Item $spr $sb
  }
  Write-Host '[2/9] Gravando os sprites novos...'
  $r = Write-NewSpr $sb $spr $blob
  if ($r -ne 'ok') { Copy-Item $sb $spr -Force; throw $r }
  Write-Host '[2/9] Tibia.spr atualizado.'

  # 3. items.otb
  $otb = Join-Path $items 'items.otb'
  $null = Get-Original $otb 'items.otb' $OTB_OLD
  Copy-Item (Join-Path $base 'items.otb') $otb -Force
  Write-Host '[3/9] items.otb atualizado.'

  # 4. items.xml (parte do original ou remove os itens da versao anterior)
  $xml = Join-Path $items 'items.xml'; $xb = Join-Path $bk 'items.xml'
  if (Test-Path $xb) { $x = [IO.File]::ReadAllText($xb, [Text.Encoding]::UTF8) }
  else {
    $x = [IO.File]::ReadAllText($xml, [Text.Encoding]::UTF8)
    if (-not $x.Contains('<item id="32600"')) { Copy-Item $xml $xb }
    $x = [regex]::Replace($x, '<item id="(32[6-9]\d\d|3[3-9]\d\d\d)"[^\n]*?</item>\r?\n?', '')
  }
  $new = [IO.File]::ReadAllText((Join-Path $base 'novos_itens.xml'), [Text.Encoding]::UTF8)
  $i = $x.LastIndexOf('</items>')
  $x = $x.Substring(0, $i) + "`n" + $new + $x.Substring($i)
  [IO.File]::WriteAllText($xml, $x, (New-Object Text.UTF8Encoding($true)))
  Write-Host '[4/9] items.xml atualizado.'

  # 5. mapa (sempre a partir do original)
  $map = Join-Path $world 'Styller.otbm'; $orig = Join-Path $world 'Styller_antes_da_neon.otbm'
  if (-not (Test-Path $orig)) { Copy-Item $map $orig }
  $enc = [Text.Encoding]::GetEncoding(28591)
  $bytes = [IO.File]::ReadAllBytes($orig); $s = $enc.GetString($bytes)
  if ($s.IndexOf('Neon City', [StringComparison]::Ordinal) -ge 0) { throw 'O backup do mapa ja contem a Neon City.' }
  $pat = -join [char[]](0xFF, 0xFE, 0x0C, 0xFE, 0x0D)
  $i = $s.IndexOf($pat, [StringComparison]::Ordinal)
  if ($i -lt 0 -or $s.IndexOf($pat, $i + 1, [StringComparison]::Ordinal) -ge 0) { throw 'Nao reconheci a lista de cidades do mapa.' }
  $s = $null; $i = $i + 1
  $area = [IO.File]::ReadAllBytes((Join-Path $base 'neon_area.bin')); $town = [IO.File]::ReadAllBytes((Join-Path $base 'neon_town.bin'))
  $fs = [IO.File]::Open($map, 'Create')
  try { $fs.Write($bytes, 0, $i); $fs.Write($area, 0, $area.Length); $fs.Write($bytes, $i, 2); $fs.Write($town, 0, $town.Length); $fs.Write($bytes, $i + 2, $bytes.Length - $i - 2) } finally { $fs.Close() }
  Write-Host '[5/9] Neon City v__V__ colocada no mapa.'
  # 6. NPCs, scripts e objetos interativos
  $srv = Join-Path $root 'Servidor'; $pk = Join-Path $base 'servidor'
  $lista = Get-Content (Join-Path $pk 'arquivos.txt') | Where-Object { $_.Trim() -ne '' }
  foreach ($f in $lista) {
    $dst = Join-Path $srv $f
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
    Copy-Item -LiteralPath (Join-Path $pk $f) -Destination $dst -Force
  }
  Write-Host ('[6/9] ' + $lista.Count + ' arquivos de NPCs/scripts copiados.')

  # 7-9. registros (blocos marcados, refeitos a cada instalacao)
  Put-Block (Join-Path $srv 'data\world\styller-spawn.xml') '</spawns>' (Join-Path $pk 'neon_spawns.xml')
  Write-Host '[7/9] NPCs, carros, drones e bonecos de treino adicionados ao styller-spawn.xml.'
  Put-Block (Join-Path $srv 'data\actions\actions.xml') '</actions>' (Join-Path $pk 'neon_actions.xml')
  Write-Host '[8/9] Maquinas, cabines, teloes e terminais registrados (actions.xml).'
  Put-Block (Join-Path $srv 'data\globalevents\globalevents.xml') '</globalevents>' (Join-Path $pk 'neon_globalevents.xml')
  Write-Host '[9/9] Efeitos de ambiente registrados (globalevents.xml).'
  Write-Host ''
  Set-Content -Path $verFile -Value '__V__' -Encoding ASCII
  Write-Host 'Tudo pronto! Neon City v__V__ instalada. Ligue o servidor e o cliente. Com o GOD: /goto 15509,15511,7  (ou fale com o Piloto do Spinner no heliponto)'
} catch {
  Write-Host ''
  Write-Host ('ERRO: ' + $_.Exception.Message)
  exit 1
}

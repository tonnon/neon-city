# Neon City - launcher do jogo no SEU PC (127.0.0.1) e posicao do GOD para testes.
# Rodar pelo VS Code: Terminal > Executar Tarefa (Ctrl+Shift+B = jogar).
#   jogo.ps1 jogar [lugar]   liga banco + servidor + cliente no seu PC; com lugar, o GOD ja entra la
#   jogo.ps1 goto <lugar>    leva o GOD ao lugar: deslogado grava no banco; logado teleporta em ~1 s
#   jogo.ps1 status          o que esta ligado e onde o GOD esta
# lugar = um nome de $LUGARES ou "x,y,z" (coordenada absoluta, a mesma do /goto).
param([string]$Acao = 'jogar', [string]$Lugar = '')
$ErrorActionPreference = 'Continue'

$ROOT = 'C:\OT_Gabbana'; if ($env:OT_ROOT) { $ROOT = $env:OT_ROOT }
$GOD  = 'GOD Neuromancer'
$LUGARES = [ordered]@{
  'templo'    = '15509,15511,7'   # praca do templo da Neon City
  'chateau'   = '15444,15456,7'   # Chateau do Merovingio (entrada)
  'backdoors' = '15421,15450,7'   # Backdoors (porta da rua)
  'esquina'   = '15388,15388,7'   # esquina do anel externo (curva dos carros)
  'rua'       = '15522,15466,7'   # calcada de Chiba: fachadas de 5 andares e carros passando
  'construto' = '15398,15397,7'   # as duas poltronas, a TV e as pilulas
  'ninsei'    = '15525,15410,7'   # feira noturna da Nin-Sei
  'murada'    = '15599,15511,7'   # beco dos corticos da Cidade Murada
  'drivein'   = '15558,15537,7'   # Cine Nuvem de Prata
  'columbario'= '15567,15510,7'   # Columbario do Canal
  'arena'     = '15455,15527,7'   # dentro da Arena Pacifica
}
$SRV  = Join-Path $ROOT 'Servidor'
$DB   = Join-Path $ROOT 'MariaDB'
$ADMIN = Join-Path $DB 'bin\mariadb-admin.exe'; if (-not (Test-Path $ADMIN)) { $ADMIN = Join-Path $DB 'bin\mysqladmin.exe' }
$CLI   = Join-Path $DB 'bin\mariadb.exe';       if (-not (Test-Path $CLI))   { $CLI   = Join-Path $DB 'bin\mysql.exe' }
# usuario, senha e banco: os mesmos do servidor (config.lua); nada de senha neste arquivo, que e publico
$CFG = Get-Content (Join-Path $SRV 'config.lua') -ErrorAction SilentlyContinue
function Get-Cfg($k) { foreach ($l in $CFG) { if ($l -match ('^\s*' + $k + '\s*=\s*"([^"]*)"')) { return $Matches[1] } } }
$DBUSER = Get-Cfg 'sqlUser'; $DBPASS = Get-Cfg 'sqlPass'; $DBNAME = Get-Cfg 'sqlDatabase'
$GOTO_FILE = Join-Path $SRV 'data\neon_goto.txt'
$CLIENT_CFG = Join-Path $env:APPDATA 'OTClientV8\ot-gabbana\config.otml'
$LATIN1 = [Text.Encoding]::GetEncoding(28591)

# globalevent do servidor: le data/neon_goto.txt e teleporta o GOD quando ele estiver logado
$HOOK_LUA = @'
-- Neon City (teste): leva o GOD ao ponto pedido por tools/jogo.ps1 (arquivo data/neon_goto.txt).
local ARQ, NOME = "data/neon_goto.txt", "GOD Neuromancer"
function onThink(interval, lastExecution, thinkInterval)
	local f = io.open(ARQ, "r")
	if not f then return true end
	local s = f:read("*a") or ""
	f:close()
	local x, y, z = s:match("(%d+)%D+(%d+)%D+(%d+)")
	if not x then os.remove(ARQ) return true end
	local cid = getPlayerByName(NOME)
	if not cid or not isPlayer(cid) then return true end -- espera o GOD logar
	local pos = {x = tonumber(x), y = tonumber(y), z = tonumber(z)}
	os.remove(ARQ)
	doTeleportThing(cid, pos, false)
	doSendMagicEffect(pos, CONST_ME_TELEPORT)
	doPlayerSendTextMessage(cid, MESSAGE_STATUS_CONSOLE_BLUE, "Neon City: GOD levado para " .. x .. "," .. y .. "," .. z)
	return true
end
'@

function Test-Server { [bool](Get-Process -Name 'OT_Gabbana' -ErrorAction SilentlyContinue) }
function Test-Client { [bool](Get-Process -Name 'otclient_dx', 'otclient_gl' -ErrorAction SilentlyContinue) }
function Test-Port($p) {
  $c = New-Object Net.Sockets.TcpClient
  try { return ($c.ConnectAsync('127.0.0.1', $p).Wait(700) -and $c.Connected) } catch { return $false } finally { $c.Close() }
}
function Stop-Erro($msg) { Write-Host ''; Write-Host ('ERRO: ' + $msg); exit 1 }

function Invoke-Sql($q) {
  $out = & $CLI "-u$DBUSER" "-p$DBPASS" $DBNAME -N -B -e $q 2>&1
  if ($LASTEXITCODE -ne 0) { Stop-Erro ('banco: ' + ($out -join ' ')) }
  return $out
}

function Start-Db {
  if (-not (Test-Path (Join-Path $DB 'bin\mariadbd.exe'))) { Stop-Erro "nao achei o MariaDB em $DB" }
  if (-not (Test-Path (Join-Path $DB 'data\gabbana_ok.txt'))) { Stop-Erro 'o banco do jogo ainda nao foi criado: rode C:\OT_Gabbana\JOGAR_NO_PC.cmd uma vez.' }
  & $ADMIN "-u$DBUSER" "-p$DBPASS" ping 2>$null | Out-Null
  if ($LASTEXITCODE -eq 0) { return }
  Write-Host 'Ligando o MariaDB...'
  $ini = Join-Path $DB 'data\my.ini'
  if (Test-Path $ini) { $a = @("--defaults-file=`"$ini`"", '--console') } else { $a = @("--datadir=`"$DB\data`"", '--port=3306', '--console') }
  Start-Process -WindowStyle Minimized (Join-Path $DB 'bin\mariadbd.exe') -ArgumentList $a
  for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep 1
    & $ADMIN "-u$DBUSER" "-p$DBPASS" ping 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) { return }
  }
  Stop-Erro 'o MariaDB nao respondeu em 60 s (veja a janela minimizada do MariaDB).'
}

# instala (ou atualiza) o globalevent de teleporte; vale a partir da proxima vez que o servidor ligar
function Install-Hook {
  $lua = Join-Path $SRV 'data\globalevents\scripts\neon_dev_goto.lua'
  if (-not (Test-Path $lua) -or [IO.File]::ReadAllText($lua) -ne $HOOK_LUA) {
    [IO.File]::WriteAllText($lua, $HOOK_LUA, (New-Object Text.UTF8Encoding($false)))
  }
  $xml = Join-Path $SRV 'data\globalevents\globalevents.xml'
  $s = $LATIN1.GetString([IO.File]::ReadAllBytes($xml))
  if ($s.Contains('NEON DEV INICIO')) { return }
  $bak = "$xml.antes_neon_dev"; if (-not (Test-Path $bak)) { Copy-Item $xml $bak }
  $i = $s.LastIndexOf('</globalevents>')
  if ($i -lt 0) { Stop-Erro "nao achei </globalevents> em $xml" }
  $blk = "<!-- NEON DEV INICIO (tools/jogo.ps1: teleporte do GOD para testes) -->`r`n`t<globalevent name=`"neonDevGoto`" interval=`"1000`" event=`"script`" value=`"neon_dev_goto.lua`"/>`r`n<!-- NEON DEV FIM -->`r`n"
  [IO.File]::WriteAllBytes($xml, $LATIN1.GetBytes($s.Substring(0, $i) + $blk + $s.Substring($i)))
  Write-Host 'Teleporte do GOD instalado no servidor (globalevents.xml).'
}

function Resolve-Lugar($l) {
  $k = $l.Trim().ToLower()
  if ($LUGARES.Contains($k)) { $l = $LUGARES[$k] }
  if ($l -notmatch '^\s*(\d+)\s*[,; ]\s*(\d+)\s*[,; ]\s*(\d+)\s*$') {
    Stop-Erro ("lugar invalido: '$l'. Use x,y,z ou um destes: " + (($LUGARES.Keys) -join ', '))
  }
  $p = @([int]$Matches[1], [int]$Matches[2], [int]$Matches[3])
  if ($p[2] -gt 15 -or $p[0] -lt 1 -or $p[1] -lt 1 -or $p[0] -gt 65000 -or $p[1] -gt 65000) { Stop-Erro "coordenada fora do mapa: $l" }
  return $p
}

function Set-GodPos($l) {
  $p = Resolve-Lugar $l
  $txt = ($p -join ',')
  Start-Db
  $srvOn = Test-Server
  $online = 0
  if ($srvOn) { $online = [int]((Invoke-Sql "SELECT online FROM players WHERE name = '$GOD'") | Select-Object -First 1) }
  if (-not $srvOn) { Remove-Item $GOTO_FILE -ErrorAction SilentlyContinue }   # pedido velho nao vale mais
  if ($online -eq 0) {
    Invoke-Sql "UPDATE players SET posx = $($p[0]), posy = $($p[1]), posz = $($p[2]) WHERE name = '$GOD'" | Out-Null
  }
  if ($srvOn) { [IO.File]::WriteAllText($GOTO_FILE, $txt) }
  if ($online -eq 0) { Write-Host "GOD posicionado: entra em $txt no proximo login."; return }
  for ($i = 0; $i -lt 30; $i++) { Start-Sleep -Milliseconds 200; if (-not (Test-Path $GOTO_FILE)) { Write-Host "GOD teleportado agora para $txt."; return } }
  Write-Host "O GOD esta logado, mas o servidor nao leu o pedido (ele foi ligado antes do teleporte ser instalado)."
  Write-Host "No jogo: /goto $txt  (da proxima vez que o servidor ligar, isto passa a ser automatico)."
}

function Set-ClientServer($name, $hostStr) {
  if ((Test-Client) -or -not (Test-Path $CLIENT_CFG)) { return }
  $t = $LATIN1.GetString([IO.File]::ReadAllBytes($CLIENT_CFG))
  $n = [regex]::Replace($t, '(?m)^server: .*$', "server: $name")
  $n = [regex]::Replace($n, '(?m)^host: .*$', "host: $hostStr")
  if ($n -ne $t) { [IO.File]::WriteAllBytes($CLIENT_CFG, $LATIN1.GetBytes($n)) }
}

function Start-Client {
  if (Test-Client) { Write-Host 'O cliente ja esta aberto.'; return }
  Start-Process -FilePath (Join-Path $ROOT 'Cliente\otclient_dx.exe') -WorkingDirectory (Join-Path $ROOT 'Cliente')
  Write-Host 'Cliente aberto.'
}

function Show-Status {
  Write-Host ('Servidor: ' + $(if (Test-Server) { if (Test-Port 7171) { 'ligado' } else { 'carregando' } } else { 'desligado' }))
  Write-Host ('Cliente:  ' + $(if (Test-Client) { 'aberto' } else { 'fechado' }))
  & $ADMIN "-u$DBUSER" "-p$DBPASS" ping 2>$null | Out-Null
  if ($LASTEXITCODE -ne 0) { Write-Host 'Banco:    desligado'; return }
  Write-Host 'Banco:    ligado'
  $r = (Invoke-Sql "SELECT posx, posy, posz, online FROM players WHERE name = '$GOD'") -split "`t"
  Write-Host ("GOD:      $($r[0]),$($r[1]),$($r[2])" + $(if ($r[3] -eq '1') { ' (logado)' } else { '' }))
}

switch ($Acao.ToLower()) {
  'jogar' {
    Start-Db
    if (-not (Test-Server)) { Install-Hook; Remove-Item $GOTO_FILE -ErrorAction SilentlyContinue }
    if ($Lugar) { Set-GodPos $Lugar }
    if (-not (Test-Server)) {
      Write-Host 'Ligando o servidor (janela "OT Gabbana - Servidor"; para desligar, no jogo: /shutdown)...'
      # caminho completo: com NoDefaultCurrentDirectoryInExePath o cmd nao acha o exe so pelo nome
      $exe = Join-Path $SRV 'OT_Gabbana.exe'
      Start-Process cmd.exe -WorkingDirectory $SRV -ArgumentList '/c', "title OT Gabbana - Servidor (nao feche) & `"$exe`" || pause"
      $t0 = Get-Date
      while (-not (Test-Port 7171)) {
        Start-Sleep 2
        $s = [int]((Get-Date) - $t0).TotalSeconds
        if (-not (Test-Server) -and $s -gt 10) { Stop-Erro 'o servidor fechou enquanto carregava: veja a mensagem na janela dele.' }
        if ($s -gt 300) { Stop-Erro 'o servidor nao abriu a porta 7171 em 5 minutos.' }
        if ($s % 10 -lt 2) { Write-Host "  carregando o mapa... $s s" }
      }
      Write-Host ('Servidor pronto em ' + [int]((Get-Date) - $t0).TotalSeconds + ' s.')
    } else { Write-Host 'O servidor ja estava ligado.' }
    Set-ClientServer 'OT Gabbana' '127.0.0.1:7171:860:12'   # cliente sempre no seu PC
    Start-Client
    Show-Status
  }
  'goto' {
    if (-not $Lugar) { Stop-Erro ('diga o lugar: x,y,z ou ' + (($LUGARES.Keys) -join ', ')) }
    Set-GodPos $Lugar
  }
  'status' { Show-Status }
  default { Stop-Erro "acao desconhecida: $Acao (use jogar, goto ou status)" }
}

$ErrorActionPreference = "Continue"

function Get-PrimaryName {
    foreach ($container in @("fb-rs1", "fb-rs2", "fb-rs3")) {
        $name = docker exec $container mongosh --quiet --eval "const p = rs.status().members.find(m => m.stateStr === 'PRIMARY'); if (p) print(p.name)" 2>$null
        if ($LASTEXITCODE -eq 0 -and $name) {
            return ($name | Select-Object -First 1).Trim()
        }
    }
    return $null
}

function Get-MemberState {
    param($Container, $MemberName)
    $state = docker exec $Container mongosh --quiet --eval "const s = rs.status().members.find(m => m.name === '$MemberName'); if (s) print(s.stateStr)" 2>$null
    if ($LASTEXITCODE -eq 0 -and $state) {
        return ($state | Select-Object -First 1).Trim()
    }
    return $null
}

function Show-Members {
    param($Container)
    docker exec $Container mongosh --quiet --eval "printjson(rs.status().members.map(m => ({name: m.name, state: m.stateStr, health: m.health})))"
}

$primary = Get-PrimaryName
if (-not $primary) {
    Write-Output "No hay primario revisa el replica set"
    exit 1
}

$primaryContainer = $primary.Split(":")[0]
Write-Output ("Primario antes " + $primary)
Show-Members $primaryContainer

$inicio = Get-Date
docker stop $primaryContainer | Out-Null
Write-Output ("Contenedor detenido " + $primaryContainer)

$nuevo = $null
while (((Get-Date) - $inicio).TotalSeconds -lt 60) {
    Start-Sleep -Milliseconds 500
    $nuevo = Get-PrimaryName
    if ($nuevo -and $nuevo -ne $primary) {
        break
    }
}

$tiempo = ((Get-Date) - $inicio).TotalSeconds
if (-not $nuevo -or $nuevo -eq $primary) {
    Write-Output "No se eligio un nuevo primario en 60 segundos"
    exit 1
}

Write-Output ("Nuevo primario " + $nuevo)
Write-Output ("Tiempo de eleccion " + [math]::Round($tiempo, 2) + " segundos")
Show-Members ($nuevo.Split(":")[0])

docker start $primaryContainer | Out-Null
Write-Output ("Contenedor reiniciado " + $primaryContainer)

$estado = $null
$inicio2 = Get-Date
while (((Get-Date) - $inicio2).TotalSeconds -lt 60) {
    Start-Sleep -Seconds 1
    $estado = Get-MemberState $primaryContainer $primary
    if ($estado -eq "SECONDARY") {
        break
    }
}

Write-Output ("Estado del nodo reiniciado " + $estado)
Show-Members ($nuevo.Split(":")[0])

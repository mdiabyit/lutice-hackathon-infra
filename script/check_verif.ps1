# On force la mise à jour des données en interrogeant l'API à chaque lancement
Write-Host "🔄 Actualisation des données Scaleway..." -ForegroundColor Gray
$data = Invoke-RestMethod -Uri "http://localhost:5000/api/instances" -Method Get

# 1. Affichage Complet et Propre (Uniquement GR4)
Write-Host "`n--- TABLEAU DE BORD GROUPE 4 ---" -ForegroundColor Cyan
$gr4 = $data | Where-Object { $_.name -like "*gr4*" }

if ($null -eq $gr4) {
    Write-Host "Aucune instance GR4 trouvée." -ForegroundColor Yellow
} else {
    $gr4 | Format-Table name, offre, state, ip, volume, id -AutoSize
}

# 2. Boucle de suppression interactive
foreach ($srv in $gr4) {
    # Protection stricte pour ne pas supprimer l'instance de prod
    if ($srv.name -notlike "*lerebours*") {
        Write-Host ""
        $choice = Read-Host "[O/N] Supprimer $($srv.name) (IP: $($srv.ip)) ?"
        if ($choice -eq "O" -or $choice -eq "o") {
            $res = Invoke-RestMethod -Uri "http://localhost:5000/api/cleanup-confirm" -Method Post -Body ($srv | ConvertTo-Json) -ContentType "application/json"
            Write-Host "✅ Instance supprimée avec succès." -ForegroundColor Green
        } else {
            Write-Host "❌ Conservation de $($srv.name)." -ForegroundColor Yellow
        }
    }
}

Write-Host "`nTerminé." -ForegroundColor Cyan

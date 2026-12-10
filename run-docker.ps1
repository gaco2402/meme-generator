# Zaženi v mapi projekta:  powershell -ExecutionPolicy Bypass -File .\run-docker.ps1
# Izpis se shrani v docker-izpis.txt (za poročilo).
Start-Transcript -Path .\docker-izpis.txt -Force | Out-Null

Write-Host "`n>>> docker build -t meme-generator ." -ForegroundColor Cyan
docker build -t meme-generator .

docker rm -f meme-generator 2>$null | Out-Null

Write-Host "`n>>> docker run -p 5000:5000 meme-generator   (v ozadju: -d)" -ForegroundColor Cyan
docker run -d --name meme-generator -p 5000:5000 meme-generator

Start-Sleep -Seconds 3
Write-Host "`n>>> docker ps" -ForegroundColor Cyan
docker ps

Write-Host "`nOdpri http://localhost:5000" -ForegroundColor Green
Stop-Transcript | Out-Null

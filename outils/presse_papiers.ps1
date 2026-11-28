# Enregistre l'image du presse-papiers (bouton "Copier l'image" de Gemini) dans $Sortie (png)
param([string]$Sortie)
Remove-Item $Sortie -ErrorAction SilentlyContinue
for ($i = 0; $i -lt 20 -and -not (Test-Path $Sortie); $i++) {
  Start-Sleep 1
  powershell -STA -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms,System.Drawing; `$i=[System.Windows.Forms.Clipboard]::GetImage(); if(`$i){`$i.Save('$Sortie',[System.Drawing.Imaging.ImageFormat]::Png); [System.Windows.Forms.Clipboard]::Clear()}" | Out-Null
}
if (Test-Path $Sortie) { python -c "from PIL import Image;print(Image.open(r'$Sortie').size)" } else { "PRESSE-PAPIERS VIDE" }

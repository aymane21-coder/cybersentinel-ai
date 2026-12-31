Add-Type -AssemblyName System.Drawing

$BaseDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SlidesJson = Get-Content -Path (Join-Path $BaseDir "slides.json") -Raw -Encoding UTF8 | ConvertFrom-Json
$OutDir = Join-Path $BaseDir "frames"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$W = 1280
$H = 720

function New-RoundedPath([float]$x, [float]$y, [float]$w, [float]$h, [float]$r) {
    $path = New-Object System.Drawing.Drawing2D.GraphicsPath
    $d = $r * 2
    $path.AddArc($x, $y, $d, $d, 180, 90)
    $path.AddArc($x + $w - $d, $y, $d, $d, 270, 90)
    $path.AddArc($x + $w - $d, $y + $h - $d, $d, $d, 0, 90)
    $path.AddArc($x, $y + $h - $d, $d, $d, 90, 90)
    $path.CloseFigure()
    return $path
}

$total = $SlidesJson.Count

for ($idx = 0; $idx -lt $total; $idx++) {
    $s = $SlidesJson[$idx]
    $bmp = New-Object System.Drawing.Bitmap($W, $H)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit

    # Background gradient
    $bgRect = New-Object System.Drawing.Rectangle(0, 0, $W, $H)
    $bgBrush = New-Object System.Drawing.Drawing2D.LinearGradientBrush(
        $bgRect,
        [System.Drawing.Color]::FromArgb(255, 7, 11, 18),
        [System.Drawing.Color]::FromArgb(255, 13, 22, 36),
        45.0
    )
    $g.FillRectangle($bgBrush, $bgRect)

    # Subtle cyber grid
    $gridPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(14, 56, 189, 248), 1)
    for ($x = 0; $x -lt $W; $x += 64) { $g.DrawLine($gridPen, $x, 0, $x, $H) }
    for ($y = 0; $y -lt $H; $y += 64) { $g.DrawLine($gridPen, 0, $y, $W, $y) }

    # Top accent bar
    $topRect = New-Object System.Drawing.Rectangle(0, 0, $W, 5)
    $topBrush = New-Object System.Drawing.Drawing2D.LinearGradientBrush(
        $topRect,
        [System.Drawing.Color]::FromArgb(255, 56, 189, 248),
        [System.Drawing.Color]::FromArgb(255, 34, 197, 94),
        0.0
    )
    $g.FillRectangle($topBrush, $topRect)

    # Fonts & Brushes
    $fTag = New-Object System.Drawing.Font("Segoe UI", 12, [System.Drawing.FontStyle]::Bold)
    $fBadge = New-Object System.Drawing.Font("Consolas", 10.5, [System.Drawing.FontStyle]::Bold)
    $fTitle = New-Object System.Drawing.Font("Segoe UI", 31, [System.Drawing.FontStyle]::Bold)
    $fSub = New-Object System.Drawing.Font("Segoe UI", 16, [System.Drawing.FontStyle]::Regular)
    $fCardTitle = New-Object System.Drawing.Font("Segoe UI", 15, [System.Drawing.FontStyle]::Bold)
    $fCardBody = New-Object System.Drawing.Font("Segoe UI", 12.5, [System.Drawing.FontStyle]::Regular)
    $fFooter = New-Object System.Drawing.Font("Segoe UI", 11.5, [System.Drawing.FontStyle]::Bold)
    $fCaption = New-Object System.Drawing.Font("Segoe UI", 13.5, [System.Drawing.FontStyle]::Regular)

    $bCyan = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 56, 189, 248))
    $bLightCyan = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 186, 230, 253))
    $bWhite = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 248, 250, 252))
    $bMuted = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 148, 163, 184))
    $bBody = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 203, 213, 225))
    $bGreen = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 34, 197, 94))
    $bLightGreen = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 134, 239, 172))

    # Tag
    $g.DrawString($s.tag, $fTag, $bCyan, 64, 38)

    # Badge pill
    $badgeSize = $g.MeasureString($s.badge, $fBadge)
    $bw = [float]($badgeSize.Width + 24)
    $bx = [float]($W - 64 - $bw)
    $badgePath = New-RoundedPath $bx 32 $bw 30 15
    $g.FillPath((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(36, 56, 189, 248))), $badgePath)
    $g.DrawPath((New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(120, 56, 189, 248), 1.2)), $badgePath)
    $g.DrawString($s.badge, $fBadge, $bLightCyan, ($bx + 12), 39)

    # Title & Subtitle
    $g.DrawString($s.title, $fTitle, $bWhite, 64, 82)
    $subRect = New-Object System.Drawing.RectangleF(64, 148, ($W - 128), 64)
    $g.DrawString($s.subtitle, $fSub, $bMuted, $subRect)

    # Cards
    $cards = $s.cards
    $count = $cards.Count
    $cols = if ($count -eq 4) { 2 } else { $count }
    $gap = 22
    $areaW = $W - 128
    $cardW = [float](($areaW - $gap * ($cols - 1)) / $cols)
    $cardH = if ($count -eq 4) { 148.0 } else { 240.0 }
    $startY = if ($count -eq 4) { 228.0 } else { 242.0 }

    for ($i = 0; $i -lt $count; $i++) {
        $c = $cards[$i]
        $col = $i % $cols
        $row = [math]::Floor($i / $cols)
        $cx = [float](64 + $col * ($cardW + $gap))
        $cy = [float]($startY + $row * ($cardH + 20))

        $cardPath = New-RoundedPath $cx $cy $cardW $cardH 14
        $g.FillPath((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(225, 17, 24, 39))), $cardPath)
        $borderCol = if ($i -eq 0) { [System.Drawing.Color]::FromArgb(145, 56, 189, 248) } else { [System.Drawing.Color]::FromArgb(65, 148, 163, 184) }
        $g.DrawPath((New-Object System.Drawing.Pen($borderCol, 1.5)), $cardPath)

        # Dot
        $dotBrush = if ($i % 2 -eq 0) { $bCyan } else { $bGreen }
        $g.FillEllipse($dotBrush, ($cx + 20), ($cy + 24), 10, 10)

        # Card Title
        $ctRect = New-Object System.Drawing.RectangleF(($cx + 38), ($cy + 17), ($cardW - 54), 34)
        $g.DrawString($c.title, $fCardTitle, $bWhite, $ctRect)

        # Card Body
        $cbRect = New-Object System.Drawing.RectangleF(($cx + 20), ($cy + 58), ($cardW - 40), ($cardH - 70))
        $g.DrawString($c.body, $fCardBody, $bBody, $cbRect)
    }

    # Footer banner
    $footPath = New-RoundedPath 64 566 ($W - 128) 42 10
    $g.FillPath((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(28, 34, 197, 94))), $footPath)
    $g.DrawPath((New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(95, 34, 197, 94), 1.2)), $footPath)
    $g.DrawString(("> " + $s.footer), $fFooter, $bLightGreen, 82, 577)

    # Bottom subtitle bar
    $g.FillRectangle((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(240, 3, 7, 18))), 0, 628, $W, 92)
    $g.DrawLine((New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 30, 41, 59), 1)), 0, 628, $W, 628)

    $capRect = New-Object System.Drawing.RectangleF(64, 642, ($W - 210), 66)
    $g.DrawString($s.caption, $fCaption, $bWhite, $capRect)

    $numText = "{0:D2} / {1:D2}" -f ($idx + 1), $total
    $g.DrawString($numText, $fBadge, $bMuted, ($W - 124), 664)

    # Progress bar at very bottom
    $progW = [int](($W * ($idx + 1)) / $total)
    $g.FillRectangle($bCyan, 0, ($H - 4), $progW, 4)

    $outPath = Join-Path $OutDir ("slide_{0:D2}.png" -f ($idx + 1))
    $bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose()
    $bmp.Dispose()
}

Write-Output "Rendered $total HD slides to $OutDir"

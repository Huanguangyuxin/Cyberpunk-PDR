# Zero-dependency Windows 10/11 local HTTP 206 Range streaming server for AFTERIMAGE (`dist/`).
# Avoids loading a ~930 MB Base64 single-file HTML into browser DOM RAM and unlocks full
# multi-core TaskWorkerPool BC7 texture transcoding + persistent D3D12 shader cache.
param(
  [string]$DistDir = (Join-Path $PSScriptRoot "..\dist"),
  [int]$PreferredPort = 64888,
  [switch]$NoOpen
)

$ErrorActionPreference = "Stop"
$ResolvedDist = (Resolve-Path -LiteralPath $DistDir).Path

function Get-FreeLoopbackPort([int]$StartPort) {
  for ($p = $StartPort; $p -lt ($StartPort + 50); $p++) {
    try {
      $probe = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $p)
      $probe.Start()
      $probe.Stop()
      return $p
    } catch {}
  }
  $ephemeral = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 0)
  $ephemeral.Start()
  $port = ([System.Net.IPEndPoint]$ephemeral.LocalEndpoint).Port
  $ephemeral.Stop()
  return $port
}

function Get-MimeType([string]$Path) {
  $ext = [System.IO.Path]::GetExtension($Path).ToLowerInvariant()
  switch ($ext) {
    ".html" { return "text/html; charset=utf-8" }
    ".js"   { return "text/javascript; charset=utf-8" }
    ".mjs"  { return "text/javascript; charset=utf-8" }
    ".cjs"  { return "text/javascript; charset=utf-8" }
    ".json" { return "application/json; charset=utf-8" }
    ".css"  { return "text/css; charset=utf-8" }
    ".wasm" { return "application/wasm" }
    ".png"  { return "image/png" }
    ".jpg"  { return "image/jpeg" }
    ".jpeg" { return "image/jpeg" }
    ".svg"  { return "image/svg+xml" }
    ".flac" { return "audio/flac" }
    default { return "application/octet-stream" }
  }
}

$Port = Get-FreeLoopbackPort -StartPort $PreferredPort
$Prefix = "http://127.0.0.1:$Port/"
$Listener = [System.Net.HttpListener]::new()
$Listener.Prefixes.Add($Prefix)
$Listener.Start()

Write-Host ""
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host "  AFTERIMAGE · Windows 流式高性能预览服已启动" -ForegroundColor Cyan
Write-Host "  入口地址: $Prefix" -ForegroundColor Green
Write-Host "  优势: HTTP 206 按需流式加载 + 多核并行 BC7 纹理转码 + 省约 1GB 内存" -ForegroundColor Yellow
Write-Host "  提示: 关闭此窗口即可停止本地服务 (Ctrl+C)" -ForegroundColor Gray
Write-Host "==============================================================" -ForegroundColor Cyan

if (-not $NoOpen) {
  $BrowserCandidates = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LocalAppData\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
    "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
  )
  $FoundBrowser = $BrowserCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
  if ($FoundBrowser) {
    Start-Process -FilePath $FoundBrowser -ArgumentList @("--enable-unsafe-webgpu", "--new-window", $Prefix) | Out-Null
  } else {
    Start-Process $Prefix | Out-Null
  }
}

try {
  while ($Listener.IsListening) {
    $Context = $Listener.GetContext()
    $Req = $Context.Request
    $Res = $Context.Response
    try {
      $RawPath = [System.Uri]::UnescapeDataString($Req.Url.AbsolutePath).TrimStart('/')
      if ($RawPath.StartsWith("__forgeax-bundle/")) {
        $RawPath = $RawPath.Substring("__forgeax-bundle/".Length)
      }
      if ([string]::IsNullOrWhiteSpace($RawPath)) {
        $RawPath = "index.html"
      }
      $Candidate = [System.IO.Path]::GetFullPath((Join-Path $ResolvedDist ($RawPath -replace '/', '\')))
      if (-not $Candidate.StartsWith($ResolvedDist, [System.StringComparison]::OrdinalIgnoreCase) -or -not (Test-Path -LiteralPath $Candidate -PathType Leaf)) {
        $Res.StatusCode = 404
        $Res.Close()
        continue
      }

      $FileInfo = [System.IO.FileInfo]::new($Candidate)
      $TotalLen = $FileInfo.Length
      $Res.ContentType = Get-MimeType -Path $Candidate
      $Res.AddHeader("Accept-Ranges", "bytes")
      $Res.AddHeader("Cache-Control", "no-cache")

      $RangeHeader = $Req.Headers["Range"]
      $Start = 0L
      $End = $TotalLen - 1L
      $IsPartial = $false

      if ($RangeHeader -and $RangeHeader -match '^bytes=(\d+)-(\d*)$') {
        $Start = [int64]$Matches[1]
        if (-not [string]::IsNullOrEmpty($Matches[2])) {
          $End = [Math]::Min([int64]$Matches[2], $TotalLen - 1L)
        }
        if ($Start -ge 0 -and $Start -le $End -and $Start -lt $TotalLen) {
          $IsPartial = $true
        }
      }

      if ($Req.HttpMethod -eq "HEAD") {
        $Res.StatusCode = 200
        $Res.ContentLength64 = $TotalLen
        $Res.Close()
        continue
      }

      $SliceLen = ($End - $Start) + 1L
      if ($IsPartial) {
        $Res.StatusCode = 206
        $Res.AddHeader("Content-Range", "bytes $Start-$End/$TotalLen")
      } else {
        $Res.StatusCode = 200
      }
      $Res.ContentLength64 = $SliceLen

      $Fs = [System.IO.File]::Open($Candidate, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
      try {
        if ($Start -gt 0) { [void]$Fs.Seek($Start, [System.IO.SeekOrigin]::Begin) }
        $Buf = New-Object byte[] 262144
        $Remaining = $SliceLen
        while ($Remaining -gt 0) {
          $ToRead = [int][Math]::Min([int64]$Buf.Length, $Remaining)
          $ReadCount = $Fs.Read($Buf, 0, $ToRead)
          if ($ReadCount -le 0) { break }
          $Res.OutputStream.Write($Buf, 0, $ReadCount)
          $Remaining -= $ReadCount
        }
      } finally {
        $Fs.Dispose()
      }
      $Res.OutputStream.Flush()
      $Res.Close()
    } catch {
      try { $Res.Abort() } catch {}
    }
  }
} finally {
  $Listener.Stop()
  $Listener.Close()
}

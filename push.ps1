<#
  push.ps1 - creates the GitHub repo and pushes the capstone.
  Needs: git, GitHub CLI (gh) logged in (gh auth login), and Python.
  Usage (PowerShell, inside this folder):
      .\push.ps1
      .\push.ps1 -RepoName "my-repo" -Visibility private
#>
param(
    [string]$RepoName   = "nand2tetris-capstone-box-2501350074",
    [ValidateSet("public","private")][string]$Visibility = "public"
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# 1. self-test (python or py launcher)
$py = if (Get-Command python -ErrorAction SilentlyContinue) { "python" } else { "py" }
& $py capstone\tests\verify.py
if ($LASTEXITCODE -ne 0) { throw "Self-tests failed - not pushing." }

# 2. check tools
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "git is not installed." }
if (-not (Get-Command gh  -ErrorAction SilentlyContinue)) { throw "GitHub CLI not installed: winget install GitHub.cli" }
$ErrorActionPreference = "Continue"
gh auth status *> $null
$loggedIn = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = "Stop"
if (-not $loggedIn) { gh auth login }

# 3. local repo
if (-not (Test-Path .git)) { git init -b main }
if (-not (git config user.name))  { git config user.name "Kunal Sharma" }
if (-not (git config user.email)) {
    $mail = Read-Host "Enter your GitHub e-mail for commits"
    git config user.email $mail
}
git add .
git commit -m "Capstone: Hack computer, Python assembler and Box program (Kunal Sharma, 2501350074, K=74)"

# 4. create GitHub repo + push
gh repo create $RepoName --$Visibility --source=. --remote=origin --push `
   --description "Nand2Tetris capstone - Kunal Sharma (2501350074): CPU/Memory/Computer, assembler.py, Box.asm"

Write-Host "`nDone! Repo: " -NoNewline
gh repo view --web

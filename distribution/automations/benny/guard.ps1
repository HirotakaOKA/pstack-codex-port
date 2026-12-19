$runtime = Get-Command -Name node.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $runtime) { [Console]::Error.WriteLine("Node.js is required"); exit 127 }
& $runtime.Source (Join-Path $PSScriptRoot "guard.mjs") @args
exit $LASTEXITCODE

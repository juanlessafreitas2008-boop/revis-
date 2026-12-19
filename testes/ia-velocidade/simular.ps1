# Cenários simulados de falha do Gemini (sem chave real, sem custo). Mede antes x depois.
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$deno = if ($env:DENO) { $env:DENO } else { "deno" }
Remove-Item Env:GEMINI_MODELOS -ErrorAction SilentlyContinue
Remove-Item Env:KEYFILE -ErrorAction SilentlyContinue
$cenarios = [ordered]@{
  "1-normal (3.5-flash responde em 5 s)"                     = '{"gemini-3.5-flash":{"tipo":"ok","ms":5000}}'
  "2-lotado (3.5-flash 503 em 3 s; 3-flash ok em 5 s)"       = '{"gemini-3.5-flash":{"tipo":"503","ms":3000},"gemini-3-flash-preview":{"tipo":"ok","ms":5000}}'
  "3-lento (3.5-flash responde so em 30 s; 3-flash ok em 5 s)" = '{"gemini-3.5-flash":{"tipo":"ok","ms":30000},"gemini-3-flash-preview":{"tipo":"ok","ms":5000}}'
  "4-travado (3.5-flash nao responde; 3-flash ok em 5 s)"    = '{"gemini-3.5-flash":{"tipo":"trava"},"gemini-3-flash-preview":{"tipo":"ok","ms":5000}}'
  "5-dois lotados (503 em 3 s nos dois; lite ok em 2 s)"     = '{"gemini-3.5-flash":{"tipo":"503","ms":3000},"gemini-3-flash-preview":{"tipo":"503","ms":3000},"gemini-3.5-flash-lite":{"tipo":"ok","ms":2000}}'
}
foreach ($nome in $cenarios.Keys) {
  $env:SIMULAR = $cenarios[$nome]
  $a = Start-Process -PassThru -NoNewWindow -FilePath $deno -ArgumentList 'run','-A','rodar.ts','antes-main.ts','8201' -RedirectStandardOutput "$env:TEMP\sim-a.log" -RedirectStandardError "$env:TEMP\sim-a.err"
  $d = Start-Process -PassThru -NoNewWindow -FilePath $deno -ArgumentList 'run','-A','rodar.ts','../../supabase/functions/ia/index.ts','8202' -RedirectStandardOutput "$env:TEMP\sim-d.log" -RedirectStandardError "$env:TEMP\sim-d.err"
  Start-Sleep 4
  & $deno run -A sim-cliente.ts $nome
  Stop-Process -Id $a.Id, $d.Id -Force -ErrorAction SilentlyContinue
  Start-Sleep 1
}

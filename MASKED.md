# MASKED (2026-12-16)

- .env.bak-20261125T121623.redacted / .env.bak2-20261125T160554.redacted are masked copies of the
  raw .env backup files. All *_KEY / *_TOKEN / *_SECRET / *PASSWORD* / *PASS* values were replaced
  with [redacted], plus any gho_/ghp_/sk-/AKIA/zr_live_ token patterns.
- The raw .env.bak-20261125T121623 and .env.bak2-20261125T160554 were intentionally NOT committed
  (secret material). No other secret-named files existed among the untracked set.
- state/ contains approval-auto logs (47M cron log + 131K main log); scanned: no gho_/ghp_/sk-16/AKIA/zr_live_ tokens.

# kilder/husregister

Husregisteret er kilde for kartet: `datalag.py` leser `utfylling-v39.json` og `tak_dom.json` herfra ved hver bygging,
og `verktoy/husregister_ark.py` leser `reservert.txt` og `tak_dom.json`.

En commit som bare endrer denne mappa, endrer kartet. Hjørnemerket på /rask («rask · kilde <hash>») viser derfor
commiten siden er bygd fra (HEAD i rask-samlet), ikke siste commit i en stiliste (PAG-1846, 24.11.2026).

# Padrões de código
- Prefixos da Unreal (`A`, `U`, `F`, `E`, `I`, `b` para booleanos) e prefixo de projeto `SB`.
- Um sistema por pasta; cabeçalhos públicos só com o que outros módulos usam.
- Erros recuperáveis: `SB_ENSURE_OR_RETURN` e `UE_LOG(LogStreetBrasil, ...)`; `check()` só para invariantes.
- Comentário `/** */` em classes e funções públicas, explicando o porquê.
- Unidades na Unreal em cm; dados de veículo documentados em metros e kg.
- Python: biblioteca padrão; no Blender, `bpy`. Operações que movem ou renomeiam simulam por padrão.

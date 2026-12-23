# Pipeline do Blender
- Template: `Blender/Templates/automotive_template.blend` (metros, coleções, materiais `M_SB_*`).
- Recriar template e modelo de teste: `Blender/Scripts/create_template.py`.
- Eixos: +X frente, +Y esquerda, +Z cima. Escala aplicada (1,1,1) antes de exportar.
- FBX: `apply_unit_scale`, `FBX_SCALE_UNITS`, eixos `-Z`/`Y`, suavização por face, sem ossos extras.
  Modelos estáticos: um arquivo por peça, com `UCX_` e `SOCKET_` juntos.
- UV em toda malha; normais recalculadas para fora, arestas marcadas acima de 35°.
- Originais novos em `Blender/Projects` (LFS); exportações em `Exports`. Não duplicar texturas entre veículos.
- Conferir exportações: `python Tools/Validation/validate_fbx.py <pasta>`.
- Detalhes do Gol: `Assets/Vehicles/Gol_Quadrado/Documentation/documentacao_tecnica.md`.

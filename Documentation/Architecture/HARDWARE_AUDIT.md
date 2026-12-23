# Auditoria de hardware

**Pendente.** Nenhum computador seu estava conectado, então nada foi medido.
Execute `Tools\Validation\audit_windows.ps1`; ele substitui este arquivo com processador, RAM, placa de vídeo,
VRAM, driver, discos, sistema e o perfil gráfico sugerido.

| Perfil | Critério de partida | Configuração |
|---|---|---|
| Alto | VRAM ≥ 12 GB e RAM ≥ 32 GB | Epic, Lumen e VSM, meta 60 fps em 1440p |
| Médio | VRAM ≥ 8 GB e RAM ≥ 16 GB | High, Lumen por software, TSR, 60 fps em 1080p |
| Baixo | abaixo disso | Medium, avaliar desligar Lumen e VSM |

Os limites são uma regra de projeto, não uma especificação da Epic.

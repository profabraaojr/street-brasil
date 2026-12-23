# Estrutura do projeto

| Pasta | Conteúdo |
|---|---|
| `Project/` | projeto Unreal (`.uproject`, `Config`, `Content`, `Source`, `Plugins`) |
| `Assets/` | ativos por tipo; cada veículo em `Assets/Vehicles/<nome>` |
| `Blender/` | `Projects` (originais novos, via LFS), `Scripts`, `Templates`, `Exports` |
| `Scripts/` | pipeline do Gol já existente (modelagem, exportação, validação) |
| `Tools/` | `Python`, `Validation`, `Export` |
| `Documentation/` | arquitetura, design, modelagem, programação, testes |
| `Tests/`, `tests/` | ver nota abaixo |
| `docs/` | **jogo web publicado** pelo GitHub Pages; não é documentação |

## Desvios do pedido
- `Scripts/` ficou onde está: o pipeline e o jogo web dependem desses caminhos. Ferramentas novas vão em
  `Tools/`; modelagem nova, em `Blender/Scripts`.
- Os testes do jogo web estão em `tests/`. No Windows, `Tests/` e `tests/` seriam a mesma pasta, por isso
  só existe `tests/`.
- O Gol e o protótipo web foram feitos antes desta etapa e foram mantidos.

# Versões de software

Este arquivo é substituído pela auditoria quando `audit_windows.ps1` roda no seu computador.

## Verificado no ambiente de nuvem (Linux)
| Ferramenta | Versão |
|---|---|
| Blender (módulo bpy) | 5.0.1 |
| Python | 3.11.18 |
| Node.js (jogo web e testes) | 22 |
| Git | 2.43.0 |
| Git LFS | 3.8.1 |
| Unreal Engine, Visual Studio, Windows SDK | indisponíveis |

## Alvo no Windows (a confirmar na instalação)
| Ferramenta | Alvo |
|---|---|
| Unreal Engine | 5.9 |
| Visual Studio | 2022, 17.14 ou mais novo (a Epic recomenda o 2026) |
| MSVC | mínimo 14.38, recomendado 14.50 |
| Windows SDK | padrão 10.0.26100.0, mínimo 10.0.22621.0 |

Fonte: resumo de busca das [notas da UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes).
A página não pôde ser aberta daqui, e a data de lançamento (10/12/2026) veio de uma única fonte.
A 5.9 é muito recente. Se você já tem outra versão instalada, avise antes de instalar: basta trocar
`EngineAssociation` no `.uproject` e testar.

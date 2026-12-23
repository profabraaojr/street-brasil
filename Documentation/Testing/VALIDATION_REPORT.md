# Relatório de validação

| # | Item | Resultado |
|---|---|---|
| 1 | Unreal disponível | **pendente** (Windows) |
| 2 | Projeto inicializável | **pendente**: `.uproject` é JSON válido, nunca aberto |
| 3 | C++ compilável | **pendente**: escrito, nunca compilado |
| 4 | Blender disponível | OK na nuvem (bpy 5.0.1); no Windows, pendente |
| 5 | Python funcional | OK na nuvem (3.11) |
| 6 | Exportação do modelo de teste | OK: reimportado com 1,0 m de altura, seta em +X, `UCX_` e socket |
| 7 | Importação na Unreal | **pendente**: script de teste com sintaxe conferida |
| 8 | Git configurado | OK: `.gitignore`, `.gitattributes`, filtros LFS conferidos; nenhum arquivo em LFS ainda |
| 9 | Estrutura de pastas | OK |
| 10 | Documentação | OK |

Scripts PowerShell: sintaxe sem erros no PowerShell 7.4; **não executados em Windows**.

## Problemas encontrados
- Modelo de teste saiu sem UV na primeira execução; o validador acusou e foi corrigido.
- Sem acesso ao computador e às páginas da Epic.

## Compatibilidade Blender → Unreal
Ida e volta do FBX conferida só no Blender. Escala, eixo Y espelhado, sockets e colisões precisam do teste 7.

# STREET BRASIL

Jogo de corrida com carros populares brasileiros. O Blender cria e prepara os ativos; a Unreal Engine 5
executa física, renderização e personalização. Todo carro começa original de fábrica e evolui.

## Jogar no navegador
**https://profabraaojr.github.io/street-brasil/**

Protótipo web (WebGL) com o Gol modelado no Blender. Não é a versão Unreal.
Setas ou WASD dirigem, Espaço puxa o freio de mão, C troca a câmera, R volta à pista, G abre a garagem.
No celular há botões na tela. Cada volta completa conta: 1 libera o estágio Rua, 3 a Preparação,
6 a Competição. Para testar tudo de uma vez, acrescente `?livre=1` ao endereço.

![Gol Quadrado original](Assets/Vehicles/Gol_Quadrado/Documentation/previews/estagio0.png)

## Situação
| Item | Estado |
|---|---|
| Gol Quadrado v0.1 (Blender, FBX, LODs, colisões, sockets) | gerado e validado no Blender |
| Importação na Unreal Engine 5 | script escrito, **não executado** |
| Jogo web: física, pista, garagem e evolução | jogável |
| Física, condução e garagem na UE5 | não iniciado |
| Outros 11 carros | pastas reservadas |

## Gerar o Gol
Requer Python 3.11 e o módulo `bpy`.

```bash
pip install bpy
```

```bash
python Scripts/Blender/build_gol.py
```

```bash
python Scripts/Export/export_ue.py
```

```bash
python Scripts/Validation/validate.py
```

Para atualizar o modelo do jogo web: `python Scripts/Export/export_web.py`.
Testes do jogo: `node tests/physics.test.mjs` e `node tests/game.test.mjs` (este requer Playwright).

`python Scripts/Validation/validate.py --selftest` testa o próprio validador;
`python Scripts/Blender/render_previews.py` recria as imagens.

O `.blend` é editável, mas `build_gol.py` o sobrescreve. Depois de editar à mão, não o regenere:
rode apenas exportação e validação.

## Na Unreal
Abra um projeto UE5, ative *Python Editor Script Plugin* e execute `Scripts/Export/ue5_import.py`.
Detalhes em [documentação técnica](Assets/Vehicles/Gol_Quadrado/Documentation/documentacao_tecnica.md).

## Licenças
Código: MIT (`LICENSE`). Modelos, materiais e imagens: CC BY 4.0 (`LICENSE-ASSETS.md`).
O jogo web inclui three.js (MIT, `docs/vendor/LICENSE-three.txt`).
Marcas e nomes de veículos pertencem aos seus titulares e não são licenciados por este repositório.

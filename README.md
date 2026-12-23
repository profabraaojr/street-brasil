# STREET BRASIL

Jogo de corrida com carros populares brasileiros. O Blender cria e prepara os ativos; a Unreal Engine 5
executa física, renderização e personalização. Todo carro começa original de fábrica e evolui.

![Gol Quadrado](Assets/Vehicles/Gol_Quadrado/Documentation/previews/frente_34.png)

## Situação
| Item | Estado |
|---|---|
| Gol Quadrado v0.1 (Blender, FBX, LODs, colisões, sockets) | gerado e validado no Blender |
| Importação na Unreal Engine 5 | script escrito, **não executado** |
| Física, condução e garagem | não iniciado |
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

`python Scripts/Validation/validate.py --selftest` testa o próprio validador;
`python Scripts/Blender/render_previews.py` recria as imagens.

O `.blend` é editável, mas `build_gol.py` o sobrescreve. Depois de editar à mão, não o regenere:
rode apenas exportação e validação.

## Na Unreal
Abra um projeto UE5, ative *Python Editor Script Plugin* e execute `Scripts/Export/ue5_import.py`.
Detalhes em [documentação técnica](Assets/Vehicles/Gol_Quadrado/Documentation/documentacao_tecnica.md).

## Licenças
Código: MIT (`LICENSE`). Modelos, materiais e imagens: CC BY 4.0 (`LICENSE-ASSETS.md`).
Marcas e nomes de veículos pertencem aos seus titulares e não são licenciados por este repositório.

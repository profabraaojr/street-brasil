# Configuração da Unreal

Arquivos escritos, **ainda não abertos nem compilados em um editor**.

| Recurso | Decisão | Motivo e custo |
|---|---|---|
| DirectX 12 + SM6 | ligado | exigido por Nanite e VSM |
| Lumen (software) | ligado | dispensa RT por hardware; custo alto em GPU fraca, medir |
| Ray tracing por hardware | desligado | reavaliar após a auditoria |
| Nanite | habilitado no projeto | ligar por malha em cenário rígido; não usar em vidro nem no chassi esqueletal |
| Virtual Shadow Maps | ligado | combina com Nanite; custo sobe com objetos móveis sem Nanite |
| World Partition | por mapa | criar o mundo pelo modelo *Open World*; testes usam mapas pequenos |
| Chaos Vehicles, Enhanced Input, Niagara, MetaSounds | plugins ligados | módulos entram no `Build.cs` quando houver código |
| UMG | módulo da engine | sem plugin |

## C++ e Blueprints
C++ para veículo, progresso, salvamento e catálogo de peças. Blueprints para montagem, ajuste visual e UI.
Organização: `Source/StreetBrasil/{Public,Private}/<Sistema>` (`Core`, `Save`; depois `Vehicle`,
`Customization`, `Input`, `UI`, `Audio`).

## Gráficos e áudio
Escalabilidade padrão da engine (Low a Epic), definida pelo perfil do `HARDWARE_AUDIT.md`.
Áudio: MetaSounds para motor e pneus; classes de som Master, Motor, Efeitos, Música e Interface, a criar no editor.

## Feito no editor (manual)
Mapa padrão, ativos `IA_*`/`IMC_Driving` e classes de som são `.uasset` e só podem ser criados na Unreal.

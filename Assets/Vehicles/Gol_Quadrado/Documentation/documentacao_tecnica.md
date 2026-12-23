# Gol Quadrado: documentação técnica (v0.1)

## Estado
Primeira versão jogável do ponto de vista dos arquivos, **ainda não validada na Unreal Engine** e sem teste de condução.
Pelo critério de qualidade do projeto, o modelo não está concluído.

## Convenções
- Unidade: metro (Blender), 1 m = 100 cm na Unreal. +X frente, +Y esquerda, +Z cima.
- Origem do veículo no solo, no meio do comprimento. Pivô de portas, capô e tampa na dobradiça.
- Nomes: `SM_GolQ_<Peça>[_L|_R]`, `SOCKET_<Ponto>`, `UCX_<Malha>_NN`, `INST_<Peça>_<Canto>`, `M_SB_<Material>`.
- Coleções: `GolQ/` Carroceria, Vidros, Iluminacao, Interior, Rodas, Catalogo_Rodas, Personalizados, Sockets.

## Dimensões
Ver `spec.json`. Cada valor traz o grau de confiança; nenhum veio de manual ou desenho técnico da fabricante.

## Interação futura
| Peça | Eixo na Unreal | Observação |
|---|---|---|
| Door_L / Door_R | Z (yaw) | vidro, forração, friso, retrovisor e maçaneta são filhos (ver `parent` no manifesto) |
| Hood | Y (pitch) | pivô junto ao para-brisa |
| Tailgate | Y (pitch) | pivô no teto, vidro traseiro filho |

## Rodas, suspensão e condução
- Aro, pneu, cubo, disco (dianteira), tambor (traseira) e pinça são malhas separadas.
- `wheels.py` gera aro e pneu por diâmetro, largura e perfil; há seis estilos.
- `SK_GolQ_Chassis.fbx` tem os ossos `Root` e `Wheel_FL/FR/RL/RR` para o Chaos Vehicle.
- Falta fazer na Unreal: Physics Asset (caixa no `Root`, esfera de raio 28,8 cm em cada roda), Blueprint do
  veículo, curvas de motor, componentes visuais das rodas presos aos ossos e altura de suspensão.

## Níveis de detalhe
LOD1 e LOD2 por peça (decimação automática, 50% e 22%) e `SM_GolQ_Traffic_LOD3.fbx` em malha única.
Os LODs **precisam de revisão visual**: a decimação pode deformar cascas finas.

## Materiais
Cores paramétricas, sem mapas de textura. UVs automáticas (Smart Project): servem para material liso,
não para adesivos ou pintura desenhada. A cor muda na Unreal pelo parâmetro `BaseColor` das instâncias.

## Evolução do carro
O jogador começa no estágio 0 (fábrica). `Parts/parts_library.json` marca `unlock_stage` de 0 a 3.
A distribuição das peças entre os estágios é uma proposta, a ajustar no design do jogo.

## Limitações conhecidas
- Superfícies facetadas e sem os vincos, borrachas de vidro e detalhes finos do carro real.
- Frente de faróis duplos baseada em foto do Gol esportivo 1.8 enviada pelo autor; o ano exato não foi confirmado.
- Caixas de roda, assoalho e interior simplificados; motor não modelado.
- A roda de série (`Snowflake14`) aproxima a roda de liga da foto; não foi medida.
- A comparação com as fotos foi visual, sem sobreposição nem desenho técnico.

## Origem e licença
Geometria, materiais e renders gerados pelos scripts deste repositório, sem modelos de terceiros
nem extraídos de outros jogos. Licença dos ativos: CC BY 4.0.
"Volkswagen" e "Gol" são marcas de seus titulares; este projeto não tem vínculo com a fabricante e
os modelos não trazem logotipos.

## Jogo web (`docs/`)
- `js/physics.js`: modelo de veículo com pneus (ângulo de deriva e círculo de atrito), transferência de peso,
  tração dianteira, curva de torque, câmbio automático de 5 marchas, freio de mão e ré.
- Massa, torque e relações são estimativas; os ganhos por estágio são decisão de jogo.
- Medido nos testes (fábrica / competição): 0–100 km/h em 9,4 / 5,7 s; máxima de 181 / 205 km/h;
  100–0 em 46 / 31 m.
- Limites: sem colisão com árvores e casas (há uma barreira invisível), sem adversários, sem irregularidade de piso.
- A física do jogo web não é transferida para a Unreal; lá será usado o Chaos Vehicle.

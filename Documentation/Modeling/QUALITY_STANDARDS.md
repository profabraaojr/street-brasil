# Padrões de qualidade
Valores de partida; revisar com medições no hardware auditado.

| Tema | Padrão |
|---|---|
| Nomes | `SM_`, `SK_`, `M_`, `MI_`, `T_`, `A_`, `BP_`, `IA_`, `IMC_`; sem acentos nem espaços |
| Unidades | Blender em m, Unreal em cm; tolerância de 25 mm nas dimensões do veículo |
| Materiais | poucos materiais mestre com instâncias; cor por parâmetro |
| Texturas | potência de 2; carro até 4096, peças 1024–2048; sufixos `_BC`, `_N`, `_ORM` |
| Colisões | cascas convexas `UCX_` simples; rodas por esfera no Physics Asset |
| LODs | veículo: LOD0 garagem, 1, 2 e 3 para tráfego; revisão visual obrigatória |
| Triângulos (LOD0) | meta de 80 a 150 mil no carro do jogador; o Gol atual está bem abaixo |
| Performance | 60 fps (16,6 ms) no perfil Médio; medir com `stat unit` e Unreal Insights |
| Documentação | origem e licença de cada ativo; limitações declaradas |

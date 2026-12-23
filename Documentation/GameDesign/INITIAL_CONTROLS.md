# Controles iniciais

Direção: arcade realista (pneus e peso simulados, com assistências). Câmera em terceira pessoa com braço de mola.

| Ação | Teclado / mouse | Xbox (XInput) | Enhanced Input |
|---|---|---|---|
| Acelerar | W / ↑ | RT | `IA_Throttle` (Axis1D) |
| Frear / ré | S / ↓ | LT | `IA_Brake` (Axis1D) |
| Direção | A D / ← → | analógico esquerdo | `IA_Steer` (Axis1D) |
| Freio de mão | Espaço | A | `IA_Handbrake` |
| Olhar em volta | mouse | analógico direito | `IA_Look` (Axis2D) |
| Trocar câmera | C | Y | `IA_Camera` |
| Voltar à pista | R | View | `IA_Reset` |
| Pausa / garagem | Esc | Menu | `IA_Pause` |

Zona morta sugerida: 0,15 nos analógicos. Controles XInput são reconhecidos pela engine no Windows.

O jogo web já usa o teclado desta tabela (e G para garagem, M para som), mas **não lê controle Xbox nem mouse**.
Na Unreal, os ativos `IA_*` e `IMC_Driving` ainda precisam ser criados no editor.

Salvamento local: classe `USBSaveGame` (C++); no jogo web, `localStorage` do navegador.

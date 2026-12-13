# Garra Robótica Tátil de 3 Dedos — Arquitetura TriFinger / ODRI (6 Servos TD-8120MG)

Este diretório contém a engenharia mecânica CAD completa (FreeCAD 1.1) e a validação física/tátil (MuJoCo 3.x) da **Garra TriFinger V3**, projetada com **acionamento direto em cisalhamento duplo (*Double-Shear Clevis*)** usando **6 servomotores digitais TD-8120MG (20 kgf.cm)** e **3 sensores táteis FSR/RP-C7.6**.

---

## 1. Destaques da Engenharia Mecânica V3 (Inspirada no ODRI TriFinger)

1. **Chassi Central Tri-Lobe a 120° ([`chassi_base_trifinger.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/chassi_base_trifinger.FCStd)):**
   - Hub central aliviado com 3 recortes côncavos estilizados e 6 furos escareados M4 para fixação em bancada ou braço robótico.
   - 3 berços radiais (`0°`, `120°`, `240°`) com alojamento de `41.2 x 41.0 x 20.8 mm` (`+0.6 mm` de folga para impressão 3D), 4 furos M3 (`Ø 3.35 mm`) para as abas do servo TD-8120MG, janela inferior de cabos e furo coaxial traseiro (`Ø 3.35 mm`) para o pino de suporte em cisalhamento duplo.
2. **Elo Proximal Esquelético ([`upper_link_trifinger.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/upper_link_trifinger.FCStd), `L = 80.0 mm`):**
   - Garfo duplo (*clevis* com vão interno de `48.0 mm`) que abraça o berço da base sem atrito.
   - Orelha direita com rebaixo concêntrico de `Ø 20.6 mm` + 4 furos M3 para o *horn* metálico **25T**; orelha esquerda com furo `Ø 3.35 mm` para o pino traseiro coaxial.
   - Vigas laterais com janelas duplas de alívio em treliça ODRI e berço distal integrado (`X = 80.0 mm`) para alojar o segundo servo **TD-8120MG** (cotovelo `PIP`).
3. **Elo Distal Y-Fork em Viga I + Cúpula Tátil TPU ([`lower_link_tatil_trifinger.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/lower_link_tatil_trifinger.FCStd), `L = 76.0 mm`):**
   - Transição suave em **Y-Fork** (gerada por *Loft* sólido contínuo) do garfo do cotovelo (`58 mm`) para a haste central em perfil **I-Beam** (`17 x 17 mm` com alívios laterais).
   - Colar anelar de retenção estilo ODRI (`Ø 21 mm`) seguido de bulbo esférico (`R = 8.5 mm`).
   - **Nicho Tátil Integrado:** Cavidade circular de `Ø 8.6 mm x 0.85 mm` na face interna de preensão (`-Z`) para o sensor **RP-C7.6 / FSR 400** + canal longitudinal de `3.0 x 1.6 mm` para proteção dos fios.
   - **Cúpula Envolvente em TPU 85A ([`pad_tatil_tpu.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/pad_tatil_tpu.stl)):** Luva hemisférica (`R_ext = 10.5 mm`) com anéis externos de aderência (*grip ribs*) e **ressalto transdutor interno (`Ø 8.2 mm x 0.7 mm`)** que encaixa dentro do nicho do FSR para concentrar a força de contato.

---

## 2. Arquivos do Diretório `versao_3_dedos/`

### 📁 `cad/` (Projetos Nativos FreeCAD com `GuiDocument.xml` e Cores ODRI)
- [`garra_trifinger_v3.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/garra_trifinger_v3.FCStd): Montagem completa 3D com **16 objetos visíveis** (1 Chassi Grafite + 6 Servos TD-8120MG Pretos + 3 Upper Links Azuis + 3 Lower Links Prata + 3 Cúpulas TPU Verdes) em postura convergente de preensão.
- [`chassi_base_trifinger.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/chassi_base_trifinger.FCStd): Chassi Base Tri-Lobe individual.
- [`upper_link_trifinger.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/upper_link_trifinger.FCStd): Elo Proximal individual.
- [`lower_link_tatil_trifinger.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/lower_link_tatil_trifinger.FCStd): Elo Distal + Cúpula Tátil TPU acoplada.
- [`build_trifinger_v3.py`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/build_trifinger_v3.py): Script paramétrico que reconstrói todos os `.FCStd` e `.stl`.

### 📁 `stl/` (Malhas Prontas para Impressão 3D Terceirizada e MuJoCo)
| Arquivo STL | Material Recomendado | Quantidade | Dimensões da Peça |
| :--- | :--- | :---: | :---: |
| [`chassi_base_trifinger_petg.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/chassi_base_trifinger_petg.stl) | **PETG** (Infill 40%) | **1x** | `146.4 x 169.0 x 38.0 mm` |
| [`upper_link_petg.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/upper_link_petg.stl) | **PETG** (Infill 40%) | **3x** | `107.5 x 59.0 x 28.0 mm` |
| [`lower_link_petg.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/lower_link_petg.stl) | **PETG** (Infill 40%) | **3x** | `96.5 x 58.0 x 24.0 mm` |
| [`pad_tatil_tpu.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/pad_tatil_tpu.stl) | **TPU 85A / 95A** | **3x** | `21.5 x 22.0 x 22.0 mm` |
| [`servo_td8120mg_ref.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/servo_td8120mg_ref.stl) | *(Apenas Referência Visual)* | — | `54.5 x 52.7 x 20.2 mm` |

---

## 3. Como Executar a Simulação e o Benchmark no MuJoCo

O modelo [`hand_trifinger_v3.xml`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/mujoco/hand_trifinger_v3.xml) carrega diretamente as malhas `.stl` exportadas do FreeCAD V3:

### 1. Simulação Visual Interativa 3D:
```bash
/home/john/miniconda3/bin/python3 versao_3_dedos/mujoco/simulate_3finger.py
```

### 2. Benchmark de Preensão Tátil em Malha Fechada (Sim-to-Real):
```bash
/home/john/miniconda3/bin/python3 versao_3_dedos/mujoco/grasp_3finger_benchmark.py
```
- **Resultado validado:** Toque simultâneo nos 3 dedos em `t = 1.59 s` (`MCP = 76.9°`, `PIP = 57.7°`) e estabilização em *Force Closure* com **2.75 N** de força normal por dedo (`MCP = 78.5°`, `PIP = 60.4°`).

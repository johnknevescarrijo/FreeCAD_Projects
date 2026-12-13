# AGENTS.md - Diretrizes de Engenharia e Especificações do Projeto (TriFinger V3 - ODRI)

Este documento define os requisitos técnicos, arquitetura eletromecânica **Direct-Drive em Cisalhamento Duplo**, especificações para simulação física em **MuJoCo**, regras de tolerância para impressão 3D terceirizada e plano de execução da **Garra Robótica Tátil de 3 Dedos (Versão 3)** inspirada na plataforma **TriFinger / Open Dynamic Robot Initiative (ODRI)**.

---

## 1. Visão Geral da Arquitetura & Metodologia

Como as peças estruturais serão **encomendadas de um serviço de impressão 3D terceirizado**, erros dimensionais ou cinemáticos custam tempo e dinheiro. O desenvolvimento adota validação rigorosa **in-silico (Sim-to-Real)** antes da fabricação:

```
+-------------------------------------------------------------------------+
|                   FLUXO DE DESENVOLVIMENTO (TRIFINGER V3)               |
+-------------------------------------------------------------------------+

 [FreeCAD 1.1: Modelagem CAD Paramétrica V3] ─── (Tolerâncias + GuiDocument)
               │
               ▼
 [Exportação de Malhas STL & MJCF] ─── (Geometrias STL reais + XML MuJoCo)
               │
               ▼
 [MuJoCo 3.x: Simulação Física & Tátil] ─── (6 Servos Direct-Drive + 3 FSR)
               │
               ▼
 [Validação de Preensão (Force Closure)] ─── (Benchmark de agarre em malha fechada)
               │
               ▼
 [Encomenda da Impressão 3D] ─── (PETG para chassi/elos, TPU 85A para cúpulas)
               │
               ▼
 [Sim-to-Real / Deploy no ESP32] ─── (Mesmos ângulos MCP/PIP validados no MuJoCo)
```

### Por que a Arquitetura TriFinger / ODRI de 3 Dedos (6 Servos Direct-Drive)?
1. **Zero Histerese Mecânica:** Elimina linhas de pesca (Dyneema), tubos PTFE e elásticos de retorno. O ângulo comandado no servo (`θ_MCP`, `θ_PIP`) reflete diretamente a postura da ponta tátil (`J(θ)` determinístico).
2. **Simetria Radial a 120° (`0°`, `120°`, `240°`):** Os 3 dedos convergem em direção ao centro da arena de manipulação, garantindo *Force Closure* (fechamento de força isostático) em objetos cilíndricos, esféricos ou prismáticos.
3. **Articulações em Cisalhamento Duplo (*Double-Shear Clevis*):** Cada junta apoia o eixo estriado **25T** de um lado e um **pino metálico coaxial de 3mm** do lado oposto, eliminando torção em balanço sob o torque de **20 kgf.cm**.

---

## 2. Especificações de Hardware

### 2.1 Servomotores (6x TD-8120MG — Acionamento Direto)
- **Quantidade Total:** **6 servomotores** (**2 servos independentes por dedo**: 1 para a junta da base `MCP` e 1 para a junta do cotovelo `PIP`).
- **Dimensões Reais do Corpo:** `40.5 x 20.2 x 40.5 mm` (padrão *Standard RC*), com eixo de saída deslocado a **10.0 mm** da face frontal (`30.5 mm` da face traseira) e abas laterais com 4 furos M3 (`dx = -34.25 mm, +14.25 mm`; `dz = ±5.0 mm`).
- **Torque:** **20 kgf.cm** a 6.6V (~**2.0 N.m**).
- **Engrenagens & Eixo:** Metálicas com estria **25T** (acopladas a *horns* redondos de alumínio 25T de Ø 20mm com 4 furos M3 em Ø 14mm).
- **Tensão de Operação:** 4.8V a 6.6V DC.

### 2.2 Sensores Táteis (3x FSR 400 / RP-C7.6)
- **Quantidade:** **3 sensores piezoresistivos** (1 embutido na face interna de preensão de cada elo distal).
- **Dimensões Ativas:** Pastilha circular de **Ø 7.6 mm x 0.4 mm** alojada em nicho rebaixado de **Ø 8.6 mm x 0.85 mm** com canal guiado de **3.0 x 1.6 mm** para o chicote elétrico.
- **Transdução Mecânica:** A cúpula envolvente em **TPU 85A** possui um **ressalto concentrador interno (Ø 8.2 mm x 0.7 mm)** que apoia diretamente sobre a área sensível do FSR, garantindo leitura uniforme de força normal mesmo em contatos oblíquos.

### 2.3 Alimentação Elétrica (Crítico)
- ⚠️ **NUNCA alimentar os 6 servos pelo pino 5V/VIN ou 3.3V do ESP32!**
  - Cada servo TD-8120MG pode drenar picos de **1.8A a 2.2A** sob carga de preensão.
  - Para 6 servos operando simultaneamente: **Fonte chaveada dedicada de 6V DC com capacidade mínima de 10A a 12A** (60W - 72W).
  - **GND Comum:** O `GND` da fonte de 6V deve ser interligado ao `GND` do ESP32 e do módulo PCA9685.

### 2.4 Microcontrolador (ESP32 + Driver PCA9685)
- **Controle PWM:** Módulo **PCA9685 (16 canais PWM via I2C)** ou 6 canais `ledc` nativos do ESP32 (50 Hz, pulso de `500 µs` a `2500 µs`).
- **Leitura Analógica Tátil:** 3 entradas `ADC1` de 12 bits do ESP32 (`GPIO 32, 33, 34`) com divisores resistivos de **10 kΩ** em 3.3V.

---

## 3. Diretrizes de Tolerância para Impressão 3D Terceirizada

Para garantir montagem perfeita sem retrabalho manual pós-impressão (FDM/SLS):

| Elemento | Dimensão Nominal | Dimensão no CAD V3 | Folga Aplicada | Observação |
| :--- | :--- | :--- | :--- | :--- |
| **Berço do Servo TD-8120MG** | `40.5 x 20.2 mm` | **`41.2 x 20.8 mm`** | `+0.6 mm` a `+0.7 mm` | Encaixe deslizante sem estufar paredes em PETG. |
| **Pino Coaxial Traseiro (Double-Shear)** | `Ø 3.00 mm` | **`Ø 3.35 mm`** | `+0.35 mm` | Giro livre do pino de inox de suporte oposto ao horn. |
| **Recesso do Horn Metálico 25T** | `Ø 20.0 mm` | **`Ø 20.6 mm`** | `+0.60 mm` | Assentamento concêntrico do disco de alumínio 25T. |
| **Furos Passantes M3 (Abas e Horn)** | `Ø 3.00 mm` | **`Ø 3.20 a 3.35 mm`** | `+0.20 a +0.35 mm` | Passagem direta de parafusos M3 sem rosca forçada no plástico. |
| **Vão Interno dos Garfos (Clevis)** | `47.0 mm` (berço) | **`48.0 mm` (`±24.0 mm`)** | `+0.50 mm` por lado | Evita atrito lateral entre o garfo móvel e o berço do servo. |
| **Nicho do Sensor Tátil (`RP-C7.6`)** | `Ø 7.6 x 0.4 mm` | **`Ø 8.6 x 0.85 mm`** | `+1.0 mm` Ø / `+0.45 mm` prof. | Acomoda a pastilha sensora e a solda sem pré-compressão. |
| **Cúpula Tátil Envolvente (TPU)** | Bulbo `R 8.5 mm` | **Cavidade `R 8.6 mm`** | `+0.10 mm` radial | Ajuste firme (*snap-fit* elástico) sobre o colar de retenção. |

### Especificações de Materiais para Encomenda:
1. **Estrutura Rígida (7 peças):** **PETG** (infill 40% gyroid, 4 perímetros) — 1x `chassi_base_trifinger_petg.stl`, 3x `upper_link_petg.stl`, 3x `lower_link_petg.stl`.
2. **Cúpulas Táteis (3 peças):** **TPU 85A ou 95A** (infill 25% gyroid, 3 perímetros) — 3x `pad_tatil_tpu.stl`.

---

## 4. Modelagem CAD e Simulação em MuJoCo (`versao_3_dedos/`)

### 4.1 Estrutura de Arquivos do Projeto
- **Modelagem CAD (FreeCAD 1.1):**
  - [`versao_3_dedos/cad/build_trifinger_v3.py`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/build_trifinger_v3.py): Script gerador paramétrico completo com suporte a `GuiDocument.xml` (cores ODRI, visibilidade ativa e câmera isométrica).
  - [`versao_3_dedos/cad/garra_trifinger_v3.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/garra_trifinger_v3.FCStd): Montagem completa com 16 componentes (Chassi Tri-Lobe + 6 Servos TD-8120MG + 3 Upper Links + 3 Lower Links + 3 Cúpulas TPU).
  - [`versao_3_dedos/cad/chassi_base_trifinger.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/chassi_base_trifinger.FCStd), [`upper_link_trifinger.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/upper_link_trifinger.FCStd), [`lower_link_tatil_trifinger.FCStd`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/cad/lower_link_tatil_trifinger.FCStd).
- **Malhas para Impressão 3D e Simulação (`versao_3_dedos/stl/`):**
  - [`chassi_base_trifinger_petg.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/chassi_base_trifinger_petg.stl), [`upper_link_petg.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/upper_link_petg.stl), [`lower_link_petg.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/lower_link_petg.stl), [`pad_tatil_tpu.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/pad_tatil_tpu.stl), [`servo_td8120mg_ref.stl`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/stl/servo_td8120mg_ref.stl).
- **Simulação MuJoCo (`versao_3_dedos/mujoco/`):**
  - [`versao_3_dedos/mujoco/hand_trifinger_v3.xml`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/mujoco/hand_trifinger_v3.xml): Modelo MJCF carregando as malhas STL reais do FreeCAD V3, 6 atuadores calibrados (`forcerange="-2.0 2.0"`) e 3 sensores `<touch>`.
  - [`versao_3_dedos/mujoco/simulate_3finger.py`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/mujoco/simulate_3finger.py): Simulador visual 3D interativo.
  - [`versao_3_dedos/mujoco/grasp_3finger_benchmark.py`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/tatil_robotic/versao_3_dedos/mujoco/grasp_3finger_benchmark.py): Benchmark de preensão tátil em malha fechada (confirmação de *Force Closure* simétrico a **2.75 N** por dedo em `MCP = 78.5°`, `PIP = 60.4°`).

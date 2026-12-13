# MEMORY.md - Base de Conhecimento, Custos e Parâmetros de Engenharia (TriFinger V3 - ODRI)

Este arquivo armazena o histórico de decisões arquiteturais, especificações eletromecânicas consolidadas, parâmetros exatos do CAD V3 e resultados de simulação Sim-to-Real da **Garra Robótica Tátil de 3 Dedos (6 Servos TD-8120MG)**.

---

## 1. Decisão Arquitetural Consolidada: TriFinger / ODRI (3 Dedos, 6 Servos Direct-Drive)

### Por que a transição de 5 dedos por tendão para 3 dedos acionados por 6 servos (TriFinger / ODRI)?
1. **Eliminação de Tendões e Elásticos:** A versão anterior de 5 dedos (InMoov V2, removida do repositório) sofria com atrito nos tubos PTFE, fluência da linha Dyneema e subatuação (1 servo puxando 3 falanges acopladas).
2. **Controle Independente de Postura e Força Normal (2 DOF por Dedo):** Com **2 servos TD-8120MG por dedo** (`MCP` na base + `PIP` no cotovelo), a matriz Jacobiana $J(\theta) \in \mathbb{R}^{2 \times 2}$ é quadrada e bem-condicionada, permitindo controlar independentemente a altura de contato e a força de aperto normal medida pelo sensor tátil.
3. **Geometria Radial Simétrica a 120° (`0°`, `120°`, `240°`):** Baseada na plataforma **TriFinger (Open Dynamic Robot Initiative - Max Planck / NYU)**, em que os 3 dedos convergem para o centro da arena, proporcionando *Force Closure* tridimensional.

### Correções de Engenharia Mecânica Aplicadas na Revisão V3:
- **Alinhamento Coaxial Verdadeiro (Eixo `Y` Local):** Os berços dos 6 servos TD-8120MG (`40.5 x 20.2 x 40.5 mm`) posicionam o eixo estriado **25T** (a `10.0 mm` da face frontal do servo) exatamente sobre o eixo de rotação `Y` das juntas `MCP` (`R = 68.0 mm, Z = 22.0 mm`) e `PIP` (`L_upper = 80.0 mm`).
- **Garfos de Cisalhamento Duplo (*Double-Shear Clevis*):** Tanto o `Upper Link` quanto o `Lower Link` abraçam o berço do servo por ambos os lados (`Y = ±24.0 mm`), acoplando no disco *horn* 25T à direita (`Ø 20.6 mm` + 4 furos M3) e num pino metálico coaxial de `Ø 3.0 mm` à esquerda (furo `Ø 3.35 mm`).
- **Elo Distal em Y-Fork + Viga I (*I-Beam*) + Cúpula TPU com Concentrador de Força:** Transição contínua por *Loft* sólido do garfo para a haste em perfil I, colar de retenção ODRI, nicho rebaixado de `Ø 8.6 x 0.85 mm` na face interna (`-Z`) para o sensor **RP-C7.6 / FSR 400**, canal de fios de `3.0 x 1.6 mm` e cúpula de **TPU 85A** com ressalto interno (`Ø 8.2 x 0.7 mm`) que comprime diretamente a zona ativa do sensor.

---

## 2. Parâmetros Dimensionais e Cinemáticos Exatos (CAD V3 <-> MuJoCo)

| Parâmetro | Valor no CAD V3 / MuJoCo | Descrição Técnica |
| :--- | :--- | :--- |
| **Raio das Juntas de Base (`R_BASE_JOINT`)** | `68.0 mm` (`0.068 m`) | Distância do centro `(0,0)` ao eixo `MCP` de cada um dos 3 dedos (`0°, 120°, 240°`). |
| **Altura das Juntas de Base (`Z_BASE_JOINT`)** | `22.0 mm` (`0.022 m`) | Elevação do eixo `MCP` em relação à face inferior do chassi Tri-Lobe. |
| **Comprimento do Elo Proximal (`L_UPPER`)** | `80.0 mm` (`0.080 m`) | Distância entre o eixo `MCP` (base) e o eixo `PIP` (cotovelo). |
| **Comprimento do Elo Distal (`L_LOWER`)** | `76.0 mm` (`0.076 m`) | Distância entre o eixo `PIP` e o centro da hemisfera tátil distal (`R = 10.5 mm` com TPU). |
| **Cavidade do Servo TD-8120MG** | `41.2 x 41.0 x 20.8 mm` | Folga de `+0.6 mm` a `+0.7 mm` sobre o corpo nominal de `40.5 x 40.5 x 20.2 mm`. |
| **Postura Aberta Inicial (MuJoCo)** | `MCP = 65.9°`, `PIP = 40.1°` | `1.15 rad` e `0.70 rad` — pontas abertas a `R ≈ 62 mm` do centro. |
| **Postura de Preensão Confirmada** | `MCP = 78.5°`, `PIP = 60.4°` | Toque simétrico nos 3 dedos a `t = 1.59 s` estabilizando em **2.75 N** por dedo. |

---

## 3. Lista de Materiais (BOM) e Orçamento Estimado (AliExpress + Impressão 3D)

| Categoria | Item / Especificação | Qtd | Custo Estimado (R$) |
| :--- | :--- | :--- | :--- |
| **Atuação** | Servomotor Digital **TD-8120MG** (20 kgf.cm, Metal Gear, 25T) + Horn Alumínio 25T | 6 un | R$ 215,00 – R$ 280,00 |
| **Sensoriamento Tátil** | Sensor de Força Resistivo **RP-C7.6-LT / FSR 400** (Ø 7.6mm) + Resistores 10kΩ | 3 a 5 un | R$ 60,00 – R$ 95,00 |
| **Controle & PWM** | **ESP32 DevKit V1** + Módulo Driver **PCA9685** (16ch PWM I2C) | 1 kit | R$ 45,00 – R$ 65,00 |
| **Alimentação** | Fonte Chaveada Colmeia **6V 10A / 12A** (ou 5V 10A) + Conector XT60 | 1 un | R$ 55,00 – R$ 80,00 |
| **Fixadores Mecânicos** | Kit Parafusos **M3** (8mm, 10mm, 12mm), Pinos Inox **Ø 3mm x 12mm** e Rolamentos MR63ZZ | 1 kit | R$ 35,00 – R$ 55,00 |
| **Impressão 3D** | **7 peças em PETG** (1 Chassi + 3 Upper + 3 Lower) + **3 Cúpulas em TPU 85A** | 10 peças | R$ 150,00 – R$ 240,00 |
| **TOTAL ESTIMADO** | **Projeto Completo com Impostos (Remessa Conforme) e Frete** | — | **R$ 560,00 – R$ 815,00** |

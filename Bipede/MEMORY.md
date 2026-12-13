# MEMORY - Projetos Bípede (FreeCAD)

## 1. Histórico de Versões do Projeto

### Versão 1: Original (`complete.stl`)
* **Altura:** ~16,2 cm. Malha única de 31.622 triângulos com cabeça volumosa e mecanismo de pescoço.
* **Servos:** Micro servos 9g (SG90).

### Versão 2: Redesign Compacto / Baixo Custo (`bipede_v2_completo.FCStd`)
* **Altura:** ~12,6 cm (sem cabeça).
* **Foco:** Microcontrolador ESP32 DevKit e servos MG90S (2 kgf.cm).
* **Peças geradas:** `stls_impressao/` (tronco, tampa superior com berço ESP32, coxas e tíbias estilizadas, pés com trilhos anatômicos).

---

### Versão 3 (Atual): Robô Bípede Humanoide de 30 cm - Design Estilizado V2 (`bipede_30cm_completo.FCStd`)
* **Conceito de Design:**
  * O design geométrico primitivo/blocado foi substituído pela **geometria orgânica e refinada da Versão 2 (`bipede_v2_completo`)**, preservando as linhas estéticas fluidas, a tampa superior com berço para eletrônica e o perfil esguio das pernas.
  * O conjunto foi escalado por um fator proporcional $S \approx 2,259$ a partir do chão ($Z=0$), atingindo exatamente a altura total de **30,0 cm** (300 mm).
* **Vantagens em Relação ao Modelo de 50 cm:**
  * Redução drástica do risco de quebra mecânica ($E_{\text{queda}} \approx 1,5\text{ J}$ vs $15\text{ J}$).
  * Sobra substancial de torque utilizando atuadores standard (DS3218 / DS3225).
  * Sem efeito de oscilação elástica ou folga angular (*backlash*) destrutiva nas pernas.
* **Processamento a Bordo (Espaço Amplo no Tronco):**
  * Volume interno no tronco estilizado ($178\text{ mm}$ largura $\times 142\text{ mm}$ profundidade $\times 153\text{ mm}$ altura), acomodando com total folga qualquer placa SBC do mercado e bateria LiPo 2S no fundo.
  * Tampa superior com torres de fixação, fendas de ventilação/passagem de fiação e abertura para interruptor tipo gangorra.

### 1.1 Decisão em Aberto: Escolha do Computador de Bordo (SBC) e Câmera
Ficou definido que **não é obrigatório usar uma Raspberry Pi 4** (que encarece o projeto, esquenta e consome até 15W). As seguintes opções estão em aberto para a decisão final:

1. **Raspberry Pi Zero 2 W (Recomendada para Câmera CSI):**
   * *Prós:* Muito leve (12g), consumo mínimo (1,5W a 3W), porta CSI nativa para a câmera oficial da Raspberry Pi por fita flat.
   * *Ponto de atenção:* 512 MB de RAM (suficiente para OpenCV e cinemática, mas sem interface gráfica pesada). Preço: ~R$ 160–200.
2. **Orange Pi Zero 3 (Melhor Custo-Benefício e RAM):**
   * *Prós:* Preço imbatível (~R$ 120–150), processador rápido Allwinner H618 (Cortex-A53 a 1.5GHz), opções de **1GB ou 2GB de RAM LPDDR4** (ampla folga para Python, OpenCV e ROS2).
   * *Câmera:* Utiliza mini câmera USB (UVC) de R$ 30–40.
3. **Orange Pi Zero 2W:**
   * *Prós:* Formato compacto (igual à Pi Zero), 1GB a 2GB de RAM, com suporte a câmera CSI via adaptador ou câmera USB. Preço: ~R$ 130–160.
4. **Raspberry Pi 4 / 5:**
   * *Aplicação:* Mantida como opção caso o projeto evolua para tarefas pesadas de IA (SLAM 3D com LiDAR ou YOLOv8 a 30 FPS).

*Posicionamento da Câmera:* Em aberto entre embutida no peito (olhando para o chão a 15–20°) ou no topo da tampa/cabeça (com suporte fixo ou micro servo Pan/Tilt).

---

## 2. Dimensões Estruturais da Versão 30 cm (Estilo V2)

* **Altura Total:** **30,0 cm** (300 mm).
* **Chassi e Tronco:**
  * Largura total $X$: $\sim 17,8\text{ cm}$ (178 mm).
  * Profundidade total $Y$: $\sim 14,2\text{ cm}$ (142 mm).
  * Altura da base do tronco ao topo da tampa: de $Z \approx 131\text{ mm}$ a $300\text{ mm}$.
  * Tampa superior de fechamento: $13,1\text{ cm} \times 9,0\text{ cm} \times 2,0\text{ cm}$ com 4 postes de canto e janelas de cabos.
* **Pernas Articuladas (Coxas e Canelas):**
  * Coxas e Tíbias modeladas com alma estrutural curva e janela central de alívio inercial.
  * Encaixes circulares para articulação suave de quadril, joelho e tornozelo.
* **Bases dos Pés:**
  * Pés estilizados com trilhos duplos e rampa chanfrada na ponta.
  * Comprimento total: **18,8 cm** (188 mm) — ampla área de apoio contra tombamento.
  * Envergadura da postura: pés espaçados lateralmente entre $X = -14,2\text{ cm}$ e $+13,3\text{ cm}$, garantindo centro de massa estável.

---

## 3. Arquivos Gerados da Versão 30 cm

* **Projeto Completo FreeCAD:** [bipede_30cm_completo.FCStd](file:///home/john/Programacao/Estudos/FreeCAD_Projects/Bipede/bipede_30cm_completo.FCStd)
* **Tampa Superior (STEP Universal):** [tampa_superior_30cm.step](file:///home/john/Programacao/Estudos/FreeCAD_Projects/Bipede/tampa_superior_30cm.step)
* **Visualização da Montagem 3D Renderizada:** [render_montagem_30cm.png](file:///home/john/Programacao/Estudos/FreeCAD_Projects/Bipede/render_montagem_30cm.png)
* **Pasta de STLs para Impressão 3D:** [`stls_impressao_30cm/`](file:///home/john/Programacao/Estudos/FreeCAD_Projects/Bipede/stls_impressao_30cm)
  * `01_tronco_30cm.stl` (tronco principal estilizado)
  * `02_tampa_superior_30cm.stl` (tampa com suporte de eletrônica)
  * `03_coxa_direita_30cm.stl` (coxa direita anatômica)
  * `04_coxa_esquerda_30cm.stl` (coxa esquerda anatômica)
  * `05_tibia_direita_30cm.stl` (canela direita anatômica)
  * `06_tibia_esquerda_30cm.stl` (canela esquerda anatômica)
  * `07_pe_direito_30cm.stl` (pé direito com trilhos de estabilidade)
  * `08_pe_esquerdo_30cm.stl` (pé esquerdo com trilhos de estabilidade)
  * `09_suporte_hip_roll_30cm.stl` (suporte ortogonal Hip Roll -> Hip Pitch para servo DS3225)
  * `10_cabeca_modulo_visao_30cm.stl` (cabeça/cúpula com suporte de câmera e passagem de cabos)

* **Arquivos CAD Individuais das Novas Peças:**
  * [suporte_hip_roll_30cm.step](file:///home/john/Programacao/Estudos/FreeCAD_Projects/Bipede/suporte_hip_roll_30cm.step) e [suporte_hip_roll_30cm.FCStd](file:///home/john/Programacao/Estudos/FreeCAD_Projects/Bipede/suporte_hip_roll_30cm.FCStd)
  * [cabeca_modulo_visao_30cm.step](file:///home/john/Programacao/Estudos/FreeCAD_Projects/Bipede/cabeca_modulo_visao_30cm.step) e [cabeca_modulo_visao_30cm.FCStd](file:///home/john/Programacao/Estudos/FreeCAD_Projects/Bipede/cabeca_modulo_visao_30cm.FCStd)

---

## 4. Recomendações de Fabricação e Montagem (30 cm Upgraded)

* **Material de Impressão:** **PETG** (altamente recomendado pela tenacidade, absorção de choque e perfeita adesão entre camadas).
* **Parâmetros no Fatiador (Cura / PrusaSlicer):**
  * Paredes: 4 perímetros (100% de infill nos suportes de servo e braços).
  * Preenchimento (Infill): 25% a 35% Gyroid para corpo e pés.
  * As coxas e tíbias devem ser impressas deitadas para orientar as linhas de filamento na direção longitudinal de esforço.
* **Eletrônica e Atuadores:**
  * 8x a 10x Servos Digitais Standard **DS3218** (20 kgf.cm) ou **DS3225** (25 kgf.cm).
  * Placa controladora **PCA9685** (16 canais I2C PWM).
  * Computador de bordo **Orange Pi Zero 3 (2GB)** ou **Raspberry Pi Zero 2 W** (ou RPi 4/5 para IA pesada).
  * Bateria LiPo 2S (7.4V de 2200 a 3300 mAh) com regulador Step-Down DC-DC para 5V.


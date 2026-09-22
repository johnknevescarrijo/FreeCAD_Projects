# Robô UGV Agrícola para Semeadura e Repique Automatizado

Este repositório contém o projeto e especificações para a construção de um veículo terrestre não tripulado (**UGV - Unmanned Ground Vehicle**) voltado à automação agrícola de baixo custo (semeadura de precisão e repique de mudas em bandejas ou canteiros).

---

## 🚜 Conceito Mecânico: Pórtico Móvel ("Straddle Chassis")

Para evitar a compactação do solo e permitir que o robô opere sobre **bandejas de mudas** (128/200 células) ou **canteiros elevados** (largura de 60cm a 80cm), o design adota a arquitetura de **pórtico sobre 4 rodas**:

- **Vão Livre Central**: A altura livre do solo ao quadro é de ~350 mm a 400 mm, permitindo passar sobre as plantas sem encostar nelas.
- **Estrutura Modular**: Perfis de alumínio estrutural V-Slot 2020 / 2040 com conexões impressas em 3D (PETG/ABS).
- **Mecanismo Cartesiano Interno (X-Y-Z)**: O robô estaciona sobre a bandeja ou seção do canteiro e aciona uma mecânica estilo CNC/impressora 3D (correias GT2 + fuso T8 com motores de passo NEMA 17) para posicionar as ferramentas com precisão milimétrica.

### Cabeçote Multifuncional
1. **Semeadura (Pick-and-Place por Vácuo)**:
   - Mini bomba de vácuo 12V + válvula solenoide de despressurização rápida.
   - Agulha com ponta romba (0.8 a 1.5 mm).
   - Coleta a semente por sucção e a deposita com precisão na célula/berço.
2. **Repique (Transplante de Mudas)**:
   - Pinça suave de duas garras com ponteiras em TPU flexível acionada por micro servo (MG90S).
   - Perfurador cônico para abertura prévia da cavidade na terra.

---

## ⚡ Arquitetura Eletrônica Modular

O robô foi concebido para uma evolução em duas etapas sem perda de hardware:

### Fase 1: Controle Inicial com ESP32
- **Microcontrolador**: ESP32 DevKit V1 (38 pinos).
- **Controle dos Eixos X/Y/Z**: 3x Drivers A4988 ou TMC2209.
- **Tração 4WD / Diferencial**: 2x Pontes H duplas (BTS7960 ou L298N) comandando motores DC com redução (ex: JGB37-520 ou PG45).
- **Interface**: WebServer / WebSockets gerado pelo próprio ESP32 via Wi-Fi (acessível pelo celular ou navegador).

### Fase 2: Autonomia com Raspberry Pi + ESP32
- **Cérebro de Alto Nível**: Raspberry Pi 4 ou 5 rodando Linux + ROS 2 (Robot Operating System) ou scripts Python com OpenCV.
- **Câmera**: Raspberry Pi Camera v3 ou webcam USB instalada no pórtico olhando para baixo (top-down view).
- **Funções da Câmera**:
  - Detecção visual de células vazias vs. células com mudas germinadas.
  - Alinhamento de canteiro e estimativa de odometria visual.
- **Comunicação**: O Raspberry Pi envia comandos de movimento e coordenadas via USB Serial / UART para o ESP32 (que atua como controladora em tempo real).

---

## 📐 Estrutura de Arquivos para o FreeCAD

Recomenda-se organizar a modelagem em módulos:
```text
robo_agricolo/
├── README.md
├── CAD/
│   ├── pecas_3d/          # Peças modeladas no PartDesign (suportes, cantoneiras, garras)
│   ├── perfis_comprados/   # Modelos STEP de perfis 2020, motores NEMA 17, rodas
│   └── montagem_geral.FCStd# Montagem completa do UGV (A2plus ou Assembly4)
└── firmware/
    ├── esp32_control/     # Código de baixo nível (C++/Arduino ou ESP-IDF)
    └── rpi_vision/        # Scripts Python de visão computacional e controle de trajetória
```

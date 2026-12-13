#!/usr/bin/env python3
"""
build_trifinger_v3.py
Modelagem CAD de Engenharia Mecânica no FreeCAD para o Sistema Completo:
1. Garra TriFinger V3 (6 Servos TD-8120MG):
   - Baseada na arquitetura TriFinger / Open Dynamic Robot Initiative (ODRI).
   - 3 Dedos simétricos a 120° (0°, 120°, 240°) com acionamento direto em cisalhamento duplo (Double-Shear Clevis).
   - Folgas de impressão 3D terceirizada rigorosas conforme AGENTS.md (+0.35mm em pinos, +0.6mm em nichos de servo, furos M3 3.35mm).
   - Elo Distal esquelético com nicho de sensor tátil FSR/RP-C7.6 (Ø 8.6 x 0.85 mm), canal interno de cabos e cúpula envolvente em TPU.
2. Braço Robótico 2-DOF de Posicionamento Espacial (2 Servos DS3225 25kgf.cm):
   - Junta 1: Pedestal de Base com Flange de Bancada Ø 130mm e Servo 1 (DS3225 - Yaw) com eixo central em Z = 190mm.
   - Junta 2: Torre Giratória Yaw com Berço em Cisalhamento Duplo para Servo 2 (DS3225 - Pitch) centrado em Z = 242mm.
   - Elo Boom: Viga estrutural treliçada L = 210mm com garfo traseiro clevis e flange terminal de acoplamento direto à mão.
3. Arena Côncava Auto-Centralizadora:
   - Tigela côncava Ø 220mm com platô central de captura em Z = 64mm e paredes chanfradas subindo até Z = 92mm.
4. Montagens:
   - garra_trifinger_v3.FCStd (Mão TriFinger isolada - 16 componentes)
   - sistema_completo_trifinger_v3.FCStd (Sistema Completo Integrado - 22 componentes)
"""

import sys
import os
import math

try:
    import FreeCAD
    import FreeCADGui
    import Part
    import Mesh
except ImportError as e:
    print(f"ERRO: Execute via FreeCAD AppImage: {e}")
    sys.exit(1)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SCRIPT_DIR)
OUTPUT_CAD_DIR = os.path.join(ROOT_DIR, "cad")
OUTPUT_STL_DIR = os.path.join(ROOT_DIR, "stl")
os.makedirs(OUTPUT_CAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_STL_DIR, exist_ok=True)

print("=== INICIANDO ENGENHARIA CAD: SISTEMA COMPLETO TRIFINGER V3 + BRAÇO 2-DOF + ARENA ===")

# ==============================================================================
# PALETA DE CORES PROFISSIONAIS (Padrão ODRI / Industrial)
# ==============================================================================
COLOR_CHASSIS    = (0.18, 0.20, 0.24)   # Grafite Anodizado (Chassi Central da Mão)
COLOR_UPPER_LINK = (0.16, 0.48, 0.82)   # Azul ODRI (Elo Proximal)
COLOR_LOWER_LINK = (0.82, 0.85, 0.88)   # Prata Metálico / PETG Cinza Claro (Elo Distal)
COLOR_TPU_PAD    = (0.12, 0.82, 0.38)   # Verde Tátil TPU (Finger Padding)
COLOR_SERVO_CASE = (0.10, 0.11, 0.13)   # Preto Fosco (Corpo dos Servos TD-8120MG e DS3225)
COLOR_SERVO_HORN = (0.85, 0.68, 0.15)   # Dourado/Alumínio (Horn Metálico 25T)
COLOR_PEDESTAL   = (0.22, 0.24, 0.28)   # Grafite Industrial Escuro (Pedestal de Base)
COLOR_TURRET     = (0.18, 0.22, 0.26)   # Grafite Azulado (Torre Giratória Yaw)
COLOR_BOOM       = (0.16, 0.48, 0.82)   # Azul ODRI (Viga do Braço Pitch)
COLOR_ARENA      = (0.86, 0.88, 0.90)   # Platina / Branco Industrial (Arena Côncava)

# ==============================================================================
# PARÂMETROS DIMENSIONAIS E CINEMÁTICOS
# ==============================================================================
# Dimensões da Mão TriFinger
L_UPPER = 80.0        # Comprimento entre eixos do Elo Proximal (MCP -> PIP)
L_LOWER = 76.0        # Comprimento entre eixo PIP e centro do bulbo tátil distal
R_BASE_JOINT = 68.0   # Raio do círculo das 3 juntas de base (MCP) no chassi
Z_BASE_JOINT = 22.0   # Altura Z das juntas de base acima do fundo do chassi
THETA_MCP = -82.0     # Postura angular MCP para preensão convergente
THETA_PIP = -62.0     # Postura angular PIP para preensão convergente

# Dimensões do Braço 2-DOF
L_BOOM = 210.0        # Comprimento do braço entre eixo Pitch e centro da mão
X_ARM_BASE = -210.0   # Posição X da base do braço no mundo
Z_YAW_JOINT = 190.0   # Altura Z da junta Yaw do braço no mundo
Z_PITCH_JOINT = 242.0 # Altura Z da junta Pitch do braço no mundo (plano de montagem da mão)

# ==============================================================================
# 0. MODELOS DE REFERÊNCIA DOS SERVOS METÁLICOS 25T (TD-8120MG e DS3225)
# ==============================================================================
def make_servo_td8120mg_reference():
    """Modelo de referência do Servo TD-8120MG (40.5 x 20.2 x 40.5 mm)."""
    body = Part.makeBox(40.5, 40.5, 20.2, FreeCAD.Vector(-30.5, -20.25, -10.1))
    ears = Part.makeBox(54.5, 2.8, 20.2, FreeCAD.Vector(-37.5, 8.0, -10.1))
    boss = Part.makeCylinder(6.0, 4.0, FreeCAD.Vector(0, 20.25, 0), FreeCAD.Vector(0, 1, 0))
    horn = Part.makeCylinder(10.0, 3.0, FreeCAD.Vector(0, 21.2, 0), FreeCAD.Vector(0, 1, 0))
    rear_pin = Part.makeCylinder(1.5, 8.5, FreeCAD.Vector(0, -28.5, 0), FreeCAD.Vector(0, 1, 0))
    
    holes = []
    for xh in [-34.25, 14.25]:
        for zh in [-5.0, 5.0]:
            holes.append(Part.makeCylinder(1.6, 10.0, FreeCAD.Vector(xh, 5.0, zh), FreeCAD.Vector(0, 1, 0)))
            
    servo_shape = body.fuse(ears).fuse(boss).fuse(horn).fuse(rear_pin)
    for h in holes:
        servo_shape = servo_shape.cut(h)
    return servo_shape

solid_servo_ref = make_servo_td8120mg_reference()

def make_servo_ds3225_reference():
    """Modelo de referência do Servo Digital DS3225 25kg (40.5 x 20.5 x 40.5 mm)."""
    body = Part.makeBox(40.5, 40.5, 20.5, FreeCAD.Vector(-30.5, -20.25, -10.25))
    ears = Part.makeBox(54.5, 2.8, 20.5, FreeCAD.Vector(-37.5, 8.0, -10.25))
    boss = Part.makeCylinder(6.0, 4.0, FreeCAD.Vector(0, 20.25, 0), FreeCAD.Vector(0, 1, 0))
    horn = Part.makeCylinder(10.0, 3.0, FreeCAD.Vector(0, 21.2, 0), FreeCAD.Vector(0, 1, 0))
    rear_pin = Part.makeCylinder(1.5, 8.5, FreeCAD.Vector(0, -28.5, 0), FreeCAD.Vector(0, 1, 0))
    
    servo_shape = body.fuse(ears).fuse(boss).fuse(horn).fuse(rear_pin)
    
    holes = []
    for xh in [-34.25, 14.25]:
        for zh in [-5.0, 5.0]:
            holes.append(Part.makeCylinder(1.6, 10.0, FreeCAD.Vector(xh, 5.0, zh), FreeCAD.Vector(0, 1, 0)))
    for ang_h in [0, 90, 180, 270]:
        rh = math.radians(ang_h)
        holes.append(Part.makeCylinder(1.6, 10.0, FreeCAD.Vector(7.0 * math.cos(rh), 18.0, 7.0 * math.sin(rh)), FreeCAD.Vector(0, 1, 0)))
        
    for h in holes:
        servo_shape = servo_shape.cut(h)
    return servo_shape

solid_servo_ds3225_ref = make_servo_ds3225_reference()

# ==============================================================================
# 1. CHASSI BASE TRIFINGER A 120° (Chassi_Base_TriFinger_PETG)
# ==============================================================================
print("--> Modelando 1/7: Chassi Base Tri-Lobe a 120°...")

def make_trifinger_chassis():
    hub_outer = Part.makeCylinder(48.0, 16.0, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1))
    hub_rim   = Part.makeCylinder(50.0, 4.0,  FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1))
    hub_inner = Part.makeCylinder(18.0, 24.0, FreeCAD.Vector(0, 0, -2.0), FreeCAD.Vector(0, 0, 1))
    
    arms_union = hub_outer.fuse(hub_rim)
    cuts_union = [hub_inner]
    
    for ang_m in [60.0, 180.0, 300.0]:
        rm = math.radians(ang_m)
        for r_hole in [28.0, 40.0]:
            xm, ym = r_hole * math.cos(rm), r_hole * math.sin(rm)
            cuts_union.append(Part.makeCylinder(2.2, 24.0, FreeCAD.Vector(xm, ym, -2.0), FreeCAD.Vector(0, 0, 1)))
            cuts_union.append(Part.makeCylinder(4.2, 6.0, FreeCAD.Vector(xm, ym, 11.5), FreeCAD.Vector(0, 0, 1)))
        xc, yc = 64.0 * math.cos(rm), 64.0 * math.sin(rm)
        cuts_union.append(Part.makeCylinder(22.0, 40.0, FreeCAD.Vector(xc, yc, -2.0), FreeCAD.Vector(0, 0, 1)))

    for angle_deg in [0.0, 120.0, 240.0]:
        cradle_w = 47.0
        cradle_box = Part.makeBox(36.0, cradle_w, 22.0, FreeCAD.Vector(32.0, -cradle_w/2.0, 0.0))
        cradle_front = Part.makeCylinder(16.0, cradle_w, FreeCAD.Vector(R_BASE_JOINT, -cradle_w/2.0, Z_BASE_JOINT), FreeCAD.Vector(0, 1, 0))
        cradle_rear  = Part.makeCylinder(16.0, cradle_w, FreeCAD.Vector(38.0, -cradle_w/2.0, Z_BASE_JOINT), FreeCAD.Vector(0, 1, 0))
        cradle_mid   = Part.makeBox(30.0, cradle_w, 32.0, FreeCAD.Vector(38.0, -cradle_w/2.0, 6.0))
        arm_solid = cradle_box.fuse(cradle_front).fuse(cradle_rear).fuse(cradle_mid)
        
        servo_cav = Part.makeBox(41.2, 41.0, 20.8, FreeCAD.Vector(R_BASE_JOINT - 30.8, -20.5, Z_BASE_JOINT - 10.4))
        servo_top_open = Part.makeBox(41.2, 41.0, 20.0, FreeCAD.Vector(R_BASE_JOINT - 30.8, -20.5, Z_BASE_JOINT))
        horn_slot = Part.makeCylinder(7.0, 10.0, FreeCAD.Vector(R_BASE_JOINT, 18.0, Z_BASE_JOINT), FreeCAD.Vector(0, 1, 0))
        rear_pin_hole = Part.makeCylinder(3.35/2.0, 12.0, FreeCAD.Vector(R_BASE_JOINT, -26.0, Z_BASE_JOINT), FreeCAD.Vector(0, 1, 0))
        
        for xh in [R_BASE_JOINT - 34.25, R_BASE_JOINT + 14.25]:
            for zh in [Z_BASE_JOINT - 5.0, Z_BASE_JOINT + 5.0]:
                m3_hole = Part.makeCylinder(3.35/2.0, 52.0, FreeCAD.Vector(xh, -26.0, zh), FreeCAD.Vector(0, 1, 0))
                m3_hole_rot = m3_hole.copy()
                m3_hole_rot.rotate(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), angle_deg)
                cuts_union.append(m3_hole_rot)

        wire_pass = Part.makeBox(26.0, 22.0, 14.0, FreeCAD.Vector(40.0, -11.0, -1.0))

        arm_solid.rotate(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), angle_deg)
        arms_union = arms_union.fuse(arm_solid)
        
        for c_part in [servo_cav, servo_top_open, horn_slot, rear_pin_hole, wire_pass]:
            c_rot = c_part.copy()
            c_rot.rotate(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), angle_deg)
            cuts_union.append(c_rot)

    chassis = arms_union
    for c in cuts_union:
        chassis = chassis.cut(c)
    return chassis

solid_chassis = make_trifinger_chassis()

# ==============================================================================
# 2. ELO PROXIMAL ESQUELÉTICO (Upper_Link_PETG, L = 80.0 mm)
# ==============================================================================
print("--> Modelando 2/7: Elo Proximal Esquelético (Upper Link)...")

def make_upper_link():
    ear_left  = Part.makeCylinder(13.5, 5.5, FreeCAD.Vector(0, -29.5, 0), FreeCAD.Vector(0, 1, 0))
    ear_right = Part.makeCylinder(13.5, 5.5, FreeCAD.Vector(0,  24.0, 0), FreeCAD.Vector(0, 1, 0))
    beam_left  = Part.makeBox(46.0, 5.5, 27.0, FreeCAD.Vector(0, -29.5, -13.5))
    beam_right = Part.makeBox(46.0, 5.5, 27.0, FreeCAD.Vector(0,  24.0, -13.5))
    bridge_cyl = Part.makeCylinder(13.5, 59.0, FreeCAD.Vector(42.0, -29.5, 0), FreeCAD.Vector(0, 1, 0))
    
    elbow_rear  = Part.makeCylinder(14.0, 47.0, FreeCAD.Vector(48.0, -23.5, 0), FreeCAD.Vector(0, 1, 0))
    elbow_mid   = Part.makeBox(32.0, 47.0, 28.0, FreeCAD.Vector(48.0, -23.5, -14.0))
    elbow_front = Part.makeCylinder(14.0, 47.0, FreeCAD.Vector(L_UPPER, -23.5, 0), FreeCAD.Vector(0, 1, 0))
    
    upper_raw = ear_left.fuse(ear_right).fuse(beam_left).fuse(beam_right).fuse(bridge_cyl).fuse(elbow_rear).fuse(elbow_mid).fuse(elbow_front)
    
    cuts = []
    cuts.append(Part.makeBox(52.5, 48.0, 40.0, FreeCAD.Vector(-16.0, -24.0, -20.0)))
    cuts.append(Part.makeBox(55.0, 10.0, 40.0, FreeCAD.Vector(46.0, -33.5, -20.0)))
    cuts.append(Part.makeBox(55.0, 10.0, 40.0, FreeCAD.Vector(46.0,  23.5, -20.0)))
    
    cuts.append(Part.makeCylinder(20.6/2.0, 3.0, FreeCAD.Vector(0, 23.8, 0), FreeCAD.Vector(0, 1, 0)))
    cuts.append(Part.makeCylinder(6.5/2.0, 10.0, FreeCAD.Vector(0, 22.0, 0), FreeCAD.Vector(0, 1, 0)))
    for ang_h in [0, 90, 180, 270]:
        rh = math.radians(ang_h)
        cuts.append(Part.makeCylinder(3.2/2.0, 10.0, FreeCAD.Vector(7.0*math.cos(rh), 22.0, 7.0*math.sin(rh)), FreeCAD.Vector(0, 1, 0)))
        
    cuts.append(Part.makeCylinder(3.35/2.0, 10.0, FreeCAD.Vector(0, -32.0, 0), FreeCAD.Vector(0, 1, 0)))
    cuts.append(Part.makeCylinder(6.0, 70.0, FreeCAD.Vector(16.5, -35.0, 0), FreeCAD.Vector(0, 1, 0)))
    cuts.append(Part.makeCylinder(5.5, 70.0, FreeCAD.Vector(30.0, -35.0, 0), FreeCAD.Vector(0, 1, 0)))
    
    cuts.append(Part.makeBox(41.2, 41.0, 20.8, FreeCAD.Vector(L_UPPER - 30.8, -20.5, -10.4)))
    cuts.append(Part.makeBox(41.2, 41.0, 20.0, FreeCAD.Vector(L_UPPER - 30.8, -20.5,  0.0)))
    cuts.append(Part.makeCylinder(7.0, 10.0, FreeCAD.Vector(L_UPPER, 18.0, 0), FreeCAD.Vector(0, 1, 0)))
    cuts.append(Part.makeCylinder(3.35/2.0, 10.0, FreeCAD.Vector(L_UPPER, -26.0, 0), FreeCAD.Vector(0, 1, 0)))
    
    for xh in [L_UPPER - 34.25, L_UPPER + 14.25]:
        for zh in [-5.0, 5.0]:
            cuts.append(Part.makeCylinder(3.35/2.0, 52.0, FreeCAD.Vector(xh, -26.0, zh), FreeCAD.Vector(0, 1, 0)))
            
    cuts.append(Part.makeBox(16.0, 20.0, 14.0, FreeCAD.Vector(35.0, -10.0, -7.0)))

    solid_u = upper_raw
    for c in cuts:
        solid_u = solid_u.cut(c)
    return solid_u

solid_upper = make_upper_link()

# ==============================================================================
# 3. ELO DISTAL TÁTIL ODRI (Lower_Link_PETG, L = 76.0 mm) + PAD TPU
# ==============================================================================
print("--> Modelando 3/7: Elo Distal Tátil e Pad TPU...")

def make_lower_link_and_pad():
    ear_l = Part.makeCylinder(12.0, 5.0, FreeCAD.Vector(0, -29.0, 0), FreeCAD.Vector(0, 1, 0))
    ear_r = Part.makeCylinder(12.0, 5.0, FreeCAD.Vector(0,  24.0, 0), FreeCAD.Vector(0, 1, 0))
    fork_l = Part.makeBox(22.0, 5.0, 24.0, FreeCAD.Vector(0, -29.0, -12.0))
    fork_r = Part.makeBox(22.0, 5.0, 24.0, FreeCAD.Vector(0,  24.0, -12.0))
    
    w_start = Part.makePolygon([
        FreeCAD.Vector(22.0, -29.0, -12.0),
        FreeCAD.Vector(22.0,  29.0, -12.0),
        FreeCAD.Vector(22.0,  29.0,  12.0),
        FreeCAD.Vector(22.0, -29.0,  12.0),
        FreeCAD.Vector(22.0, -29.0, -12.0),
    ])
    w_end = Part.makePolygon([
        FreeCAD.Vector(38.0, -8.5, -8.5),
        FreeCAD.Vector(38.0,  8.5, -8.5),
        FreeCAD.Vector(38.0,  8.5,  8.5),
        FreeCAD.Vector(38.0, -8.5,  8.5),
        FreeCAD.Vector(38.0, -8.5, -8.5),
    ])
    y_taper = Part.makeLoft([w_start, w_end], True, False)
    
    strut_main = Part.makeBox(28.0, 17.0, 17.0, FreeCAD.Vector(36.0, -8.5, -8.5))
    collar = Part.makeCylinder(10.5, 4.0, FreeCAD.Vector(61.0, 0, 0), FreeCAD.Vector(1, 0, 0))
    
    tip_cyl = Part.makeCylinder(8.5, 12.0, FreeCAD.Vector(64.0, 0, 0), FreeCAD.Vector(1, 0, 0))
    tip_sph = Part.makeSphere(8.5, FreeCAD.Vector(L_LOWER, 0, 0))
    
    lower_raw = ear_l.fuse(ear_r).fuse(fork_l).fuse(fork_r).fuse(y_taper).fuse(strut_main).fuse(collar).fuse(tip_cyl).fuse(tip_sph)
    
    cuts = []
    clevis_void = Part.makeBox(37.0, 48.0, 32.0, FreeCAD.Vector(-15.0, -24.0, -16.0))
    clevis_arch = Part.makeCylinder(18.0, 32.0, FreeCAD.Vector(8.5, 0, -16.0), FreeCAD.Vector(0, 0, 1))
    cuts.append(clevis_void)
    cuts.append(clevis_arch)
    cuts.append(Part.makeCylinder(4.0, 30.0, FreeCAD.Vector(31.0, 0, -15.0), FreeCAD.Vector(0, 0, 1)))
    
    cuts.append(Part.makeCylinder(20.6/2.0, 2.8, FreeCAD.Vector(0, 23.8, 0), FreeCAD.Vector(0, 1, 0)))
    cuts.append(Part.makeCylinder(6.5/2.0, 10.0, FreeCAD.Vector(0, 22.0, 0), FreeCAD.Vector(0, 1, 0)))
    for ang_h in [0, 90, 180, 270]:
        rh = math.radians(ang_h)
        cuts.append(Part.makeCylinder(3.2/2.0, 10.0, FreeCAD.Vector(7.0*math.cos(rh), 22.0, 7.0*math.sin(rh)), FreeCAD.Vector(0, 1, 0)))
        
    cuts.append(Part.makeCylinder(3.35/2.0, 10.0, FreeCAD.Vector(0, -31.0, 0), FreeCAD.Vector(0, 1, 0)))
    cuts.append(Part.makeBox(24.0, 6.5, 11.0, FreeCAD.Vector(35.0, -9.0, -5.5)))
    cuts.append(Part.makeBox(24.0, 6.5, 11.0, FreeCAD.Vector(35.0,  2.5, -5.5)))
    
    # Nicho do Sensor Tátil FSR / RP-C7.6 (Ø 8.6 mm x 0.85 mm profundidade)
    fsr_pocket = Part.makeCylinder(8.6/2.0, 2.2, FreeCAD.Vector(71.5, 0, -9.2), FreeCAD.Vector(0, 0, 1))
    cuts.append(fsr_pocket)
    
    wire_ch = Part.makeBox(46.0, 3.0, 2.2, FreeCAD.Vector(25.5, -1.5, -9.2))
    cuts.append(wire_ch)
    
    solid_l = lower_raw
    for c in cuts:
        solid_l = solid_l.cut(c)
        
    # Cúpula envolvente em TPU
    pad_cyl_ext = Part.makeCylinder(10.5, 11.0, FreeCAD.Vector(65.0, 0, 0), FreeCAD.Vector(1, 0, 0))
    pad_sph_ext = Part.makeSphere(10.5, FreeCAD.Vector(L_LOWER, 0, 0))
    pad_outer = pad_cyl_ext.fuse(pad_sph_ext)
    
    for xr in [68.0, 72.0, 75.5]:
        rib = Part.makeCylinder(11.0, 1.2, FreeCAD.Vector(xr, 0, 0), FreeCAD.Vector(1, 0, 0))
        pad_outer = pad_outer.fuse(rib)
        
    pad_cyl_int = Part.makeCylinder(8.6, 12.0, FreeCAD.Vector(64.0, 0, 0), FreeCAD.Vector(1, 0, 0))
    pad_sph_int = Part.makeSphere(8.6, FreeCAD.Vector(L_LOWER, 0, 0))
    pad_cavity = pad_cyl_int.fuse(pad_sph_int)
    
    fsr_puck = Part.makeCylinder(8.2/2.0, 1.2, FreeCAD.Vector(71.5, 0, -8.8), FreeCAD.Vector(0, 0, 1))
    solid_pad = pad_outer.cut(pad_cavity).fuse(fsr_puck)
    return solid_l, solid_pad

solid_lower, solid_tpu_pad = make_lower_link_and_pad()

# ==============================================================================
# 4. PEDESTAL DE BASE DO BRAÇO (Arm_Base_Pedestal_PETG)
# ==============================================================================
print("--> Modelando 4/7: Pedestal de Base do Braço (Junta Yaw)...")

def make_arm_base_pedestal():
    """
    Pedestal tubular robusto para fixação em bancada:
    - Centrado em (0, 0, 0) local (fica em X = -210mm no mundo).
    - Flange circular Ø 130mm x 8mm com 4 furos passantes M5 escareados em r = 52mm.
    - Coluna tubular R_ext = 34mm, R_int = 22mm, H = 190mm com 4 nervuras triangulares.
    - Janela passa-cabos 20 x 30mm em Z = 25..55mm.
    - Topo Z = 145..190mm: Berço para Servo 1 DS3225 (Yaw) com saída central do horn 25T
      no eixo +Z e pista anelar lisa em Z = 190mm para apoio axial da torre giratória.
    """
    flange = Part.makeCylinder(65.0, 8.0, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1))
    col_ext = Part.makeCylinder(34.0, 190.0, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1))
    pedestal_raw = flange.fuse(col_ext)
    
    # 4 Nervuras triangulares em 0°, 90°, 180°, 270°
    for ang in [0, 90, 180, 270]:
        p1 = FreeCAD.Vector(33.0, 0, 8.0)
        p2 = FreeCAD.Vector(62.0, 0, 8.0)
        p3 = FreeCAD.Vector(33.0, 0, 65.0)
        poly = Part.makePolygon([p1, p2, p3, p1])
        face = Part.Face(poly)
        rib = face.extrude(FreeCAD.Vector(0, 6.0, 0))
        rib.translate(FreeCAD.Vector(0, -3.0, 0))
        if ang != 0:
            rib.rotate(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), ang)
        pedestal_raw = pedestal_raw.fuse(rib)
        
    cuts = []
    # Furo interno tubular de Z = -2 a Z = 145mm
    cuts.append(Part.makeCylinder(22.0, 147.0, FreeCAD.Vector(0, 0, -2.0), FreeCAD.Vector(0, 0, 1)))
    
    # 4 Furos M5 no flange (r = 52mm, 45°, 135°, 225°, 315°)
    for ang in [45, 135, 225, 315]:
        ra = math.radians(ang)
        xf = 52.0 * math.cos(ra)
        yf = 52.0 * math.sin(ra)
        cuts.append(Part.makeCylinder(2.7, 12.0, FreeCAD.Vector(xf, yf, -2.0), FreeCAD.Vector(0, 0, 1)))
        cuts.append(Part.makeCylinder(5.0, 5.0, FreeCAD.Vector(xf, yf, 4.0), FreeCAD.Vector(0, 0, 1)))
        
    # Janela lateral passa-cabos virada para -X
    cuts.append(Part.makeBox(40.0, 20.0, 30.0, FreeCAD.Vector(-45.0, -10.0, 25.0)))
    
    # Berço do Servo 1 (DS3225 - Yaw) no topo Z = 145..190mm
    cuts.append(Part.makeBox(41.2, 20.8, 43.0, FreeCAD.Vector(-30.8, -10.4, 145.0)))
    cuts.append(Part.makeCylinder(11.0, 10.0, FreeCAD.Vector(0, 0, 184.0), FreeCAD.Vector(0, 0, 1)))
    for xh in [-34.25, 14.25]:
        for yh in [-5.0, 5.0]:
            cuts.append(Part.makeCylinder(1.65, 30.0, FreeCAD.Vector(xh, yh, 165.0), FreeCAD.Vector(0, 0, 1)))
            
    pedestal = pedestal_raw
    for c in cuts:
        pedestal = pedestal.cut(c)
    return pedestal

solid_pedestal = make_arm_base_pedestal()

# ==============================================================================
# 5. TORRE GIRATÓRIA YAW (Arm_Turret_Yaw_PETG)
# ==============================================================================
print("--> Modelando 5/7: Torre Giratória Yaw (Junta Pitch)...")

def make_arm_turret_yaw():
    """
    Torre giratória acoplada ao servo Yaw:
    - Centrada em (0, 0, 0) local (Z_world = 190mm).
    - Base: disco Ø 68mm x 14mm com recesso para horn 25T e furos M3.
    - Berço superior em cisalhamento duplo para o Servo 2 DS3225 (Pitch) centrado em Z = 52mm:
      Largura externa 47mm (Y in [-23.5, +23.5]), cavidade 41.2 x 20.8mm com saída do horn em +Y
      e furo coaxial Ø 3.35mm em -Y.
    """
    base_disk = Part.makeCylinder(34.0, 14.0, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1))
    
    turret_body = Part.makeBox(36.0, 47.0, 40.0, FreeCAD.Vector(-24.0, -23.5, 14.0))
    cyl_pitch = Part.makeCylinder(16.0, 47.0, FreeCAD.Vector(0, -23.5, 52.0), FreeCAD.Vector(0, 1, 0))
    cyl_rear  = Part.makeCylinder(16.0, 47.0, FreeCAD.Vector(-16.0, -23.5, 52.0), FreeCAD.Vector(0, 1, 0))
    turret_top = Part.makeBox(16.0, 47.0, 16.0, FreeCAD.Vector(-16.0, -23.5, 52.0))
    
    turret_raw = base_disk.fuse(turret_body).fuse(cyl_pitch).fuse(cyl_rear).fuse(turret_top)
    
    cuts = []
    # Recesso inferior para o horn 25T do servo Yaw (Ø 20.6mm x 4.0mm) + furos
    cuts.append(Part.makeCylinder(10.3, 4.2, FreeCAD.Vector(0, 0, -0.1), FreeCAD.Vector(0, 0, 1)))
    cuts.append(Part.makeCylinder(4.0, 16.0, FreeCAD.Vector(0, 0, -0.1), FreeCAD.Vector(0, 0, 1)))
    for ang in [0, 90, 180, 270]:
        ra = math.radians(ang)
        cuts.append(Part.makeCylinder(1.6, 16.0, FreeCAD.Vector(7.0*math.cos(ra), 7.0*math.sin(ra), -0.1), FreeCAD.Vector(0, 0, 1)))
        
    # Cavidade do servo DS3225 Pitch centrado em Z = 52mm
    cuts.append(Part.makeBox(41.2, 41.0, 20.8, FreeCAD.Vector(-30.8, -20.5, 41.6)))
    cuts.append(Part.makeBox(41.2, 41.0, 20.0, FreeCAD.Vector(-30.8, -20.5, 52.0)))
    cuts.append(Part.makeCylinder(7.0, 10.0, FreeCAD.Vector(0, 18.0, 52.0), FreeCAD.Vector(0, 1, 0)))
    cuts.append(Part.makeCylinder(3.35/2.0, 10.0, FreeCAD.Vector(0, -25.0, 52.0), FreeCAD.Vector(0, 1, 0)))
    
    for xh in [-34.25, 14.25]:
        for zh in [52.0 - 5.0, 52.0 + 5.0]:
            cuts.append(Part.makeCylinder(1.65, 52.0, FreeCAD.Vector(xh, -26.0, zh), FreeCAD.Vector(0, 1, 0)))
            
    cuts.append(Part.makeCylinder(8.0, 30.0, FreeCAD.Vector(0, 0, 10.0), FreeCAD.Vector(0, 0, 1)))
    
    turret = turret_raw
    for c in cuts:
        turret = turret.cut(c)
    return turret

solid_turret = make_arm_turret_yaw()

# ==============================================================================
# 6. ELO BOOM DO BRAÇO (Arm_Boom_Link_PETG, L = 210.0 mm)
# ==============================================================================
print("--> Modelando 6/7: Elo Boom do Braço (Viga Estrutural + Flange Terminal)...")

def make_arm_boom_link():
    """
    Elo Boom do Braço Robótico (L = 210mm entre eixo Pitch e centro da garra):
    - Garfo traseiro clevis com vão interno de 48mm (Y in [-24, +24]) e largura externa 60mm.
      Orelha +Y com recesso Ø 20.6mm para horn 25T e orelha -Y com furo Ø 3.35mm para pino coaxial.
    - Vigas laterais treliçadas situadas em Z in [0, 26mm] (acima do plano Z=0 para evitar colisão).
    - Flange circular terminal em X = 210mm, Y = 0mm (Ø 96mm x 10mm, furo livre central Ø 36mm)
      com 6 furos passantes M4 escareados que casam milimetricamente com o chassi da mão!
    """
    ear_l = Part.makeCylinder(20.0, 6.0, FreeCAD.Vector(0, -30.0, 0), FreeCAD.Vector(0, 1, 0))
    ear_r = Part.makeCylinder(20.0, 6.0, FreeCAD.Vector(0,  24.0, 0), FreeCAD.Vector(0, 1, 0))
    beam_l = Part.makeBox(170.0, 6.0, 24.0, FreeCAD.Vector(0, -30.0, 0.0))
    beam_r = Part.makeBox(170.0, 6.0, 24.0, FreeCAD.Vector(0,  24.0, 0.0))
    
    cross1 = Part.makeBox(15.0, 60.0, 12.0, FreeCAD.Vector(50.0, -30.0, 12.0))
    cross2 = Part.makeBox(15.0, 60.0, 12.0, FreeCAD.Vector(115.0, -30.0, 12.0))
    
    flange_ext = Part.makeCylinder(48.0, 10.0, FreeCAD.Vector(L_BOOM, 0, 0), FreeCAD.Vector(0, 0, 1))
    trans_box  = Part.makeBox(45.0, 60.0, 12.0, FreeCAD.Vector(160.0, -30.0, 0.0))
    
    boom_raw = ear_l.fuse(ear_r).fuse(beam_l).fuse(beam_r).fuse(cross1).fuse(cross2).fuse(flange_ext).fuse(trans_box)
    
    cuts = []
    # Vão interno do garfo
    cuts.append(Part.makeBox(37.0, 48.0, 44.0, FreeCAD.Vector(-22.0, -24.0, -22.0)))
    
    # Orelha +Y: recesso horn 25T e furos M3
    cuts.append(Part.makeCylinder(4.0, 10.0, FreeCAD.Vector(0, 22.0, 0), FreeCAD.Vector(0, 1, 0)))
    cuts.append(Part.makeCylinder(10.3, 3.2, FreeCAD.Vector(0, 23.8, 0), FreeCAD.Vector(0, 1, 0)))
    for ang in [0, 90, 180, 270]:
        ra = math.radians(ang)
        cuts.append(Part.makeCylinder(1.6, 10.0, FreeCAD.Vector(7.0*math.cos(ra), 22.0, 7.0*math.sin(ra)), FreeCAD.Vector(0, 1, 0)))
        
    # Orelha -Y: furo coaxial pino de inox Ø 3.35mm
    cuts.append(Part.makeCylinder(3.35/2.0, 10.0, FreeCAD.Vector(0, -32.0, 0), FreeCAD.Vector(0, 1, 0)))
    
    # Janelas de alívio estrutural nas longarinas laterais
    for x_alivio in [35.0, 85.0, 140.0]:
        cuts.append(Part.makeCylinder(7.0, 70.0, FreeCAD.Vector(x_alivio, -35.0, 12.0), FreeCAD.Vector(0, 1, 0)))
        
    # Flange terminal: furo livre central Ø 36mm
    cuts.append(Part.makeCylinder(18.0, 14.0, FreeCAD.Vector(L_BOOM, 0, -2.0), FreeCAD.Vector(0, 0, 1)))
    # 6 furos passantes M4 (Ø 4.4mm com escareado Ø 8.4mm x 4.0mm) em 60°, 180°, 300°
    for ang in [60.0, 180.0, 300.0]:
        ra = math.radians(ang)
        for r_h in [28.0, 40.0]:
            xh = L_BOOM + r_h * math.cos(ra)
            yh = r_h * math.sin(ra)
            cuts.append(Part.makeCylinder(2.2, 14.0, FreeCAD.Vector(xh, yh, -2.0), FreeCAD.Vector(0, 0, 1)))
            cuts.append(Part.makeCylinder(4.2, 5.0, FreeCAD.Vector(xh, yh, 6.0), FreeCAD.Vector(0, 0, 1)))
            
    cuts.append(Part.makeBox(30.0, 24.0, 14.0, FreeCAD.Vector(L_BOOM - 35.0, -12.0, -1.0)))
    
    boom = boom_raw
    for c in cuts:
        boom = boom.cut(c)
    return boom

solid_boom = make_arm_boom_link()

# ==============================================================================
# 7. ARENA CÔNCAVA AUTO-CENTRALIZADORA (Arena_Concava_PETG)
# ==============================================================================
print("--> Modelando 7/7: Arena Côncava Auto-Centralizadora...")

def make_arena_concava():
    """
    Arena côncava centrada em (0, 0, 0) no chão:
    - Base cilíndrica R_ext = 110mm (Ø 220mm), H = 92mm.
    - Platô central de captura em Z = 64mm para r <= 42mm.
    - Parede cônica auto-centralizadora subindo de Z = 64mm (r = 42mm) até Z = 92mm (r = 104mm).
    - Cavidade oca inferior para economia de filamento e suporte de impressão estável.
    """
    cyl_ext = Part.makeCylinder(110.0, 92.0, FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1))
    
    cone_bowl = Part.makeCone(42.0, 104.0, 28.0, FreeCAD.Vector(0, 0, 64.0), FreeCAD.Vector(0, 0, 1))
    cyl_top_open = Part.makeCylinder(104.0, 10.0, FreeCAD.Vector(0, 0, 92.0), FreeCAD.Vector(0, 0, 1))
    bowl = cone_bowl.fuse(cyl_top_open)
    
    cav1 = Part.makeCylinder(96.0, 44.0, FreeCAD.Vector(0, 0, -2.0), FreeCAD.Vector(0, 0, 1))
    cav2 = Part.makeCone(96.0, 36.0, 14.0, FreeCAD.Vector(0, 0, 42.0), FreeCAD.Vector(0, 0, 1))
    cavity = cav1.fuse(cav2)
    
    arena = cyl_ext.cut(bowl).cut(cavity)
    return arena

solid_arena = make_arena_concava()

# ==============================================================================
# 8. MONTAGEM 1: GARRA TRIFINGER V3 ISOLADA (garra_trifinger_v3.FCStd)
# ==============================================================================
print("--> Gerando Montagem 1: Garra TriFinger V3 Isolada (16 componentes)...")
doc_hand = FreeCAD.newDocument("TriFinger_ODRI_V3")

obj_chassis = doc_hand.addObject("Part::Feature", "Chassi_Base_TriFinger_PETG")
obj_chassis.Shape = solid_chassis
hand_objects = [(obj_chassis, COLOR_CHASSIS)]

for i, ang in enumerate([0.0, 120.0, 240.0]):
    tag = f"Dedo_{int(ang)}deg"
    rad = math.radians(ang)
    
    p_mcp = FreeCAD.Vector(R_BASE_JOINT * math.cos(rad), R_BASE_JOINT * math.sin(rad), Z_BASE_JOINT)
    rot_base = FreeCAD.Rotation(FreeCAD.Vector(0, 0, 1), ang)
    
    # 0. Servo MCP
    obj_s1 = doc_hand.addObject("Part::Feature", f"{tag}_ServoBase_TD8120MG")
    obj_s1.Shape = solid_servo_ref
    obj_s1.Placement = FreeCAD.Placement(p_mcp, rot_base)
    hand_objects.append((obj_s1, COLOR_SERVO_CASE))
    
    # 1. Upper Link
    rot_mcp = rot_base.multiply(FreeCAD.Rotation(FreeCAD.Vector(0, 1, 0), THETA_MCP))
    obj_u = doc_hand.addObject("Part::Feature", f"{tag}_UpperLink_PETG")
    obj_u.Shape = solid_upper
    obj_u.Placement = FreeCAD.Placement(p_mcp, rot_mcp)
    hand_objects.append((obj_u, COLOR_UPPER_LINK))
    
    # Posição do cotovelo PIP
    p_pip = p_mcp.add(rot_mcp.multVec(FreeCAD.Vector(L_UPPER, 0, 0)))
    
    # 2. Servo Cotovelo PIP
    obj_s2 = doc_hand.addObject("Part::Feature", f"{tag}_ServoCotovelo_TD8120MG")
    obj_s2.Shape = solid_servo_ref
    obj_s2.Placement = FreeCAD.Placement(p_pip, rot_mcp)
    hand_objects.append((obj_s2, COLOR_SERVO_CASE))
    
    # 3. Lower Link Tátil
    rot_pip = rot_mcp.multiply(FreeCAD.Rotation(FreeCAD.Vector(0, 1, 0), THETA_PIP))
    obj_l = doc_hand.addObject("Part::Feature", f"{tag}_LowerLink_PETG")
    obj_l.Shape = solid_lower
    obj_l.Placement = FreeCAD.Placement(p_pip, rot_pip)
    hand_objects.append((obj_l, COLOR_LOWER_LINK))
    
    # 4. Cúpula Tátil TPU
    obj_pad = doc_hand.addObject("Part::Feature", f"{tag}_PadTatil_TPU")
    obj_pad.Shape = solid_tpu_pad
    obj_pad.Placement = FreeCAD.Placement(p_pip, rot_pip)
    hand_objects.append((obj_pad, COLOR_TPU_PAD))

doc_hand.recompute()

gdoc_hand = FreeCADGui.getDocument(doc_hand.Name)
if gdoc_hand:
    for obj, color in hand_objects:
        vo = gdoc_hand.getObject(obj.Name)
        if vo:
            vo.Visibility = True
            vo.DisplayMode = "Shaded"
            vo.ShapeColor = color
    if FreeCADGui.ActiveDocument.ActiveView:
        FreeCADGui.ActiveDocument.ActiveView.viewIsometric()
        FreeCADGui.ActiveDocument.ActiveView.fitAll()

hand_assembly_fcstd = os.path.join(OUTPUT_CAD_DIR, "garra_trifinger_v3.FCStd")
doc_hand.saveAs(hand_assembly_fcstd)
print(f"--> Montagem da mão salva em: {hand_assembly_fcstd}")

# ==============================================================================
# 9. MONTAGEM 2: SISTEMA COMPLETO INTEGRADO (sistema_completo_trifinger_v3.FCStd)
# ==============================================================================
print("--> Gerando Montagem 2: Sistema Completo Integrado (22 componentes)...")
doc_sys = FreeCAD.newDocument("SistemaCompletoTriFingerV3")
sys_objects = []

# 1. Arena Côncava em (0, 0, 0)
obj_arena = doc_sys.addObject("Part::Feature", "Arena_Concava_PETG")
obj_arena.Shape = solid_arena
obj_arena.Placement = FreeCAD.Placement(FreeCAD.Vector(0, 0, 0), FreeCAD.Rotation())
sys_objects.append((obj_arena, COLOR_ARENA))

# 2. Pedestal de Base do Braço em (-210, 0, 0)
obj_ped = doc_sys.addObject("Part::Feature", "Arm_Base_Pedestal_PETG")
obj_ped.Shape = solid_pedestal
obj_ped.Placement = FreeCAD.Placement(FreeCAD.Vector(X_ARM_BASE, 0.0, 0.0), FreeCAD.Rotation())
sys_objects.append((obj_ped, COLOR_PEDESTAL))

# 3. Servo 1 Yaw (DS3225) alojado no topo do pedestal
obj_s_yaw = doc_sys.addObject("Part::Feature", "Servo_Arm_Yaw_DS3225")
obj_s_yaw.Shape = solid_servo_ds3225_ref
rot_syaw = FreeCAD.Rotation(FreeCAD.Vector(1, 0, 0), 90.0)
pos_syaw = FreeCAD.Vector(X_ARM_BASE, 0.0, 165.8)
obj_s_yaw.Placement = FreeCAD.Placement(pos_syaw, rot_syaw)
sys_objects.append((obj_s_yaw, COLOR_SERVO_CASE))

# 4. Torre Giratória Yaw em (-210, 0, 190)
obj_turret = doc_sys.addObject("Part::Feature", "Arm_Turret_Yaw_PETG")
obj_turret.Shape = solid_turret
obj_turret.Placement = FreeCAD.Placement(FreeCAD.Vector(X_ARM_BASE, 0.0, Z_YAW_JOINT), FreeCAD.Rotation())
sys_objects.append((obj_turret, COLOR_TURRET))

# 5. Servo 2 Pitch (DS3225) alojado na torre em (-210, 0, 242)
obj_s_pitch = doc_sys.addObject("Part::Feature", "Servo_Arm_Pitch_DS3225")
obj_s_pitch.Shape = solid_servo_ds3225_ref
obj_s_pitch.Placement = FreeCAD.Placement(FreeCAD.Vector(X_ARM_BASE, 0.0, Z_PITCH_JOINT), FreeCAD.Rotation())
sys_objects.append((obj_s_pitch, COLOR_SERVO_CASE))

# 6. Elo Boom do Braço articulado em (-210, 0, 242)
obj_boom = doc_sys.addObject("Part::Feature", "Arm_Boom_Link_PETG")
obj_boom.Shape = solid_boom
obj_boom.Placement = FreeCAD.Placement(FreeCAD.Vector(X_ARM_BASE, 0.0, Z_PITCH_JOINT), FreeCAD.Rotation())
sys_objects.append((obj_boom, COLOR_BOOM))

# 7. Mão TriFinger V3 completa invertida acoplada na ponta do braço em (0, 0, 242)
p_hand_world = FreeCAD.Placement(FreeCAD.Vector(0.0, 0.0, Z_PITCH_JOINT), FreeCAD.Rotation(FreeCAD.Vector(1, 0, 0), 180.0))

obj_chassis_sys = doc_sys.addObject("Part::Feature", "Chassi_Base_TriFinger_PETG")
obj_chassis_sys.Shape = solid_chassis
obj_chassis_sys.Placement = p_hand_world
sys_objects.append((obj_chassis_sys, COLOR_CHASSIS))

for i, ang in enumerate([0.0, 120.0, 240.0]):
    tag = f"Dedo_{int(ang)}deg"
    rad = math.radians(ang)
    
    p_mcp_local = FreeCAD.Vector(R_BASE_JOINT * math.cos(rad), R_BASE_JOINT * math.sin(rad), Z_BASE_JOINT)
    rot_base_local = FreeCAD.Rotation(FreeCAD.Vector(0, 0, 1), ang)
    
    obj_s1 = doc_sys.addObject("Part::Feature", f"{tag}_ServoBase_TD8120MG")
    obj_s1.Shape = solid_servo_ref
    obj_s1.Placement = p_hand_world.multiply(FreeCAD.Placement(p_mcp_local, rot_base_local))
    sys_objects.append((obj_s1, COLOR_SERVO_CASE))
    
    rot_mcp_local = rot_base_local.multiply(FreeCAD.Rotation(FreeCAD.Vector(0, 1, 0), THETA_MCP))
    obj_u = doc_sys.addObject("Part::Feature", f"{tag}_UpperLink_PETG")
    obj_u.Shape = solid_upper
    obj_u.Placement = p_hand_world.multiply(FreeCAD.Placement(p_mcp_local, rot_mcp_local))
    sys_objects.append((obj_u, COLOR_UPPER_LINK))
    
    p_pip_local = p_mcp_local.add(rot_mcp_local.multVec(FreeCAD.Vector(L_UPPER, 0, 0)))
    
    obj_s2 = doc_sys.addObject("Part::Feature", f"{tag}_ServoCotovelo_TD8120MG")
    obj_s2.Shape = solid_servo_ref
    obj_s2.Placement = p_hand_world.multiply(FreeCAD.Placement(p_pip_local, rot_mcp_local))
    sys_objects.append((obj_s2, COLOR_SERVO_CASE))
    
    rot_pip_local = rot_mcp_local.multiply(FreeCAD.Rotation(FreeCAD.Vector(0, 1, 0), THETA_PIP))
    obj_l = doc_sys.addObject("Part::Feature", f"{tag}_LowerLink_PETG")
    obj_l.Shape = solid_lower
    obj_l.Placement = p_hand_world.multiply(FreeCAD.Placement(p_pip_local, rot_pip_local))
    sys_objects.append((obj_l, COLOR_LOWER_LINK))
    
    obj_pad = doc_sys.addObject("Part::Feature", f"{tag}_PadTatil_TPU")
    obj_pad.Shape = solid_tpu_pad
    obj_pad.Placement = p_hand_world.multiply(FreeCAD.Placement(p_pip_local, rot_pip_local))
    sys_objects.append((obj_pad, COLOR_TPU_PAD))

doc_sys.recompute()

gdoc_sys = FreeCADGui.getDocument(doc_sys.Name)
if gdoc_sys:
    for obj, color in sys_objects:
        vo = gdoc_sys.getObject(obj.Name)
        if vo:
            vo.Visibility = True
            vo.DisplayMode = "Shaded"
            vo.ShapeColor = color
    if FreeCADGui.ActiveDocument.ActiveView:
        FreeCADGui.ActiveDocument.ActiveView.viewIsometric()
        FreeCADGui.ActiveDocument.ActiveView.fitAll()

system_assembly_fcstd = os.path.join(OUTPUT_CAD_DIR, "sistema_completo_trifinger_v3.FCStd")
doc_sys.saveAs(system_assembly_fcstd)
print(f"--> Montagem do Sistema Completo salva em: {system_assembly_fcstd}")

# ==============================================================================
# 10. EXPORTAÇÃO DE ARQUIVOS INDIVIDUAIS .FCStd E .STL
# ==============================================================================
def save_single_part(doc_name, feat_name, shape, color, fcstd_file, stl_file):
    d = FreeCAD.newDocument(doc_name)
    o = d.addObject("Part::Feature", feat_name)
    o.Shape = shape
    d.recompute()
    gd = FreeCADGui.getDocument(d.Name)
    if gd and gd.getObject(o.Name):
        gd.getObject(o.Name).Visibility = True
        gd.getObject(o.Name).DisplayMode = "Shaded"
        gd.getObject(o.Name).ShapeColor = color
        if FreeCADGui.ActiveDocument.ActiveView:
            FreeCADGui.ActiveDocument.ActiveView.viewIsometric()
            FreeCADGui.ActiveDocument.ActiveView.fitAll()
    d.saveAs(os.path.join(OUTPUT_CAD_DIR, fcstd_file))
    Mesh.export([o], os.path.join(OUTPUT_STL_DIR, stl_file))
    print(f"    Exportado: {fcstd_file} e {stl_file}")

print("--> Exportando Peças Estruturais Individuais (.FCStd e .stl)...")

# 1. Chassi da Mão
save_single_part("ChassiBaseTriFinger", "Chassi_Base_PETG", solid_chassis, COLOR_CHASSIS,
                 "chassi_base_trifinger.FCStd", "chassi_base_trifinger_petg.stl")

# 2. Upper Link da Mão
save_single_part("UpperLinkTriFinger", "Upper_Link_PETG", solid_upper, COLOR_UPPER_LINK,
                 "upper_link_trifinger.FCStd", "upper_link_petg.stl")

# 3. Lower Link + Pad da Mão
doc_l = FreeCAD.newDocument("LowerLinkTatilTriFinger")
ol = doc_l.addObject("Part::Feature", "Lower_Link_PETG")
ol.Shape = solid_lower
op = doc_l.addObject("Part::Feature", "Pad_Tatil_TPU")
op.Shape = solid_tpu_pad
doc_l.recompute()
gl = FreeCADGui.getDocument(doc_l.Name)
if gl:
    if gl.getObject(ol.Name):
        gl.getObject(ol.Name).Visibility = True
        gl.getObject(ol.Name).DisplayMode = "Shaded"
        gl.getObject(ol.Name).ShapeColor = COLOR_LOWER_LINK
    if gl.getObject(op.Name):
        gl.getObject(op.Name).Visibility = True
        gl.getObject(op.Name).DisplayMode = "Shaded"
        gl.getObject(op.Name).ShapeColor = COLOR_TPU_PAD
    if FreeCADGui.ActiveDocument.ActiveView:
        FreeCADGui.ActiveDocument.ActiveView.viewIsometric()
        FreeCADGui.ActiveDocument.ActiveView.fitAll()
doc_l.saveAs(os.path.join(OUTPUT_CAD_DIR, "lower_link_tatil_trifinger.FCStd"))
Mesh.export([ol], os.path.join(OUTPUT_STL_DIR, "lower_link_petg.stl"))
Mesh.export([op], os.path.join(OUTPUT_STL_DIR, "pad_tatil_tpu.stl"))
print("    Exportado: lower_link_tatil_trifinger.FCStd, lower_link_petg.stl e pad_tatil_tpu.stl")

# 4. Pedestal de Base do Braço
save_single_part("ArmBasePedestal", "Arm_Base_Pedestal_PETG", solid_pedestal, COLOR_PEDESTAL,
                 "arm_base_pedestal.FCStd", "arm_base_pedestal_petg.stl")

# 5. Torre Giratória Yaw do Braço
save_single_part("ArmTurretYaw", "Arm_Turret_Yaw_PETG", solid_turret, COLOR_TURRET,
                 "arm_turret_yaw.FCStd", "arm_turret_yaw_petg.stl")

# 6. Elo Boom do Braço
save_single_part("ArmBoomLink", "Arm_Boom_Link_PETG", solid_boom, COLOR_BOOM,
                 "arm_boom_link.FCStd", "arm_boom_link_petg.stl")

# 7. Arena Côncava
save_single_part("ArenaConcava", "Arena_Concava_PETG", solid_arena, COLOR_ARENA,
                 "arena_concava.FCStd", "arena_concava_petg.stl")

# 8. STLs de Referência dos Servomotores (Para MuJoCo e Visualização)
doc_s_ref = FreeCAD.newDocument("ServoRefTD8120MG")
os_td = doc_s_ref.addObject("Part::Feature", "Servo_TD8120MG")
os_td.Shape = solid_servo_ref
doc_s_ref.recompute()
Mesh.export([os_td], os.path.join(OUTPUT_STL_DIR, "servo_td8120mg_ref.stl"))
print("    Exportado: servo_td8120mg_ref.stl")

doc_ds_ref = FreeCAD.newDocument("ServoRefDS3225")
os_ds = doc_ds_ref.addObject("Part::Feature", "Servo_DS3225")
os_ds.Shape = solid_servo_ds3225_ref
doc_ds_ref.recompute()
Mesh.export([os_ds], os.path.join(OUTPUT_STL_DIR, "servo_ds3225_ref.stl"))
print("    Exportado: servo_ds3225_ref.stl")

print("=== ENGENHARIA CAD CONCLUÍDA COM SUCESSO! ===")
sys.exit(0)

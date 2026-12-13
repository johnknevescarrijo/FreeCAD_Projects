#!/usr/bin/env python3
"""
simulate_3finger.py
Simulação Interativa 3D em MuJoCo para o Sistema Integrado TriFinger V3 + Braço 2-DOF:
- Carrega hand_trifinger_v3.xml com as malhas STL reais do FreeCAD V3 (arena côncava, pedestal, turret, boom, chassi e elos).
- Executa continuamente em loop o Ciclo Completo de Pick and Place em 4 Fases:
    1. Descida do Braço (Arm Lower) sobre o platô central da arena.
    2. Agarre Tátil em Malha Fechada (Force Closure ~2.5 a 3.2 N por dedo).
    3. Elevação do Objeto (~80 mm) e Transporte Espacial com Giro Yaw.
    4. Descida, Pouso no Platô da Arena, Abertura dos Dedos e Retração do Braço.
- Monitora os sensores de força FSR/RP-C7.6 e as juntas do braço em tempo real.
"""

import os
import sys
import time
import numpy as np
import mujoco

try:
    import mujoco.viewer
    VIEWER_AVAILABLE = True
except ImportError:
    VIEWER_AVAILABLE = False

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
XML_PATH = os.path.join(CURRENT_DIR, "hand_trifinger_v3.xml")

def main():
    print("=" * 78)
    print("🤖 SIMULAÇÃO INTERATIVA: PICK AND PLACE TRIFINGER V3 + BRAÇO 2-DOF")
    print("=" * 78)
    print(f"Carregando modelo MJCF: {XML_PATH}")

    if not os.path.exists(XML_PATH):
        print(f"ERRO: Arquivo não encontrado: {XML_PATH}")
        sys.exit(1)

    model = mujoco.MjModel.from_xml_path(XML_PATH)
    data = mujoco.MjData(model)

    act_yaw   = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, "act_arm_yaw")
    act_pitch = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, "act_arm_pitch")
    act_mcp   = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, f"act_d{a}_mcp") for a in ["0", "120", "240"]]
    act_pip   = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, f"act_d{a}_pip") for a in ["0", "120", "240"]]

    j_pitch   = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, "j_arm_pitch")
    j_yaw     = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, "j_arm_yaw")
    sens_touch = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SENSOR, f"sensor_touch_d{a}") for a in ["0", "120", "240"]]
    obj_body   = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "objeto_alvo")

    finger_names = ["D0", "D120", "D240"]

    # Inicializar estado inicial
    PITCH_INIT  = -0.36
    PITCH_LIFT  = -0.38
    GRAV_OFFSET = -0.0057
    OPEN_MCP    = 1.15
    OPEN_PIP    = 0.70

    data.qpos[model.jnt_qposadr[j_pitch]] = PITCH_INIT
    data.ctrl[act_pitch] = PITCH_INIT
    data.ctrl[act_yaw]   = 0.0
    for i in range(3):
        data.ctrl[act_mcp[i]] = OPEN_MCP
        data.ctrl[act_pip[i]] = OPEN_PIP

    mujoco.mj_forward(model, data)

    # Gerenciador de ciclo contínuo
    class PickAndPlaceController:
        def __init__(self):
            self.cycle_time = 0.0
            self.cur_mcp = [OPEN_MCP] * 3
            self.cur_pip = [OPEN_PIP] * 3
            self.phase_str = "Inicializando"

        def update(self, dt):
            self.cycle_time += dt
            t = self.cycle_time % 9.0  # Período total do ciclo = 9.0 segundos

            # -------------------------------------------------------------
            # Sub-fase 1: Descida do Braço (t: 0.0 a 1.8s)
            # -------------------------------------------------------------
            if t < 1.8:
                self.phase_str = "1. Descida do Braço"
                alpha = min(1.0, t / 1.5)
                tgt_p = PITCH_INIT * (1.0 - alpha) + GRAV_OFFSET * alpha
                data.ctrl[act_pitch] = tgt_p
                data.ctrl[act_yaw]   = 0.0
                self.cur_mcp = [OPEN_MCP] * 3
                self.cur_pip = [OPEN_PIP] * 3
                for i in range(3):
                    data.ctrl[act_mcp[i]] = self.cur_mcp[i]
                    data.ctrl[act_pip[i]] = self.cur_pip[i]

            # -------------------------------------------------------------
            # Sub-fase 2: Preensão Tátil em Malha Fechada (t: 1.8 a 3.6s)
            # -------------------------------------------------------------
            elif t < 3.6:
                self.phase_str = "2. Preensão Tátil (Force Closure)"
                data.ctrl[act_pitch] = GRAV_OFFSET
                data.ctrl[act_yaw]   = 0.0
                for i in range(3):
                    f = data.sensordata[sens_touch[i]]
                    if f < 2.50:
                        self.cur_mcp[i] += 0.00045
                        self.cur_pip[i] += 0.00065
                    data.ctrl[act_mcp[i]] = self.cur_mcp[i]
                    data.ctrl[act_pip[i]] = self.cur_pip[i]

            # -------------------------------------------------------------
            # Sub-fase 3: Elevação e Giro Yaw (t: 3.6 a 6.2s)
            # -------------------------------------------------------------
            elif t < 6.2:
                self.phase_str = "3. Elevação e Giro Yaw"
                t_sub = t - 3.6
                alpha_lift = min(1.0, t_sub / 1.0)
                tgt_p = PITCH_LIFT * alpha_lift + GRAV_OFFSET * (1.0 - alpha_lift)
                data.ctrl[act_pitch] = tgt_p

                # Giro Yaw
                if t_sub < 1.0:
                    tgt_y = 0.0
                elif t_sub < 2.0:
                    tgt_y = 0.30 * np.sin(np.pi * (t_sub - 1.0) / 1.0)
                else:
                    tgt_y = 0.0
                data.ctrl[act_yaw] = tgt_y

                for i in range(3):
                    data.ctrl[act_mcp[i]] = self.cur_mcp[i]
                    data.ctrl[act_pip[i]] = self.cur_pip[i]

            # -------------------------------------------------------------
            # Sub-fase 4a: Descida e Pouso (t: 6.2 a 7.6s)
            # -------------------------------------------------------------
            elif t < 7.6:
                self.phase_str = "4a. Pouso na Arena"
                t_sub = t - 6.2
                alpha_down = min(1.0, t_sub / 1.1)
                tgt_p = PITCH_LIFT * (1.0 - alpha_down) + GRAV_OFFSET * alpha_down
                data.ctrl[act_pitch] = tgt_p
                data.ctrl[act_yaw]   = 0.0
                for i in range(3):
                    data.ctrl[act_mcp[i]] = self.cur_mcp[i]
                    data.ctrl[act_pip[i]] = self.cur_pip[i]

            # -------------------------------------------------------------
            # Sub-fase 4b: Soltura e Retração (t: 7.6 a 9.0s)
            # -------------------------------------------------------------
            else:
                self.phase_str = "4b. Abertura e Retração"
                t_sub = t - 7.6
                alpha_ret = min(1.0, t_sub / 1.0)
                tgt_p = -0.36 * alpha_ret + GRAV_OFFSET * (1.0 - alpha_ret)
                data.ctrl[act_pitch] = tgt_p
                data.ctrl[act_yaw]   = 0.0
                self.cur_mcp = [OPEN_MCP] * 3
                self.cur_pip = [OPEN_PIP] * 3
                for i in range(3):
                    data.ctrl[act_mcp[i]] = OPEN_MCP
                    data.ctrl[act_pip[i]] = OPEN_PIP

    controller = PickAndPlaceController()

    print("\nIniciando execução contínua...")
    print("Pressione Ctrl+C para encerrar a qualquer momento.\n")

    if VIEWER_AVAILABLE:
        try:
            with mujoco.viewer.launch_passive(model, data) as viewer:
                print(">> Janela 3D do MuJoCo inicializada com sucesso!")
                last_print = time.time()
                while viewer.is_running():
                    step_start = time.time()
                    controller.update(model.opt.timestep)
                    mujoco.mj_step(model, data)
                    viewer.sync()

                    if time.time() - last_print > 0.20:
                        forces = [data.sensordata[sens_touch[i]] for i in range(3)]
                        obj_z = data.xpos[obj_body][2] * 1000.0
                        pitch_deg = np.degrees(data.qpos[model.jnt_qposadr[j_pitch]])
                        f_str = " | ".join([f"{finger_names[i]}: {forces[i]:4.2f}N" for i in range(3)])
                        print(f"\r[{controller.phase_str:<26s}] Pitch={pitch_deg:5.1f}° | ObjZ={obj_z:5.1f}mm | {f_str}", end="", flush=True)
                        last_print = time.time()

                    dt = model.opt.timestep - (time.time() - step_start)
                    if dt > 0:
                        time.sleep(dt)
        except Exception as e:
            print(f"\n[Aviso Viewer]: {e}. Alternando para modo Headless no terminal.")
            run_headless(model, data, controller, sens_touch, finger_names, obj_body, j_pitch)
    else:
        run_headless(model, data, controller, sens_touch, finger_names, obj_body, j_pitch)

def run_headless(model, data, controller, sens_touch, finger_names, obj_body, j_pitch):
    print("Executando 1 ciclo completo headless (9.0 segundos de simulação física)...")
    total_steps = int(9.0 / model.opt.timestep)
    for s in range(total_steps):
        controller.update(model.opt.timestep)
        mujoco.mj_step(model, data)
        if s % 250 == 0:
            forces = [data.sensordata[sens_touch[i]] for i in range(3)]
            obj_z = data.xpos[obj_body][2] * 1000.0
            pitch_deg = np.degrees(data.qpos[model.jnt_qposadr[j_pitch]])
            f_str = " | ".join([f"{finger_names[i]}: {forces[i]:4.2f}N" for i in range(3)])
            print(f"[t={data.time:4.2f}s | {controller.phase_str:<24s}] Pitch={pitch_deg:5.1f}° | ObjZ={obj_z:5.1f}mm | {f_str}")
    print("\nCiclo headless concluído com estabilidade total!")

if __name__ == "__main__":
    main()

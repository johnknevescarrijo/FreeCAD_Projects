import math
import FreeCAD
import Part

try:
    import FreeCADGui
    FreeCADGui.setupWithoutGUI()
except Exception:
    pass

def set_color(obj, r, g, b, transp=0):
    """Define a cor e transparência do objeto se a interface visual estiver ativa."""
    if hasattr(obj, "ViewObject") and obj.ViewObject is not None:
        obj.ViewObject.ShapeColor = (r, g, b)
        if transp > 0:
            obj.ViewObject.Transparency = transp

def criar_robo_completo(
    comp=900.0,
    larg=700.0,
    alt_vao=380.0,
    esp=20.0
):
    """
    Gera o modelo CAD completo do Robô UGV Agrícola no FreeCAD,
    incluindo Chassi, Rodas 4WD, Pórtico Cartesiano, Cabeçote de Ferramentas,
    Caixa Eletrônica, e a Casca / Carenagem protetora (Body Shell).
    """
    doc = FreeCAD.newDocument("UGV_Agricola_Completo")

    # Grupos organizacionais
    grp_chassi = doc.addObject("App::DocumentObjectGroup", "01_Chassi_Estrutural")
    grp_locomocao = doc.addObject("App::DocumentObjectGroup", "02_Sistema_Locomocao_4WD")
    grp_portico = doc.addObject("App::DocumentObjectGroup", "03_Portico_Cartesiano")
    grp_cabecote = doc.addObject("App::DocumentObjectGroup", "04_Cabecote_Semeadura_Repique")
    grp_eletronica = doc.addObject("App::DocumentObjectGroup", "05_Eletronica_e_Bateria")
    grp_casca = doc.addObject("App::DocumentObjectGroup", "06_Carenagem_Casca")
    grp_referencia = doc.addObject("App::DocumentObjectGroup", "07_Ambiente_Referencia")

    # =========================================================================
    # 1. CHASSI ESTRUTURAL (Perfis de Alumínio 2020 e Cantoneiras)
    # =========================================================================
    # Vigas Longitudinais (X)
    v_long_esq = Part.makeBox(comp, esp, esp)
    v_long_esq.translate(FreeCAD.Vector(0, 0, alt_vao))
    obj_vle = doc.addObject("Part::Feature", "Perfil_Longitudinal_Esq_2020")
    obj_vle.Shape = v_long_esq
    set_color(obj_vle, 0.75, 0.75, 0.78)
    grp_chassi.addObject(obj_vle)

    v_long_dir = Part.makeBox(comp, esp, esp)
    v_long_dir.translate(FreeCAD.Vector(0, larg - esp, alt_vao))
    obj_vld = doc.addObject("Part::Feature", "Perfil_Longitudinal_Dir_2020")
    obj_vld.Shape = v_long_dir
    set_color(obj_vld, 0.75, 0.75, 0.78)
    grp_chassi.addObject(obj_vld)

    # Vigas Transversais (Y)
    comp_transv = larg - 2 * esp
    v_trans_frt = Part.makeBox(esp, comp_transv, esp)
    v_trans_frt.translate(FreeCAD.Vector(0, esp, alt_vao))
    obj_vtf = doc.addObject("Part::Feature", "Perfil_Transversal_Frontal_2020")
    obj_vtf.Shape = v_trans_frt
    set_color(obj_vtf, 0.75, 0.75, 0.78)
    grp_chassi.addObject(obj_vtf)

    v_trans_trs = Part.makeBox(esp, comp_transv, esp)
    v_trans_trs.translate(FreeCAD.Vector(comp - esp, esp, alt_vao))
    obj_vtt = doc.addObject("Part::Feature", "Perfil_Transversal_Traseiro_2020")
    obj_vtt.Shape = v_trans_trs
    set_color(obj_vtt, 0.75, 0.75, 0.78)
    grp_chassi.addObject(obj_vtt)

    # Pernas Verticais (Z)
    pos_pernas = [
        (0, 0, "Perna_Frontal_Esq"),
        (comp - esp, 0, "Perna_Traseira_Esq"),
        (0, larg - esp, "Perna_Frontal_Dir"),
        (comp - esp, larg - esp, "Perna_Traseira_Dir"),
    ]

    for x, y, nome in pos_pernas:
        perna = Part.makeBox(esp, esp, alt_vao)
        perna.translate(FreeCAD.Vector(x, y, 0))
        obj_p = doc.addObject("Part::Feature", nome)
        obj_p.Shape = perna
        set_color(obj_p, 0.70, 0.70, 0.75)
        grp_chassi.addObject(obj_p)

        # Cantoneiras de canto impressas em 3D (PETG Azul/Ciano)
        cantoneira = Part.makeBox(esp + 15, esp + 15, esp + 15)
        cantoneira.translate(FreeCAD.Vector(x - 5 if x > 0 else x - 2, y - 5 if y > 0 else y - 2, alt_vao - 5))
        obj_c = doc.addObject("Part::Feature", "Suporte_Canto_" + nome)
        obj_c.Shape = cantoneira
        set_color(obj_c, 0.0, 0.65, 0.85)
        grp_chassi.addObject(obj_c)

    # =========================================================================
    # 2. SISTEMA DE LOCOMOÇÃO (Rodas Off-Road, Cubos e Motores DC)
    # =========================================================================
    raio_roda = 65.0
    larg_roda = 50.0
    raio_aro = 40.0

    pos_rodas = [
        (esp / 2.0, -larg_roda / 2.0 - 15.0, raio_roda, "Roda_Frontal_Esquerda"),
        (comp - esp / 2.0, -larg_roda / 2.0 - 15.0, raio_roda, "Roda_Traseira_Esquerda"),
        (esp / 2.0, larg + larg_roda / 2.0 + 15.0, raio_roda, "Roda_Frontal_Direita"),
        (comp - esp / 2.0, larg + larg_roda / 2.0 + 15.0, raio_roda, "Roda_Traseira_Direita"),
    ]

    for rx, ry, rz, rnome in pos_rodas:
        # Pneu com garras off-road
        pneu = Part.makeCylinder(raio_roda, larg_roda)
        pneu.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90)
        pneu.translate(FreeCAD.Vector(rx, ry + larg_roda / 2.0, rz))

        # Aro metálico
        aro = Part.makeCylinder(raio_aro, larg_roda + 2.0)
        aro.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90)
        aro.translate(FreeCAD.Vector(rx, ry + (larg_roda + 2.0) / 2.0, rz))

        obj_pneu = doc.addObject("Part::Feature", "Pneu_" + rnome)
        obj_pneu.Shape = pneu
        set_color(obj_pneu, 0.15, 0.15, 0.15)
        grp_locomocao.addObject(obj_pneu)

        obj_aro = doc.addObject("Part::Feature", "Aro_" + rnome)
        obj_aro.Shape = aro
        set_color(obj_aro, 0.9, 0.5, 0.1) # Cubo Laranja esportivo
        grp_locomocao.addObject(obj_aro)

        # Motor DC com caixa de redução na perna
        motor_dc = Part.makeCylinder(18.5, 75.0)
        motor_dc.translate(FreeCAD.Vector(rx, (ry + 30.0 if ry < 0 else ry - 30.0), rz + 10.0))
        obj_mot = doc.addObject("Part::Feature", "Motor_DC_" + rnome)
        obj_mot.Shape = motor_dc
        set_color(obj_mot, 0.3, 0.3, 0.35)
        grp_locomocao.addObject(obj_mot)

    # =========================================================================
    # 3. PÓRTICO CARTESIANO INTERNO (Eixos X, Y e Z)
    # =========================================================================
    x_pos_carro = comp * 0.45
    viga_gantry_y = Part.makeBox(esp, comp_transv, esp)
    viga_gantry_y.translate(FreeCAD.Vector(x_pos_carro, esp, alt_vao - 25.0))
    obj_gy = doc.addObject("Part::Feature", "Viga_Movel_Gantry_Y")
    obj_gy.Shape = viga_gantry_y
    set_color(obj_gy, 0.8, 0.8, 0.82)
    grp_portico.addObject(obj_gy)

    # Carrinhos de roldanas V-Wheel nas pontas da viga móvel
    placa_esq = Part.makeBox(65.0, 10.0, 50.0)
    placa_esq.translate(FreeCAD.Vector(x_pos_carro - 20.0, esp, alt_vao - 40.0))
    obj_pe = doc.addObject("Part::Feature", "Carro_Linear_Esq_X")
    obj_pe.Shape = placa_esq
    set_color(obj_pe, 0.0, 0.65, 0.85)
    grp_portico.addObject(obj_pe)

    placa_dir = Part.makeBox(65.0, 10.0, 50.0)
    placa_dir.translate(FreeCAD.Vector(x_pos_carro - 20.0, larg - esp - 10.0, alt_vao - 40.0))
    obj_pd = doc.addObject("Part::Feature", "Carro_Linear_Dir_X")
    obj_pd.Shape = placa_dir
    set_color(obj_pd, 0.0, 0.65, 0.85)
    grp_portico.addObject(obj_pd)

    # Motor de Passo NEMA 17 do Eixo Y
    motor_nema_y = Part.makeBox(42.0, 42.0, 40.0)
    motor_nema_y.translate(FreeCAD.Vector(x_pos_carro - 10.0, esp + 15.0, alt_vao - 20.0))
    obj_my = doc.addObject("Part::Feature", "Motor_NEMA17_Eixo_Y")
    obj_my.Shape = motor_nema_y
    set_color(obj_my, 0.2, 0.2, 0.2)
    grp_portico.addObject(obj_my)

    # =========================================================================
    # 4. CABEÇOTE DE FERRAMENTAS (Semeadura por Vácuo + Pinça de Repique + Eixo Z)
    # =========================================================================
    y_pos_cab = larg * 0.5
    carro_z = Part.makeBox(70.0, 70.0, 90.0)
    carro_z.translate(FreeCAD.Vector(x_pos_carro - 25.0, y_pos_cab - 35.0, alt_vao - 110.0))
    obj_cz = doc.addObject("Part::Feature", "Carro_Deslizante_Eixo_Z")
    obj_cz.Shape = carro_z
    set_color(obj_cz, 0.0, 0.65, 0.85) # Peça 3D PETG
    grp_cabecote.addObject(obj_cz)

    # Motor NEMA 17 do Eixo Z (topo)
    motor_nema_z = Part.makeBox(42.0, 42.0, 40.0)
    motor_nema_z.translate(FreeCAD.Vector(x_pos_carro - 11.0, y_pos_cab - 21.0, alt_vao - 15.0))
    obj_mz = doc.addObject("Part::Feature", "Motor_NEMA17_Eixo_Z")
    obj_mz.Shape = motor_nema_z
    set_color(obj_mz, 0.2, 0.2, 0.2)
    grp_cabecote.addObject(obj_mz)

    # Fuso T8 de Aço Inox descendo do eixo Z
    fuso_t8 = Part.makeCylinder(4.0, 180.0)
    fuso_t8.translate(FreeCAD.Vector(x_pos_carro + 10.0, y_pos_cab, alt_vao - 170.0))
    obj_ft8 = doc.addObject("Part::Feature", "Fuso_Trapezoidal_T8")
    obj_ft8.Shape = fuso_t8
    set_color(obj_ft8, 0.85, 0.85, 0.9)
    grp_cabecote.addObject(obj_ft8)

    # Ferramenta 1: Agulha de Vácuo para Semeadura (Cone + Bico rombo)
    corpo_suc = Part.makeCone(14.0, 3.0, 45.0)
    corpo_suc.translate(FreeCAD.Vector(x_pos_carro + 15.0, y_pos_cab - 15.0, alt_vao - 155.0))
    agulha = Part.makeCylinder(1.2, 25.0)
    agulha.translate(FreeCAD.Vector(x_pos_carro + 15.0, y_pos_cab - 15.0, alt_vao - 180.0))
    dispensador = corpo_suc.fuse(agulha)
    obj_disp = doc.addObject("Part::Feature", "Bico_Semeadura_Vacuo")
    obj_disp.Shape = dispensador
    set_color(obj_disp, 0.9, 0.75, 0.2) # Latão/Dourado
    grp_cabecote.addObject(obj_disp)

    # Ferramenta 2: Pinça de Repique (Servo MG90S + Dedos em TPU)
    corpo_servo = Part.makeBox(23.0, 12.0, 28.0)
    corpo_servo.translate(FreeCAD.Vector(x_pos_carro - 15.0, y_pos_cab + 10.0, alt_vao - 140.0))
    obj_srv = doc.addObject("Part::Feature", "MicroServo_Repique_MG90S")
    obj_srv.Shape = corpo_servo
    set_color(obj_srv, 0.1, 0.1, 0.5) # Azul escuro metal gear
    grp_cabecote.addObject(obj_srv)

    # Dedos da pinça em TPU
    dedo_esq = Part.makeBox(4.0, 10.0, 40.0)
    dedo_esq.translate(FreeCAD.Vector(x_pos_carro - 12.0, y_pos_cab + 8.0, alt_vao - 180.0))
    dedo_dir = Part.makeBox(4.0, 10.0, 40.0)
    dedo_dir.translate(FreeCAD.Vector(x_pos_carro - 3.0, y_pos_cab + 8.0, alt_vao - 180.0))
    pincas = dedo_esq.fuse(dedo_dir)
    obj_pin = doc.addObject("Part::Feature", "Pincas_Repique_TPU")
    obj_pin.Shape = pincas
    set_color(obj_pin, 0.1, 0.8, 0.4) # Verde TPU flexível
    grp_cabecote.addObject(obj_pin)

    # Câmera de Visão Computacional Top-Down (Raspberry Pi Camera)
    cam_box = Part.makeBox(25.0, 25.0, 10.0)
    cam_box.translate(FreeCAD.Vector(x_pos_carro - 12.0, y_pos_cab - 12.0, alt_vao - 122.0))
    obj_cam = doc.addObject("Part::Feature", "Camera_TopDown_Visao")
    obj_cam.Shape = cam_box
    set_color(obj_cam, 0.1, 0.1, 0.1)
    grp_cabecote.addObject(obj_cam)

    # =========================================================================
    # 5. ELETRÔNICA, CONTROLADORES E BATERIA
    # =========================================================================
    caixa_eletr = Part.makeBox(220.0, 160.0, 70.0)
    caixa_eletr.translate(FreeCAD.Vector(comp - 260.0, (larg - 160.0) / 2.0, alt_vao + esp))
    obj_cel = doc.addObject("Part::Feature", "Caixa_Eletronica_IP65")
    obj_cel.Shape = caixa_eletr
    set_color(obj_cel, 0.9, 0.9, 0.92, transp=30)
    grp_eletronica.addObject(obj_cel)

    bateria = Part.makeBox(150.0, 100.0, 95.0)
    bateria.translate(FreeCAD.Vector(40.0, (larg - 100.0) / 2.0, alt_vao + esp))
    obj_bat = doc.addObject("Part::Feature", "Bateria_12V_LiFePO4")
    obj_bat.Shape = bateria
    set_color(obj_bat, 0.2, 0.2, 0.2)
    grp_eletronica.addObject(obj_bat)

    # =========================================================================
    # 6. CARENAGEM / CASCA EXTERNA (Body Shell Protetora)
    # =========================================================================
    folga_casca = 15.0
    comp_casca = comp + 2 * folga_casca
    larg_casca = larg + 2 * folga_casca
    alt_casca = 160.0

    bloco_externo = Part.makeBox(comp_casca, larg_casca, alt_casca)
    bloco_externo.translate(FreeCAD.Vector(-folga_casca, -folga_casca, alt_vao - 10.0))

    esp_parede = 3.5
    bloco_interno = Part.makeBox(comp_casca - 2 * esp_parede, larg_casca - 2 * esp_parede, alt_casca)
    bloco_interno.translate(FreeCAD.Vector(-folga_casca + esp_parede, -folga_casca + esp_parede, alt_vao - 15.0))
    casca_oca = bloco_externo.cut(bloco_interno)

    # Recorte Frontal Chanfrado
    recorte_frontal = Part.makeBox(180.0, larg_casca + 20.0, 90.0)
    recorte_frontal.translate(FreeCAD.Vector(-folga_casca - 10.0, -folga_casca - 10.0, alt_vao + alt_casca - 70.0))
    casca_formada = casca_oca.cut(recorte_frontal)

    # Recorte Lateral de Janela de Inspeção (Ambos os lados)
    recorte_lat_esq = Part.makeBox(comp * 0.5, 20.0, 90.0)
    recorte_lat_esq.translate(FreeCAD.Vector(comp * 0.25, -folga_casca - 10.0, alt_vao + 10.0))
    casca_formada = casca_formada.cut(recorte_lat_esq)

    recorte_lat_dir = Part.makeBox(comp * 0.5, 20.0, 90.0)
    recorte_lat_dir.translate(FreeCAD.Vector(comp * 0.25, larg + folga_casca - 10.0, alt_vao + 10.0))
    casca_formada = casca_formada.cut(recorte_lat_dir)

    obj_casca = doc.addObject("Part::Feature", "Carenagem_Casca_Principal")
    obj_casca.Shape = casca_formada
    set_color(obj_casca, 0.95, 0.95, 0.96) # Branco industrial
    grp_casca.addObject(obj_casca)

    # 6.2 Tampa de Serviço Superior (Hatch de Bateria e ESP32)
    tampa_servico = Part.makeBox(280.0, larg_casca * 0.6, 8.0)
    tampa_servico.translate(FreeCAD.Vector(comp - 320.0, (larg_casca - (larg_casca * 0.6)) / 2.0 - folga_casca, alt_vao + alt_casca - 12.0))
    obj_tampa = doc.addObject("Part::Feature", "Tampa_Servico_Bateria_Hatch")
    obj_tampa.Shape = tampa_servico
    set_color(obj_tampa, 1.0, 0.45, 0.05) # Laranja de Segurança
    grp_casca.addObject(obj_tampa)

    # 6.3 Domo de Proteção da Câmera Frontal
    domo_cam = Part.makeSphere(30.0)
    domo_cam.translate(FreeCAD.Vector(60.0, larg / 2.0, alt_vao + alt_casca - 30.0))
    obj_domo = doc.addObject("Part::Feature", "Domo_Protetor_Sensor_Camera")
    obj_domo.Shape = domo_cam
    set_color(obj_domo, 0.2, 0.2, 0.25, transp=40)
    grp_casca.addObject(obj_domo)

    # 6.4 Para-lamas Protetores das Rodas (Mudguards em PETG)
    for rx, ry, rz, rnome in pos_rodas:
        plama = Part.makeCylinder(raio_roda + 12.0, larg_roda + 16.0)
        plama.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(1, 0, 0), 90)
        corte_plama = Part.makeBox(raio_roda * 3, larg_roda + 20.0, raio_roda + 20.0)
        corte_plama.translate(FreeCAD.Vector(-raio_roda * 1.5, -larg_roda, -raio_roda - 20.0))
        plama_semi = plama.cut(corte_plama)
        plama_semi.translate(FreeCAD.Vector(rx, ry + (larg_roda + 16.0) / 2.0, rz))

        obj_plama = doc.addObject("Part::Feature", "Paralama_" + rnome)
        obj_plama.Shape = plama_semi
        set_color(obj_plama, 1.0, 0.45, 0.05) # Laranja
        grp_casca.addObject(obj_plama)

    # =========================================================================
    # 7. AMBIENTE DE REFERÊNCIA (Bandeja de Mudas de 128 Alvéolos no Solo)
    # =========================================================================
    bandeja_base = Part.makeBox(540.0, 280.0, 48.0)
    bandeja_base.translate(FreeCAD.Vector((comp - 540.0) / 2.0, (larg - 280.0) / 2.0, 0.0))
    obj_ban = doc.addObject("Part::Feature", "Bandeja_Mudas_128_Celulas")
    obj_ban.Shape = bandeja_base
    set_color(obj_ban, 0.12, 0.38, 0.18)
    grp_referencia.addObject(obj_ban)

    doc.recompute()
    caminho_salvar = "CAD/robo_completo.FCStd"
    doc.saveAs(caminho_salvar)
    print(f"Modelo CAD completo gerado com sucesso em: {caminho_salvar}")

if __name__ == "__main__":
    criar_robo_completo()

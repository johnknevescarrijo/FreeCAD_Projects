import sys
import FreeCAD
import Part

def criar_chassi_base(comprimento=800.0, largura=600.0, altura_vao=400.0, espessura_perfil=20.0):
    """
    Gera a estrutura de chassi em pórtico (Straddle Chassis) no FreeCAD
    utilizando representações paramétricas de perfis de alumínio 2020.
    """
    doc = FreeCAD.newDocument("Chassi_UGV_Agricola")
    
    # 1. Vigas Longitudinais (X)
    viga_long_esq = Part.makeBox(comprimento, espessura_perfil, espessura_perfil)
    viga_long_esq.translate(FreeCAD.Vector(0, 0, altura_vao))
    obj_vle = doc.addObject("Part::Feature", "Viga_Longitudinal_Esquerda_2020")
    obj_vle.Shape = viga_long_esq

    viga_long_dir = Part.makeBox(comprimento, espessura_perfil, espessura_perfil)
    viga_long_dir.translate(FreeCAD.Vector(0, largura - espessura_perfil, altura_vao))
    obj_vld = doc.addObject("Part::Feature", "Viga_Longitudinal_Direita_2020")
    obj_vld.Shape = viga_long_dir

    # 2. Vigas Transversais (Y)
    comprimento_transversal = largura - 2 * espessura_perfil
    viga_transv_front = Part.makeBox(espessura_perfil, comprimento_transversal, espessura_perfil)
    viga_transv_front.translate(FreeCAD.Vector(0, espessura_perfil, altura_vao))
    obj_vtf = doc.addObject("Part::Feature", "Viga_Transversal_Frontal_2020")
    obj_vtf.Shape = viga_transv_front

    viga_transv_tras = Part.makeBox(espessura_perfil, comprimento_transversal, espessura_perfil)
    viga_transv_tras.translate(FreeCAD.Vector(comprimento - espessura_perfil, espessura_perfil, altura_vao))
    obj_vtt = doc.addObject("Part::Feature", "Viga_Transversal_Traseira_2020")
    obj_vtt.Shape = viga_transv_tras

    # 3. Pernas Verticais (Z) - Colunas do Pórtico
    posicoes_pernas = [
        (0, 0, "Perna_Vertical_Frontal_Esquerda"),
        (comprimento - espessura_perfil, 0, "Perna_Vertical_Traseira_Esquerda"),
        (0, largura - espessura_perfil, "Perna_Vertical_Frontal_Direita"),
        (comprimento - espessura_perfil, largura - espessura_perfil, "Perna_Vertical_Traseira_Direita"),
    ]

    for x, y, nome in posicoes_pernas:
        perna = Part.makeBox(espessura_perfil, espessura_perfil, altura_vao)
        perna.translate(FreeCAD.Vector(x, y, 0))
        obj_p = doc.addObject("Part::Feature", nome)
        obj_p.Shape = perna

    # 4. Representação do Pórtico Cartesiano Interno (Eixo X móvel)
    eixo_x_gantry = Part.makeBox(espessura_perfil, comprimento_transversal, espessura_perfil)
    eixo_x_gantry.translate(FreeCAD.Vector(comprimento / 2.0 - espessura_perfil / 2.0, espessura_perfil, altura_vao - 25.0))
    obj_gx = doc.addObject("Part::Feature", "Eixo_X_Movel_Gantry")
    obj_gx.Shape = eixo_x_gantry

    # 5. Representação do Cabeçote Z (Semeadura / Repique)
    cabecote = Part.makeBox(60.0, 60.0, 120.0)
    cabecote.translate(FreeCAD.Vector(comprimento / 2.0 - 30.0, largura / 2.0 - 30.0, altura_vao - 120.0))
    obj_cab = doc.addObject("Part::Feature", "Cabecote_Semeadura_Repique_Z")
    obj_cab.Shape = cabecote

    # 6. Representação da Bandeja de Mudas de Referência no Chão (540mm x 280mm x 50mm padrão)
    bandeja = Part.makeBox(540.0, 280.0, 50.0)
    bandeja.translate(FreeCAD.Vector((comprimento - 540.0) / 2.0, (largura - 280.0) / 2.0, 0))
    obj_ban = doc.addObject("Part::Feature", "Referencia_Bandeja_Mudas_128_Celulas")
    obj_ban.Shape = bandeja

    doc.recompute()
    doc.saveAs("CAD/chassi_base.FCStd")
    print("Modelo gerado com sucesso em CAD/chassi_base.FCStd")

if __name__ == "__main__":
    criar_chassi_base()

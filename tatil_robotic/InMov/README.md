# InMoov - Mão Robótica (Arquivos Originais STL & Documentação)

Este diretório contém os arquivos de modelo 3D (**STL**) e esquemáticos da mão robótica do projeto **InMoov** (desenvolvido originalmente por Gaël Langevin).

---

## 📁 Estrutura de Pastas

- **`stl/`**: Arquivos de impressão 3D (malhas `.stl`) de todas as partes da mão direita e punho.
- **`docs/`**: Manuais, diagramas e esquemáticos elétricos (Arduino / Servomotores / Luva de controle).

---

## 🖐️ Mapeamento das Peças STL (`stl/`)

| Arquivo STL | Descrição |
| :--- | :--- |
| `thumb5.stl` | Polegar (*Thumb*) |
| `Index3.stl` | Dedo Indicador |
| `Majeure3.stl` | Dedo Médio (*Middle finger*) |
| `ringfinger3.stl` | Dedo Anelar (*Ring finger*) |
| `Auriculaire3.stl` | Dedo Mínimo / Mindinho (*Pinky*) |
| `coverfinger1.stl` | Cobertura / acabamento dos dedos |
| `robcap3V1.stl` | Tampas das articulações dos dedos |
| `robpart1.stl` | Falange proximal |
| `robpart2V2.stl` | Falange média |
| `robpart3.stl` | Falange distal (ponta do dedo) |
| `robpart4v2.stl` | Estrutura da palma da mão (base) |
| `robpart5V2.stl` | Suporte complementar da palma |
| `topsurface4.stl` | Superfície superior / dorso da mão |
| `WristlargeV3.stl` | Articulação do punho (anel grande) |
| `WristsmallV3.stl` | Articulação do punho (anel pequeno) |
| `cableholder1.stl` | Suporte e guia para os cabos/tendões de tração |
| `Bolt_entretoise4.stl`| Pinos e espaçadores de fixação |
| `ardiuinosupport.stl` | Suporte para montagem de Arduino |

---

## 🛠️ Como usar no FreeCAD para criar sua "Versão 2"

1. **Importar STL**:
   - No FreeCAD: `Arquivo` -> `Importar` -> selecione o arquivo `.stl`.
2. **Converter Malha em Sólido (B-Rep / Part)**:
   - Abra a bancada **Part** (*Part Workbench*).
   - Selecione a malha importada na árvore de projeto.
   - Vá no menu: `Peça` -> `Criar forma a partir de malha...` (tolerância padrão `0.1`).
   - (Opcional para simplificar faces coplanares): com a nova forma selecionada, vá em `Peça` -> `Refinar forma`.
   - Converta em sólido: `Peça` -> `Converter para sólido`.
3. **Modificações**:
   - Com o sólido gerado, você pode usá-lo na bancada **Part Design** ou **Part** para fazer cortes, adicionar furos, novos suportes para sensores táteis ou alterar a geometria para sua versão personalizada.

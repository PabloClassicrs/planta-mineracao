# Formato fixo do export/unreal/layout.json (os dois workers seguem isto)

Unidades Unreal: centímetros, com a conversão de docs/UNREAL.md 5.1:
- X_ue = X_bl × 100
- Y_ue = −Y_bl × 100
- Z_ue = Z_bl × 100
- yaw_ue = −rotZ_bl (graus)

```json
{
  "versao": 1,
  "fonte": "planta.blend/PLANTA_FUNCIONAL.blend",
  "conversao": "X*100, -Y*100, Z*100, yaw=-rotZ",
  "content_root": "/Game/Planta",
  "equipamentos": [
    {
      "id": "Moinho",                    // único no mapa (CIL1..CIL6 são ids distintos)
      "tipo": "moinho",                  // pasta em export/unreal/<tipo>/ e em /Game/Planta/<Tipo>/
      "pasta_outliner": "03_MoagemECiclonagem",
      "fbx": ["moinho/SM_Moinho.fbx", "moinho/SM_Moinho_Base.fbx"],   // relativo a export/unreal/
      "location": [x, y, z],             // cm, origem do equipamento no mundo Unreal
      "rotation": [roll, pitch, yaw],    // graus Unreal
      "partes": [
        {"mesh": "SM_Moinho_Base", "colisao": "complexa"},          // complexa | simples | nenhuma
        {"mesh": "SM_Moinho_EstruturaPintada", "colisao": "complexa"},
        {"mesh": "SM_Moinho_ConjuntoGirante", "colisao": "simples",
         "movel": {"pivo_local": [x, y, z],   // cm, no referencial local do equipamento (já com Y invertido)
                   "eixo_local": [1, 0, 0],   // vetor unitário no referencial local Unreal
                   "rpm": 18.0,
                   "sentido": 1,              // +1 ou −1 (regra da mão esquerda da Unreal, documentar)
                   "origem_na_malha": "auto"}} // auto | pivo | zero: o script detecta se a malha veio com a posição embutida (Bake Meshes) ou com origem no pivô
      ]
    }
  ],
  "engrenagens": [
    {"motora": "Moinho/SM_Moinho_ConjuntoGirante", "movida": "Moinho/SM_Moinho_Pinhao",
     "dentes_motora": 192, "dentes_movida": 24, "relacao": 8.0, "sentido_oposto": true}
  ]
}
```

Regras:
- Cada malha listada em "partes" deve existir no FBX correspondente com exatamente esse nome.
- Peças móveis são malhas próprias.
- Malhas onde se anda (pisos, grades, passarelas, escadas, plataformas, lajes, rampas, bacia) ficam separadas como SM_<Tipo>_Pisos sempre que possível, com "colisao": "complexa". O restante fica "simples" ou "nenhuma" (tubos finos, parafusos).

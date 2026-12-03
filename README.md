# 🚀 Escape Protocol — Nave Libertas

> Jogo de escape room em **realidade virtual**, desenvolvido em **Unity 6** com o **XR Interaction Toolkit**.

Acordas a bordo da nave **Libertas**, à deriva no espaço. Os alarmes tocam, o oxigénio está a fugir e o reator está instável. Explora a nave, resolve o puzzle de cada sala e volta a pôr os sistemas a funcionar antes que seja tarde demais.

![Unity](https://img.shields.io/badge/Unity-6000.3-black?logo=unity)
![C#](https://img.shields.io/badge/C%23-512BD4?logo=dotnet&logoColor=white)
![OpenXR](https://img.shields.io/badge/OpenXR-VR-blue)
![Blender](https://img.shields.io/badge/Blender-F5792A?logo=blender&logoColor=white)

---

## 🎮 Jogabilidade

O jogo está dividido em missões, cada uma ligada a uma sala da nave:

1. **Acordar**: começas no quarto da tripulação, com a nave em estado de emergência.
2. **Encontrar uma ferramenta**: a porta está encravada e precisas de um pé de cabra para a forçar.
3. **Reparar o oxigénio**: descobre o código do painel e roda as válvulas pela ordem certa.
4. **Sinal de emergência**: restabelece as comunicações da nave.
5. **Reparar o reator**: insere o módulo e estabiliza o arrefecimento e a pressão.
6. **Cockpit**: ativa as alavancas finais e estabiliza a nave.

Ao longo do jogo recebes **dicas contextuais** e objetivos no ecrã. As luzes de emergência, as partículas (vapor, faíscas), a vibração da nave e o áudio mudam à medida que restauras cada sistema.

## 🗺️ Mapa da nave

| # | Sala | Descrição |
|---|------|-----------|
| 01 | Lounge | Hub central circular que liga todas as salas |
| 02 | Quarto | Ponto de partida do jogador |
| 03 | Sala de Oxigénio | Painel de código e válvulas |
| 04 | Sala de Peças | Componentes e ferramentas |
| 05 | Sala do Reator | Puzzle do reator |
| 06 | Conduta | Corredor de acesso ao cockpit |
| 07 | Cockpit | Controlos finais da nave |
| 08 | Duto | Passagem lateral de manutenção |

O layout base foi gerado de forma procedimental com o script Python para Blender [`nave_libertas_v3.py`](nave_libertas_v3.py).

## 🛠️ Tecnologias

- **Unity 6** (`6000.3.10f1`) com **URP** (Universal Render Pipeline)
- **XR Interaction Toolkit** 2.3, **OpenXR** e **XR Hands**
- **Input System**
- **TextMesh Pro** para a interface em VR
- **Blender** (Python) para gerar o mapa 3D da nave

## 📁 Estrutura do projeto

```
Assets/
├── Scenes/          # Start (menu inicial), Mapa Completo (jogo), ...
├── Scripts/         # Sistemas principais: missões, oxigénio, motor, cockpit, portas
├── Scripts_V2/      # Puzzles finais, dicas, menu inicial e menu de pausa
├── Models/          # Modelos 3D (.fbx)
├── Materials/       # Materiais
├── Audio/           # Efeitos sonoros e música
└── Video/           # Vídeos e imagens do espaço (janelas da nave)
nave_libertas_v3.py  # Gerador do ambiente da nave para Blender
```

### Scripts principais

| Script | Função |
|--------|--------|
| `MissionManager` | Controla a progressão das missões e as narrações |
| `OxygenSystemController` / `O2SystemController` / `O2CodePanel` | Puzzle do oxigénio (código e válvulas) |
| `EngineSystemController` / `ReactorPuzzleController` | Puzzle do reator e do motor |
| `CockpitFinalController` / `CockpitLever` | Sequência final no cockpit |
| `JammedDoor` | Porta encravada que exige o pé de cabra |
| `HintManager` / `TriggerHint` | Sistema de dicas e objetivos |
| `StartMenuController` / `PauseMenuManager` | Menus inicial e de pausa em VR |

## ▶️ Como executar

**Requisitos:** Unity Hub, Unity `6000.3.10f1` e um headset compatível com OpenXR (por exemplo, Meta Quest via Link ou Air Link).

1. Clona o repositório:
   ```bash
   git lfs install
   git clone https://github.com/Simao-PB/Escape-Protocol.git
   ```
2. No **Unity Hub**, escolhe *Add project from disk* e seleciona a pasta.
3. Abre a cena `Assets/Scenes/Start.unity`.
4. Liga o headset e carrega em **Play**.

## 🕹️ Controlos (VR)

| Ação | Controlo |
|------|----------|
| Interagir / agarrar | Gatilho / Grip |
| Mover | Analógico |
| Menu de pausa | Botão de menu (comando esquerdo) |

## 👤 Autor

**Simão Barroso** · [GitHub](https://github.com/Simao-PB) · [Portfólio](https://simao-pb.github.io)

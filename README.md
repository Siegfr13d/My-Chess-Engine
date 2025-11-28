# My-Chess-Engine 🎯

Uma engine de xadrez desenvolvida em Python que joga “por material” e calcula múltiplos lances à frente usando força-bruta + poda Alpha‑Beta pruning — inspirado (conceitualmente) em motores como Stockfish. O objetivo principal é fornecer uma base simples e didática de motor de xadrez, com possibilidade futura de desenvolver uma IA que jogue contra ela.

## 📂 Estrutura do repositório

- `Chess.py` — Interface / GUI do jogo (usa pygame para renderização, clique e arraste peças etc).  
- `Engine.py` — Lógica da engine: geração de movimentos, avaliação de posições, busca com força bruta e poda alfa-beta.  
- `SmartMoveFinder.py` — (Se presente) módulo auxiliar para heurísticas ou lógica de escolha de jogadas “inteligentes”.  
- `Pieces PNG/` — Imagens das peças (brancas e pretas) usadas na interface gráfica.  
- `Chess SFX/` — Efeitos sonoros (movimento, captura, notificação etc).  
- Outros arquivos auxiliares, exemplos ou de configuração.

## ⚙️ Como rodar / requisitos

### Dependências

- Python 3.12 (recomendado).  
- pygame (instalado via `pip install pygame`).  

### Executando o jogo

```bash
git clone https://github.com/Siegfr13d/My-Chess-Engine.git
cd My-Chess-Engine
python Chess.py   # ou py -3.12 Chess.py

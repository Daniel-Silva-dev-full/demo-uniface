Passe slides virando a cabeça, usando apenas a webcam.
## Como funciona
- Detecção: o RetinaFace localiza o maior rosto na imagem.
- Pose da cabeça: o HeadPose estima o ângulo de giro (yaw).
- Calibração: os primeiros quadros definem a sua posição neutra.
## Requisitos
- Python 3.10 ou superior
- Webcam
- Internet na primeira execução, para baixar os modelos
- Os slides precisam estar em modo apresentação

## Instalação

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
```
**CPU**
```bash
pip install "uniface[cpu]>=3.5,<4" opencv-python pyautogui
```

## Uso
1. Olhe para a tela até aparecer "Pronto!".
2. Abra a apresentação e clique nela, para que receba as teclas.
3. Vire a cabeça para um lado para avançar, ou para o outro para voltar.
Para sair, aperte `q` na janela da câmera.

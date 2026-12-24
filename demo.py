"""Passe slides virando a cabeça (versão fluida). Sair: tecla q ou Ctrl+C.

O vídeo roda no laço principal; a IA roda em outra thread, sempre no quadro
mais recente. Assim os quadros antigos são descartados em vez de formar fila.
"""
import threading
import time

import cv2
import numpy as np
import pyautogui
from uniface.constants import HeadPoseWeights, RetinaFaceWeights
from uniface.detection import RetinaFace
from uniface.draw import draw_head_pose
from uniface.headpose import HeadPose

LIMIAR = 20        # graus de giro para trocar de slide
CENTRO = 8         # precisa voltar para perto do centro antes do próximo comando
CONFIRMAR = 2      # análises seguidas para confirmar o gesto
INVERTER = False   # mude para True se os lados ficarem trocados

pyautogui.PAUSE = 0  # remove a pausa de 0,1 s após cada tecla

# modelos leves e detecção em resolução menor
detector = RetinaFace(model_name=RetinaFaceWeights.MNET_025, input_size=(320, 320))
head_pose = HeadPose(model_name=HeadPoseWeights.MOBILENET_V3_SMALL)

cam = cv2.VideoCapture(0)
if not cam.isOpened():
    raise SystemExit("Não consegui abrir a webcam.")
cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

trava = threading.Lock()
parar = threading.Event()
quadro_novo = None
pose = None  # (bbox, pitch, yaw, roll)
mensagem = "Calibrando: olhe para a tela"


def analisar():
    global quadro_novo, pose, mensagem
    calibracao, neutro = [], None
    armado, contagem, anterior = True, 0, 0

    while not parar.is_set():
        with trava:
            frame, quadro_novo = quadro_novo, None
        if frame is None:
            time.sleep(0.005)
            continue

        faces = detector.detect(frame)
        direcao, atual = 0, None

        if faces:
            face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
            x1, y1, x2, y2 = map(int, face.bbox)
            recorte = frame[max(y1, 0):y2, max(x1, 0):x2]

            if recorte.size > 0:
                r = head_pose.estimate(recorte)
                atual = (face.bbox, r.pitch, r.yaw, r.roll)

                if neutro is None:
                    calibracao.append(r.yaw)
                    if len(calibracao) >= 20:
                        neutro = float(np.median(calibracao))
                        mensagem = "Pronto!"
                else:
                    yaw = (r.yaw - neutro) * (-1 if INVERTER else 1)
                    if abs(yaw) < CENTRO:
                        armado = True
                    elif armado and abs(yaw) > LIMIAR:
                        direcao = 1 if yaw > 0 else -1

        pose = atual
        contagem = contagem + 1 if direcao and direcao == anterior else int(bool(direcao))
        anterior = direcao

        if contagem >= CONFIRMAR:
            pyautogui.press("right" if direcao > 0 else "left")
            mensagem = "Proximo slide >>" if direcao > 0 else "<< Slide anterior"
            armado, contagem = False, 0


trabalhador = threading.Thread(target=analisar, daemon=True)
trabalhador.start()

try:
    while trabalhador.is_alive():
        ok, frame = cam.read()
        if not ok:
            break

        with trava:
            quadro_novo = frame.copy()

        atual = pose
        if atual:
            draw_head_pose(frame, *atual)

        tela = cv2.flip(frame, 1)
        cv2.putText(tela, mensagem, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.imshow("Controle por cabeca", tela)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    parar.set()
    trabalhador.join(timeout=2)
    cam.release()
    cv2.destroyAllWindows()
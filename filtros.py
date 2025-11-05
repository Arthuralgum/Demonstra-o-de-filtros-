#Importando as bibliotecas que utilizaremos para esse projeto:

import cv2
import numpy as np
from tkinter import Tk, Button, Label, filedialog, Frame, Scale, HORIZONTAL
from PIL import Image, ImageTk



# Cria a janela principal da interfaçe gráfica
janela = Tk()
janela.title("Transformações Lineares em Imagens")

frame_imagem = Frame(janela)
frame_imagem.pack(side="left", padx=10, pady=10)

frame_botoes = Frame(janela)
frame_botoes.pack(side="right", padx=10, pady=10, fill="y")

# Cria o rótulo onde a imagem será exibida
label_img = Label(janela)
label_img.pack()

#Essa função serve para simplismente carregar a imagem desejada para o código
def carregar_imagem():
    global img, img_tk
    caminho = filedialog.askopenfilename() #pedindo o caminho do arquivo
    img = cv2.imdecode(np.fromfile(caminho, dtype=np.uint8), cv2.IMREAD_COLOR)
    exibir_imagem(img)

#Função para converter a Matriz RGB da imagem
#E exibir a imagem na interfaçe gráfica
def exibir_imagem(imagem):
    imagem_rgb = cv2.cvtColor(imagem, cv2.COLOR_BGR2RGB)
    imagem_pil = Image.fromarray(imagem_rgb)
    img_tk = ImageTk.PhotoImage(imagem_pil)
    label_img.config(image=img_tk)
    label_img.image = img_tk

#==============================================================================================================================================================#

'''
A seguir estão as funções de transformações
que serão acessiveis em uma interface interativa simples

Um filtro de imagem que tem base uma matriz linear aplica uma matriz sobre os vetores que representam os pixels ( como RGB ou cordenadas) dessa forma, 
preservando a estrutura linear da imagem assim podendo serem feitas transformações como ajuste de brilho, conversão  para escalas de cinza e rotação da imagem.
A transformação linear pega os vetores e aplica uma operações matemáticas que seguem a regra T(a+b) = T (a) + T (b) e T(c.a)= c.T(a). 
'''

#==============================================================================================================================================================#

                #Alteração do brilho da imagem:

# No filtro se brilho a matriz é multiplicada por uma constante cujo valores <1 diminuem o brilho e valores >1 aumento o brilho.

# Exemplos:
#     Se um pixel tem (R, G, B) = (100, 120, 80) e k = 1.2 →
#     Novo pixel = (120, 144, 96).
#     Ou seja, tudo fica mais claro.


#     (R, G, B) = (200, 150, 100), k = 0.5 →
#     Novo pixel = (100, 75, 50).
#     Ou seja, tudo fica mais escuro.


def alterar_brilho(k):
    altura, largura, canais = img.shape

    k = float(k) #altera o brilho entre 0% (k = 0.0) ate 200% (k = 2.0)

    
    # Criando a imagem de saída
    img_modificada = np.zeros_like(img, dtype=np.uint8)
    
    #Loopando por todo elemento RGB de cada pixel da imagem
    for h in range(altura):
        for l in range(largura):
            for c in range(canais):

                #A Matriz RGB de cada Pixel
                #Sendo multiplica o valor pelo fator k:
                #         \/\/\/
                novo_valor = img[h, l, c] * k
                
                # Limita para o intervalo 0-255
                if novo_valor > 255:
                    novo_valor = 255
                img_modificada[h, l, c] = int(novo_valor)
    exibir_imagem(img_modificada)

#======================================================================================================================================================================#

                #Filtro Preto e Branco da imagem:

# O que faz:
# Transforma cada pixel colorido em um tom de cinza.
# Esses pesos representam como o olho humano percebe cada cor:
# 	•	o verde tem mais peso,
# 	•	o vermelho médio,
# 	•	e o azul menos peso.

# O valor calculado y é usado para os três canais:
# R’ = G’ = B’ = y

# Exemplo:
# (R, G, B) = (100, 150, 200) →
# y = 0.299×100 + 0.587×150 + 0.114×200 = 143
# Novo pixel = (143, 143, 143)

def filtro_pb():
    altura, largura, canais = img.shape

    # Criando a imagem de saída

    img_filtrada = np.zeros_like(img, dtype=np.uint8)
    
    #Loopando por todo pixel da imagem apenas
    for h in range(altura):
        for l in range(largura):

            #Elementos da Matriz RGB:
            # |R|
            # |G|
            # |B|

            #Obs. Na biblioteca Cv2 ele utiliza o formato:
            # |B|               |R|
            # |G|  ao invés de  |G|
            # |R|               |B|

            R = img[h, l, 2] # Elemento B da Matriz (M13)
            G = img[h, l, 1] # Elemento B da Matriz (M12)
            B = img[h, l, 0] # Elemento B da Matriz (M10)
            
            #Realizando a conta matemática do filtro
            Pixel = 0.299 * R + 0.5887 * G + 0.114 * B

            #Limitando o Novo valor do pixel entre 0-255
            img_filtrada[h,l] = int(np.clip(Pixel, 0, 255))

    exibir_imagem(img_filtrada)

#=======================================================================================================================================================#

                #Rotação da imagem:

# Cada pixel [x, y] é multiplicado por essa matriz:

#       |cos(theta)  -sen(theta)|
#       |sen(theta)  cos(theta) |

# O que faz:
# Gira a imagem no plano 2D pelo ângulo \theta.
# 	•	Se \theta > 0: gira no sentido anti-horário.
# 	•	Se \theta < 0: gira no sentido horário.

# Exemplo:
# Se você escolher \theta = 90°, a imagem gira 90° para a esquerda.

def rotacionar_imagem(angulo):
    altura, largura, canais = img.shape

    # Criando a imagem de saída
    img_rotacionada = np.zeros_like(img, dtype=np.uint8)

    #Aumentando o campo de saída oara não recortar a imagem sem querer
    nova_altura = int(altura * 1.5)
    nova_largura = int(largura * 1.5)
    img_rotacionada = np.zeros((nova_altura, nova_largura, canais), dtype=np.uint8)

    theta = np.radians(angulo)

    # centro da imagem original
    cx, cy = largura // 2, altura // 2
    # centro da nova imagem
    novo_cx, novo_cy = nova_largura // 2, nova_altura // 2

    #Loopando por todo pixel da imagem apenas
    for h in range(altura):
        for l in range(largura):

            # coordenadas relativas ao centro original
            x = l - cx
            y = h - cy
            
            #Aplicando a Rotação do pixel
            xr = int(x * np.cos(theta) - y * np.sin(theta))
            yr = int(x * np.sin(theta) + y * np.cos(theta))

            # voltar para o sistema da nova imagem
            xr += novo_cx
            yr += novo_cy

            #Aplica a transformação linear no pixel
            img_rotacionada[yr, xr] = img[h, l]

    exibir_imagem(img_rotacionada)


# === BOTÕES ===

Button(frame_botoes, text="Carregar Imagem", command=carregar_imagem, width=20).pack(pady=5)

slider_brilho = Scale(
    frame_botoes, from_=0.1, to=2.0, resolution=0.1,
    orient=HORIZONTAL, label="Brilho", length=200
)
slider_brilho.set(1.0)  # comecar no 1.00
slider_brilho.pack(pady=5)

def alterar_brilho_event(event):
    valor = slider_brilho.get()
    alterar_brilho(valor)

slider_brilho.bind("<ButtonRelease-1>", alterar_brilho_event)
Button(frame_botoes, text="Preto e Branco", command=filtro_pb, width=20).pack(pady=5)
Button(frame_botoes, text="Rotação", command=lambda: rotacionar_imagem(90), width=20).pack(pady=5)

# Inicia a janela
janela.mainloop()
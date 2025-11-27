'''
User input and current game scenario
'''

import pygame as p
import Engine, SmartMoveFinder
from multiprocessing import Process, Queue

BOARD_WIDTH = BOARD_HEIGHT = 520 #Before it was 512
MOVE_LOG_PANEL_WIDTH = 250
MOVE_LOG_PANEL_HEIGHT = BOARD_HEIGHT
DIMENSION = 5
SQ_SIZE = BOARD_HEIGHT//DIMENSION
MAX_FPS = 60
IMAGES = {}
AUDIO = {}
PROMOTION_PIECES = ['Q', 'R', 'B', 'N'] # The promotion choices
PIECE_SIZE = 60  # Size of each piece icon (you may adjust this)
PROMOTION_PANEL_WIDTH = PIECE_SIZE * len(PROMOTION_PIECES)
PROMOTION_PANEL_HEIGHT = PIECE_SIZE 


'''
Inicializa as imagens que serão usadas
'''
def loadImages():
    pieces = ['wp','wR', 'wN', 'wB', 'wK', 'wQ','bp','bR', 'bN', 'bB', 'bK', 'bQ']
    for piece in pieces:
        IMAGES[piece] = p.transform.scale(p.image.load("Pieces PNG/" + piece + ".png"), (SQ_SIZE, SQ_
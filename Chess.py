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
        IMAGES[piece] = p.transform.scale(p.image.load("Pieces PNG/" + piece + ".png"), (SQ_SIZE, SQ_SIZE))

'''
Initializes the sounds that will be used
'''
def loadSounds():
    sounds = ['capture', 'castle', 'check', 'move', 'promote']
    for sound in sounds:
        AUDIO[sound] = "Chess SFX/" + sound + ".mp3"

'''
É onde ocorre tudo
'''
def main():
    p.init()
    p.mixer.init()
    screen = p.display.set_mode((BOARD_WIDTH + MOVE_LOG_PANEL_WIDTH, BOARD_HEIGHT))
    clock = p.time.Clock()
    screen.fill(p.Color('White'))
    moveLogFont = p.font.SysFont("Arial", 14, False, False)
    gs = Engine.GameState()
    validMoves = gs.getValidMoves()
    moveMade = False
    animate = False
    dragging = False
    loadImages()
    loadSounds()
    running = True
    sqSelected = () #No square is selected initially
    playerClicks = []
    gameOver = False
    playerOne = True #If a human is playing white, this is true, if the bot is playing white, than it's false
    playerTwo = False #Same as above, but for black
    AIThinking = False
    moveFinderProcess = None
    moveUndone = False
    dragging = False
    draggedPiece = None
    dragEnd = p.mouse.get_pos()  # Initialize dragEnd
    while running:
        humanTurn = (gs.whiteToMove and playerOne) or (not gs.whiteToMove and playerTwo)
        for e in p.event.get():
            if e.type ==p.QUIT:
                running = False
                #Mouse handler
            elif e.type == p.MOUSEBUTTONDOWN:
                if not gameOver:
                    location = p.mouse.get_pos() #(x,y) pos of mouse
                    col = location[0]//SQ_SIZE
                    row = location[1]//SQ_SIZE

                    if col >= 8: #The user clicked the same square twice or clicked the mouse log
                        sqSelected = () #Deselect
                        playerClicks = [] #Clear player clicks

                    else:
                        if sqSelected == (row, col):
                            sqUnselectedAfterMouseUp = True
                        else:
                            sqUnselectedAfterMouseUp = False
                        sqSelected = (row, col)
                        playerClicks.append(sqSelected) #Append for both 1st and 2nd clicks
                        if gs.board[sqSelected[0]][sqSelected[1]] != "--":
                            dragging = True
                            draggedPiece = sqSelected
                            dragEnd = p.mouse.get_pos()



                    if len(playerClicks) == 2 and humanTurn: #After 2nd click
                        move = Engine.Move(playerClicks[0], playerClicks[1], gs.board)
                        #print(move.getChessNotation())
                        for i in range (len(validMoves)):                        
                            if move == validMoves[i]:
                                if move.pawnPromotion:
                                    promotion_choice = handle_promotion(screen, move.pieceMoved[0])
                                    gs.makeMove(move, promotion_choice)
                                else:
                                    gs.makeMove(validMoves[i])
                                moveMade = True
                                animate = True
                                sqSelected = ()
                                playerClicks = []
                        if not moveMade:
                            playerClicks = [sqSelected]
                            

                execute_once = True

            elif e.type == p.MOUSEBUTTONUP:
                if dragging:
                    dragEnd = p.mouse.get_pos()
                    startRow, startCol = draggedPiece
                    endRow = dragEnd[1] // SQ_SIZE
                    endCol = dragEnd[0] // SQ_SIZE
                    move = Engine.Move((startRow, startCol), (endRow, endCol), gs.board)
                    for i in range(len(validMoves)):
                        if move == validMoves[i]:
                            if move.pawnPromotion:
                                promotion_choice = handle_promotion(screen, move.pieceMoved[0])
                                gs.makeMove(move, promotion_choice)
                            else:
                                gs.makeMove(validMoves[i])
                            moveMade = True
                            animate = False
                            sqSelected = ()
                            playerClicks = []
                    if not moveMade:
                        if sqUnselectedAfterMouseUp:
                            if endRow == draggedPiece[0] and endCol == draggedPiece[1]:
                                sqSelected = ()
                                playerClicks = []
                        else:
                            sqSelected = draggedPiece
                    dragging = False
                    draggedPiece = None



            elif e.type == p.MOUSEMOTION:
                if dragging:
                    if execute_once:
                        colors = [p.Color("white"), p.Color("gray")]
                        color = colors[(row + col) % 2]
                        p.draw.rect(screen, color, p.Rect(row * SQ_SIZE, col * SQ_SIZE, SQ_SIZE, SQ_SIZE))
                        animate = False
                        execute_once = False
                        #print("Executed only once")
                    #print("Is dragging")
                    # Update piece position while dragging
                    dragEnd = p.mouse.get_pos()

            #Key handler
            elif e.type == p.KEYDOWN:
                    
                    if e.key == p.K_z: #Undo move when z is pressed
                        gs.undoMove()
                        moveMade = True
                        animate = False
                        gameOver = False
                        if AIThinking:
                            moveFinderProcess.terminate()
                            AIThinking = False
                        moveUndone = True

                    elif e.key == p.K_r: #Reset board when r is pressed
                        gs = Engine.GameState()
                        validMoves = gs.getValidMoves()
                        sqSelected = ()
                        playerClicks = []
                        moveMade = False
                        animate = False
                        gameOver = False
                        if AIThinking:
                            moveFinderProcess.terminate()
                            AIThinking = False
                        moveUndone = True

                    elif e.key == p.K_f:  # Load custom position when f is pressed
                            fen = input("Enter FEN string: ")
                            gs.loadPositionFromFen(fen)
                            validMoves = gs.getValidMoves()
                            sqSelected = ()
                            playerClicks = []
                            moveMade = False
                            animate = False
                            gameOver = False
                            if AIThinking:
                                moveFinderProcess.terminate()
                                AIThinking = False
                            moveUndone = True

        #AI move finder
        if not gameOver and not humanTurn and not moveUndone:
            if not AIThinking:
                AIThinking = True
                #print("Thinking...")
                returnQueue = Queue() #Used to pass data between threads
                moveFinderProcess = Process(target=SmartMoveFinder.findBestMove, args=(gs, validMoves, returnQueue))
                moveFinderProcess.start() #Call findBestMove(gs, validMoves, returnQueue)

            if not moveFinderProcess.is_alive():
                #print("Done thinking")
                AIMove = returnQueue.get()
                if AIMove is None:
                    print("Doing Random Stuff")
                    AIMove = SmartMoveFinder.findRandomMove(validMoves)
                gs.makeMove(AIMove)
                moveMade = True
                animate = True
                AIThinking = False

        if moveMade:           
            if animate:
                animateMove(gs.moveLog[-1], screen, gs.board, clock, gs)
            validMoves = gs.getValidMoves()
            which_sound_to_play(gs.moveLog[-1], gs.inCheck)
            moveMade = False
            animate = False
            moveUndone = False

        drawGamestate(screen, gs, validMoves, sqSelected, moveLogFont, draggedPiece)

        if dragging and draggedPiece:
            row, col = draggedPiece
            piece = gs.board[row][col]
            if piece != "--":
                #drawPieces(screen, gs.board)
                screen.blit(IMAGES[piece], p.Rect(dragEnd[0] - SQ_SIZE//2, dragEnd[1] - SQ_SIZE//2, SQ_SIZE, SQ_SIZE))

        if gs.CheckMate or gs.StaleMate:
            gameOver = True
            drawEndGameText(screen, "Stalemate" if gs.StaleMate else "Black wins by checkmate" if gs.whiteToMove else "White wins by checkmate")

        if gs.is_threefold_repetition():
            gameOver = True
            drawEndGameText(screen, "Draw by Three Fold Repetition")

        clock.tick(MAX_FPS)
        p.display.flip()

'''
Responsável pelos gráficos
'''
def drawGamestate(screen, gs, validMoves, sqSelected, moveLogFont, draggedPiece):
    drawBoard(screen, gs)
    highlightSquares(screen, gs, validMoves, sqSelected)
    drawPieces(screen, gs.board, draggedPiece, gs)
    drawMoveLog(screen, gs, moveLogFont)

'''
Desenha o tabuleiro
'''
def drawBoard(screen, gs):
    global colors
    colors = [p.Color("white"), p.Color("gray")]
    for r in range(gs.rows):
        for c in range(gs.cols):
            color = colors[(r+c)%2]
            p.draw.rect(screen, color, p.Rect(c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))

'''
Highlight square selected and moves for piece selected
'''
def highlightSquares(screen, gs, validMoves, sqSelected):
    if sqSelected != ():
        r, c = sqSelected
        if gs.board[r][c][0] == ("w" if gs.whiteToMove else "b"): #sqSelected is a piece that can be moved
            #Highlight selected square
            s = p.Surface((SQ_SIZE, SQ_SIZE))
            s.set_alpha(100)
            s.fill(p.Color("blue"))
            screen.blit(s,(c*SQ_SIZE, r*SQ_SIZE))
            #Highlight moves from selected square
            s.fill(p.Color("yellow"))
            for move in validMoves:
                if move.startRow == r and move.startCol == c:
                    screen.blit(s, (move.endCol*SQ_SIZE, move.endRow*SQ_SIZE))

'''
Desenha as peças no tabuleiro de acordo com o estado atual do jogo
'''
def drawPieces(screen, board, draggedPiece, gs):
    for r in range(gs.rows):
        for c in range(gs.cols):
            piece = board[r][c]
            if piece != "--" and (r, c) != draggedPiece: #Not an empty square 
                screen.blit(IMAGES[piece], p.Rect(c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))

'''
Draws the move log
'''
def drawMoveLog(screen, gs, font):
    moveLogRect = p.Rect(BOARD_WIDTH, 0 , MOVE_LOG_PANEL_WIDTH, MOVE_LOG_PANEL_HEIGHT)
    p.draw.rect(screen, p.Color("black"), moveLogRect)
    moveLog = gs.moveLog
    moveTexts = []
    for i in range(0, len(moveLog), 2):
        moveString = str(i//2 + 1) + ". " + str(moveLog[i]) + " "
        if i+1 < len(moveLog):
            moveString += str(moveLog[i+1]) + "  "
        moveTexts.append(moveString)

    movesPerRow = 3
    padding = 5
    lineSpacing = 2
    textY = padding
    for i in range (0, len(moveTexts), movesPerRow):
        text = ""
        for j in range (movesPerRow):
            if i+j < len(moveTexts):
                text += moveTexts[i+j]
        textObject = font.render(text, True, p.Color("white"))
        textLocation = moveLogRect.move(padding, textY)
        screen.blit(textObject, textLocation)
        textY += textObject.get_height() + lineSpacing

def animateMove(move, screen, board, clock, gs):
    global colors
    dR = move.endRow - move.startRow
    dC = move.endCol - move.startCol
    framesPerSquare = 10 #Frames to move 1 square
    frameCount = (abs(dR)+ abs(dC)*framesPerSquare)
    for frame in range(frameCount + 1):
        r,c = (move.startRow + dR*frame/frameCount, move.startCol + dC*frame/frameCount)
        drawBoard(screen, gs)
        drawPieces(screen, board, None, gs)
        #Erase the piece moved from the endsquare
        color = colors[(move.endRow + move.endCol) % 2]
        endSquare = p.Rect(move.endCol*SQ_SIZE, move.endRow*SQ_SIZE, SQ_SIZE, SQ_SIZE)
        p.draw.rect(screen, color, endSquare)
        #Draw captured piece onto rectangle
        if move.pieceCaptured != "--":
            if move.enPassant:
                enPassantRow = move.endRow+1 if move.pieceCaptured[0] == "b" else move.endRow-1 
                endSquare = p.Rect(move.endCol*SQ_SIZE, enPassantRow*SQ_SIZE, SQ_SIZE, SQ_SIZE)
            screen.blit(IMAGES[move.pieceCaptured], endSquare)
        #Draw moving piece
        screen.blit(IMAGES[move.pieceMoved], p.Rect(c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))
        p.display.flip()
        clock.tick(60)

def drawEndGameText(screen, text):
    font = p.font.SysFont("Helvitca", 32, True, False)
    textObject = font.render(text, 0, p.Color("Gray"))
    textLocation = p.Rect(0, 0, BOARD_WIDTH, BOARD_HEIGHT).move(BOARD_WIDTH/2 - textObject.get_width()/2, BOARD_HEIGHT/2 - textObject.get_height()/2)
    screen.blit(textObject, textLocation)
    textObject = font.render(text, 0, p.Color("Black"))
    screen.blit(textObject, textLocation.move(2, 2))

def play_sound(sound_file):
    p.mixer.music.load(sound_file)
    p.mixer.music.play()

def which_sound_to_play(move, inCheck):
    if not inCheck:
        if move.pieceCaptured != "--":
            play_sound(AUDIO["capture"])
        elif move.castle:
            play_sound(AUDIO["castle"])
        else:
            play_sound(AUDIO["move"])
        if move.pawnPromotion:
            play_sound(AUDIO["promote"])
    else:
        play_sound(AUDIO["check"])

def handle_promotion(screen, piece_color):
    # Create a surface for the promotion options
    promotion_panel = p.Surface((PROMOTION_PANEL_WIDTH, PROMOTION_PANEL_HEIGHT))
    promotion_panel.fill(p.Color('gray'))

    # Draw each piece option
    for i, piece in enumerate(PROMOTION_PIECES):
        piece = piece_color + piece
        promotion_panel.blit(IMAGES[piece], (i * PIECE_SIZE, 0))

    # Get the center of the screen to position the panel
    screen_center = (screen.get_width() // 2, screen.get_height() // 2)
    panel_rect = promotion_panel.get_rect(center=screen_center)
    # Adjust the x-coordinate to move the panel to the right
    offset_x = 255  # Change this value to adjust how much to move to the right
    panel_rect.x += offset_x
    screen.blit(promotion_panel, panel_rect.topleft)
    p.display.flip()

    # Wait for user input to select a piece
    while True:
        for event in p.event.get():
            if event.type == p.QUIT:
                p.quit()
            elif event.type == p.MOUSEBUTTONDOWN:
                mouse_pos = p.mouse.get_pos()
                # Check if the click is inside the promotion panel
                if panel_rect.collidepoint(mouse_pos):
                    x, y = mouse_pos[0] - panel_rect.x, mouse_pos[1] - panel_rect.y
                    selected_index = x // PIECE_SIZE
                    if 0 <= selected_index < len(PROMOTION_PIECES):
                        selected_piece = PROMOTION_PIECES[selected_index]
                        return selected_piece

if __name__ == "__main__":
    main()
    
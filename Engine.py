'''
Guarda todas as informações atuais do jogo e determina as jogadas que podem ser feitas, avaliando-as também.
'''
import random as rd

class GameState():
    def __init__(self, rows = 5, cols = 5):
        self.rows = rows
        self.cols = cols
        self.board = self.createAnyBoard(rows, cols)

        #Tabuleiro 8x8 Tradicional, organização também tradicional
        #Cada String representa uma peça, a primeira letra (minúscula) é a cor e a segunda a função

        #self.board = self.createInitialBoard()
        self.piece_ammount = self.count_pieces(self.board)
        
        self.moveFunctions = {"p": self.getPawnMoves, "R": self.getRookMoves, "N": self.getKnightMoves, "Q": self.getQueenMoves, "B": self.getBishopMoves, "K": self.getKingMoves}

        self.whiteToMove = True
        self.moveLog = []
        if rows and cols == 5:
            self.whiteKingLocation = (4, 4)
            self.blackKingLocation = (0, 4)
        if rows and cols ==8:
            self.whiteKingLocation = (7, 4)
            self.blackKingLocation = (0, 4)
        self.CheckMate = False
        self.StaleMate = False
        self.EnPassantExists = False #Flag variable for the existance of en passant for the purpose of three fold repetition
        self.enpassantPossible = () #Coordinates for the square in which en passant is possible
        self.enpassantPossibleLog = [self.enpassantPossible]
        self.currentCastlingRight = CastleRights(True, True, True, True)
        self.pastCastlingRight = self.currentCastlingRight #Keeps track of the castling rights 
        self.castleRightsLog = [CastleRights(self.currentCastlingRight.wks, self.currentCastlingRight.bks, self.currentCastlingRight.wqs, self.currentCastlingRight.bqs)]

        self.inCheck = False
        self.pins = []
        self.checks = []

        self.zobrist = ZobristHash()
        self.position_history = []
        self.position_count = {}
        self.zobrist.compute_hash(self.board, self.whiteToMove)
        self.update_position_history()

    '''def createInitialBoard(self):
        return [
            ['bR', 'bN', 'bB', 'bQ', 'bK', 'bB', 'bN', 'bR'],
            ['bp', 'bp', 'bp', 'bp', 'bp', 'bp', 'bp', 'bp'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],         
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],   
            ['wp', 'wp', 'wp', 'wp', 'wp', 'wp', 'wp', 'wp'],
            ['wR', 'wN', 'wB', 'wQ', 'wK', 'wB', 'wN', 'wR']
            ]'''
    
    def createAnyBoard(self, rows, cols):
        board = [["--" for _ in range(cols)] for _ in range(rows)]
        # Define custom 5x5 setup
        if rows == 5 and cols == 5:
            board[0] = ["bR", "bN", "bB", "bQ", "bK"]
            board[1] = ["bp", "bp", "bp", "bp", "bp"]
            board[3] = ["wp", "wp", "wp", "wp", "wp"]
            board[4] = ["wR", "wN", "wB", "wQ", "wK"]
        else:
            # Standard 8x8 setup
            board[0] = ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"]
            board[1] = ["bp"] * cols
            board[6] = ["wp"] * cols
            board[7] = ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]
        return board


    '''
    Loads a position from a FEN string
    '''
    def loadPositionFromFen(self, fen):
        parts = fen.split(' ')
        rows = parts[0].split('/')
        self.board = []
        for row in rows:
            board_row = []
            for char in row:
                if char.isdigit():
                    board_row.extend(['--'] * int(char))
                else:
                    my_notation_char = self.fen_to_internal(char)
                    board_row.append(my_notation_char)
            self.board.append(board_row)
        self.piece_ammount = self.count_pieces()
        self.whiteToMove = parts[1] == 'w'
        self.currentCastlingRight = CastleRights('K' in parts[2], 'Q' in parts[2], 'k' in parts[2], 'q' in parts[2])
        self.enpassantPossible = () if parts[3] == '-' else (8 - int(parts[3][1]), ord(parts[3][0]) - ord('a'))
        self.moveLog = []
        self.whiteKingLocation = self.find_king('w')
        self.blackKingLocation = self.find_king('b')
        self.zobrist.compute_hash(self.board, 'w' if self.whiteToMove else 'b')
        self.position_count = {}
        self.position_history = []

    '''
    Converts FEN characters to my internal notaion
    '''
    def fen_to_internal(self, fen_char):
        if fen_char.isupper() and fen_char != "P":
            return 'w' + fen_char.upper()
        elif fen_char.islower() and fen_char != "p":
            return 'b' + fen_char.upper()
        elif fen_char == "P":
            return "wp"
        elif fen_char == "p":
            return "bp"
        return '--'

    '''
    Finds the king location in the board (useful for when a FEN is loaded, because the king is not at it's usual spot)
    '''
    def find_king(self, color):
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == color + 'K':
                    return (r, c)
        return None

    def makeMove(self, move, promotion_choice=None):
        self.board[move.startRow][move.startCol] = "--"
        self.board[move.endRow][move.endCol] = move.pieceMoved
        #print(move.endRow)
        #print(move.endCol)
        self.moveLog.append(move) #Logs the move
        self.whiteToMove = not self.whiteToMove #Swaps active player

        #Update king location after make move
        #print(f"Making move: {move.getChessNotation()}")  # Debug print statement
        if move.pieceMoved == "wK":
            self.whiteKingLocation = (move.endRow, move.endCol)
        elif move.pieceMoved == "bK":
            self.blackKingLocation = (move.endRow, move.endCol)     

        if move.pawnPromotion:
            if promotion_choice is None:
                promotion_choice = "Q"
            self.board[move.endRow][move.endCol] = move.pieceMoved[0] + promotion_choice

        if move.enPassant:
            self.board[move.startRow][move.endCol] = "--" #Capturing the pawn

        #Update enpassantPossible variable
        if move.pieceMoved[1] == "p" and abs(move.startRow - move.endRow) == 2:
            self.enpassantPossible = ((move.startRow + move.endRow)//2, move.startCol)
            if move.pieceMoved[0] == "w":
                if 0< move.endCol < self.cols - 1:
                    if self.board[move.endRow][move.endCol+1] == "bp" or self.board[move.endRow][move.endCol-1] == "bp":
                        self.EnPassantExists = True
                if move.endCol == 0:
                    if self.board[move.endRow][move.endCol+1] == "bp":
                        self.EnPassantExists = True
                else:
                    if self.board[move.endRow][move.endCol-1] == "bp":
                        self.EnPassantExists = True
            else:
                if 0< move.endCol < self.cols - 1:
                    if self.board[move.endRow][move.endCol+1] == "wp" or self.board[move.endRow][move.endCol-1] == "wp":
                        self.EnPassantExists = True
                if move.endCol == 0:
                    if self.board[move.endRow][move.endCol+1] == "wp":
                        self.EnPassantExists = True
                else:
                    if self.board[move.endRow][move.endCol-1] == "wp":
                        self.EnPassantExists = True

        else:
            self.enpassantPossible = ()

        self.zobrist.update_hash(move, self.whiteToMove)
        self.update_position_history()
        self.EnPassantExists = False

        #Castle move
        if move.castle:
            #print("Castling move detected")  # Debug print statement
            if move.endCol - move.startCol == 2: #Kingside castle
                self.board[move.endRow][move.endCol- 1] = self.board[move.endRow][move.endCol+ 1] #Moves the rook
                self.board[move.endRow][move.endCol+ 1] = "--" #Erases old rook
            else: #Queenside castle
                self.board[move.endRow][move.endCol+ 1] = self.board[move.endRow][move.endCol- 2] #Moves the rook
                self.board[move.endRow][move.endCol- 2] = "--" #Erases old rook

        self.enpassantPossibleLog.append(self.enpassantPossible)

        #Update castling rights - whenever a rook or king moves
        self.updateCastleRights(move)
        self.castleRightsLog.append(CastleRights(self.currentCastlingRight.wks, self.currentCastlingRight.bks, self.currentCastlingRight.wqs, self.currentCastlingRight.bqs))

    """
    Undoes the last move made
    """
    def undoMove(self):
        if len(self.moveLog) != 0:
            move = self.moveLog.pop()
            self.board[move.startRow][move.startCol] = move.pieceMoved
            #print("a piece was captured")
            self.board[move.endRow][move.endCol] = move.pieceCaptured
            self.whiteToMove = not self.whiteToMove #Swaps active player

            #Update king location after undo move
            if move.pieceMoved == "wK":
                self.whiteKingLocation = (move.startRow, move.startCol)
            elif move.pieceMoved == "bK":
                self.blackKingLocation = (move.startRow, move.startCol)

            #Undo Enpassant
            if move.enPassant:
                self.board[move.endRow][move.endCol] = "--" #Leave landing square blank
                self.board[move.startRow][move.endCol] = move.pieceCaptured

            self.enpassantPossibleLog.pop()
            self.enpassantPossible = self.enpassantPossibleLog[-1]

            #Undo castling rights
            self.castleRightsLog.pop() #Get rid of new castle rights from the move we are undoing
            newRights = self.castleRightsLog[-1]
            self.currentCastlingRight = CastleRights(newRights.wks, newRights.bks, newRights.wqs, newRights.bqs) #Set the current castle rights to the last one in the list
            #Undo castle move
            if move.castle:
                if move.endCol - move.startCol == 2: #Kingside
                    self.board[move.endRow][move.endCol+ 1] = self.board[move.endRow][move.endCol- 1]
                    self.board[move.endRow][move.endCol- 1] = "--"
                else: #Queenside
                    self.board[move.endRow][move.endCol- 2] = self.board[move.endRow][move.endCol+ 1]
                    self.board[move.endRow][move.endCol+ 1] = "--"
            
            self.position_history.pop() #Removes move undone from position history

            # Update position count dictionary
            current_hash = self.zobrist.hash_value
            if current_hash in self.position_count:
                self.position_count[current_hash] -= 1
                if self.position_count[current_hash] == 0:
                    del self.position_count[current_hash]

            self.CheckMate = False
            self.StaleMate = False

    '''
    Appends the current hash value to the position history, and updates the count of this hash in the position count dictionary
    '''
    def update_position_history(self):
            hash_value = self.zobrist.hash_value
            self.position_history.append(hash_value)
            if not self.EnPassantExists:
                if hash_value in self.position_count:
                    self.position_count[hash_value] += 1
                else:
                    self.position_count[hash_value] = 1       

    '''
    Checks if the current position hash has appeared at least three times in the position count dictionary
    '''
    def is_threefold_repetition(self):
        current_hash = self.zobrist.hash_value
        return self.position_count.get(current_hash, 0) >= 3
    
    def updateCastleRights(self, move):
        if move.pieceMoved == "wK":
            self.currentCastlingRight.wks = False
            self.currentCastlingRight.wqs = False
        elif move.pieceMoved == "bK":
            self.currentCastlingRight.bks = False
            self.currentCastlingRight.bqs = False
        elif move.pieceMoved == "wR":
            if move.startRow == 7:
                if move.startCol == 0: #Left rook
                    self.currentCastlingRight.wqs = False
                elif move.startCol == 7: #Right rook
                    self.currentCastlingRight.wks = False
        elif move.pieceMoved == "bR":
            if move.startRow == 0:
                if move.startCol == 0: #Left rook
                    self.currentCastlingRight.bqs = False
                elif move.startCol == 7: #Right rook
                    self.currentCastlingRight.bks = False

        #If a rook is captured
        if move.pieceCaptured == "wR":
            if move.endRow == 7:
                if move.endCol == 0:
                    self.currentCastlingRight.wqs = False        
                elif move.endCol == 7:
                    self.currentCastlingRight.wks = False
        elif move.pieceCaptured == "bR":
            if move.endRow == 0:
                if move.endCol == 0:
                    self.currentCastlingRight.bqs = False        
                elif move.endCol == 7:
                    self.currentCastlingRight.bks = False

    def getValidMoves(self):
        moves = []
        self.inCheck, self.pins, self.checks  = self.checkForPinsAndChecks()
        tempEnpassantPossible = self.enpassantPossible
        tempCastleRights = CastleRights(self.currentCastlingRight.wks, self.currentCastlingRight.bks, self.currentCastlingRight.wqs, self.currentCastlingRight.bqs)        
        if self.whiteToMove:
            if self.rows and self.cols == 8:
                self.getCastleMoves(self.whiteKingLocation[0], self.whiteKingLocation[1], moves, "w")
            kingRow = self.whiteKingLocation[0]
            kingCol = self.whiteKingLocation[1]
            #print(str(self.whiteKingLocation[0]) + str(self.whiteKingLocation[1]))
        else:
            if self.rows and self.cols == 8:
                self.getCastleMoves(self.blackKingLocation[0], self.blackKingLocation[1], moves, "b")
            kingRow = self.blackKingLocation[0]
            kingCol = self.blackKingLocation[1]
            #print(str(self.blackKingLocation[0]) + str(self.blackKingLocation[1]))
        #print(f"Valid moves: {[move.getChessNotation() for move in moves]}")  # Debug print statement
        if self.inCheck:
            #print("Is in check")
            if len(self.checks) == 1: #Only 1 check
                moves = self.getAllPossibleMoves()
                check = self.checks[0] #Check information
                checkRow = check[0]
                checkCol = check[1]
                pieceChecking = self.board[checkRow][checkCol] #Enemy piece causing the check
                validSquares = [] #Squares that piece can move to
                if pieceChecking[1] == "N": #If knight is checking, it must be captured
                    validSquares = [(checkRow, checkCol)]
                else:
                    for i in range(1, self.rows):
                        validSquare = (kingRow + check[2] * i, kingCol + check[3] * i)
                        validSquares.append(validSquare)
                        if validSquare[0] == checkRow and validSquare[1] == checkCol:
                            break
                for i in range(len(moves) -1, -1, -1):
                    if moves[i].pieceMoved[1] != "K": #Move doesn't move king, so it must be block or capture
                        if not (moves[i].endRow, moves[i].endCol) in validSquares: #Move doesn't block check or capture piece
                            moves.remove(moves[i])
            else: #Double check, so king has to move
                self.getKingMoves(kingRow, kingCol, moves)
            if len(moves) == 0:
                self.CheckMate = True
        else: #Not in check, so any legal move is possible
            moves = moves + self.getAllPossibleMoves()
            if len(moves) == 0:
                self.StaleMate = True

        self.enpassantPossible = tempEnpassantPossible
        self.currentCastlingRight = tempCastleRights
        return moves
    
    '''
    Conta a quantidade de peças no tabuleiro
    '''
    def count_pieces(self, board):
        piece_count = 0
        for row in self.board:
            for square in row:
                if square != '--':
                    piece_count += 1
        return piece_count
    
    '''
    Determina se o jogador atual está em cheque
    '''
    def inCheck(self):
        print("This is being called")
        if self.whiteToMove:
            return self.squareUnderAttack(self.whiteKingLocation[0], self.whiteKingLocation[1])
        else:
            return self.squareUnderAttack(self.blackKingLocation[0], self.blackKingLocation[1])
        
    """
    Determines if the player can attack the square r, c
    """
    
    def squareUnderAttack(self, r, c, allyColor):
        self.whiteToMove = not self.whiteToMove #Switches turns
        oppMoves = self.getAllPossibleMoves()
        self.whiteToMove = not self.whiteToMove #Switches back
        for move in oppMoves:
            if move.endRow == r and move.endCol == c:
                return True
        return False
               
    def getAllPossibleMoves(self):
        moves = []
        for r in range(len(self.board)): #Number of rows 
            for c in range(len(self.board[r])): #Number of cols in given row
                piece_color = self.board[r][c][0]
                if (piece_color == "w" and self.whiteToMove) or (piece_color == "b" and not self.whiteToMove):
                    piece = self.board[r][c][1]
                    self.moveFunctions[piece](r, c, moves)

        return moves
    
    def getPawnMoves(self, r, c , moves):
        piecePinned = False
        pinDirection = ()
        for i in range(len(self.pins) -1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piecePinned = True
                pinDirection = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break

        if self.whiteToMove:
            moveAmount = -1
            startRow = self.rows -2
            enemyColor = 'b'
            kingRow, kingCol = self.whiteKingLocation
        else:
            moveAmount = 1
            startRow = 1
            enemyColor = 'w'
            kingRow, kingCol = self.blackKingLocation

        if self.board[r+moveAmount][c] == "--": # Peão pode avançar uma casa sempre que a casa da frente estiver vazia
            if not piecePinned or pinDirection == (moveAmount, 0):
                moves.append(Move((r, c), (r+moveAmount, c), self.board))
                if self.rows and self.cols == 8: #Peão só anda duas casa no tabuleiro 8x8
                    if r == startRow and self.board[r+2*moveAmount][c] == "--": # Peão pode avançar duas casas...
                        moves.append(Move((r, c), (r+2*moveAmount, c), self.board))
        if c-1 >= 0: #Captures to the left
            if not piecePinned or pinDirection == (moveAmount, -1):
                if self.board[r+moveAmount][c-1][0] == enemyColor:
                        moves.append(Move((r, c), (r+moveAmount, c-1), self.board))
                if (r+moveAmount, c-1) == self.enpassantPossible:
                    attackingPiece = blockingPiece = False
                    if kingRow == r:
                        if kingCol < c: #King is left of the pawn
                            #Inside between king and pawn; outside range between pawn border
                            insideRange = range(kingCol+1, c-1)
                            outsideRange = range(c+1, self.cols)
                        else: #King right of the pawn
                            insideRange = range(kingCol-1, c, -1)
                            outsideRange = range(c-2, -1, -1)
                        for i in insideRange:
                            if self.board[r][i] != "--": #Some other piece in between en passant pawns and king blocking the attack
                                blockingPiece = True
                        for i in outsideRange:
                            square = self.board[r][i]
                            if square[0] == enemyColor and (square[1] == "R" or square[1] == "Q"): #Attacking piece
                                attackingPiece = True
                            elif square != "--":
                                blockingPiece = True
                    if not attackingPiece or blockingPiece:
                        moves.append(Move((r, c), (r+moveAmount, c-1), self.board, enPassant = True))
        if c+1 <= self.cols -1: #Captures to the right
            if not piecePinned or pinDirection == (moveAmount, 1):
                if self.board[r+moveAmount][c+1][0] == enemyColor:
                        moves.append(Move((r, c), (r+moveAmount, c+1), self.board))
                if (r+moveAmount, c+1) == self.enpassantPossible:
                    attackingPiece = blockingPiece = False
                    if kingRow == r:
                        if kingCol < c: #King is left of the pawn
                            #Inside between king and pawn; outside range between pawn border
                            insideRange = range(kingCol+1, c)
                            outsideRange = range(c+2, self.cols)
                        else: #King right of the pawn
                            insideRange = range(kingCol-1, c+1, -1)
                            outsideRange = range(c-1, -1, -1)
                        for i in insideRange:
                            if self.board[r][i] != "--": #Some other piece in between en passant pawns and king blocking the attack
                                blockingPiece = True
                        for i in outsideRange:
                            square = self.board[r][i]
                            if square[0] == enemyColor and (square[1] == "R" or square[1] == "Q"): #Attacking piece
                                attackingPiece = True
                            elif square != "--":
                                blockingPiece = True
                    if not attackingPiece or blockingPiece:
                        moves.append(Move((r, c), (r+moveAmount, c+1), self.board, enPassant = True))

    def getRookMoves(self, r, c , moves):
        piecePinned = False
        pinDirection = ()
        for i in range(len(self.pins)-1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piecePinned = True
                pinDirection = (self.pins[i][2], self.pins[i][3])
                if self.board[r][c][1] != "Q":
                    self.pins.remove(self.pins[i])
                break

        directions = ((-1, 0), (0, -1), (1, 0), (0, 1))
        enemyColor = "b" if self.whiteToMove else "w"
        for d in directions:
            for i  in range (1,self.rows):
                endRow = r + d[0] * i
                endCol = c + d[1] * i
                if 0 <= endRow < self.rows and 0 <= endCol < self.cols:
                    if not piecePinned or pinDirection == d or pinDirection == (-d[0], -d[1]):
                        endPiece = self.board[endRow][endCol]
                        if endPiece == "--":
                            moves.append(Move((r, c), (endRow, endCol), self.board))
                        elif endPiece[0] == enemyColor:
                            moves.append(Move((r, c), (endRow, endCol), self.board))
                            break
                        else: 
                            break
                else: 
                    break

    def getBishopMoves(self, r, c , moves):
        piecePinned = False
        pinDirection = ()
        for i in range(len(self.pins)-1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piecePinned = True
                pinDirection = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break
        directions = ((1, 1), (1, -1), (-1, 1), (-1, -1))
        enemyColor = "b" if self.whiteToMove else "w"
        for d in directions:
            for i  in range (1,self.rows):
                endRow = r + d[0] * i
                endCol = c + d[1] * i
                if 0 <= endRow < self.rows and 0 <= endCol < self.cols:
                    if not piecePinned or pinDirection == d or pinDirection == (-d[0], -d[1]):
                        endPiece = self.board[endRow][endCol]
                        if endPiece == "--":
                            moves.append(Move((r, c), (endRow, endCol), self.board))
                        elif endPiece[0] == enemyColor:
                            moves.append(Move((r, c), (endRow, endCol), self.board))
                            break
                        else: 
                            break
                else: 
                    break

    def getKnightMoves(self, r, c , moves):
        piecePinned = False
        for i in range(len(self.pins) -1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piecePinned = True
                self.pins.remove(self.pins[i])
                break
        knightMoves = ((1, 2), (1, -2), (2, 1), (2, -1), (-1, 2), (-1, -2), (-2, 1), (-2, -1))
        allyColor = "w" if self.whiteToMove else "b"
        for m in knightMoves:
            endRow = r + m[0] 
            endCol = c + m[1]
            if 0 <= endRow < self.rows and 0 <= endCol < self.cols:
                if not piecePinned:
                    endPiece = self.board[endRow][endCol]
                    if endPiece[0] != allyColor:
                        moves.append(Move((r, c), (endRow, endCol), self.board))

    def getQueenMoves(self, r, c , moves):
        self.getRookMoves(r, c , moves)
        self.getBishopMoves(r, c , moves)

    def getKingMoves(self, r, c , moves):
        rowMoves = (-1, -1, -1, 0, 0, 1, 1, 1)
        colMoves = (-1, 0, 1, -1, 1, -1, 0, 1)
        allyColor = "w" if self.whiteToMove else "b"
        for i in range(8):
            endRow = r + rowMoves[i]
            endCol = c + colMoves[i]
            if 0 <= endRow < self.rows and 0 <= endCol < self.cols:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != allyColor:
                    if allyColor == "w":
                        self.whiteKingLocation = (endRow, endCol)
                    else:
                        self.blackKingLocation = (endRow, endCol)
                    inCheck, pins, checks = self.checkForPinsAndChecks()
                    if not inCheck:
                        moves.append(Move((r, c), (endRow, endCol), self.board))
                    if allyColor == "w":
                        self.whiteKingLocation = (r, c)
                    else:
                        self.blackKingLocation = (r, c)

        """
        Generate all valid castling moves for the king at (r, c) and add them to the list of moves
        """   
    def getCastleMoves(self, r, c, moves, allyColor):
        if self.squareUnderAttack(r, c, allyColor):
            return #Can't castle while in check
        if(self.whiteToMove and self.currentCastlingRight.wks) or (not self.whiteToMove and self.currentCastlingRight.bks):
            self.getKingsideCastleMoves(r, c, moves, allyColor)
            #print("Tem KSCR")
        if(self.whiteToMove and self.currentCastlingRight.wqs) or (not self.whiteToMove and self.currentCastlingRight.bqs):
            self.getQueensideCastleMoves(r, c, moves, allyColor)
            #print("Tem QSCR")

    def getKingsideCastleMoves(self, r, c, moves, allyColor):
        if self.board[r][c+1] == "--" and self.board[r][c+2] == "--" and not self.squareUnderAttack(r, c+1, allyColor) and not self.squareUnderAttack(r, c+2, allyColor):
            #inCheck1, pins1, checks1 = self.checkForPinsAndChecks(r, c+1)
            #inCheck2, pins2, checks2 = self.checkForPinsAndChecks(r, c+2)
            #if not inCheck1 and not inCheck2:
            moves.append(Move((r, c), (r, c+2), self.board, castle = True))
            #print("KSCastle allowed")

    def getQueensideCastleMoves(self, r, c, moves, allyColor):
        if self.board[r][c-1] == "--" and self.board[r][c-2] == "--" and self.board[r][c-3] == "--" and not self.squareUnderAttack(r, c-1, allyColor) and not self.squareUnderAttack(r, c-2, allyColor):
            #inCheck1, pins1, checks1 = self.checkForPinsAndChecks(r, c+1)
            #inCheck2, pins2, checks2 = self.checkForPinsAndChecks(r, c+2)
            #if not inCheck1 and not inCheck2:
            moves.append(Move((r, c), (r, c-2), self.board, castle = True))

    
    def checkForPinsAndChecks(self):
        pins = []
        checks = []
        inCheck = False
        if self.whiteToMove:
            enemyColor = "b"
            allyColor = "w"
            startRow = self.whiteKingLocation[0]
            startCol = self.whiteKingLocation[1]
        else:
            enemyColor = "w"
            allyColor = "b"
            startRow = self.blackKingLocation[0]
            startCol = self.blackKingLocation[1]
            
        directions = ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))
        for j in range (len(directions)):
            d = directions[j]
            possiblePin = ()
            for i in range(1, 8):
                endRow = startRow + d[0] * i
                endCol = startCol + d[1] * i 
                if 0 <= endRow < self.rows and 0 <= endCol < self.cols:
                    endPiece = self.board[endRow][endCol]
                    if endPiece[0] == allyColor and endPiece[1] != "K":
                        if possiblePin == (): 
                            possiblePin = (endRow, endCol, d[0], d[1])
                        else: #2nd allied piece, so no pin or check possible in this direction
                            break
                    elif endPiece[0] == enemyColor:
                        type = endPiece[1]
                        # 5 possibilities in the following complex conditional
                        # 1) orthogonally away from king and piece is a rook
                        # 2) diagonally away from king and piece is a bishop
                        # 3) one square diagonally away from king and piece is a pawn
                        # 4) any direction and piece is a queen
                        # 5) any dir 1 square away and piece is a king (needed to prevent kings next to each other)
                        if (0 <= j <= 3 and type == "R") or \
                            (4 <= j <= 7 and type == "B") or \
                            (i == 1 and type == "p" and ((enemyColor == "w" and 6 <= j <= 7) or (enemyColor == "b" and 4 <= j <= 5))) or \
                            (type == "Q") or (i == 1 and type == "K"):
                            if possiblePin == (): #no piece blocking, so check
                                inCheck = True
                                #print("In check!")
                                checks.append((endRow, endCol, d[0], d[1]))
                                break
                            else: #piece blocking, so pin
                                pins.append(possiblePin)
                                break 
                        else: #enemy piece not applying check
                            break
                else:
                    break #off board

        #Check for knight checks
        knightMoves = ((1, 2), (1, -2), (2, 1), (2, -1), (-1, 2), (-1, -2), (-2, 1), (-2, -1))
        for m in knightMoves:
            endRow = startRow + m[0] 
            endCol = startCol + m[1]
            if 0 <= endRow < self.rows and 0 <= endCol < self.cols:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] == enemyColor and endPiece[1] == "N": #enemy knight attacking the king
                    inCheck = True
                    checks.append((endRow, endCol, m[0], m[1]))
        return inCheck, pins, checks

class CastleRights():
    def __init__(self, wks, bks, wqs, bqs):
        self.wks = wks
        self.bks = bks
        self.wqs = wqs
        self.bqs = bqs

class ZobristHash:
    def __init__(self):
        self.piece_keys = [[rd.getrandbits(64) for _ in range(12)] for _ in range(64)] #Each piece tipe (6 for black and 6 for white) is represented by a 64 bit random bitstring
        self.turn_key = rd.getrandbits(64) #The turn of each player is also represented by a random 64 bit string
        self.hash_value = 0 #This variable stores the current Zobrist hash of the board position
        self.rows = 5
        self.cols = 5
    '''
    Computes the hash for the initial board position 
    '''
    def compute_hash(self, board, whiteToMove):
        self.hash_value = 0
        for row in range(self.rows):
            for col in range(self.cols):
                piece = board[row][col]
                if piece != "--":
                    piece_index = self.get_piece_index(piece)
                    self.hash_value ^= self.piece_keys[row * 8 + col][piece_index]
        if not whiteToMove:
            self.hash_value ^= self.turn_key

    '''
    Updates the hash after each move is made
    '''
    def update_hash(self, move, whiteToMove):
        start_square = move.startRow * 8 + move.startCol
        end_square = move.endRow * 8 + move.endCol
        moving_piece = move.pieceMoved
        captured_piece = move.pieceCaptured

        # Remove the piece from the start square
        piece_index = self.get_piece_index(moving_piece)
        self.hash_value ^= self.piece_keys[start_square][piece_index]

        # If a piece is captured, remove the captured piece from the end square
        if captured_piece != "--":
            captured_piece_index = self.get_piece_index(captured_piece)
            self.hash_value ^= self.piece_keys[end_square][captured_piece_index]

        # Add the piece to the end square
        self.hash_value ^= self.piece_keys[end_square][piece_index]

        # Handle pawn promotion
        if move.pawnPromotion:
            promoted_piece = moving_piece[0] + "Q"
            promoted_piece_index = self.get_piece_index(promoted_piece)
            self.hash_value ^= self.piece_keys[end_square][promoted_piece_index]
            self.hash_value ^= self.piece_keys[end_square][piece_index]

        # Handle en passant
        if move.enPassant:
            ep_row = move.startRow if not whiteToMove else move.endRow
            ep_square = ep_row * 8 + move.endCol
            ep_piece = 'bp' if not whiteToMove else 'wp'
            ep_piece_index = self.get_piece_index(ep_piece)
            self.hash_value ^= self.piece_keys[ep_square][ep_piece_index]

        # Handle castling
        if move.castle:
            if move.endCol - move.startCol == 2:  # Kingside castle
                rook_start_square = move.endRow * 8 + move.endCol + 1
                rook_end_square = move.endRow * 8 + move.endCol - 1
            else:  # Queenside castle
                rook_start_square = move.endRow * 8 + move.endCol - 2
                rook_end_square = move.endRow * 8 + move.endCol + 1

            rook_piece = 'wR' if moving_piece[0] == 'w' else 'bR'
            rook_piece_index = self.get_piece_index(rook_piece)
            self.hash_value ^= self.piece_keys[rook_start_square][rook_piece_index]
            self.hash_value ^= self.piece_keys[rook_end_square][rook_piece_index]

        # Toggle the turn
        self.hash_value ^= self.turn_key
    
    '''
    Maps each piece string to a number index and returns the number correspondent to said piece
    '''
    def get_piece_index(self, piece):
        piece_map = {
            'wp': 0, 'wN': 1, 'wB': 2, 'wR': 3, 'wQ': 4, 'wK': 5,
            'bp': 6, 'bN': 7, 'bB': 8, 'bR': 9, 'bQ': 10, 'bK': 11
        }
        return piece_map[piece]


class Move():
                                          
    rankstoRows = {"1":7, "2": 6, "3": 5, "4": 4,
                   "5": 3, "6": 2, "7": 1, "8": 0}
    rowstoRanks = {v: k for k, v in rankstoRows.items()}
    filestoCols = {"a":0, "b": 1, "c": 2, "d": 3,
                   "e": 4, "f": 5, "g": 6, "h": 7}
    colstoFiles = {v: k for k, v in filestoCols.items()}

    def __init__(self, startSq, endSq, board, enPassant = False, castle = False, rows=5, cols=5):
        self.rows = rows
        self.startRow = startSq[0]
        self.startCol = startSq[1]
        self.endRow = endSq[0]
        self.endCol = endSq[1]
        self.pieceMoved = board[self.startRow][self.startCol]
        self.pieceCaptured = board[self.endRow][self.endCol]

        self.pawnPromotion = (self.pieceMoved == "wp" and self.endRow == 0) or (self.pieceMoved == "bp" and self.endRow == self.rows - 1)
        self.castle = castle
        self.enPassant = enPassant
        if enPassant:
            self.pieceCaptured = "wp" if self.pieceMoved == "bp" else "bp"
        self.isCapture = self.pieceCaptured != "--"
        self.moveID = self.startRow * 1000 + self.startCol * 100 + self.endRow * 10 + self.endCol


    def __eq__(self, other):
        if isinstance(other, Move):
            return self.moveID == other.moveID
        return False
    
    def getChessNotation(self):
        #You can add to make this like real chess notation
        return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(self.endRow, self.endCol)

    def getRankFile(self, r, c):
        return self.colstoFiles[c] + self.rowstoRanks[r]
    
    #Overriding the string function
    def __str__(self):
        #Castle move
        if self.castle:
            return "O-O" if self.endCol == 6 else "O-O-O"

        endSquare = self.getRankFile(self.endRow, self.endCol)
        #Pawn moves
        if self.pieceMoved[1] == "p":
            if self.isCapture:
                return self.colstoFiles[self.startCol] + "x" + endSquare
            else:
                return endSquare

            #Pawn promotions

        #Two same pieces moving to an equal square
        # Adding + for checks

        #Piece moves
        moveString = self.pieceMoved[1]
        if self.isCapture:
            moveString += "x"
        return moveString + endSquare   

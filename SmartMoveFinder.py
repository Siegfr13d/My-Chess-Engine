import random
import Engine

pieceScore = {"K":0, "Q":9, "R":5, "B":3, "N":3, "p":1}

knightMobilityMap = [[2,3,4,4,4,4,3,2],
                     [3,4,6,6,6,6,4,3],
                     [4,6,8,8,8,8,6,4],
                     [4,6,8,8,8,8,6,4],
                     [4,6,8,8,8,8,6,4],
                     [4,6,8,8,8,8,6,4],
                     [3,4,6,6,6,6,4,3],
                     [2,3,4,4,4,4,3,2]]

totalKnightMobility = 336

bishopMobilityMap = [[7,7, 7, 7, 7, 7,7,7],
                     [7,9, 9, 9, 9, 9,9,7],
                     [7,9,11,11,11,11,9,7],
                     [7,9,11,13,13,11,9,7],
                     [7,9,11,13,13,11,9,7],
                     [7,9,11,11,11,11,9,7],
                     [7,9, 9, 9, 9, 9,9,7],
                     [7,7, 7, 7, 7, 7,7,7]]

totalBishopMobility = 560

rookMobilityMap =   [[14,14,14,14,14,14,14,14],
                     [14,14,14,14,14,14,14,14],
                     [14,14,14,14,14,14,14,14],
                     [14,14,14,14,14,14,14,14],
                     [14,14,14,14,14,14,14,14],
                     [14,14,14,14,14,14,14,14],
                     [14,14,14,14,14,14,14,14],
                     [14,14,14,14,14,14,14,14]]

totalRookMobility = 896

queenMobilityMap = bishopMobilityMap+rookMobilityMap

totalQueenMobility = 1456

whitePawnMobilityMap = [[7,7,7,7,7,7,7,7],
                     [6,6,6,6,6,6,6,6],
                     [5,5,5,5,5,5,5,5],
                     [4,4,4,4,4,4,4,4],
                     [3,3,3,3,3,3,3,3],
                     [2,2,2,2,2,2,2,2],
                     [1,1,1,1,1,1,1,1],
                     [0,0,0,0,0,0,0,0]]

blackPawnMobilityMap = [[0,0,0,0,0,0,0,0],
                     [1,1,1,1,1,1,1,1],
                     [2,2,2,2,2,2,2,2],
                     [3,3,3,3,3,3,3,3],
                     [4,4,4,4,4,4,4,4],
                     [5,5,5,5,5,5,5,5],
                     [6,6,6,6,6,6,6,6],
                     [7,7,7,7,7,7,7,7]]

piecePositionScores = {"N": knightMobilityMap, "B": bishopMobilityMap, "R": rookMobilityMap, "Q": queenMobilityMap, "wp": whitePawnMobilityMap, "bp": blackPawnMobilityMap}

CHECKMATE = 1000
STALEMATE = 0
DEPTH = 4


def conditionalDepth(gs):
    totalPieceNumber = gs.count_pieces(gs.board)
    print(totalPieceNumber)
    if totalPieceNumber > 25:
        return 3
    elif totalPieceNumber > 15:
        return 8
    else:
        return 8

def findRandomMove(validMoves):
    return validMoves[random.randint(0, len(validMoves)-1)]

def findBestMoveMinMaxNoRecursion(gs, validMoves):
    turnMultiplier = 1 if gs.whiteToMove else -1
    bestPlayerMove = None
    opponentMinMaxScore = CHECKMATE
    random.shuffle(validMoves)
    for playerMove in validMoves:
        gs.makeMove(playerMove)
        opponentsMoves = gs.getValidMoves()
        opponentMaxScore = -CHECKMATE
        for opponentsMove in opponentsMoves:
            gs.makeMove(opponentsMove)
            gs.getValidMoves()
            if gs.CheckMate:
                score = CHECKMATE
            elif gs.StaleMate:
                score = STALEMATE
            score = -turnMultiplier * scoreMaterial(gs.board)
            if score > opponentMaxScore:
                opponentMaxScore = score
            gs.undoMove()
        if opponentMaxScore < opponentMinMaxScore:
            opponentMinMaxScore = opponentMaxScore
            bestPlayerMove = playerMove
        gs.undoMove()
    return bestPlayerMove

'''
Helper method to make the first recursive call
'''
def findBestMove(gs, validMoves, returnQueue):
    global nextMove, counter
    nextMove = None
    #random.shuffle(validMoves)
    counter = 0
    search_depth = conditionalDepth(gs)
    total_depth = search_depth
    print("The current depth is " + str(search_depth))
    findMoveNegaMaxAlphaBeta(gs, validMoves, search_depth, total_depth, -CHECKMATE, CHECKMATE, 1 if gs.whiteToMove else -1)
    print("Analizei " + str(counter) + " posições")
    returnQueue.put(nextMove) 

def findAllPossibleMoves(gs, validMoves, returnQueue):
    global nextMove, nodes, perft
    nextMove = None
    nodes = 0
    perft = 0
    findMoveNegaMax(gs, validMoves, DEPTH, 1 if gs.whiteToMove else -1)
    print("Perft number equals " + str(perft) + " for depth: " + str(DEPTH))
    print("Total nodes visited equals " + str(nodes) + " for depth: " + str(DEPTH))
    returnQueue.put(nextMove) 

def findMoveMinMax(gs, validMoves, depth, whiteToMove):
    global nextMove
    if depth == 0:
        return scoreMaterial(gs.board)

    if whiteToMove:
        maxScore = -CHECKMATE
        for move in validMoves:
            gs.makeMove(move)
            nextMoves = gs.getValidMoves()
            score = findMoveMinMax(gs, nextMoves, depth-1, False)
            if score > maxScore:
                maxScore = score
                if depth == DEPTH:
                    nextMove = move
            gs.undoMove()
        return(maxScore)
    else:
        minScore = CHECKMATE
        for move in validMoves:
            gs.makeMove(move)
            nextMoves = gs.getValidMoves()
            score = findMoveMinMax(gs, nextMoves, depth-1, True)
            if score < minScore:
                minScore = score
                if depth == DEPTH:
                    nextMove = move
            gs.undoMove()
        return(minScore)
    
def findMoveNegaMax(gs, validMoves, depth, turnMultiplier):
    global nextMove, nodes, perft
    nodes += 1
    if depth == 0:
        return turnMultiplier*scoreBoard(gs)
    
    maxScore = -CHECKMATE
    for move in validMoves:
        if depth == 1:
            perft += 1
        gs.makeMove(move)
        nextMoves = gs.getValidMoves()
        score = -findMoveNegaMax(gs, nextMoves, depth-1, -turnMultiplier)
        if score > maxScore:
            maxScore = score
            if depth == DEPTH:
                print(DEPTH)
                nextMove = move
        gs.undoMove()
    return(maxScore)    
    
def findMoveNegaMaxAlphaBeta(gs, validMoves, current_depth, total_depth, alpha, beta, turnMultiplier):
    global nextMove, counter
    counter += 1
    #DEPTH = depth
    if current_depth == 0:
        return turnMultiplier*scoreBoard(gs)
    
    #Move ordering - implement later
    maxScore = -CHECKMATE
    for move in validMoves:
        gs.makeMove(move)
        nextMoves = gs.getValidMoves()
        score = -findMoveNegaMaxAlphaBeta(gs, nextMoves, current_depth-1, total_depth, -beta, -alpha, -turnMultiplier)
        if score > maxScore:
            maxScore = score
            if current_depth == total_depth:
                print(move, score)
                nextMove = move
        gs.undoMove()
        if maxScore > alpha: #Pruning
            alpha = maxScore
        if alpha >= beta:
            break
    return(maxScore)    

def scoreBoard(gs):
    if gs.CheckMate:
        if gs.whiteToMove:
            return -CHECKMATE
        else:
            return CHECKMATE
    elif gs.StaleMate:
        return STALEMATE
    
    score = 0
    for row in range(len(gs.board)):
        for col in range(len(gs.board[row])):
            square = gs.board[row][col]
            if square != "--":
                #Score it positionally
                piecePositionScore = 0
                if square[1] != "K":
                    if square[1] == "p": #For pawns
                        piecePositionScore = piecePositionScores[square][row][col]
                    else: #For other pieces
                        piecePositionScore = piecePositionScores[square[1]][row][col]

                if square[0] == "w":
                    score += pieceScore[square[1]] #+ piecePositionScore * 0.1
                elif square[0] == "b":
                    score -= pieceScore[square[1]] #+ piecePositionScore * 0.1

    return score


"""
Score the board based on material
"""
def scoreMaterial(board):
    score = 0
    for row in board:
        for square in row:
            if square[0] == "w":
                score += pieceScore[square[1]]
            elif square[0] == "b":
                score -= pieceScore[square[1]]
    return(score)
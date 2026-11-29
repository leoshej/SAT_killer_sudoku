class Dimac_encoder:
    #zakodovani sudoku probehne tak, ze kazda bunka bude reprezentovana jako 3 indexy (x, y, z) s hodnotou True nebo False.
    def __init__(self):
        pass
        
    def encode(self, data):
        encoded_data = self._dimac_encode(data)
        return encoded_data 
    
class input_problem:
    #vstup jako matice nxn.
    def load_data():
        sudoku = [[5, 3, 0, 0, 7, 0, 0, 0, 0],
                  [6, 0, 0, 1, 9, 5, 0, 0, 0],
                  [0, 9, 8, 0, 0, 0, 0, 6, 0],
                  [8, 0, 0, 0, 6, 0, 0, 0, 3],
                  [4, 0, 0, 8, 0, 3, 0, 0, 1],
                  [7, 0, 0, 0, 2, 0, 0, 0, 6],
                  [0, 6, 0, 0, 0, 0, 2, 8, 0],
                  [0, 0, 0, 4, 1, 9, 0, 0, 5],
                  [0, 0, 0, 0, 8, 0, 0, 7, 9]]
        return sudoku
    
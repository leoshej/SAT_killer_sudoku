class Dimac_encoder:
    #zakodovani sudoku probehne tak, ze kazda bunka bude reprezentovana jako 3 indexy (x, y, z) s hodnotou True nebo False.
    def __init__(self):
        self.id_map = {}
    #prirazeni cisla pro kazdou moznou kombinaci.
    def get_id(self, n):
        number = 1
        for y in range(n):
            for z in range(n):
                for x in range(n):
                    self.id_map[(x, y, z)] = number
                    number += 1

    def one_control(self, values, clauses):
        for i in range(len(values)):
            for j in range(i + 1, len(values)):
                clauses.append([-values[i], -values[j]])

    def encode(self, data):
        n = len(data)
        self.get_id(n)
        clauses = []
        #kazde pole ma prave jedno cislo.
        for y in range(n):
            for z in range(n):
                cell = []
                for x in range(n):
                    cell.append(self.id_map[(x, y, z)])
                clauses.append(cell)
                self.one_control(cell, clauses)

        #kazdy radek obsahuje prave jedno cislo.
        for y in range(n):
            for x in range(n):
                row = []
                for z in range(n):
                    row.append(self.id_map[(x, y, z)])
                self.one_control(row, clauses)

        #kazdy sloupec obsahuje prave jedno cislo.
        for z in range(n):
            for x in range(n):
                column = []
                for y in range(n):
                    column.append(self.id_map[(x, y, z)])
                self.one_control(column, clauses)

        return encode_data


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

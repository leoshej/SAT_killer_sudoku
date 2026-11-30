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

    #zakodovani souctovych bloku.
    def killer_sudoku(self, cages):

        pass
        

    def encode(self, data):
        n = len(data)
        self.get_id(n)
        clauses = []
        blok = 3

        #vyplneni cisel ze zadani.
        for y in range(n):
            for z in range(n):
                value = data[y][z]
                if value != 0:
                    x = value - 1
                    clauses.append([self.id_map[(x,y,z)]])


        #kazde pole ma prave jedno cislo x.
        for y in range(n):
            for z in range(n):
                cell = []
                for x in range(n):
                    cell.append(self.id_map[(x, y, z)])
                clauses.append(cell)
                self.one_control(cell, clauses)

        #kazdy radek obsahuje prave jedno cislo x.
        for y in range(n):
            for x in range(n):
                row = []
                for z in range(n):
                    row.append(self.id_map[(x, y, z)])
                clauses.append(row)
                self.one_control(row, clauses)

        #kazdy sloupec obsahuje prave jedno cislo x.
        for z in range(n):
            for x in range(n):
                column = []
                for y in range(n):
                    column.append(self.id_map[(x, y, z)])
                clauses.append(column)
                self.one_control(column, clauses)

        #kazdy blok obsahuje prave jedno cislo x.
        for by in range(blok):
            for bz in range(blok):
                for x in range(n):
                    box_cells = []
                    for dy in range(blok):
                        for dz in range(blok):
                            y = by * blok + dy
                            z = bz * blok + dz
                            box_cells.append(self.id_map[(x, y, z)])
                    clauses.append(box_cells)
                    self.one_control(box_cells, clauses)


        #usporadani a vypsani vystupu pro kontrolu.
        len_literals = len(self.id_map)
        rows = ["p cnf " + str(len_literals) + " " + str(len(clauses))]
        for clause in clauses:
            row_text = ""
            for literal in clause:
                row_text = row_text + str(literal) + " "
            row_text = row_text + "0"
            rows.append(row_text)

        encode_data = "\n".join(rows) + "\n"
        
        print(encode_data)
        return encode_data


class input_problem:
    @staticmethod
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
    
    def load_killer():
        #test
        cages = [
            [(0, 0), (0, 1), (1, 0)],
            [(0, 2), (1, 1)],
            [(0, 3), (0, 4), (1, 3)],
            [(0, 5), (1, 4)],
            [(0, 6), (0, 7), (1, 6)],
            [(0, 8), (1, 7)],
            [(1, 2), (2, 2)],
            [(1, 5), (2, 4)],
            [(1, 8), (2, 7)],
            [(2, 0), (3, 0)],
            [(2, 1), (3, 1)],
            [(2, 3), (3, 2)],
            [(2, 5), (3, 4)],
            [(2, 6), (3, 5)],
            [(2, 8), (3, 7)],
        ]
        return cages


if __name__ == "__main__":
    data = input_problem.load_data()
    encoder = Dimac_encoder()
    encoder.encode(data)
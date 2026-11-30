from itertools import permutations
from math import isqrt
from pathlib import Path
import argparse
import json
import subprocess
import tempfile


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

    def encode(self, data, cages=None):
        if cages is None:
            cages = []

        n = len(data)
        block_size = isqrt(n)
        self.get_id(n)
        clauses = []
        next_var = len(self.id_map) + 1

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
        for by in range(block_size):
            for bz in range(block_size):
                for x in range(n):
                    box_cells = []
                    for dy in range(block_size):
                        for dz in range(block_size):
                            y = by * block_size + dy
                            z = bz * block_size + dz
                            box_cells.append(self.id_map[(x, y, z)])
                    clauses.append(box_cells)
                    self.one_control(box_cells, clauses)
        #pridani killer logiky.
        for cage in cages:
            target_sum = cage["sum"]
            cells = cage["cells"]

            for digit in range(n):
                cage_vars = []
                for y, z in cells:
                    cage_vars.append(self.id_map[(digit, y, z)])
                self.one_control(cage_vars, clauses)

            valid_combs = []
            for perm in permutations(range(1, n + 1), len(cells)):
                if sum(perm) == target_sum:
                    valid_combs.append(perm)

            if len(valid_combs) == 0:
                clauses.append([])
                continue

            combo_vars = []
            for comb in valid_combs:
                aux = next_var
                next_var += 1
                combo_vars.append(aux)
                for idx in range(len(cells)):
                    digit = comb[idx] - 1
                    y, z = cells[idx]
                    clauses.append([-aux, self.id_map[(digit, y, z)]])

            clauses.append(combo_vars)
            self.one_control(combo_vars, clauses)


        #usporadani a vypsani vystupu pro kontrolu.
        len_literals = next_var - 1
        rows = ["p cnf " + str(len_literals) + " " + str(len(clauses))]
        for clause in clauses:
            row_text = ""
            for literal in clause:
                row_text = row_text + str(literal) + " "
            row_text = row_text + "0"
            rows.append(row_text)

        encode_data = "\n".join(rows) + "\n"

        #odeslani CNF souboru do solveru.
        solver = Path(__file__).resolve().parent / "glucose-simp"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".cnf", delete=False) as cnf_file:
            cnf_file.write(encode_data)
            cnf_path = cnf_file.name

        try:
            result = subprocess.run(
                [str(solver), "-model", cnf_path],
                capture_output=True,
                text=True,
                check=False,
            )
            if "s SATISFIABLE" in result.stdout:
                positive_variables = set()
                for line in result.stdout.splitlines():
                    if line.startswith("v "):
                        positive_variables.update(
                            int(token)
                            for token in line.split()[1:]
                            if token.lstrip("-").isdigit() and int(token) > 0
                        )

                reverse_id_map = {variable: (x, y, z)
                                  for (x, y, z), variable in self.id_map.items()}
                solved_grid = [[0 for _ in range(n)] for _ in range(n)]

                for variable in positive_variables:
                    if variable in reverse_id_map:
                        x, y, z = reverse_id_map[variable]
                        solved_grid[y][z] = x + 1

                print("SATISFIABLE")
                print("vysledne sudoku:")
                for row in solved_grid:
                    print(" ".join(str(value) for value in row))
            elif "s UNSATISFIABLE" in result.stdout:
                print("UNSATISFIABLE")
        finally:
            Path(cnf_path).unlink(missing_ok=True)

        return encode_data


class input_problem:
    @staticmethod
    def _load_json(puzzle_path):
        puzzle_path = Path(puzzle_path)
        with puzzle_path.open("r", encoding="utf-8") as puzzle_file:
            return json.load(puzzle_file)

    @staticmethod
    def load_data(puzzle):
        sudoku = puzzle["grid"]
        size = puzzle["size"]

        return sudoku

    @staticmethod
    def load_killer(puzzle):
        cages = puzzle["cages"]

        for cage in cages:
            cage["cells"] = [tuple(cell) for cell in cage["cells"]]

        return cages


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Řešení Sudoku a Killer Sudoku pomocí SAT solveru Glucose.")
    parser.add_argument("input", nargs="?", type=Path,
                        default=Path(__file__).resolve().with_name("killer_sudoku_real_36.json"),
                        help="cesta k JSON souboru se zadáním (výchozí: killer_sudoku_real_36.json)")
    args = parser.parse_args()
    puzzle = input_problem._load_json(args.input)
    data = input_problem.load_data(puzzle)
    encoder = Dimac_encoder()
    encoder.encode(data, input_problem.load_killer(puzzle))

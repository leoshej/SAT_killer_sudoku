# Killer Sudoku Solver

Python projekt, který převádí obecné Sudoku a Killer Sudoku o velikosti `n × n` na DIMACS CNF a řeší ho pomocí zkompilovaného SAT solveru Glucose.

## Funkce

- podporuje velikosti `n × n`, pro které existuje celá odmocnina bloku:
  - `1 × 1`, `4 × 4`, `9 × 9`, `16 × 16`, `25 × 25`, `36 × 36`
- načítá zadání ze souboru JSON
- podporuje předvyplněné buňky (`0` znamená prázdnou buňku)
- podporuje Killer Sudoku klece se součtem
- generuje dočasný DIMACS CNF soubor
- spouští Glucose a dekóduje nalezené přiřazení proměnných zpět na mřížku
- vypíše `SATISFIABLE` nebo `UNSATISFIABLE`

## Součásti projektu

```text
main.py                         Python encoder a běh solveru
glucose-simp                    zkompilovaný Glucose executable
killer_sudoku_real_1.json       testovací 1 × 1 zadání
killer_sudoku_real_4.json       4 × 4 zadání
killer_sudoku_real_9.json       reálné 9 × 9 zadání
killer_sudoku_real_16.json      16 × 16 zadání
killer_sudoku_real_25.json      25 × 25 zadání
killer_sudoku_real_36.json      36 × 36 zadání
killer_sudoku_real_unsolvable.json  neřešitelné 9 × 9 zadání
```

Původní řešení z adresáře `glucose/build/glucose-simp` bylo zkopírováno přímo vedle `main.py`.

## Použité technologie

### Generování sudoku

- 9 × 9 zadání bylo převzato ze veřejného API Sudoku API: <https://sudoku-api.vercel.app/api/dosuku>.
- Ostatní testovací velikosti byly vytvořeny deterministicky cyklickým vzorcem:

```text
value = (row * sqrt(n) + row // sqrt(n) + column) mod n + 1
```

- Z platného řešení byla vybrána pouze část buněk jako zadání; ostatní buňky mají hodnotu `0`.
- Killer klece byly vytvořeny po řádcích jako sousední buňky a jejich součty byly spočteny z platného řešení.
- Neřešitelný 9 × 9 příklad vznikl změnou součtu klece na `30`, přestože součet tří různých povolených číslic nemůže být větší než `24`.
- Soubory se ukládají a načítají pomocí standardní Python knihovny `json`.

### SAT solver

Použitý SAT solver je **Glucose 4.2.1**, založený na MiniSAT. Projekt používá zkompilovaný executable `glucose-simp` ve stejné složce jako `main.py`.

Zdrojové soubory jsou ve složce `glucose/`. Překlad probíhal pomocí CMake:

```bash
cmake -S . -B build
cmake --build build -j$(nproc)
cp build/glucose-simp ../glucose-simp
```

Glucose se spouští přes `subprocess.run` s parametrem `-model`:

```bash
./glucose-simp -model soubor.cnf
```

Solver vrací `SATISFIABLE` nebo `UNSATISFIABLE`. U řešitelného zadání program přečte kladné literály ze řádků `v`, převádí jejich indexy zpět přes `id_map` na `(x, y, z)` a vytvoří výslednou mřížku.

## Spuštění

```bash
cd /home/leoshej/Documents/Sat_projext
python3 main.py
```

Program načte zadání z JSON souboru nastaveného v metodě `input_problem._load_json()`.
Aktuálně je nastaven soubor:

```python
killer_sudoku_real_36.json
```

Chcete-li vyzkoušet jiné zadání, změňte název souboru například takto:

```python
puzzle_path = Path(__file__).resolve().with_name("killer_sudoku_real_9.json")
```

nebo použijte neřešitelný příklad:

```python
puzzle_path = Path(__file__).resolve().with_name("killer_sudoku_real_unsolvable.json")
```

## Formát JSON

Každý puzzle má velikost, částečně vyplněnou mřížku a seznam klecí:

```json
{
  "size": 9,
  "grid": [
    [0, 0, 5, 2, 0, 0, 0, 8, 9]
  ],
  "cages": [
    {
      "sum": 7,
      "cells": [[0, 0], [0, 1], [1, 0]]
    }
  ]
}
```

Význam polí:

- `size` — počet řádků i sloupců
- `grid[y][z]` — zadání; `0` je prázdná buňka
- `sum` — požadovaný součet číslic klece
- `cells` — seznam souřadnic `[y, z]` patřící kleci

## Zakódování do DIMACS CNF

Proměnná reprezentující číslici `x` v buňce `(y, z)` má index:

```text
v = ((y * n + z) * n) + (x + 1)
```

Kde:

- `y` je řádek
- `z` je sloupec
- `x` je nula indexované číslo (`0` pro číslici `1`)

### Základní Sudoku podmínky

1. Každá buňka musí obsahovat alespoň jednu číslici.

```text
(x=1 in y,z) OR (x=2 in y,z) OR ...
```

2. Buňka nesmí současně obsahovat dvě různé číslice.

```text
NOT(x=i in y,z) OR NOT(x=j in y,z)
```

3. Každý řádek musí obsahovat každou číslici právě jednou.

4. Každý sloupec musí obsahovat každou číslici právě jednou.

5. Každý blok `b × b` musí obsahovat každou číslici právě jednou, kde:

```text
b = sqrt(n)
```

Předvyplněné buňky se přidají jako unit clauses:

```text
v 0
```

kde `v` je proměnná odpovídající zadané číslici.

### Killer Sudoku podmínky

Pro každou klec se vytvoří všechny permutace číslic od `1` do `n`, které mají správný počet buněk a součet.

Například klec tří buněk se součtem `15` může mít kombinační alternativy jako:

```text
(1, 5, 9)
(2, 5, 8)
(3, 4, 8)
...
```

Každá kombinace dostane pomocnou proměnnou `aux`. Vztah mezi kombinací a buňkami se zapíše jako:

```text
NOT(aux) OR value_at_cell
```

Je přidána přesně jedna kombinace klece:

```text
aux_1 OR aux_2 OR ... OR aux_k
```

Dvojice pomocných proměnných se vzájemně vylučují. Současně se ověřuje, že buňky klece nemají duplicitní číslice.

## DIMACS hlavička

Výstup začíná hlavičkou:

```text
p cnf pocet_promennych pocet_klauzuli
```

Každá klauzule končí nulou:

```text
5 12 -21 0
```

Řešení se zapisuje do dočasného souboru a předává se přímo Glucose:

```text
./glucose-simp -model temp.cnf
```

Dočasný soubor se po skončení odstraní.

## Výsledky testů

Testy prázdných standardních sudoku s limitem 60 sekund na jeden rozměr:

| Velikost | Výsledek | Doba |
|---|---|---:|
| `1 × 1` | SATISFIABLE | 0 s |
| `4 × 4` | SATISFIABLE | 0 s |
| `9 × 9` | SATISFIABLE | 0 s |
| `16 × 16` | SATISFIABLE | 0 s |
| `25 × 25` | SATISFIABLE | 3 s |
| `36 × 36` | SATISFIABLE | 39 s |
| `49 × 49` | timeout | přes 60 s |

Otestované reálné/nadefinované Killer Sudoku soubory:

| Soubor | Výsledek |
|---|---|
| `killer_sudoku_real_1.json` | SATISFIABLE |
| `killer_sudoku_real_4.json` | SATISFIABLE |
| `killer_sudoku_real_9.json` | SATISFIABLE |
| `killer_sudoku_real_16.json` | SATISFIABLE |
| `killer_sudoku_real_25.json` | SATISFIABLE |
| `killer_sudoku_real_36.json` | SATISFIABLE |
| `killer_sudoku_real_unsolvable.json` | UNSATISFIABLE |

Příklad neřešitelných dat: klec `[ (0,0), (0,1), (1,0) ]` má součet `30`, zatímco tři různé číslice 1–9 mohou mít maximálně součet `24`. Tím je zadání neřešitelné.

## Výstup

Řešitelný puzzle vypíše například:

```text
SATISFIABLE
vysledne sudoku:
1 2 3 4
3 4 1 2
2 1 4 3
4 3 2 1
```

Neřešitelný puzzle vypíše:

```text
UNSATISFIABLE
```

## Omezení

- velikost `n` musí být druhou mocninou bloku, aby bylo možné vytvořit bloky `sqrt(n) × sqrt(n)`
- hodnoty v `grid` musí být mezi `0` a `n`
- souřadnice klecí musí být platné souřadnice `[řádek, sloupec]`
- každá klec musí obsahovat unikátní buňky

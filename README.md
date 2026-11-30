# Killer Sudoku Solver

Python projekt, který převádí obecné Sudoku a Killer Sudoku o velikosti `n × n` na DIMACS CNF a řeší ho pomocí zkompilovaného SAT solveru Glucose.

## Funkce

- podporuje velikosti `n × n`, pro které existuje celá odmocnina bloku:
  - `1 × 1`, `4 × 4`, `9 × 9`, `16 × 16`, `25 × 25`, `36 × 36`, `49 × 49`
- načítá zadání ze souboru JSON
- podporuje předvyplněné buňky (`0` znamená prázdnou buňku)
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
killer_sudoku_real_49.json      49 × 49 zadání
killer_sudoku_real_unsolvable.json  neřešitelné 9 × 9 zadání
```

Součástí projektu je sestavený soubor `glucose-simp` pro Linux s architekturou x86-64.

## Použité technologie

### Generování sudoku

- 9 × 9 zadání bylo převzato z veřejného API Sudoku API: <https://sudoku-api.vercel.app/api/dosuku>.
- Ostatní velikosti byly vytvořeny podle 9 x 9 zadání.

- Z platného řešení byla vybrána pouze část buněk jako zadání; ostatní buňky mají hodnotu `0`.
- Killer klece byly vytvořeny po řádcích jako sousední buňky a jejich součty byly spočteny z platného řešení.
- Neřešitelný 9 × 9 příklad vznikl změnou součtu klece na `30`, přestože součet tří různých povolených číslic nemůže být větší než `24`.
- Soubory se ukládají a načítají pomocí standardní Python knihovny `json`.

### SAT solver

Použitý SAT solver je **Glucose 4.2.1**, založený na MiniSAT. Projekt používá sestavený spustitelný soubor `glucose-simp` pro Linux x86-64, který je ve stejné složce jako `main.py`.

Glucose se spouští přes `subprocess.run` s parametrem `-model`:

```bash
./glucose-simp -model soubor.cnf
```

Solver vrací `SATISFIABLE` nebo `UNSATISFIABLE`. U řešitelného zadání program přečte kladné literály ze řádků `v`, převádí jejich indexy zpět přes `id_map` na `(x, y, z)` a vytvoří výslednou mřížku.

## Spuštění

```bash
python3 main.py killer_sudoku_real_4.json
```

Argumentem je cesta k JSON souboru se zadáním. Lze použít i absolutní cestu. Bez argumentu program načte soubor `killer_sudoku_real_36.json` ze složky projektu:

```bash
python3 main.py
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
- `grid[y][z]` — zadání
- `sum` — požadovaný součet číslic klece
- `cells` — seznam souřadnic `[y, z]`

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

Předvyplněné buňky se přidají jako jednotkove clauzule;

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

Testy přiložených zadání Killer Sudoku s limitem 60 sekund na soubor, u 49 × 49 s limitem 120 sekund. Uvedené časy jsou z jednoho měření celého běhu příkazu `python3 main.py SOUBOR`, včetně vytvoření CNF a spuštění solveru. Doba běhu závisí na počítači.

| Soubor | Výsledek | Doba |
|---|---|---:|
| `killer_sudoku_real_1.json` | SATISFIABLE | 0,063 s |
| `killer_sudoku_real_4.json` | SATISFIABLE | 0,046 s |
| `killer_sudoku_real_9.json` | SATISFIABLE | 0,065 s |
| `killer_sudoku_real_16.json` | SATISFIABLE | 0,266 s |
| `killer_sudoku_real_25.json` | SATISFIABLE | 1,452 s |
| `killer_sudoku_real_36.json` | SATISFIABLE | 8,101 s |
| `killer_sudoku_real_49.json` | SATISFIABLE | 27,187 s |
| `killer_sudoku_real_unsolvable.json` | UNSATISFIABLE | 0,070 s |

Příklad neřešitelných dat: klec `[ (0,0), (0,1), (1,0) ]` má součet `30`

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

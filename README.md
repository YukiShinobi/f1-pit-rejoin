# Pit rejoin predictor

Which cars will bracket your car after a pit stop?

Use gaps in seconds from a common reference at one instant, with one target marked 1. Add each car’s expected net pit loss, then sort the adjusted gaps. Equal gaps share position. The model freezes relative pace and ignores cars on other laps.

## Try it

Use Python 3.10 or later. All calculations run locally with the standard library.

```sh
python pit_rejoin.py
python pit_rejoin.py example.csv
python -m unittest -v
```

Copy [example.csv](example.csv) to try another scenario. Pass its path as the first argument.
The parser accepts UTF-8 CSV, ignores extra named columns and rejects duplicate headers,
missing measurements and non-finite numbers. Input errors go to stderr with exit code 2.

## Input

| Column | Accepted values |
| --- | --- |
| `car` | non-empty text |
| `gap_s` | zero or more |
| `pit_loss_s` | zero or more |
| `target` | 0 or 1 |

## Example result

```json
{
  "car": "B",
  "position": 4,
  "ahead": {
    "car": "D",
    "gap_s": 2.8
  },
  "behind": {
    "car": "E",
    "gap_s": 2.2
  },
  "level": []
}
```

The example uses synthetic data. This independent F1 engineering exercise makes no claim about an actual team or race.

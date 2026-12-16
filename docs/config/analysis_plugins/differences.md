# Differences
APP/config/analysis_plugins/differences.ini

## Purpose
Configures the [Differences analysis plugin](../../src/analysis_plugins/differences.md). 

## Fields
| Field Name    | Type      | Description                                                                                                                             |
|---------------|:---------:|-----------------------------------------------------------------------------------------------------------------------------------------|
| ref_percent   | Tolerance | Percent change from the reference value at or below which the plugin will count a point as unchanged                                    |
| floor_percent | Tolerance | Smallest change the plugin will count, as a percent of the variable's average absolute reference value. Optional, 0 (off) if left out   |

Both fields are percents, so `1` means 1%. A point counts as changed when its difference from the
reference is larger than both

- `ref_percent` of the absolute reference value at that point
- `floor_percent` of the average absolute reference value across the whole variable

`ref_percent` scales with the data, so one setting works for variables of very different sizes. Where the
reference is zero, though, any percent of it is also zero and every nonzero difference would count.
`floor_percent` covers those points. It should be much smaller than `ref_percent`, or it will also
hide changes at points that are small compared to the rest of the variable.

With both fields at 0, every nonzero difference counts. A point that is NaN in the reference or the test
always counts as changed, and a point that is masked in either one never does.

## Example
```ini
[Tolerance]
ref_percent: 0.001
floor_percent: 0.00001
```

With these settings, a reference value of 15000 can change by up to 0.15 and a reference value of 0.002
by up to 0.00000002 before the point counts as changed, as long as the floor is lower than that.
Temperatures are stored in Kelvin, so 0.001% of a 277 K reference is about 0.003 K.

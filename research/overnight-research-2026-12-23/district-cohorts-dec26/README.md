# Districts and cohorts at the transition to secondary school

[Read the comparisons and interpretation](REPORT.md). The three analyses use four public author files. The tables contain aggregate estimates. Put the original inputs outside the checkout. The commands below reproduce all six CSVs in this directory. The studies discussed in the second half of the report are sourced separately.

```sh
package_dir="$PWD"
input_dir="$HOME/overnight-research-local/district-cohorts-dec26"
mkdir -p "$input_dir"
cd "$input_dir"
curl -fL --retry 3 'https://economics.mit.edu/sites/default/files/inline-files/aerdat4.sas7bdat' -o aerdat4.sas7bdat
curl -fL --retry 3 'https://economics.mit.edu/sites/default/files/publications/angbetkre06data.zip' -o colombia-exam.zip
curl -fL --retry 3 'https://owenozier.github.io/files/data/ozier2018JHRv1_1.zip' -o kenya.zip
curl -fL --retry 3 'https://www.koppensteiner.info/_files/archives/197d4a_5f95a255bc844bd8a4a35c0de0326a3e.zip' -o brazil.zip
shasum -a 256 -c "$package_dir/inputs.sha256"
cd "$package_dir"
python3 student_cohorts.py "$input_dir"
python3 brazil.py "$input_dir"
```

The run used Python 3.10.2, pandas 2.3.3, NumPy 1.24.3 and SciPy 1.15.3. Files beginning with `colombia_` and `kenya_` give percentages or percentage-point contrasts. The municipal counts, rates and school-density units in the three Brazil tables are defined in the report. A blank baseline birth-gap field means that only feeder and population calipers were applied. Student sample counts are rounded to the nearest ten. Confidence intervals are pointwise. Each pair of sex-specific estimates describes separate groups. A comparison of their magnitudes alone does not establish a sex difference.

<p align="center">
    <br>
    <img src="https://raw.githubusercontent.com/voidful/NLPrep/master/docs/img/nlprep.png" width="400"/>
    <br>
</p>
<p align="center">
    <a href="https://pypi.org/project/nlprep/">
        <img alt="PyPI" src="https://img.shields.io/pypi/v/nlprep">
    </a>
    <a href="https://github.com/voidful/NLPrep">
        <img alt="Download" src="https://img.shields.io/pypi/dm/nlprep">
    </a>
    <a href="https://github.com/voidful/NLPrep">
        <img alt="Build" src="https://img.shields.io/github/workflow/status/voidful/NLPrep/Python package">
    </a>
    <a href="https://github.com/voidful/NLPrep">
        <img alt="Last Commit" src="https://img.shields.io/github/last-commit/voidful/NLPrep">
    </a>
</p>

[Examples](examples) · [Documentation](docs) · [Package definition](pyproject.toml) · [Templates](template)

## Feature  
- Browse dataset adapters with `python -m nlprep --help`
- generate statistic report about processed dataset  
- support many pre-processing ways  
- Provide a panel for entering your parameters at runtime  
- easy to adapt your own dataset and pre-processing utility  

# Online Explorer
[https://voidful.github.io/NLPrep-Datasets/](https://voidful.github.io/NLPrep-Datasets/)   

# Documentation
Learn more from the [docs](https://voidful.github.io/NLPrep/).  

## Quick Start
### Preview a local classification dataset

Install the current checkout and try [three sample rows](examples/reviews.csv).
The preview uses the local file and writes the first two processed rows to
standard output. It does not create an output directory.

```bash
python -m pip install .
python -m nlprep --dataset clas_csv --infile examples/reviews.csv --preview 2
```

```csv
讚,1
不,0
```

Use two UTF-8 CSV columns without a header, text followed by label.
Quote text that contains commas. One-character labels and leading zeros
are valid. To write all rows to `processed/reviews.csv`, run

```bash
nlprep --dataset clas_csv --infile examples/reviews.csv --outdir processed
```

### Keep original spacing in text and labels

By default, `clas_csv` normalizes token spacing in both fields. For example,
`"實用,易懂",正面` becomes `"實 用 , 易 懂",正 面`. Use `--preserve-text` to
skip this step for a CSV of reviews or labels that must match exactly.
The same flag works for preview and export. Explicit `--util` transformations
still run, and CSV quoting may change while the field values stay intact.

```bash
python -m nlprep --dataset clas_csv --infile examples/bilingual.csv --preview 3 --preserve-text
python -m nlprep --dataset clas_csv --infile examples/bilingual.csv --outdir processed --preserve-text
```

### Download the UDIC sentiment data

```bash
nlprep --dataset clas_udicstm --outdir sentiment
```

This downloads the two source files and writes `sentiment/udicstm.csv`.
The second field is `positive` for twpos and `negative` for twneg.
See the [output sample and Python API](docs/usage.md). Previewing a
remote dataset still downloads and processes its source.

**You can also try nlprep in Google Colab: [![Google Colab](https://colab.research.google.com/assets/colab-badge.svg "nlprep")](https://colab.research.google.com/drive/1EfVXa0O1gtTZ1xEAPDyvXMnyjcHxO7Jk?usp=sharing)**

## Overview
```
$ nlprep
arguments:
  --dataset     which dataset to use     
  --outdir      write processed CSVs to a separate directory
  --preserve-text  keep original token spacing for clas_csv
  --preview N   alternatively print up to N rows per split
  --non-interactive  use preprocessing defaults
  
optional arguments:
  -h, --help    show this help message and exit
  --util        data preprocessing utility, multiple utility are supported 
  --cachedir    dir for caching raw dataset
  --infile      local dataset path
  --report      generate an HTML report (install with pip install ".[report]")
```

## Contributing
Thanks for your interest.There are many ways to contribute to this project. Get started [here](https://github.com/voidful/nlprep/blob/master/CONTRIBUTING.md).

## License ![PyPI - License](https://img.shields.io/github/license/voidful/nlprep)

* [License](https://github.com/voidful/nlprep/blob/master/LICENSE)

## Icons reference
Icons modify from <a href="https://www.flaticon.com/authors/darius-dan" title="Darius Dan">Darius Dan</a> from <a href="https://www.flaticon.com/" title="Flaticon">www.flaticon.com</a>    
Icons modify from <a href="https://www.flaticon.com/authors/freepik" title="Freepik">Freepik</a> from <a href="https://www.flaticon.com/" title="Flaticon">www.flaticon.com</a>    

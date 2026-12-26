import csv

from nlprep.middleformat import MiddleFormat

DATASETINFO = {
    'TASK': "clas"
}


def load(data):
    return data


def toMiddleFormat(path):
    """Read a headerless two-column CSV, including single-character labels."""
    dataset = MiddleFormat(DATASETINFO)
    with open(path, encoding='utf-8-sig', newline='') as csvfile:
        reader = csv.reader(csvfile, strict=True)
        try:
            for row in reader:
                if not row:
                    continue
                if len(row) != 2 or not all(field.strip() for field in row):
                    raise ValueError(f"{path}:{reader.line_num}: expected text,label (quote embedded commas)")
                dataset.add_data(row[0], row[1])
        except csv.Error as exc:
            raise ValueError(f"{path}:{reader.line_num}: {exc}") from exc
    if not dataset.pairs:
        raise ValueError(f"{path}: no classification samples")
    return dataset

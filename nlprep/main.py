import argparse
import csv
from contextlib import redirect_stdout
import importlib
import io
import os
from pathlib import Path
import sys

import datasets

from nlprep.file_utils import cached_path

# Older nlp2 releases print an unrelated LMUtil warning when PyTorch is
# absent. NLPrep only uses the text helpers and argument panel. Keep any
# other import diagnostics on stderr and let actual import failures surface.
with redirect_stdout(io.StringIO()) as messages:
    import nlp2
for message in messages.getvalue().splitlines():
    if message != "Warning: transformers not installed. LLM will not work.":
        print(message, file=sys.stderr)
from nlprep.utils.sentlevel import SentUtils
from nlprep.utils.pairslevel import PairsUtils

os.environ["PYTHONIOENCODING"] = "utf-8"


def list_all_datasets(ignore_list=[]):
    dataset_dir = os.path.dirname(__file__) + '/datasets'
    return list(filter(
        lambda x: os.path.isdir(os.path.join(dataset_dir, x)) and '__pycache__' not in x and x not in ignore_list,
        os.listdir(dataset_dir)))


def list_all_utilities():
    return list(SentUtils.keys()) + list(PairsUtils.keys())


def load_dataset(dataset_name):
    return importlib.import_module('.' + dataset_name, 'nlprep.datasets')


def load_utilities(util_name_list, disable_input_panel=False):
    sent_utils = [SentUtils[i] for i in util_name_list if i in SentUtils]
    pairs_utils = [PairsUtils[i] for i in util_name_list if i in PairsUtils]
    # handle utility argument input
    for util_list in [pairs_utils, sent_utils]:
        for ind, util in enumerate(util_list):
            util_arg = nlp2.function_argument_panel(util, disable_input_panel=disable_input_panel)
            util_list[ind] = [util, util_arg]
    return sent_utils, pairs_utils


def convert_middleformat(dataset, input_file_map=None, cache_dir=None, dataset_arg={}):
    sets = {}
    dataset_map = input_file_map if input_file_map else dataset.DATASETINFO['DATASET_FILE_MAP']
    for map_name, map_dataset in dataset_map.items():
        loaded_dataset = dataset.load(map_dataset)
        if isinstance(loaded_dataset, list):
            dataset_path = [cached_path(path, cache_dir=cache_dir) for path in loaded_dataset]
        elif isinstance(loaded_dataset, datasets.arrow_dataset.Dataset):
            dataset_path = loaded_dataset
        else:
            dataset_path = cached_path(loaded_dataset, cache_dir=cache_dir)
        sets[map_name] = dataset.toMiddleFormat(dataset_path, **dataset_arg)
    return sets


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str,
                        choices=list_all_datasets(),
                        required=True)
    parser.add_argument("--infile", type=str)
    parser.add_argument("--outdir", help="directory for processed CSV files")
    parser.add_argument("--preview", type=int, metavar="N", help="show up to N processed rows per split without writing CSVs")
    parser.add_argument("--preserve-text", action="store_true",
                        help="clas_csv: skip automatic token spacing for both text and labels")
    parser.add_argument("--non-interactive", action="store_true", help="use default preprocessing options")
    parser.add_argument("--cachedir", type=str)
    parser.add_argument("--report", action='store_true', help='dataset statistic report')
    parser.add_argument("--util", type=str, default=[], nargs='+',
                        choices=list_all_utilities())
    arg = parser.parse_args(argv)
    if arg.preserve_text and arg.dataset != "clas_csv":
        parser.error("--preserve-text requires --dataset clas_csv")
    if arg.preview is not None:
        if arg.preview < 1 or arg.outdir or arg.report:
            parser.error("--preview needs a positive count and cannot be combined with --outdir or --report")
    elif not arg.outdir:
        parser.error("choose --outdir DIRECTORY or --preview N")

    dataset = load_dataset(arg.dataset)
    if not arg.infile and not dataset.DATASETINFO.get("DATASET_FILE_MAP"):
        parser.error(f"{arg.dataset} needs a local file. Use --infile PATH")
    use_defaults = arg.non_interactive or bool(arg.preview)
    sent_utils, pairs_utils = load_utilities(arg.util, disable_input_panel=use_defaults)
    input_map = None
    if arg.infile:
        name = Path(arg.infile).name
        if name.lower().endswith(".csv"):
            name = name[:-4]
        input_map = {name: arg.infile}
        if arg.outdir and (Path(arg.outdir) / (name + ".csv")).resolve() == Path(arg.infile).resolve():
            parser.error("choose a separate --outdir to avoid replacing the input file")

    dataset_arg = nlp2.function_argument_panel(dataset.toMiddleFormat, ignore_empty=True,
                                               disable_input_panel=use_defaults)
    try:
        sets = convert_middleformat(dataset, input_file_map=input_map, cache_dir=arg.cachedir,
                                    dataset_arg=dataset_arg)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    if arg.preserve_text:
        for data in sets.values():
            data.preserve_text = True

    if arg.preview:
        # Keep utility diagnostics (e.g. setMaxLen) out of the CSV stream.
        writer = csv.writer(sys.stdout, lineterminator="\n")
        with redirect_stdout(sys.stderr):
            for name, data in sets.items():
                for split, rows in data.dump_list(pairs_utils, sent_utils, name):
                    print(f"{split}: {len(rows)} rows", file=sys.stderr)
                    writer.writerows(rows[:arg.preview])
        return

    os.makedirs(arg.outdir, exist_ok=True)
    for name, data in sets.items():
        data.dump_csvfile(os.path.join(arg.outdir, name), pairs_utils, sent_utils)
        if arg.report:
            profile = data.get_report(name)
            profile.to_file(os.path.join(arg.outdir, name + "_report.html"))


if __name__ == "__main__":
    main()

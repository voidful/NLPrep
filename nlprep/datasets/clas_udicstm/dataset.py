from nlprep.middleformat import MiddleFormat

DATASETINFO = {
    'DATASET_FILE_MAP': {
        "udicstm": [
            "https://raw.githubusercontent.com/UDICatNCHU/UdicOpenData/master/udicOpenData/Snownlp訓練資料/twpos.txt",
            "https://raw.githubusercontent.com/UDICatNCHU/UdicOpenData/master/udicOpenData/Snownlp訓練資料/twneg.txt"]
    },
    'TASK': "clas",
    'FULLNAME': "UDIC Sentiment Analysis Dataset",
    'REF': {"Source": "https://github.com/UDICatNCHU/UdicOpenData"},
    'DESCRIPTION': '正、負情緒文本依原始檔案分類，各自移除空行及忽略空格後的重複句。'
}


def load(data):
    return data


def toMiddleFormat(paths):
    dataset = MiddleFormat(DATASETINFO)
    # The file map lists twpos first and twneg second. Cached paths may be hashes.
    if not isinstance(paths, (list, tuple)) or len(paths) != 2:
        raise ValueError("UDIC needs [positive_path, negative_path]. For one local CSV use clas_csv.")
    for path, sentiment in zip(paths, ("positive", "negative")):
        seen = set()
        with open(path, encoding="utf-8-sig") as source:
            for line in source:
                text = line.strip()
                key = text.replace(" ", "")
                if key and key not in seen:
                    dataset.add_data(text, sentiment)
                    seen.add(key)
    return dataset

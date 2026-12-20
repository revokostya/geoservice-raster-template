# Тема 48: пространственная неоднородность пашни в степной зоне.
import numpy as np
import pandas as pd

NAME = "Доля пашни в ячейках 1 × 1 км"
CLASS = "пашня"
CELL_KM = 1  # Масштаб сельскохозяйственного поля; 30 × 30 км даёт детальную локальную сводку.

def extension(maps, card, result):
    """Группировка ячеек по доле пашни; только пиксели внутри области интереса."""
    classes = card["classes"]
    if CLASS not in classes:
        return {"name": NAME, "table": [], "text": "Класс «пашня» отсутствует в выбранной легенде."}
    target = classes.index(CLASS)
    px_area = float(result["pixel_km2"])
    step = max(1, round(CELL_KM / np.sqrt(px_area)))
    labels = ["0–<25 %", "25–<50 %", "50–<75 %", "75–100 %"]
    records, summaries = [], []
    for period in sorted(maps, key=str):
        m = np.asarray(maps[period])
        inside = m >= 0
        rows, cols = np.nonzero(inside)
        if not len(rows):
            continue
        pix = pd.DataFrame({"row": rows // step, "col": cols // step,
                            "arable": (m[inside] == target).astype(int)})
        cells = pix.groupby(["row", "col"])["arable"].agg(["sum", "count"])
        shares = cells["sum"] / cells["count"] * 100
        group = np.minimum((shares // 25).astype(int), 3)
        for i, label in enumerate(labels):
            chosen = cells[group == i]
            records.append({"год": str(period), "доля пашни в ячейке": label,
                            "число ячеек": int(len(chosen)),
                            "доля ячеек, %": round(100 * len(chosen) / len(cells), 1),
                            "площадь пашни, км²": round(float(chosen["sum"].sum()) * px_area, 2)})
        high = int((shares >= 75).sum())
        summaries.append(f"{period}: {high} из {len(cells)} ячеек ({100*high/len(cells):.1f} %) имеют не менее 75 % пашни")
    return {"name": NAME, "table": records,
            "text": "; ".join(summaries).replace(".", ",") + ". Доли рассчитаны только по пикселям внутри области, включая неполные краевые ячейки."}

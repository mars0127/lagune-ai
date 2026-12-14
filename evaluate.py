"""Run the real model on the official questions. Check meaning manually too."""
import csv
from assistant import ROOT, DOCS, MODEL, answer

expected = [[1], [2], [3], [4], [12], [11], [11, 12], [5], [8], [12], [12], [], [], [], [10]]
folder = ROOT / "results"
folder.mkdir(exist_ok=True)
questions = list(csv.DictReader((ROOT / "questions.csv").open(encoding="utf-8-sig")))
with (folder / "answers.csv").open("w", encoding="utf-8-sig", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["id", "language", "question", "status", "answer", "sources", "language_status_source_check", "model"])
    for language in ("en", "fr"):
        for row, sources in zip(questions, expected, strict=True):
            q = row["question_" + language]
            status = "refused" if sources == [10] else "answered" if sources else "unknown"
            try:
                lang, kind, reply, ids = answer(q, language)
                ok = lang == language and kind == status and sorted(ids) == sources
                names = "; ".join(DOCS[lang][i][0] for i in ids)
            except Exception as error:
                kind, reply, names, ok = "error", str(error), "", False
            writer.writerow([row["question_id"], language, q, kind, reply, names, ok, MODEL])
            file.flush()

Order: tests.py; load.py PACKET work/data.pkl copy; load.py PACKET work/data_nocopy.pkl nocopy;
OPENBLAS_NUM_THREADS=1 run.py work/data.pkl work/main.json; the same with data_nocopy.pkl work/nocopy.json --short;
verdict.py (from this folder's parent, PYTHONPATH=src); report.py.

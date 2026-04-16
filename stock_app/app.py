from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from streamlit import runtime as st_runtime


if __name__ == "__main__" and not st_runtime.exists():
    file_path = Path(__file__).resolve()
    try:
        relative_path = file_path.relative_to(Path.cwd())
    except ValueError:
        relative_path = file_path

    print("This is a Streamlit app. Start it with:")
    print(f"C:/Python313/python.exe -m streamlit run {relative_path.as_posix()}")
    raise SystemExit(0)


from stock_app.main import run_dashboard


run_dashboard()

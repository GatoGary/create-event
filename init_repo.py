from pathlib import Path
from tufup.repo import Repository
import sys
sys.path.insert(0, "src")

REPO_DIR = Path("repository")   # <- nombre real, no lo cambiamos más
KEYS_DIR = Path("keystore")

repo = Repository(
    app_name="mi_app",
    app_version_attr="app.__version__",
    repo_dir=REPO_DIR,
    keys_dir=KEYS_DIR,
)
repo.initialize()
import os


APP_TITLE = "Hierarchy SQLite"
DB_FILE = "task"
TABLE_NAME = "hierarhy"

COL_NAME = 0
COL_IMAGE = 1
COL_ID = 2
COL_PARENT = 3
COL_STATE = 4

COLUMN_HEADERS = ["name", "image", "id", "id_parent", "state"]
HIDDEN_COLUMNS = (COL_ID, COL_PARENT, COL_STATE)


def default_db_path():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(project_root, DB_FILE)

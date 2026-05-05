import sys

from PyQt5.QtWidgets import QApplication

from app.config import default_db_path
from app.repositories.hierarchy_repository import HierarchyRepository
from app.ui.main_window import HierarchyWindow


def main():
    app = QApplication(sys.argv)
    repository = HierarchyRepository(default_db_path())
    window = HierarchyWindow(repository)
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

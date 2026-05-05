import os

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QAction, QFileDialog, QMainWindow, QMessageBox, QToolBar, QTreeView

from app.config import APP_TITLE, COL_IMAGE, COL_NAME, HIDDEN_COLUMNS
from app.models.hierarchy_tree_model import HierarchyTreeModel


class HierarchyWindow(QMainWindow):
    def __init__(self, repository):
        super(HierarchyWindow, self).__init__()
        self.repository = repository

        self.model = HierarchyTreeModel(self)
        self.model.itemChanged.connect(self.on_item_changed)

        self.tree = QTreeView(self)
        self.tree.setModel(self.model)
        self.tree.setSelectionBehavior(QTreeView.SelectRows)
        self.tree.setSelectionMode(QTreeView.SingleSelection)
        self.tree.setEditTriggers(
            QTreeView.DoubleClicked | QTreeView.EditKeyPressed | QTreeView.SelectedClicked
        )
        self.tree.setIconSize(self.tree.iconSize() * 2)
        self.setCentralWidget(self.tree)

        self.create_toolbar()
        self.reload_tree()
        self.configure_tree_columns()

        self.setWindowTitle(APP_TITLE)
        self.resize(760, 520)

    def create_toolbar(self):
        toolbar = QToolBar("Actions", self)
        self.addToolBar(toolbar)

        add_child_action = QAction("Add child", self)
        add_child_action.triggered.connect(self.add_child)
        toolbar.addAction(add_child_action)

        set_image_action = QAction("Set image", self)
        set_image_action.triggered.connect(self.set_image)
        toolbar.addAction(set_image_action)

        refresh_action = QAction("Refresh", self)
        refresh_action.triggered.connect(self.reload_tree)
        toolbar.addAction(refresh_action)

    def configure_tree_columns(self):
        for column in HIDDEN_COLUMNS:
            self.tree.hideColumn(column)
        self.tree.expandAll()
        self.tree.resizeColumnToContents(COL_NAME)
        self.tree.resizeColumnToContents(COL_IMAGE)

    def reload_tree(self):
        self.model.load_items(self.repository.list_items())
        self.configure_tree_columns()

    def on_item_changed(self, item):
        if self.model.loading or item.column() != COL_NAME:
            return

        item_id = item.data(Qt.UserRole)
        if item_id is not None:
            self.repository.update_name(item_id, item.text())

    def selected_name_item(self):
        indexes = self.tree.selectionModel().selectedRows(COL_NAME)
        if not indexes:
            return None
        return self.model.itemFromIndex(indexes[0])

    def add_child(self):
        parent_item = self.selected_name_item()
        if parent_item is None:
            QMessageBox.information(self, "Add child", "Select a parent row first.")
            return

        child = self.repository.add_child(parent_item.data(Qt.UserRole))
        child_item = self.model.append_child(parent_item, child)
        self.tree.expand(parent_item.index())
        self.tree.setCurrentIndex(child_item.index())
        self.tree.edit(child_item.index())

    def set_image(self):
        name_item = self.selected_name_item()
        if name_item is None:
            QMessageBox.information(self, "Set image", "Select a row first.")
            return

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Select PNG image",
            os.path.expanduser("~"),
            "PNG files (*.png)",
        )
        if not filename:
            return

        with open(filename, "rb") as file:
            image_data = file.read()

        pixmap = QPixmap()
        if not pixmap.loadFromData(image_data, "PNG"):
            QMessageBox.warning(self, "Set image", "Selected file is not a valid PNG image.")
            return

        self.repository.update_image(name_item.data(Qt.UserRole), image_data)
        self.model.update_image(name_item, image_data)

    def closeEvent(self, event):
        self.repository.close()
        super(HierarchyWindow, self).closeEvent(event)

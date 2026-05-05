from PyQt5.QtCore import Qt
from PyQt5.QtGui import QBrush, QColor, QIcon, QPixmap, QStandardItem, QStandardItemModel

from app.config import COL_ID, COL_IMAGE, COL_NAME, COL_PARENT, COL_STATE, COLUMN_HEADERS


STATE_COLORS = {
    0: QColor(255, 120, 120),
    1: QColor(255, 245, 120),
    2: QColor(150, 230, 150),
}

STATE_TEXT_COLOR = QColor(0, 0, 0)


class HierarchyTreeModel(QStandardItemModel):
    def __init__(self, parent=None):
        super(HierarchyTreeModel, self).__init__(0, 5, parent)
        self.setHorizontalHeaderLabels(COLUMN_HEADERS)
        self.loading = False

    def load_items(self, items):
        self.loading = True
        self.removeRows(0, self.rowCount())

        rows_by_id = {}
        for item in items:
            rows_by_id[item.id] = self.create_row_items(item)

        for item in items:
            row_items = rows_by_id[item.id]
            parent_items = rows_by_id.get(item.parent_id)
            if parent_items is None:
                self.appendRow(row_items)
            else:
                parent_items[COL_NAME].appendRow(row_items)

        self.loading = False

    def append_child(self, parent_item, child):
        child_items = self.create_row_items(child)
        parent_item.appendRow(child_items)
        return child_items[COL_NAME]

    def create_row_items(self, item):
        name_item = QStandardItem(item.name)
        name_item.setEditable(True)
        name_item.setData(item.id, Qt.UserRole)
        if item.state in STATE_COLORS:
            name_item.setBackground(STATE_COLORS[item.state])
            name_item.setForeground(QBrush(STATE_TEXT_COLOR))

        image_item = self.create_image_item(item.image)
        id_item = self.readonly_item(str(item.id))
        parent_item = self.readonly_item("" if item.parent_id is None else str(item.parent_id))
        state_item = self.readonly_item("" if item.state is None else str(item.state))
        return [name_item, image_item, id_item, parent_item, state_item]

    def update_image(self, name_item, image_data):
        image_item = self.sibling_item(name_item, COL_IMAGE)
        if image_item is None:
            return
        pixmap = QPixmap()
        if pixmap.loadFromData(image_data, "PNG"):
            image_item.setIcon(QIcon(pixmap))
            image_item.setToolTip("PNG, {0} bytes".format(len(image_data)))

    def sibling_item(self, item, column):
        if item.parent():
            return item.parent().child(item.row(), column)
        return self.item(item.row(), column)

    def create_image_item(self, image_data):
        image_item = self.readonly_item("")
        pixmap = QPixmap()
        if image_data and pixmap.loadFromData(image_data, "PNG"):
            image_item.setIcon(QIcon(pixmap))
            image_item.setToolTip("PNG, {0} bytes".format(len(image_data)))
        return image_item

    def readonly_item(self, text):
        item = QStandardItem(text)
        item.setEditable(False)
        return item

import sqlite3

from app.config import TABLE_NAME
from app.domain import HierarchyItem


class HierarchyRepository(object):
    def __init__(self, db_path):
        self.connection = sqlite3.connect(db_path)
        self.connection.row_factory = sqlite3.Row

    def list_items(self):
        rows = self.connection.execute(
            "SELECT id, id_parent, name, image, state FROM {0} ORDER BY id".format(TABLE_NAME)
        ).fetchall()
        return [
            HierarchyItem(
                item_id=row["id"],
                parent_id=row["id_parent"],
                name=row["name"],
                image=row["image"],
                state=row["state"],
            )
            for row in rows
        ]

    def update_name(self, item_id, name):
        with self.connection:
            self.connection.execute(
                "UPDATE {0} SET name = ? WHERE id = ?".format(TABLE_NAME),
                (name, item_id),
            )

    def update_image(self, item_id, image_data):
        with self.connection:
            self.connection.execute(
                "UPDATE {0} SET image = ? WHERE id = ?".format(TABLE_NAME),
                (sqlite3.Binary(image_data), item_id),
            )

    def add_child(self, parent_id, name="New item", state=0):
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO {0} (id_parent, name, image, state) VALUES (?, ?, NULL, ?)".format(
                    TABLE_NAME
                ),
                (parent_id, name, state),
            )
            item_id = cursor.lastrowid

        return HierarchyItem(
            item_id=item_id,
            parent_id=parent_id,
            name=name,
            image=None,
            state=state,
        )

    def close(self):
        self.connection.close()

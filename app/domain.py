class HierarchyItem(object):
    def __init__(self, item_id, parent_id, name, image, state):
        self.id = item_id
        self.parent_id = parent_id
        self.name = name or ""
        self.image = image
        self.state = state

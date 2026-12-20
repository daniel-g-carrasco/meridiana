"""A source-local product index. Only open branches cross the UI boundary."""
from collections import Counter


class Directory:
    def __init__(self, objects, routes=None):
        # Assign spatial and class IDs first, in scan order. Keep these IDs
        # stable even when a shape fails or a class acquires many types.
        if routes is None:
            routes = {step: tuple((obj[field], obj.get(field + "_id"))
                                  for field in ("building", "storey", "cls"))
                      for step, obj in objects.items()}
        self.groups = [{}]
        self.paths = {}
        self.search = {}
        self.leaves = {}

        def child(parent, key):
            group = self.groups[parent]
            if key not in group:
                group[key] = len(self.groups)
                self.groups.append({})
            return group[key]

        # A preview needs one path per class and location, no product rows.
        paths = {}
        for route in dict.fromkeys(routes.values()):
            *ancestors, building, storey, cls = route
            parent = 0
            path = []
            for key in (*ancestors, building if building[0] else (0, None),
                        storey if storey[0] else (1, None), cls):
                parent = child(parent, key)
                path.append(parent)
            paths[route] = path

        for step, obj in objects.items():
            path = self.paths[step] = paths[routes[step]].copy()
            group = child(path[-1], (obj["type"] or 3, obj.get("type_id")))
            path.append(group)
            self.leaves.setdefault(group, []).append(step)
            self.search[step] = (obj["name"].casefold(), obj["guid"])

        used = {node for path in self.paths.values() for node in path}
        for n, group in enumerate(self.groups):
            counts = Counter(name for name, rid in group)
            self.groups[n] = [(child, f"{name} #{rid}" if counts[name] > 1 and rid else name)
                              for (name, rid), child in group.items() if not objects or child in used]

    def matches(self, query):
        folded = query.casefold()
        for step, (name, guid) in self.search.items():
            if folded in name or query in guid:
                yield step

    def ancestors(self, instance, step):
        return [instance] + [f"{instance}/{group}" for group in self.paths[str(step)]]

    def nodes(self, instance, label, objects, expanded, query, missing):
        """A search is flat, retaining the source and local STEP even for identical names."""
        def leaf(step):
            name = objects[step]["name"] or objects[step]["cls"]
            text = f"{name} · #{step}"
            if query:
                text = f"{label} · {text}"
            return dict(id=f"{instance}:{step}", text=text)

        def branch(group, title):
            key = f"{instance}/{group}" if group else instance
            if group not in self.leaves and not self.groups[group]:
                children = []
            elif key not in expanded:
                children = [None]  # disclosure arrow, without materialising a collapsed subtree
            elif group in self.leaves:
                children = [leaf(step) for step in self.leaves[group]]
            else:
                children = [branch(child, missing[name] if type(name) is int else name)
                            for child, name in self.groups[group]]
            return dict(id=key, text=title, children=children)

        if query:
            return [leaf(step) for step in self.matches(query)]
        return [branch(0, label)]

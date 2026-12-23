"""Diferenças de inventário sem incorporar textos antigos à cópia local."""
from base64 import b64decode
from hashlib import sha256


def _batch(at, origin, ref):
    return dict(at=at, origin=origin, ref=ref, added=[], updated=[], removed=[],
                linked=[], unlinked=[])


def _signature(item, body, lines):
    path = item["path"]
    if "endLine" in item:
        if path not in lines:
            lines[path] = body.splitlines()
        body = "\n".join(lines[path][item["line"] - 1:item["endLine"]])
    if path.endswith(".png") and body.startswith("data:image/png;base64,"):
        body = sha256(b64decode(body.split(",", 1)[1])).hexdigest()
    return path, body


class Changes:
    """Um lote por revisão, em ordem de primeiro pai, e um para a cópia local.

    Um nó é identificado pelo mesmo ID do índice. Um vínculo não direcionado
    é um par de IDs, logo a troca de destino remove e cria vínculos. Caminhos
    ausentes da lista positiva atual são pseudonimizados antes da exportação.
    """

    def __init__(self, contents):
        self.visible = contents.keys()
        self.previous = {}
        self.links = set()
        self.batches = []
        self.last = ""

    def observe(self, graph, version, at, ref, origin="git"):
        # Um relógio do Git atrasado não pode colocar a remoção antes da criação.
        self.last = max(self.last, at)
        batch = _batch(self.last, origin, ref)
        current, hidden, lines = {}, {}, {}
        for item in graph["nodes"]:
            key, path = item["id"], item["path"]
            if path not in self.visible:
                if key != path:
                    continue
                key = hidden[path] = "removed-" + sha256(path.encode()).hexdigest()[:16]
            current[key] = _signature(item, version[path], lines)
        links = {tuple(sorted((hidden.get(a, a), hidden.get(b, b)))) for a, b in graph["links"]}
        links = {(a, b) for a, b in links if a in current and b in current}
        batch["added"] = sorted(current.keys() - self.previous.keys())
        batch["removed"] = sorted(self.previous.keys() - current.keys())
        batch["updated"] = sorted(k for k in current.keys() & self.previous.keys()
                                  if current[k] != self.previous[k])
        batch["linked"] = sorted(links - self.links)
        batch["unlinked"] = sorted(self.links - links)
        self.previous, self.links = current, links
        self.batches.append(batch)
        return batch

    def finish(self, data, contents):
        data["historyAvailable"] = bool(self.batches)
        self.observe(data, contents, data["asOf"], "", "snapshot")
        # Só a primeira aparição pode ser antecipada por um registro datado.
        # Recriações subsequentes devem permanecer no lote em que ocorreram.
        earlier = {}
        sources = {
            "added": {node["id"]: node for node in data["nodes"]},
            "linked": {tuple(sorted(pair)): meta
                       for pair, meta in zip(data["links"], data["linkHistory"])},
        }
        retired = set()
        for batch in self.batches:
            retired.update(batch["removed"])
            for kind, lookup in sources.items():
                retained = []
                for key in batch[kind]:
                    first = lookup.pop(key, None)
                    # Um vínculo nunca pode ser transportado para antes da
                    # reativação de uma das pontas na qual ele foi observado.
                    revived = kind == "linked" and any(node in retired for node in key)
                    if not revived and first and first["origin"] == "record" and first["since"] < batch["at"]:
                        source = (first["since"], "record", first["ref"])
                        if source not in earlier:
                            earlier[source] = _batch(*source)
                        earlier[source][kind].append(key)
                    else:
                        retained.append(key)
                batch[kind] = retained
        data["changes"] = sorted(
            (b for b in [*earlier.values(), *self.batches]
             if any(b[k] for k in ("added", "updated", "removed", "linked", "unlinked"))),
            key=lambda b: b["at"],
        )

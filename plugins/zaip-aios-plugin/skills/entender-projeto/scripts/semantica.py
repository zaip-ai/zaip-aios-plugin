"""Embeddings E5 opcionais. Somente CPU, arquivos locais e métodos do catálogo."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import os

MODEL = "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193"
TOKENIZER = "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"
WIDTH = 384


def directory():
    root = Path(os.environ.get("ZAIP_EMBEDDINGS_DIR", ""))
    if not root.is_absolute() or str(root).startswith(("//", "\\\\")) or not root.is_dir():
        raise ValueError("Indique a pasta absoluta local do E5 em ZAIP_EMBEDDINGS_DIR.")
    return root


def checked(path, digest):
    with path.open("rb") as stream:
        checksum = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    if checksum.hexdigest() != digest:
        raise ValueError("Modelo E5 incompatível ou incompleto.")


@lru_cache(maxsize=1)
def encoder(root):
    model, vocab = root / "model_quantized.onnx", root / "tokenizer.json"
    checked(model, MODEL)
    checked(vocab, TOKENIZER)
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(vocab))
    tokenizer.enable_truncation(max_length=128)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    options.enable_cpu_mem_arena = False
    try:
        session = ort.InferenceSession(str(model), sess_options=options, providers=["CPUExecutionProvider"])
    except Exception as exc:
        raise RuntimeError("Falha ao iniciar o E5 local.") from exc

    def encode(text):
        # Tarefa simétrica. O mesmo prefixo nos dois lados da comparação.
        ids = np.asarray([tokenizer.encode("query: " + text).ids], dtype=np.int64)
        try:
            values = session.run(["last_hidden_state"], dict(input_ids=ids, attention_mask=np.ones_like(ids),
                                                             token_type_ids=np.zeros_like(ids)))[0]
        except Exception as exc:
            raise RuntimeError("Falha na inferência local.") from exc
        vector = values[0].mean(axis=0)
        return vector / max(float(np.linalg.norm(vector)), 1e-10)
    return encode


def documents(data):
    from busca_motor import VOCABULARY
    methods = sorted(s for a in data["equipe"]["agents"] for s in a["primary_methods"])
    for slug in methods:
        title = data["indice"][slug][0]
        yield slug, title, VOCABULARY.get(slug, title)


def identity(docs):
    return sha256(repr((MODEL, TOKENIZER, "query-128-v1", docs)).encode()).hexdigest()


def build(data):
    root = directory()
    docs = tuple(documents(data))
    target = root / ("zaip-" + identity(docs) + ".e5")
    encode = encoder(root)
    import numpy as np
    raw = np.asarray([encode(text) for _, title, vocab in docs for text in (title, vocab)], dtype="<f2").tobytes()
    with NamedTemporaryFile(dir=root, delete=False) as tmp:
        tmp.write(sha256(raw).digest() + raw)
    Path(tmp.name).replace(target)
    matrix.cache_clear()
    return dict(indice=target.name, metodos=len(docs), bytes=len(raw) + 32)


@lru_cache(maxsize=1)
def matrix(root, docs):
    path = root / ("zaip-" + identity(docs) + ".e5")
    size = len(docs) * 2 * WIDTH * 2 + 32
    with path.open("rb") as stream:
        binary = stream.read(size + 1)
    if len(binary) != size or sha256(binary[32:]).digest() != binary[:32]:
        raise ValueError("Índice E5 incompleto.")
    import numpy as np
    values = np.frombuffer(binary, dtype="<f2", offset=32).astype("f4").reshape(len(docs), 2, WIDTH)
    if not np.allclose(np.linalg.norm(values, axis=2), 1, atol=0.002):
        raise ValueError("Vetores inválidos.")
    return values


def scores(data, text):
    root = directory()
    docs = tuple(documents(data))
    vectors = matrix(root, docs)
    query = encoder(root)(text)
    import numpy as np
    similarity = np.einsum("ijk,k->ij", vectors, query)
    return {doc[0]: (float(row[0]), float(row[1])) for doc, row in zip(docs, similarity)}


def rank(data, text, normalized, matches, options):
    """Combine evidência de objeto e ação com dois cossenos do E5."""
    from busca_motor import eligible_suggestion, operation_family, rank_results
    lexical = {slug: score for score, slug, _, _ in rank_results(normalized, options)}
    actions = operation_family(normalized)
    ranked = []
    for slug, (title, vocabulary) in scores(data, text).items():
        if slug not in options or not eligible_suggestion(slug):
            continue
        if slug.startswith(("confirmar-pagamento", "gerenciar-assinatura-", "conciliar-", "conectar-",
                            "gerenciar-consentimento-", "enviar-", "cobrar-", "ativar-")):
            continue
        cosine = .3 * title + .7 * vocabulary
        bonus = min(lexical.get(slug, 0), 30) * .00055
        if slug.partition("-")[0] in actions:
            bonus += .004
        if matches[:1] == [slug]:
            bonus += .008
        ranked.append((cosine + bonus, cosine, slug))
    ranked.sort(reverse=True)
    if not ranked:
        return matches
    score, cosine, best = ranked[0]
    # Não transforme empates ou consultas fora de domínio em seleção automática.
    if (cosine < .858 or (len(ranked) > 1 and score - ranked[1][0] < .003)
            or (best not in lexical and cosine < .89)):
        return matches
    return [best] + [slug for slug in matches if slug != best]

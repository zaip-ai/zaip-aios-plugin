"""Prévia local e instalação limpa com arquivo reversível dos destinos conhecidos."""
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys

from dashboard import ENTRY
from task_queue import BACKLOG, LOCK, atomic, exclusive, local

ITEMS = {"AGENTS.md": False, ".agents": True, ".codex": True, ENTRY: False, "ZAIP-AIOS Brain.html": False,
         ".local/dashboard": True, ".local/zaip-aios": True}
ARCHIVES = ".local/zaip-aios-backups"
OLD_RULES = b"/dashboard/\n/zaip-aios/\n/zaip-aios-backups/\n"


PRIVATE_RULES = b"*\n"


# Interfaces oficiais anteriores, inclusive variantes da mesma edição.
BRAIN_SHELLS = {
    "261c3733b39eb183949e49e4f2e423ca6342144b19d7ba3b46e3f8abbcd553c1",  # 6.3.0 r3
    "10a45ab04f2577011526d4509d41c6a9cefd76ea5973a74f669762a4950cca98",  # 6.0.0
    "7a919ed39b5b3ea4dd1ff302709e095aa94ef48130172c53fac467203794cc57",  # 6.3.0 r1
    "3c72577085d3e92eed0bf60e6e81b375423c26884bb569a7f29f09ff27bfde1c",  # 6.2.0 r3
    "2fabcc750735dc82f9578f6f5ea289814121467b7c4a8678da76e54d2bc1f050",  # 6.2.0 r2
    "a11af179f2da45caccc0e43cd8e6fc91bb136d735629c14102d361bd57ea63b6",  # 6.0.1
    "89fe35a850a6043f4cd291e70428b4ea47d676494c4cef180f4ce30cfd0b39c4",  # 5.9.6 e RC3
    "73f13ac71c315bf836f1d629a17d0c5cbc14038ae674c3bc5d813a668d458a62",  # 5.9.5
    "72b0c2796fb51d83e6d81bde60787c46ad89ab1a766cf60083304f86eb26f5ea",  # 5.9.4
    "39e0a9451e6de6d5ed940dc56e22c0d810be820739608b3453e6071670b83c0b",  # 5.9.3
    "e3e2d6f6152a73503531673f5364491ff096cf4944eb01dafdd9eb705358ec3e",  # 5.9.2
    "e059423df5b341f7326209b9ee74d48e8a078c163d9966f6b8974dcdc3b4b980",
    "444a14c9d2d94d27f8909475320abdda5acdf94f75bbaf26de1534c0626ed237",
    "b56e6aed63f5788a2d3706f8222992abdb79c5b7edb1abfbab69cea9db56c6fb",
    "cfedc765d785e097fc621af9ccd4f96fc876907b4163b7c4c8560a8c6528d745",
    "417539592cd41f02048bee3fc5a533aabb10e14b832d1207c1403b27994f1f5d",
    "431f69684dac68c5a66ad37156a91ebb6e3023927315656327789a2bfb14713f",
}


def brain_parts(page):
    start = b'<script id="snapshot" type="application/json">'
    head, marker, body = page.partition(start)
    payload, end, tail = body.partition(b'</script>')
    if not marker or not end:
        return b'', b'', b''
    return head + marker, payload, end + tail


def brain_shell(head, tail):
    """Identidade pública da interface sem modo, repositório ou snapshot local."""
    head = re.sub(rb' data-repository="[\w.-]+/[\w.-]+"', b'', head, count=1)
    return sha256(head.replace(b'data-mode="demo"', b'data-mode="local"', 1) + tail).hexdigest()


def brain_snapshot_update(original, template):
    """Troque só a interface oficial. Nunca execute o HTML ou reindexe o projeto."""
    old_head, payload, old_tail = brain_parts(original)
    head, _, tail = brain_parts(template)
    previous, current = brain_shell(old_head, old_tail), brain_shell(head, tail)
    if not head or previous not in BRAIN_SHELLS | {current} or not payload or b'<' in payload:
        return None
    local_mode = b'data-mode="local"' in old_head
    try:
        snapshot = json.loads(payload)
    except (ValueError, RecursionError):
        return None
    if not isinstance(snapshot, dict) or snapshot.get("demo") is not (not local_mode):
        return None
    # build.py --local já gravou o repositório no snapshot. A interface
    # vigente não precisa de novo atributo nem de regravação.
    if local_mode and previous == current and b' data-repository=' not in old_head:
        return original
    if local_mode:
        head = head.replace(b'data-mode="demo"', b'data-mode="local"', 1)
    return head + payload + tail


def protect_local(path):
    """Salve regras do usuário após a exclusão padrão para manter exceções explícitas."""
    if not path.exists():
        atomic(path, PRIVATE_RULES, create=True)
        return
    prior = local(path).read_bytes()
    if prior.splitlines()[:1] == [b"*"]:
        return
    body = prior.removeprefix(b"\xef\xbb\xbf")
    merged = PRIVATE_RULES if body.replace(b"\r\n", b"\n") == OLD_RULES else PRIVATE_RULES + body
    if local(path).read_bytes() != prior:
        raise ValueError("Regras privadas mudaram. Revise .local/.gitignore antes de atualizar.")
    atomic(path, merged)


def private_status(root):
    """Inspeção local, sem retornar nomes privados e sem retirar arquivos do índice."""
    import subprocess
    if not (root/".git").exists():
        return {"git": "ausente"}
    try:
        result = subprocess.run(["git", "--no-optional-locks", "ls-files", "-z", "--", ".local/"],
                                cwd=root, timeout=5, capture_output=True,
                                env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")})
        if not result.returncode:
            n = result.stdout.count(b"\0")
            return {"rastreados": n, "aviso": "Revise os arquivos privados já rastreados antes de publicar." if n else ""}
    except (OSError, subprocess.TimeoutExpired):
        pass
    return {"git": "indisponível"}


def retirar_controle_551(root, baseline, created, preserved):
    """Remova só o controle conhecido da 5.5.1. Nunca carregue o script antigo."""
    from project_config import sem_duplicatas
    script = ".agents/tools/nome_agente.py"
    cfg = ".codex/hooks.json"
    digest = "e7da9796f65a4a49e8c3eef83d6c58846df8317443413e666711096273f3a0ef"
    if baseline.get(script) != digest:
        return
    commands = {"debf53ac9949f4f71e046eef66580c4a16b5a5ffd3ad6d941bb15e571f5f4cd0",
                "579af2447ad8a9b8a744d6cc853a544d0242646230309679410b7e3b2a05ff6b"}

    def official(item):
        if not isinstance(item, dict) or not isinstance(item.get("command"), str):
            return False
        cmd = item["command"]
        return (item == {"type": "command", "command": cmd, "timeout": 10}
                and sha256(cmd.encode()).hexdigest() in commands)

    path, tool = local(root / cfg), local(root / script)
    raw = path.read_bytes() if path.exists() else None
    remaining = raw
    if raw is not None:
        try:
            document = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=sem_duplicatas)
            events = document.get("hooks", {})
            groups = events.get("PreToolUse", [])
            if not isinstance(groups, list):
                raise ValueError
            changed = False
            for group in groups[:]:
                if (not isinstance(group, dict) or set(group) != {"matcher", "hooks"}
                        or group["matcher"] != "^(collaboration|multi_agent_v[12])?[.:]*spawn_agent$"
                        or not isinstance(group["hooks"], list)):
                    continue
                keep = [item for item in group["hooks"] if not official(item)]
                if len(keep) == len(group["hooks"]):
                    continue
                changed = True
                if keep:
                    group["hooks"] = keep
                else:
                    groups.remove(group)
        except (ValueError, AttributeError):
            return "Configuração personalizada ilegível. Revise .codex/hooks.json e o script da 5.5.1."
        if changed:
            if not groups:
                del events["PreToolUse"]
            if not events:
                del document["hooks"]
            remaining = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode() if document else None
            if local(path).read_bytes() != raw:
                raise ValueError("Configuração alterada durante a atualização.")
            if remaining is None:
                path.unlink()
            else:
                atomic(path, remaining)
            created.append(cfg)
    baseline.pop(cfg, None)
    baseline.pop(script, None)
    config = local(root / ".codex/config.toml")
    if tool.exists():
        if (sha256(tool.read_bytes()).hexdigest() != digest or b"nome_agente" in (remaining or b"")
                or (config.exists() and b"nome_agente" in config.read_bytes())):
            preserved.append(script)
            return "Script da 5.5.1 personalizado ou referenciado. Confira as regras locais preservadas."
        tool.unlink()
        created.append(script)


# As edições 5.9 inventariam apenas skills. Fixe o conjunto de metadados
# públicos na ordem abaixo para que um inventário editado no projeto não
# possa autorizar a substituição de conteúdo personalizado.
MIRROR_META = ("plugin.json", "mcp.json", "assets/perfil_icone_final.png",
               "assets/skills.json", "assets/inventory.json")
MIRROR_REPLACEMENTS = {
    "skills/criar-plugin-zaip/assets/worker.mjs": "skills/criar-plugin-zaip/assets/hostinger.mjs",
    "skills/criar-plugin-zaip/assets/wrangler.modelo.jsonc": "skills/criar-plugin-zaip/assets/hostinger.modelo.json",
}

MIRROR_BASES = {
    "964941f9ce355bb43ee977f8b99e574a65510262b0122321a9a5dacdb11a41b2",  # 6.3.0 r3 zaip-aios-plugin
    "9877a553099a071197992d837660b499393ff0e8b7e4e2ed63ba9c1deacb0b89",  # 6.3.0 r3 zaip-aios-plugin-mcp
    "935d306a0eab38ee86b8f0c9a3fd39771e8d697bf407ab6e3e3b59c9f612d7b1",  # 6.3.0 r3 zaip-aios-v6-3
    "6cb79d2b40de51400b8c8d562101f7c6f7f45132f7a2bf31c77c7bfb7efe5f5b",  # 6.3.0 r2 zaip-aios-plugin-mcp
    "e0782583d3a0833302cb368ef3402ae4282a9b60ba207ee5c2d2abd41cfeb47f",  # 6.3.0 r2 zaip-aios-plugin
    "07b79755a4398e536a989005f04b9dc17b636c3eef5e569f753661b49426872f",  # 6.3.0 r2 zaip-aios-v6-3
    "72efe9611565ba85531c7e828e81085ba84fbe599cfdca7fe7fe7c90877bcc41",  # 6.3.0 r1 zaip-aios-plugin-mcp
    "bf230150968592305708b46fe759b2c3ae59d8e3ee5667e54b14e9718843db1c",  # 6.3.0 r1 zaip-aios-plugin
    "0dc7d599dba59b557bc3a753b548fd372b7b792b553286b768970a531f67e37d",  # 6.3.0 r1 zaip-aios-v6-3
    "3a4fe38ae28ef27dfbb3c16bf19abd3d936e58259b18fa6d9d568904f2a3ae1b",  # 6.2.0 r3 zaip-aios-plugin
    "652ca798e621599f44a4968c98bafc64f76695ac19a0df7bf2e8f2fd5f4c5a74",  # 6.2.0 r3 zaip-aios-plugin-mcp
    "01d6627adca35e5eaece8ed4b4f718823bc698c4d15629347449abfa28492b98",  # 6.2.0 r3 zaip-aios-v6-2
    "576104e7306f4e193d9621df18c0e428763bac824dbfee5fe2cfc437194c1cb4",  # 6.2.0 r2 cadastro original
    "6c914f96cf53a713f36b14ea63776f4556a5b402871e924991df6d1b064e9f21",  # 6.2.0 r2 Codex CLI
    "913bfaf1ee59c12edc66f66c8c289ecf2e4ac85a2f184225be25d024c2d22a4b",  # 6.2.0 r2 portal
    "bd7199f1c676e33451c57100fa76e305b754ec25b1e223a8a1a0244b8ff1985d",  # 6.2.0 cadastro original
    "28c0f42dc20deb388152526c2c50f9f969eee560906ac4adae67b833af48dde2",  # 6.2.0 Codex CLI
    "d10468cecedddc192476e24b4d47ba09252acdc70e476a96c32950d9adb55e5e",  # 6.2.0 portal
    "4b6d000e6dfbf7801b0cf9e0b7e2849a6e12a4cd99d345db5afc43a9bfe89fef",  # ZAIP-AIOS v6.1 - cadastro original R3
    "a338179db26a7888f0db5d59531ba5aaa33c18960aeae897b8215a37b1def551",  # ZAIP-AIOS v6.1 - Codex CLI R3
    "9f55343ba0c2151a1b6409ddb6138ee8daaac70b27f9cebb3eab5b6e365e7ff7",  # ZAIP-AIOS v6.1 R3
    "86261a230148d3a6972b4f28b40ef6e988d5268f1bfa1f49998bcd985ada9f57",  # zaip-aios-v6-1-6.1.0-r2
    "3fef19121d6cd0b56ab2dee99148b59fbd2be4671968be526f52596e33835644",  # zaip-aios-plugin-mcp-6.1.0-r2
    "24d33214fd2feefc1cdc17d7235f04026fb88bc919b5ba19a2985c4596ba21b1",  # zaip-aios-v6-1-6.1.0
    "bbd7977bf010787fb3bc320780eb4a2a9d128e8ecfd64eef6519907c3a9bedfe",  # zaip-aios-plugin-mcp-6.1.0
    "4bf90ac18be3ad21e1de2122a8c5d05660bd7c512a79dbd6d9791f420e33f919",  # zaip-aios-6.1.0-codex
    "bd780480974913c4ea78617a459f5042327a70a76d8a7624e5cac3f0c9ed0a5d",  # CLI 6.1.0 R2
    "4068f5312c449dc727ec300c87eba162c6f9b832cec76564ada1f329879d3dc6",  # 6.0.1
    "e1597a0f90f7d40bd74ffccbb17340e5bc01eb098d8aa6951984e0c2deea7f43",  # 6.0.1
    "295f0873e266dbd6d191c1ba40e328ec33c2b4e4a8a08cba93ab47139edf5664",  # 6.0.1
    "348e30acf4fb99d62a59abb3008543a4c7acb623a16a94a2f2f6d767217bddee",  # 6.0.0 cadastro
    "57dc8cba3bf828299f4b1d18766f71e661f6440541d58dd531925620a4aa9435",  # 6.0.0 portal
    "aa1dfeb113f74b472d13172c76f5f6e4ab062c33d6903e36868dfde0cdaf70eb",  # 6.0.0 CLI R2
    "ae3c26cf18812811a0e2c32f3f0ef61dc3e73457bf92c3e641fbb09a1b9c1dc5",  # CLI 6.0.0 original
    "9d52fd90e7597d0c5d827fc2d2ea88e215c5d45822bb77c40a6b7a4bd5223451",  # 5.9.0 cadastro
    "5b01f5780e347afa50d45a5a1fe6dd05ceb4ddd75f33aded08ba9725be20c8d5",  # 5.9.0 CLI
    "5a071e028d1a171549c1516a59a5c4b81a43cd04c9930775f10b76b29857b6c4",  # 5.9.0 portal
    "c629810ca69ca6b0a43452a4a356eac781bd82108922160ce343601e3a1bc935",  # 5.9.1 cadastro
    "9090b2a2f094d5b911cd5fa25940c1985e36a422f3d51d3d342bb0db7457a6a8",  # 5.9.1 CLI
    "c0176154e829adc9983b15a4ec6cfba8537a2f22fa5b4fd126409316e80a124d",  # 5.9.1 portal
    "b478c38c031aa56c59c1677b8be3ec8a2c4ec64d6e77247392740a1119ae8928",  # 5.9.2 cadastro
    "eedb9f4dd9436416caf8d780b670f7458c92f7784618bbe9977b8a0f89e5870e",  # 5.9.2 CLI
    "775824e42670ee428f07beecd6a77e652e3616bd0b953a1a432afdb52f4a2c4b",  # 5.9.2 portal
    "4b13336f661d380db7ecfea2a291ce3debaa58ce218232312f3b7a5f99a26502",  # 5.9.3 cadastro
    "736afd6104a27c2b0bd05b6e7ef1c64668ff5c4c4968e3c559021c0cc04c9003",  # 5.9.3 CLI
    "1c70791330405fb0c11e6fdf75a889aade8993cb0a20b83f9f743dd61ea36022",  # 5.9.3 portal
    "77b39987d6d8de33adcecce294a1db1397a0e5bc3d116d02d4f3c97e467cf43a",  # 5.9.4 cadastro
    "be739b8f1576b965a67318b96fa43865c71b0262c1f32adb049f2d5bde1f3dc7",  # 5.9.4 CLI
    "f171b0edb11af744f96f7ca175a691854aca8ba3403c23305ef1e16dc5d13a1a",  # 5.9.4 portal
    "faf571ceb77fe2b6bb270234acb75122466662bbc0c7236807afc1ebb04e764a",  # 5.9.5 cadastro
    "8cf5d1b3415643ea97c329980bef283d4bfa642d14b62bdff9d48fc67a1447cf",  # 5.9.5 CLI
    "0c93e2a1227bcf7f2ca0847185a7c851d70569795b3ec507a5c33abf1354c662",  # 5.9.5 portal
    "1abfa898eea588c1b0ea19df3d6874a09b527c084b4e1a10f8bef833a5529a84",  # 5.9.6 cadastro
    "2f805845056b5aea6d383d2321df19b649a06999763e0df9a0c3f7daca30ece9",  # 5.9.6 CLI
    "fc868a8ac4ee83679fede534c935dd4fb7cc162e39fdaffc5402ed4980b9429f",  # 5.9.6 portal
    "2a21b19a5a954be81273c4958010b5fc447783afc7518d885aeec4f50bf0706b",  # 5.9.6-RC3 cadastro
    "13985fb80f4cb785ebd4f72a9b820934a052c0a2ea28a2c3b800be161b80bcfd",  # 5.9.6-RC3 CLI
    "a58a150f04e59cdf7eb608b69242f2046b5b9a5debc789841f28ef01949644c0",  # 5.9.6-RC3 portal
}


def mirror_directory(agents):
    """Localize apenas uma cópia do conjunto. Nunca misture duas origens."""
    nested = agents / "zaip-aios"
    markers = ("plugin.json", "assets/inventory.json", "assets/skills.json")
    if any(local(nested / name).exists() for name in markers):
        if any(local(agents / name).exists() for name in MIRROR_META):
            raise ValueError("Metadados duplicados em .agents e .agents/zaip-aios. Preserve e confira as duas cópias.")
        return nested
    if any(local(agents / name).exists() for name in markers):
        return agents
    return None


def mirror_manifest(data, *, nested):
    """Rebase só o caminho do onboarding, preservando a representação do pacote."""
    before, after = (b"./skills/", b"../skills/") if nested else (b"../skills/", b"./skills/")
    return re.sub(rb'("onboardingSkill"\s*:\s*")' + re.escape(before),
                  lambda m: m[1] + after, data, count=1)


def mirror_index(directory):
    from project_config import sem_duplicatas

    def load(name):
        return local(directory / name).read_bytes()

    meta = {name: load(name) for name in MIRROR_META}
    portable = meta.copy()
    if directory.name == "zaip-aios" and directory.parent.name == ".agents":
        portable["plugin.json"] = mirror_manifest(meta["plugin.json"], nested=False)
    identity = sha256(b"".join(sha256(data).digest() for data in portable.values())).hexdigest()
    manifest = json.loads(meta["plugin.json"], object_pairs_hook=sem_duplicatas)
    index = json.loads(meta["assets/inventory.json"], object_pairs_hook=sem_duplicatas)
    if not isinstance(manifest, dict) or not isinstance(index, dict) or not index:
        raise ValueError("Confira o manifesto e o inventário do espelho ZAIP-AIOS.")
    seen = set()
    for name, digest in index.items():
        if (not re.fullmatch(r"skills/(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+", name)
                or any(part in {".", ".."} or part.endswith(".") for part in name.split("/"))
                or name.casefold() in seen or not isinstance(digest, str)
                or not re.fullmatch("[a-f0-9]{64}", digest)):
            raise ValueError("Entrada inválida em assets/inventory.json.")
        seen.add(name.casefold())
    return manifest, identity, index, meta


def mirror_plan(root):
    """Compare apenas os destinos oficiais. Nunca interprete scripts do projeto."""
    agents = root / ".agents"
    previous_dir = mirror_directory(agents)
    if previous_dir is None:
        return {"estado": "ausente"}, []
    source = Path(__file__).resolve().parents[3]
    source_dir = mirror_directory(source) if source.name == ".agents" else source
    if source_dir is None:
        raise ValueError("Faltam os metadados da origem do espelho.")
    new, identity, index, meta = mirror_index(source_dir)
    try:
        old, previous, baseline, originals = mirror_index(previous_dir)
    except (OSError, ValueError, RecursionError) as exc:
        raise ValueError(f"Espelho incompleto em .agents. Confira os metadados do pacote. {exc}") from exc
    if previous not in MIRROR_BASES and previous != identity:
        raise ValueError("Metadados de .agents personalizados ou desconhecidos. Confira plugin.json, mcp.json e assets.")
    before, after = old.get("name"), new.get("name")
    series = ("zaip-aios-v5-9","zaip-aios-v6-0","zaip-aios-v6-1","zaip-aios-v6-2","zaip-aios-v6-3")
    if before != after and not (before in series and after in series[-2:] and series.index(before)<series.index(after)):
        raise ValueError("Edições diferentes no espelho e no instalador. Use o mesmo canal.")
    # Os cinco guias renomeados na revisão 2 ficam intactos, inclusive se
    # personalizados. Só os destinos numerados passam a ser gerenciados.
    guide = "skills/entender-projeto/assets/guide/"
    renamed = {guide + slug + ".md" for number, slug in (
        ("01", "workflow"), ("02", "agent-effort"), ("05", "decisions"),
        ("06", "curation"), ("08", "stack"))
        if f"{guide}R{number}-{slug}.md" in index}
    if "skills/gerenciar-regras/SKILL.md" in index:
        renamed.add("skills/gerenciar-politicas/SKILL.md")
    replaced = {old_name for old_name, new_name in MIRROR_REPLACEMENTS.items() if new_name in index}
    renamed.update(replaced)
    if baseline.keys() - index.keys() - renamed:
        raise ValueError("O espelho anterior inclui arquivos retirados. Preserve-os e revise o inventário.")
    changes = []
    for name, digest in index.items():
        target = local(agents / name)
        current = target.read_bytes() if target.exists() else None
        actual = sha256(current).hexdigest() if current is not None else None
        if actual == digest:
            continue
        if current is not None and actual != baseline.get(name):
            raise ValueError(f"Arquivo personalizado no espelho. Preserve e revise .agents/{name}.")
        fresh = local(source / name).read_bytes()
        if sha256(fresh).hexdigest() != digest:
            raise ValueError(f"Arquivo de origem divergente do inventário em {name}.")
        changes.append((target, current, fresh))
    # Retire apenas modelos oficiais intactos. Cópias personalizadas ficam fora do novo inventário.
    for name in sorted(replaced & (baseline.keys() - index.keys())):
        path = local(agents / name)
        if path.exists():
            data = path.read_bytes()
            if sha256(data).hexdigest() == baseline[name]:
                changes.append((path, data, None))
    # A skill antiga só sai após conferir o destino e a cópia gerenciada.
    retired = "skills/gerenciar-politicas/SKILL.md"
    if retired in baseline and retired not in index and "skills/gerenciar-regras/SKILL.md" in index:
        path = local(agents / retired)
        if path.exists():
            data = path.read_bytes()
            if sha256(data).hexdigest() != baseline[retired]:
                raise ValueError("Skill antiga personalizada. Preserve e revise gerenciar-politicas.")
            changes.append((path, data, None))
    # Grave os metadados por último. O inventário antigo continua a reconhecer
    # as versões anteriores durante a cópia dos arquivos geridos.
    destination = agents / "zaip-aios"
    meta["plugin.json"] = mirror_manifest(meta["plugin.json"], nested=True)
    moving = previous_dir != destination
    for name, data in meta.items():
        path = local(destination / name)
        if moving and path.exists():
            raise ValueError(f"Destino ocupado no espelho: {path.relative_to(root)}.")
        if moving or originals[name] != data:
            changes.append((path, None if moving else originals[name], data))
    if moving:
        changes.extend((agents / name, originals[name], None) for name in MIRROR_META)
    return dict(estado="atualizar" if changes else "conferido", anterior=old["version"],
                alvo=new["version"], arquivos=len(index) + len(meta), alteracoes=len(changes),
                mover_metadados=moving, destino=".agents/zaip-aios"), changes


def apply_mirror(root, changes, created):
    """Aplique sob a trava do setup. Recoloque só bytes desta execução em caso de falha."""
    saved = []
    try:
        for path, old, fresh in changes:
            local(path.parent, True).mkdir(parents=True, exist_ok=True)
            if (local(path).read_bytes() if path.exists() else None) != old:
                raise ValueError(f"O espelho mudou durante a atualização. Confira {path.relative_to(root)}.")
            if fresh is None:
                name = path.relative_to(root / ".agents").as_posix()
                target = root / ".agents/zaip-aios" / name
                if name == "skills/gerenciar-politicas/SKILL.md":
                    target = local(root / ".agents/skills/gerenciar-regras/SKILL.md")
                    if target.read_bytes() != (Path(__file__).resolve().parents[3] /
                                               "skills/gerenciar-regras/SKILL.md").read_bytes():
                        raise ValueError("Confira a nova skill de regras antes da migração.")
                elif name in MIRROR_REPLACEMENTS:
                    replacement = MIRROR_REPLACEMENTS[name]
                    installed = local(root / ".agents" / replacement)
                    source = local(Path(__file__).resolve().parents[3] / replacement)
                    if installed.read_bytes() != source.read_bytes():
                        raise ValueError("Confira o novo modelo da Hostinger antes de retirar o antigo.")
                elif name not in MIRROR_META or not any(p == target and local(p).read_bytes() == data
                                                        for p, _, data in saved):
                    raise ValueError("Confira a cópia dos metadados antes da retirada da origem.")
                path.unlink()
            else:
                atomic(path, fresh, create=old is None)
            saved.append((path, old, fresh))
        for path, _, fresh in saved:
            if (local(path).read_bytes() if path.exists() else None) != fresh:
                raise ValueError(f"Falha ao atualizar o espelho em {path.relative_to(root)}.")
    except BaseException:
        for path, old, fresh in reversed(saved):
            if fresh is None:
                if not local(path).exists():
                    atomic(path, old, create=True)
            elif local(path).exists() and path.read_bytes() == fresh:
                if old is None:
                    path.unlink()
                else:
                    atomic(path, old)
        raise
    if any(fresh is None for _, _, fresh in saved):
        legacy = local(root / ".agents/assets", True)
        if legacy.is_dir() and not any(legacy.iterdir()):
            legacy.rmdir()
    created.extend(path.relative_to(root).as_posix() for path, _, fresh in saved if fresh is not None)


def search_targets(agents):
    directory = Path(__file__).parent
    names = ("zaip.py", "buscar.py", "busca_motor.py", "busca.json", "limites.py", "confianca.py", "semantica.py",
             "organograma.json", "calibrar_esforco.py", "otimizar.py", "trilha.py", "journeys.py", "guias.jsonl",
             "resumo_decisoes.py",
             "context_gate.py", "metrics630.py", "work_layout.py", "knowledge.py", "retrieval.py", "search_records.py", "decisions.py", "policies.py", "effects.py", "approval.py", "curation.py", "work_guard.py", "brief.py", "planning.py", "acceptance.py", "documents.py", "storage.py", "meeting_sources.py", "minutes.py", "meetings.py", "pending_items.py", "priorities.py", "curators.py", "resolve_batch.py", "history_manual.py", "consolidation.py", "archive_history.py", "history_read.py", "analysis.py", "meeting_analysis.py", "migration_analyses.py", "context_layout.py", "migration_plan.py", "migration_convert.py", "migration.py", "migration_views.py", "promotion.py", "rule_review.py")
    return {agents / "tools" / name:
            (directory / ("calibrar_local.py" if name == "calibrar_esforco.py" else name)).read_bytes()
            for name in names}


def project(path):
    if ".." in path.parts:
        raise ValueError("Indique a raiz sem atalhos.")
    root = local(path.absolute(), True).resolve(strict=True)
    home = Path.home().resolve()
    profiles = [(home / ".codex").resolve(), Path(os.getenv("CODEX_HOME") or home / ".codex").resolve()]
    if (root.parent == root or home.is_relative_to(root) or root.name == ".local"
            or any(root.is_relative_to(p) or p.is_relative_to(root) for p in profiles)
            or any(part.lower() in {".git", ".codex", ".agents"} for part in root.parts)):
        raise ValueError("Use a pasta do projeto fora do perfil global e das pastas de configuração.")
    if local(root / "AGENTS.override.md").exists():
        raise ValueError("AGENTS.override.md ativo. Preserve as instruções da equipe.")
    local(root / ".local", True)
    local(root / ".local/.gitignore")
    return root


def snapshot(root):
    """Registre metadados locais sem abrir o conteúdo de memórias ou configurações."""
    records = []
    def visit(path, directory):
        local(path, directory)
        info = path.stat()
        if (directory and path.is_mount()) or path.name.lower() == ".git":
            raise ValueError(f"Repositório ou volume independente em {path}.")
        records.append((path.relative_to(root).as_posix(), info.st_dev, info.st_ino,
                        info.st_mode, info.st_size, info.st_mtime_ns))
        if directory:
            for child in sorted(path.iterdir()):
                visit(child, stat.S_ISDIR(child.lstat().st_mode))
    names = []
    for name, directory in ITEMS.items():
        path = local(root / name, directory)
        if path.exists():
            names.append(name)
            visit(path, directory)
    return names, records


def revision(root, options):
    names, records = snapshot(root)
    digest = sha256(json.dumps([str(root), options, records], sort_keys=True).encode()).hexdigest()
    return names, digest


def personal_guide(data):
    """Aceite só instruções UTF-8 sem vestígios de um bloco gerenciado."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return False
    return "\x00" not in text and not re.search(r"zaip-aios\s*:\s*projeto\b", text, re.I)


def preview(root, options):
    names, digest = revision(root, options)
    if (names == ["AGENTS.md"] and not local(root / "AGENTS.override.md").exists()
            and personal_guide(local(root / names[0]).read_bytes())):
        # A operação limpa continua exigindo a confirmação específica da prévia.
        merge = True
    else:
        merge = False
    base = local(root / ARCHIVES, True)
    index = 1
    while local(base / f"{digest[:12]}-{index}", True).exists():
        index += 1
    dest = f"{ARCHIVES}/{digest[:12]}-{index}"
    return dict(projeto=str(root), somente_leitura=True, destinos=list(ITEMS),
                criar_se_ausente=".local/.gitignore",
                existentes=names, preservar_agents=merge, backup=dest if names else None,
                confirmacao=sha256((digest + dest).encode()).hexdigest() if names else None,
                aviso=("A instalação preserva AGENTS.md e acrescenta somente o bloco ZAIP-AIOS. "
                       if merge else "") + "A instalação limpa arquiva os itens existentes por inteiro, incluindo regras, "
                      "memórias e configurações locais. Eles deixam de ficar ativos. "
                      "Preserve o backup em sigilo. A atualização mantém os dados no projeto.")


def move(source, target):
    local(source, source.is_dir())
    if os.path.lexists(target):
        raise ValueError(f"Destino já ocupado: {target}")
    local(target.parent, True).mkdir(parents=True, exist_ok=True)
    source.rename(target)


def idle(root):
    # No Windows, arquivos abertos impedem renomear os diretórios. Só faça a
    # troca com a equipe sem escritores e interrompa se existir uma trava ativa.
    with ExitStack() as locks:
        for name in (LOCK, BACKLOG, ".local/zaip-aios/dashboard.lock", ".agents/tools/fila.lock",
                     ".agents/tools/queue.lock", ".agents/tools/backlog.lock", ".agents/dashboard/write.lock"):
            if local(root / name).exists():
                locks.enter_context(exclusive(root, name))
        for path in (root / ".agents/memories/tasks").glob("*.json"):
            if json.loads(local(path).read_bytes()).get("estado") == "Em execução":
                raise ValueError("Conclua ou pause o trabalho ativo da fila antes da instalação limpa.")
        for name in (".local/zaip-aios/dashboard/executor.json", ".agents/dashboard/executor.json"):
            if local(root / name).exists():
                raise ValueError("Revise o executor e preserve seus controles antes de reinstalar.")


def clean(root, options, plan, token, install):
    if not plan["existentes"] or token != plan["confirmacao"]:
        raise ValueError("Revise a prévia da instalação limpa e confirme os itens atuais.")
    idle(root)
    private = local(root / ".local", True)
    private.mkdir(mode=0o700, exist_ok=True)
    ignore = local(private / ".gitignore")
    if not ignore.exists():
        with ignore.open("xb") as out:
            out.write(PRIVATE_RULES)
    base = local(root / ARCHIVES, True)
    base.mkdir(mode=0o700, exist_ok=True)
    archive = local(root / plan["backup"], True)
    if preview(root, options) != plan:
        raise ValueError("Projeto alterado. Gere outra prévia.")
    archive.mkdir(mode=0o700)
    with (archive / ".gitignore").open("xb") as out:
        out.write(b"*\n")
    old, new = archive / "anterior", archive / "nova"
    old.mkdir()
    new.mkdir()
    with (archive / "plano.json").open("x", encoding="utf8") as out:
        json.dump({"projeto": str(root), "anteriores": plan["existentes"], "novos": list(ITEMS)}, out)
    # Validar e montar antes de tocar nos originais. Só publicar entradas próprias.
    result = install(new)
    if result["pendencias"] or result["perfis_pendentes"] or snapshot(new)[0] != list(ITEMS):
        raise ValueError(f"Instalação incompleta. Originais preservados. Ensaio em {archive}.")
    idle(root)
    names, digest = revision(root, options)
    if sha256((digest + plan["backup"]).encode()).hexdigest() != token:
        raise ValueError("O projeto mudou desde a prévia. Originais preservados.")
    done = []
    try:
        for source, target, entries in ((root, old, names), (new, root, ITEMS)):
            for name in entries:
                move(source / name, target / name)
                done.append((target / name, source / name))
        # A impressão digital e o painel dependem do caminho definitivo.
        import admin
        admin.render(root, version=result["versao_plugin"])
    except BaseException as exc:
        pending = []
        for source, target in reversed(done):
            try:
                move(source, target)
            except (OSError, ValueError):
                pending.append(str(source))
        status = f"Revisão manual necessária em {pending}" if pending else "Originais restaurados"
        raise ValueError(f"{status}. Plano em {archive}. Causa: {exc}") from exc
    result.update(backup=str(old), arquivados=names)
    return result


def sync_local_brain(root):
    """Só a distribuição em uso fornece código. O projeto fornece os documentos."""
    import subprocess
    page = local(root / ".agents/brain/index.html").read_bytes()
    head, payload, tail = brain_parts(page)
    if b'data-mode="local"' not in head:
        return False
    assets = Path(__file__).resolve().parent.parent / "assets/frontends/brain"
    public, _, end = brain_parts((assets / "index.html").read_bytes())
    if brain_shell(head, tail) != brain_shell(public, end) or json.loads(payload).get("demo") is not False:
        raise ValueError("Confira a interface do Brain local antes de sincronizar.")
    # Evite importar build, chronology ou ferramentas de um projeto de destino.
    program = """
from pathlib import Path
import sys
scripts, assets, root = map(Path, sys.argv[1:])
sys.path[:0] = [str(scripts), str(assets)]
import metrics630, dashboard, brain_index
from task_queue import exclusive, BACKLOG
brain_index.SOURCE = root / '.agents'
import build
with exclusive(root, BACKLOG):
    metrics630.publish_pair(root, lambda stage: build.build(local=True, target=stage, paired=True),
                            dashboard.publish)
"""
    job = subprocess.run([sys.executable, "-I", "-B", "-c", program, str(Path(__file__).resolve().parent),
                          str(assets), str(root)], capture_output=True)
    if job.returncode:
        raise ValueError("Falha na sincronização. Confira os registros e execute zaip.py paineis.")
    return True


def verify(args, result):
    from confianca import diagnosticar
    result["privacidade_local"] = private_status(args.projeto)
    result["confianca"] = diagnosticar(args.projeto)
    result["python"] = ".".join(map(str, sys.version_info[:3]))
    result["nomes_agentes"] = "Use a chamada calibrada sem hooks. Confira o perfil e o título retornados."
    if result.get("somente_leitura"):
        result.update(checkup="local", conversas=0, delegacoes=0)
        return
    if result["perfis_pendentes"] or result["pendencias"]:
        result["checkup"] = "Resolva os conflitos indicados antes de verificar a instalação."
        return
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "validar-instalacao-zaip-aios/scripts"))
    try:
        from checkup import inspect, message
        if args.atualizar and result.get("ativo") and ".agents/brain/index.html" not in result.get("preservados", []):
            result["paineis_sincronizados"] = sync_local_brain(args.projeto.resolve())
        score, errors = inspect(args.projeto, panel=True)
        result["nota"] = score
        result["checkup"] = message(score, errors)
        result["pendencias"].extend(errors)
    except (OSError, ValueError) as exc:
        result["checkup"] = f"Instalação aplicada. Falha ao verificar ou registrar a nota local — {exc}"
        result["pendencias"].append(result["checkup"])


def prepare(args, proposal, setup):
    root = project(args.projeto)
    prefs = json.loads(args.preferencias)
    from registro_instalacao import package_version
    from velocidade import KEY, permission, plan_speed
    fast = None if args.allow_fast is None else args.allow_fast == "true"
    route = args.orchestration
    options = [args.perfil, prefs, package_version(), fast, route]
    if args.painel and not args.atualizar:
        raise ValueError("A proposta do painel exige atualização.")
    if args.atualizar:
        mirror, changes = mirror_plan(root)
        if not args.aplicar:
            from project_config import ARQUIVO, ROUTES, carregar, inicial
            config = local(root / ARQUIVO)
            current = carregar(config.read_bytes(), migrate=True) if config.exists() else inicial()
            desired = current["allow_fast"] if fast is None else fast
            route = route or current["orchestration"]
            if proposal is not None:
                if fast is not None or args.orchestration is not None:
                    raise ValueError("Não combine proposta e opções de velocidade ou orquestração.")
                desired = permission(proposal, desired)
                route = proposal.get("orchestration", route)
                if route not in ROUTES or type(desired) is not bool:
                    raise ValueError("Confira orchestration e allow-fast-mode-via-chat na proposta.")
            plan_speed(root, desired)
            from task_queue import control_moves
            from migration_analyses import migrate as migrate_analyses
            from context_layout import migrate as migrate_layout
            controls = {source.relative_to(root).as_posix(): dest.relative_to(root).as_posix()
                        for source, dest in control_moves(root / ".agents").items()}
            return dict(somente_leitura=True, projeto=str(root), controles=controls, contexto=migrate_layout(root), analises=migrate_analyses(root), destinos=list(ITEMS), **{KEY: desired}, orchestration=route,
                        criar_se_ausente=".local/.gitignore", espelho=mirror,
                        operacao="Atualizar componentes do ZAIP-AIOS sem arquivar pastas.")
        if not local(root / ".agents/zaip-aios/version.md").exists():
            raise ValueError("Falta o registro da instalação. Confira a prévia antes de instalar.")
        result = setup(root, prefs, args.perfil, proposal, fast=fast, orchestration=route,
                       mirror=changes if mirror["estado"] != "ausente" else None)
        if changes:
            mirror["estado"] = "pendente" if result["pendencias"] or result["perfis_pendentes"] else "atualizado"
        return dict(result, espelho=mirror)
    plan = preview(root, options)
    if not args.aplicar:
        return dict(plan, **{KEY: permission({}) if fast is None else fast}, orchestration=route or "Executive")
    if args.limpa:
        return clean(root, options, plan, args.limpa, lambda path: setup(path, prefs, args.perfil, fast=fast, orchestration=route))
    if plan["existentes"] and not plan["preservar_agents"]:
        raise ValueError("Itens existentes. Use --atualizar ou confirme a prévia com --limpa CÓDIGO.")
    return setup(root, prefs, args.perfil, fast=fast, orchestration=route)

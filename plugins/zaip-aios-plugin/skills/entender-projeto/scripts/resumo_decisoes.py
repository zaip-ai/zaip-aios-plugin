"""Selecione aprovações sem executar código do projeto nem abrir originais."""
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

AREAS = ("business", "product", "technology", "growth", "finance", "operations")


def instant(value):
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if moment.tzinfo is None:
        raise ValueError("instante sem fuso")
    return moment.astimezone(timezone.utc)


def validity(row, now):
    state = row["validity"]
    if row["status"] != "approved" or state in ("inactive", "revoked", "superseded"):
        return state if row["status"] == "approved" else "inactive"
    if row.get("expires_at") and instant(row["expires_at"]) <= now:
        return "expired"
    return "scheduled" if instant(row["effective_at"]) > now else "active"


def approvals(row, now):
    history = row.get("history", [])
    if not isinstance(history, list):
        raise ValueError("histórico inválido")
    events = [e for e in history if e["action"] == "approve"]
    if not events and row["status"] == "approved":
        events = [dict(at=row["approved_at"], by=row["approved_by"])]
    seen = set()
    for e in events:
        stamp = instant(e["at"])
        if not isinstance(e["by"], str) or not e["by"].strip() or stamp > now or stamp in seen:
            raise ValueError("aprovação ambígua")
        seen.add(stamp)
    return seen


def report(project, area=None, start=None, end=None, limit=5, zone=None):
    base = project.resolve() / ".agents" / "decisions"
    if base.resolve() != base or not base.is_dir():
        raise ValueError("Acervo de decisões ausente ou redirecionado.")
    now = datetime.now(timezone.utc)
    warnings, rows, duplicates = [], {}, set()
    for owner in (area,) if area else AREAS:
        folder = base / owner
        try:
            if folder.resolve() != folder:
                raise ValueError()
            files = sorted(folder.iterdir())
        except (OSError, ValueError):
            warnings.append(f"{owner} indisponível")
            continue
        for path in files:
            if path.suffix != ".json":
                continue
            ref = path.relative_to(project.resolve()).as_posix()
            try:
                if path.resolve() != path or not path.is_file():
                    raise ValueError()
                r = json.loads(path.read_bytes())
                if r["kind"] != "decisions" or r["area"] != owner or r["id"] != path.stem:
                    raise ValueError()
                key = r["id"]
                if key in rows:
                    duplicates.add(key)
                    warnings.append(f"ID duplicado em {ref}")
                    continue
                times = approvals(r, now)
                rows[key] = [dict(id=key, area=owner, titulo=r["title"], fonte=ref,
                                  aprovacao=t, vigencia=validity(r, now)) for t in times]
            except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
                warnings.append(f"Verificar {ref}")
    selected = []
    for key, entries in rows.items():
        if key in duplicates:
            continue
        for entry in entries:
            day = entry["aprovacao"].astimezone(zone).date()
            if (not start or day >= start) and (not end or day <= end):
                selected.append(entry)
    selected.sort(key=lambda item: item["aprovacao"], reverse=True)
    result = selected[:limit] if limit else selected
    for entry in result:
        entry["aprovacao"] = entry["aprovacao"].astimezone(zone).isoformat()
    return dict(eventos=len(selected), decisoes=len({e["id"] for e in selected}),
                exibidos=result, avisos=warnings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projeto", type=Path, required=True)
    parser.add_argument("--area", choices=AREAS)
    parser.add_argument("--inicio", type=date.fromisoformat)
    parser.add_argument("--fim", type=date.fromisoformat)
    parser.add_argument("--limite", type=int, default=5, help="Zero mostra todos.")
    parser.add_argument("--fuso", help="Fuso IANA, por padrão o do computador.")
    args = parser.parse_args()
    if args.limite < 0 or (args.inicio and args.fim and args.inicio > args.fim):
        parser.error("Verifique o limite e a ordem das datas.")
    try:
        tz = ZoneInfo(args.fuso) if args.fuso else None
        print(json.dumps(report(args.projeto, args.area, args.inicio, args.fim, args.limite, tz),
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, ZoneInfoNotFoundError) as exc:
        parser.error(str(exc))

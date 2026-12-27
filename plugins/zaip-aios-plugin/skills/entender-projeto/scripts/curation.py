"""Operações locais de curadoria. O objeto JSON de entrada vem por stdin."""
import argparse
import json
from pathlib import Path
import sys

from project_config import consultar
from task_queue import exclusive, BACKLOG
from work_layout import unique, migration_guard

COMMANDS = ["resultados-analises","comparar-analises","revisar-resultado","analisar","importar-derivado","classificar","relacoes","previa-contexto","promover-contexto","avisos","previa-vinculo","vincular-work","original",
            "prever-migracao", "migrar", "reindexar", "validar", "propor", "previa", "decidir", "reconciliar", "planejar", "reagrupar",
            "detalhar", "salvar-detalhes", "aceite", "resultado", "armazenamento", "configurar-drive",
            "localizar", "referenciar", "consultar", "capacidades",
            "configurar-reunioes", "localizar-reunioes", "origem", "sintese", "reuniao", "pendencias", "escala", "configurar-escala", "rotina", "responder",
            "diagnosticar-historico", "consolidar", "arquivar", "restaurar-historico", "resumos", "conferir-historico"]


def dispatch(root, command, payload):
    if command == "revisar-resultado":
        from analysis import review_item
        return review_item(root, **payload)
    if command == "comparar-analises":
        from analysis import compare_analyses
        return compare_analyses(root, **payload)
    if command == "resultados-analises":
        from analysis import results
        return results(root, **payload)
    if command == "analisar":
        from analysis import analyze
        return analyze(root, **payload)
    from knowledge import save, validate
    from decisions import proposal, links
    import approval, promotion
    if command=="relacoes":
        return links(root,**payload)
    if command=="previa-contexto":
        return promotion.preview(root,**payload)
    if command=="avisos":
        return promotion.notices(root,**payload)
    if command=="previa-vinculo":
        return promotion.link_preview(root,**payload)
    if command == "prever-migracao":
        import migration_plan
        return migration_plan.diagnose(root)
    if command == "validar":
        return validate(root)
    if command == "previa":
        return approval.preview(root, **payload)
    import planning, brief, acceptance
    if command == "planejar":
        return planning.plan(root, **payload)
    if command == "detalhar":
        return brief.preview(root, **payload)
    if command == "aceite":
        return acceptance.criteria(root, **payload)
    import storage, documents, meeting_sources, minutes
    if command=="original":
        return documents.original(root,**payload)
    if command=="classificar":
        return minutes.classify(**payload)
    if command == "localizar-reunioes":
        return meeting_sources.discover(root, **payload)
    if command == "origem":
        return meeting_sources.inspect_source(root, **payload)
    if command == "sintese":
        return minutes.brief(**payload)
    if command == "armazenamento":
        return storage.settings(root)
    if command == "localizar":
        return documents.locate(root, **payload)
    if command == "consultar":
        return documents.consult(root, **payload)
    if command == "capacidades":
        return documents.capabilities(**payload)
    import curators, priorities, resolve_batch
    if command in ("resumos","conferir-historico"):
        import history_read
        return (history_read.summaries if command=="resumos" else history_read.verify_archive)(root, **payload)
    if command == "diagnosticar-historico":
        import history_manual
        return history_manual.diagnose(root, **payload)
    if command == "pendencias":
        return priorities.digest(root, **payload)
    if command == "escala":
        rules=curators.settings(root)
        return dict(rules=rules, revision=curators.revision(rules))
    if command == "rotina":
        return curators.routine(root)
    if not consultar(root)["ativo"]:
        raise ValueError("Projeto pausado")
    if command!="migrar":
        migration_guard(root)
    if command == "importar-derivado":
        from knowledge import DERIVED
        row = payload.get("row")
        if (set(payload) != {"row", "authorized"} or payload["authorized"] is not True
                or not isinstance(row, dict) or row.get("kind") not in DERIVED):
            raise ValueError("Confirme a importação de um derivado vinculado a uma análise")
        with exclusive(root, BACKLOG):
            if not consultar(root)["ativo"]:
                raise ValueError("Projeto pausado")
            path = save(root, row)
        return dict(id=row["id"], kind=row["kind"], analysis_id=row["analysis_id"],
                    path=path.relative_to(root).as_posix())
    if command=="promover-contexto":
        return promotion.promote(root,**payload)
    if command=="vincular-work":
        return promotion.link(root,**payload)
    if command == "migrar":
        import migration
        return migration.run(root, **payload)
    if command == "reindexar":
        import migration_views
        return migration_views.refresh(root, **payload)
    if command in ("consolidar", "arquivar", "restaurar-historico"):
        import consolidation, archive_history, history_manual
        history_manual.ensure_manual(payload.get("manual"))
        operation={"consolidar":consolidation.consolidate,"arquivar":archive_history.archive,
                   "restaurar-historico":archive_history.restore}[command]
        return operation(root, **payload)
    if command == "configurar-escala":
        return curators.configure(root, **payload)
    if command == "responder":
        return resolve_batch.resolve(root, **payload)
    if command == "configurar-reunioes":
        return meeting_sources.config(root, **payload)
    if command == "reuniao":
        import meetings
        return meetings.process(root, **payload)
    if command == "configurar-drive":
        return storage.settings(root, **payload)
    if command == "referenciar":
        return documents.reference(root, **payload)
    if command == "reagrupar":
        return planning.regroup(root, **payload)
    if command == "salvar-detalhes":
        return brief.update(root, **payload)
    if command == "resultado":
        return acceptance.outcome(root, **payload)
    if command == "propor":
        row = proposal(**payload)
        with exclusive(root, BACKLOG):
            save(root, row)
        return dict(id=row["id"], status=row["status"])
    if command == "decidir":
        return approval.apply(root, **payload)
    if command == "reconciliar":
        return approval.reconcile(root, **payload)
    raise ValueError("Operação desconhecida")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=COMMANDS)
    opt = cli.parse_args()
    try:
        root = Path.cwd().resolve()
        folder = Path(__file__).resolve().parent
        if folder.parts[-2:] == (".agents", "tools") and folder.parents[1] != root:
            raise ValueError("Execute na raiz do projeto")
        request = {} if opt.command == "validar" else json.load(sys.stdin, object_pairs_hook=unique)
        if not isinstance(request, dict):
            raise ValueError("Informe objeto JSON")
        print(json.dumps(dispatch(root, opt.command, request), ensure_ascii=False))
    except (ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
        cli.exit(1, f"Curadoria interrompida. {exc}\n")


if __name__ == "__main__":
    main()

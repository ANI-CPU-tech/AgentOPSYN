from django.db import migrations

from agent.runner import create_tables

TABLES = ("checkpoint_writes", "checkpoint_blobs", "checkpoints", "checkpoint_migrations")


class Migration(migrations.Migration):
    """LangGraph's own tables for saved progress."""

    # LangGraph builds its indexes in a way that cannot run in a transaction.
    atomic = False

    dependencies = [("agent", "0003_agentrun_llmusage_runstep_and_more")]

    operations = [
        migrations.RunPython(
            lambda apps, editor: create_tables(),
            lambda apps, editor: [
                editor.execute(f"DROP TABLE IF EXISTS {name}") for name in TABLES
            ],
        )
    ]

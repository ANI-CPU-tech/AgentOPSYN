from django.db import migrations

SQL = """
CREATE OR REPLACE FUNCTION opsyn_refuse_audit_change() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'Audit records cannot be changed or deleted.';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER audit_entry_append_only
    BEFORE UPDATE OR DELETE ON gateway_auditentry
    FOR EACH ROW EXECUTE FUNCTION opsyn_refuse_audit_change();

CREATE TRIGGER audit_entry_no_truncate
    BEFORE TRUNCATE ON gateway_auditentry
    FOR EACH STATEMENT EXECUTE FUNCTION opsyn_refuse_audit_change();

CREATE TRIGGER approval_audit_append_only
    BEFORE UPDATE OR DELETE ON approvals_auditlog
    FOR EACH ROW EXECUTE FUNCTION opsyn_refuse_audit_change();

CREATE TRIGGER approval_audit_no_truncate
    BEFORE TRUNCATE ON approvals_auditlog
    FOR EACH STATEMENT EXECUTE FUNCTION opsyn_refuse_audit_change();
"""

REVERSE = """
DROP TRIGGER approval_audit_no_truncate ON approvals_auditlog;
DROP TRIGGER approval_audit_append_only ON approvals_auditlog;
DROP TRIGGER audit_entry_no_truncate ON gateway_auditentry;
DROP TRIGGER audit_entry_append_only ON gateway_auditentry;
DROP FUNCTION opsyn_refuse_audit_change();
"""


class Migration(migrations.Migration):
    dependencies = [
        ("gateway", "0001_initial"),
        ("approvals", "0002_alter_auditlog_action_alter_auditlog_actor_and_more"),
    ]

    operations = [migrations.RunSQL(SQL, REVERSE)]

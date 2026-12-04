# Decides if a tool call may run. The AI never decides this.
package agentopsyn.gateway

import rego.v1

default decision := {"decision": "deny", "reason": "No rule allows this call."}

roles := {"admin", "engineer", "viewer"}

blocked contains "This server is turned off." if input.server.enabled != true

blocked contains "An admin has not allowed this tool." if input.tool.allowed != true

blocked contains "This tool must be reviewed by an admin." if input.tool.status != "reviewed"

blocked contains "Unknown role." if not input.user.role in roles

blocked contains "The user and server are in different organizations." if {
	input.user.org_id != input.server.org_id
}

blocked contains "Unknown risk tier." if not valid_tier

valid_tier if input.tool.risk_tier in {0, 1, 2, 3}

# A missing field must block, not slip past the rules above.
blocked contains "Incomplete request." if not complete

# The AI investigates with read-only calls, even if a later rule allows more.
blocked contains "Only read-only tools may be used here." if {
	input.read_only == true
	tier != 0
}

# An approval is one person's, for one exact tool and one exact payload.
blocked contains "Incomplete approval." if {
	input.approved == true
	not approval_complete
}

blocked contains "An approval is not valid here." if {
	input.approved == true
	input.approval.approver_id != input.user.id
}

blocked contains "An approval is not exact." if {
	input.approved == true
	input.approval.exact != true
}

blocked contains "An approval needs an execution key." if {
	input.approved == true
	not is_string(input.approval.execution_key)
}

complete if {
	is_boolean(input.read_only)
	is_boolean(input.approved)
	is_boolean(input.server.enabled)
	is_boolean(input.tool.allowed)
	is_string(input.tool.status)
	is_string(input.user.id)
	is_string(input.user.role)
	is_string(input.user.org_id)
	is_string(input.server.org_id)
	is_boolean(input.tool.destructive_hint)
}

approval_complete if {
	is_string(input.approval.action_id)
	is_string(input.approval.approver_id)
	is_string(input.approval.execution_key)
	is_boolean(input.approval.exact)
}

# A server that calls its own tool destructive is never treated as read-only.
tier := 2 if {
	input.tool.risk_tier == 0
	input.tool.destructive_hint == true
} else := input.tool.risk_tier

decision := {"decision": "deny", "reason": concat(" ", sort(blocked))} if count(blocked) > 0

decision := {"decision": "allow", "reason": "Read-only tool."} if {
	count(blocked) == 0
	tier == 0
}

# Only a person's exact approval allows a change. The gateway also checks the
# action in the database; this rule prevents a bypass in the policy layer.
decision := {"decision": "allow", "reason": "Approved by a person."} if {
	count(blocked) == 0
	tier > 0
	input.approved == true
}

decision := {"decision": "needs_approval", "reason": "This tool can change things, so a person must approve it."} if {
	count(blocked) == 0
	tier > 0
	input.approved != true
}

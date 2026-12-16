package agentopsyn.gateway_test

import rego.v1

import data.agentopsyn.gateway

base := {
	"read_only": false,
	"approved": false,
	"approval": {},
	"user": {"id": "u1", "role": "engineer", "org_id": "o1"},
	"server": {"enabled": true, "org_id": "o1"},
	"tool": {"allowed": true, "status": "reviewed", "risk_tier": 0, "destructive_hint": false, "read_only_hint": false},
	"grant": "none",
}

# A tool nobody has reviewed yet, as a server first offers it.
fresh := json.patch(base, [
	{"op": "replace", "path": "/tool/allowed", "value": false},
	{"op": "replace", "path": "/tool/status", "value": "new"},
	{"op": "replace", "path": "/tool/risk_tier", "value": 3},
])

fresh_read := json.patch(fresh, [
	{"op": "replace", "path": "/read_only", "value": true},
	{"op": "replace", "path": "/tool/read_only_hint", "value": true},
])

approval := {
	"action_id": "a1",
	"approver_id": "u1",
	"execution_key": "k1",
	"exact": true,
}

with_patch(path, value) := json.patch(base, [{"op": "replace", "path": path, "value": value}])

without(path) := json.remove(base, [path])

result(i) := d if d := gateway.decision.decision with input as i

test_read_only_allowed if result(base) == "allow"

test_viewer_may_read if result(with_patch("/user/role", "viewer")) == "allow"

test_tiers_need_approval if {
	every t in [1, 2, 3] { result(with_patch("/tool/risk_tier", t)) == "needs_approval" }
}

test_bad_tier_denied if {
	every t in [-1, 4, "0", null] { result(with_patch("/tool/risk_tier", t)) == "deny" }
}

test_destructive_is_not_read_only if result(with_patch("/tool/destructive_hint", true)) == "needs_approval"

test_not_allowed_denied if result(with_patch("/tool/allowed", false)) == "deny"

test_changed_denied if result(with_patch("/tool/status", "changed")) == "deny"

test_disabled_denied if result(with_patch("/server/enabled", false)) == "deny"

test_other_org_denied if result(with_patch("/server/org_id", "o2")) == "deny"

test_unknown_role_denied if result(with_patch("/user/role", "root")) == "deny"

test_empty_denied if result({}) == "deny"

test_missing_fields_denied if {
	every p in ["/read_only", "/approved", "/user/id", "/user/role", "/user/org_id", "/server/org_id", "/server/enabled", "/tool/allowed", "/tool/status", "/tool/risk_tier", "/tool/destructive_hint", "/tool/read_only_hint", "/grant"] {
		result(without(p)) == "deny"
	}
}

test_approval_without_details_denied if {
	result(object.union(with_patch("/tool/risk_tier", 2), {"approved": true})) == "deny"
}

test_exact_approval_allows_a_change if {
	result(object.union(with_patch("/tool/risk_tier", 2), {"approved": true, "approval": approval})) == "allow"
}

test_approval_for_someone_else_denied if {
	result(object.union(with_patch("/tool/risk_tier", 2), {
		"approved": true,
		"approval": object.union(approval, {"approver_id": "u2"}),
	})) == "deny"
}

test_approval_must_be_exact if {
	result(object.union(with_patch("/tool/risk_tier", 2), {
		"approved": true,
		"approval": object.union(approval, {"exact": false}),
	})) == "deny"
}

test_approval_needs_execution_key if {
	result(object.union(with_patch("/tool/risk_tier", 2), {
		"approved": true,
		"approval": object.remove(approval, ["execution_key"]),
	})) == "deny"
}

test_read_only_mode_denies_approved_change if {
	result(object.union(with_patch("/tool/risk_tier", 2), {
		"read_only": true,
		"approved": true,
		"approval": approval,
	})) == "deny"
}

test_read_only_mode_allows_reading if result(with_patch("/read_only", true)) == "allow"

test_read_only_mode_denies_changes if {
	every t in [1, 2, 3] {
		result(json.patch(base, [
			{"op": "replace", "path": "/read_only", "value": true},
			{"op": "replace", "path": "/tool/risk_tier", "value": t},
		])) == "deny"
	}
}

test_read_only_mode_denies_destructive if {
	result(json.patch(base, [
		{"op": "replace", "path": "/read_only", "value": true},
		{"op": "replace", "path": "/tool/destructive_hint", "value": true},
	])) == "deny"
}

# --- D19: a person allows a tool for themselves in the chat ---

test_unreviewed_read_needs_the_person if result(fresh_read) == "deny"

test_once_allows_a_read if result(json.patch(fresh_read, [{"op": "replace", "path": "/grant", "value": "once"}])) == "allow"

test_always_allows_a_read if result(json.patch(fresh_read, [{"op": "replace", "path": "/grant", "value": "always"}])) == "allow"

test_unknown_grant_denied if result(json.patch(fresh_read, [{"op": "replace", "path": "/grant", "value": "forever"}])) == "deny"

test_grant_never_makes_a_change_read_only if {
	result(json.patch(fresh_read, [
		{"op": "replace", "path": "/grant", "value": "always"},
		{"op": "replace", "path": "/tool/read_only_hint", "value": false},
	])) == "deny"
}

test_grant_never_covers_destructive if {
	result(json.patch(fresh_read, [
		{"op": "replace", "path": "/grant", "value": "always"},
		{"op": "replace", "path": "/tool/destructive_hint", "value": true},
	])) == "deny"
}

test_grant_needs_a_known_version if {
	every s in ["changed", "missing"] {
		result(json.patch(fresh_read, [
			{"op": "replace", "path": "/grant", "value": "once"},
			{"op": "replace", "path": "/tool/status", "value": s},
		])) == "deny"
	}
}

test_admin_turned_off_beats_grant if {
	result(json.patch(fresh_read, [
		{"op": "replace", "path": "/grant", "value": "always"},
		{"op": "replace", "path": "/tool/status", "value": "reviewed"},
	])) == "deny"
}

test_unreviewed_change_needs_approval if result(fresh) == "needs_approval"

test_unreviewed_change_runs_when_approved if {
	result(object.union(fresh, {"approved": true, "approval": approval})) == "allow"
}

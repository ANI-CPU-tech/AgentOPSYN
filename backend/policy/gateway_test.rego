package agentopsyn.gateway_test

import rego.v1

import data.agentopsyn.gateway

base := {
	"read_only": false,
	"user": {"role": "engineer", "org_id": "o1"},
	"server": {"enabled": true, "org_id": "o1"},
	"tool": {"allowed": true, "status": "reviewed", "risk_tier": 0, "destructive_hint": false},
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
	every p in ["/read_only", "/user/role", "/user/org_id", "/server/org_id", "/server/enabled", "/tool/allowed", "/tool/status", "/tool/risk_tier", "/tool/destructive_hint"] {
		result(without(p)) == "deny"
	}
}

test_approval_claims_in_input_ignored if {
	result(object.union(with_patch("/tool/risk_tier", 2), {"approved": true})) == "needs_approval"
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

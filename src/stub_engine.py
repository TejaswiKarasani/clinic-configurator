"""
Stub Automation Engine — parses and applies a TriFetch workflow config.
Demonstrates that the generated YAML/JSON config is machine-readable.

Usage:
  python stub_engine.py config.yaml
  python stub_engine.py config.json
"""
import json
import sys
from pathlib import Path


def load_config(path: str) -> dict:
    text = Path(path).read_text()
    if path.endswith(".json"):
        return json.loads(text)
    # Minimal YAML parser for our known schema
    try:
        import yaml
        return yaml.safe_load(text)
    except ImportError:
        print("Install pyyaml: pip install pyyaml")
        sys.exit(1)


def validate(config: dict) -> list[str]:
    errors = []
    if not config.get("clinic", {}).get("name"):
        errors.append("clinic.name is required")
    if not config.get("clinic", {}).get("ehr_system"):
        errors.append("clinic.ehr_system is required")
    routing = config.get("referral_routing", {})
    if routing.get("urgent_response_threshold_hours", 0) < 1:
        errors.append("referral_routing.urgent_response_threshold_hours must be >= 1")
    prior = config.get("prior_authorization", {})
    if prior.get("escalate_after_days", 0) < 1:
        errors.append("prior_authorization.escalate_after_days must be >= 1")
    return errors


def simulate(config: dict):
    clinic = config["clinic"]
    routing = config["referral_routing"]
    prior = config["prior_authorization"]
    linda = config["linda_voice_agent"]
    notif = config["notifications"]

    print(f"\n{'='*60}")
    print(f"  TriFetch Stub Automation Engine")
    print(f"  Clinic: {clinic['name']} ({clinic['specialty']})")
    print(f"  EHR: {clinic['ehr_system']} | Timezone: {clinic['timezone']}")
    print(f"{'='*60}\n")

    print("📋 REFERRAL ROUTING")
    print(f"  Strategy       : {routing['strategy']}")
    print(f"  Auto-accept    : {routing['auto_accept_known_providers']}")
    print(f"  Urgent SLA     : {routing['urgent_response_threshold_hours']}h")
    print(f"  Sources        : {', '.join(routing['accepted_sources'])}")
    if routing.get("rules"):
        print("  Custom rules   :")
        for r in routing["rules"]:
            print(f"    [{r['diagnosis']}] → {r['assign_to']}")

    print("\n🏥 PRIOR AUTHORIZATION")
    print(f"  Auto-submit    : {prior['auto_submit']}")
    print(f"  Auto-appeal    : {prior['auto_appeal_denials']}")
    print(f"  Escalate after : {prior['escalate_after_days']} days")
    print(f"  Checkpoint     : {prior['human_checkpoint']}")
    if prior.get("manual_review_payers"):
        print(f"  Manual payers  : {', '.join(prior['manual_review_payers'])}")

    print("\n📞 LINDA VOICE AGENT")
    print(f"  Name           : {linda['agent_name']}")
    print(f"  Languages      : {', '.join(linda['languages'])}")
    print(f"  Capabilities   : {', '.join(linda['capabilities'])}")
    print(f"  After-hours    : {linda['after_hours_behavior']}")
    print(f"  Escalate after : {linda['escalate_after_unanswered']} unanswered intents")

    print("\n🔔 NOTIFICATIONS")
    print(f"  Channels       : {', '.join(notif['channels'])}")
    print(f"  Events         : {', '.join(notif['events'])}")
    print(f"  Daily summary  : {notif['daily_summary']}")
    if notif.get("roles"):
        print("  Roles          :")
        for r in notif["roles"]:
            print(f"    {r['role']} → {r['contact']}")

    print(f"\n{'='*60}")
    print("  ✅ Config successfully parsed and applied by stub engine.")
    print(f"{'='*60}\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: python stub_engine.py <config.yaml|config.json>")
        sys.exit(1)

    path = sys.argv[1]
    print(f"Loading config: {path}")
    config = load_config(path)

    errors = validate(config)
    if errors:
        print("\n❌ Validation failed:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    print("✅ Validation passed")
    simulate(config)


if __name__ == "__main__":
    main()

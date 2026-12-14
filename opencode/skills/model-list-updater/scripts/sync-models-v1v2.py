#!/usr/bin/env python3
"""
sync-models.py — Generic model list syncer for OpenCode providers.

Fetches available models from a provider's /v1/models endpoint (OpenAI-compatible)
and updates the model list in opencode.jsonc.

Usage:
    python sync-models.py --provider gwdg-ai-academiccloud
    python sync-models.py --provider nvidia-nim
    python sync-models.py --all
    python sync-models.py --list              # show configured providers

Config: ~/.config/opencode/sync-models-config.json
(falls back to reading directly from opencode.jsonc if no separate config exists)

Note: This script assumes OpenAI-compatible /v1/models endpoints.
For Anthropic-style pagination (cursor-based, 20 models/page), a future
version would need to handle `has_more` / `after_id` response fields.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import jsonc_edit  # beside this script: JSONC read and comment-keeping edit

# ---------------------------------------------------------------------------
# Paths — all relative to the script's own location for self-contained skills
# ---------------------------------------------------------------------------

SKILL_DIR = Path(__file__).resolve().parent.parent  # skills/model-list-updater/
"""Current directory of the script (for self-contained skills)"""

OPencode_CONFIG = Path.home() / ".config" / "opencode" / "opencode.jsonc"
"""Path to the opencode config file"""

SYNC_CONFIG = SKILL_DIR / "config" / "providers.json"
"""Path to the sync config file of this skill (relative to SKILL_DIR)"""

CACHE_DIR = Path.home() / ".local" / "share" / "opencode" / "model-cache"
"""Path to the model cache directory of opencode"""


def detect_opencode_flavor(config_path: str) -> dict:
    """Detect which version of opencode and the flavor of the configuration file"""
    major = int(
        subprocess.check_output(["opencode", "--version"], text=True)
        .strip()
        .split(".")[0]
    )
    cfg = jsonc_edit.loads(open(config_path).read())
    file_dialect = "v2" if ("providers" in cfg and "provider" not in cfg) else "v1"
    # Write rule: match the binary; refuse V2 writes on a 1.x binary (dead key),
    # but follow an existing native V2 provider entry when the binary is 2.x.
    return {"major": major, "file": file_dialect}


def load_skill_config() -> Dict[str, Any]:
    """Load the sync-models config if it exists, otherwise return empty dict."""
    if SYNC_CONFIG.exists():
        with open(SYNC_CONFIG) as f:
            return json.load(f)
    return {}


def load_opencode_config(cfg_filename: str = str(OPencode_CONFIG)) -> Dict[str, Any]:
    """Load opencode.jsonc (comments and trailing commas allowed)."""
    with open(cfg_filename) as f:
        return jsonc_edit.loads(f.read())


def save_opencode_config(config: Dict[str, Any]) -> None:
    """Write the changed model lists back into opencode.jsonc, keeping its comments and layout.

    Only providers' "models" values are rewritten (or added); anything else that differs is refused, so the
    file is never rewritten wholesale.
    """
    text = OPencode_CONFIG.read_text(encoding="utf-8")
    old = jsonc_edit.loads(text)
    for section in ("providers", "provider"):
        for name, prov in (config.get(section) or {}).items():
            if "models" in prov and (old.get(section) or {}).get(name, {}).get("models") != prov["models"]:
                text = jsonc_edit.set_value(text, [section, name, "models"], prov["models"])
    if jsonc_edit.loads(text) != config:
        raise RuntimeError("only model lists can be written back; %s left unchanged" % OPencode_CONFIG)
    tmp = OPencode_CONFIG.with_name(OPencode_CONFIG.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(str(tmp), str(OPencode_CONFIG))


def resolve_env_var(value: str) -> Optional[str]:
    """
    Resolve environment variable references like '{env:MY_API_KEY}'.
    Returns None if the env var is not set.
    """
    if isinstance(value, str) and value.startswith("{env:") and value.endswith("}"):
        env_name = value[5:-1]
    else:
        env_name = value
    return os.environ.get(env_name)


# ---------------------------------------------------------------------------
# Provider config helpers
# ---------------------------------------------------------------------------
class OCConfigReader:
    """Base class for reading opencode configuration files (v1/v2)"""

    cfg: dict[str, Any]
    """The parsed configuration dictionary."""

    which: int
    """The detected opencode version flavor (1 or 2)."""

    source: Optional[str]
    """The path to the opencode configuration file."""

    mapping: dict[int, dict[str, str]] = {
        1: {"providers": "provider"},
        2: {"providers": "providers"},
    }
    """The mapping of which config key to use for providers based on the opencode version."""

    def __init__(self, cfg: dict, /, which: int = 1, source: Optional[str] = None):
        self.cfg = cfg
        self.which = which
        self.source = source

    @staticmethod
    def detect_opencode_version_flavor(cfg: dict[str, Any]) -> int:
        """Detect if the configuration is following the V1 or V2 API."""
        major = int(
            subprocess.check_output(["opencode", "--version"], text=True)
            .strip()
            .split(".")[0]
        )
        file_dialect = "v2" if ("providers" in cfg and "provider" not in cfg) else "v1"
        if major < 2:
            file_dialect = "v1"
        return int(file_dialect[1:])

    @classmethod
    def from_file(cls, cfg_filename: str) -> "OCConfigReader":
        cfg = load_opencode_config(cfg_filename)
        which = cls.detect_opencode_version_flavor(cfg)
        return cls(cfg, which, source=cfg_filename)

    @property
    def providers(self) -> dict:
        return self.cfg[self.mapping[self.which]["providers"]]

    @providers.setter
    def providers(self, value: dict):
        self.cfg[self.mapping[self.which]["providers"]] = value


def get_provider_config(
    sync_cfg: dict, opencode_cfg: OCConfigReader, provider_name: str
) -> Optional[Dict[str, Any]]:
    """
    Build a unified provider config from sync-models-config.json
    (if it exists) or from the opencode.jsonc provider block.

    Returns dict with keys: base_url, api_key, endpoint, name_field, filter
    """
    # Check sync-models-config.json first
    providers = sync_cfg["providers"]
    if provider_name in providers:
        p = providers[provider_name]
        env_key = p.get("env_key", "")
        # env_key can be either a bare var name ("GWDG_API_KEY") or
        # an opencode-style reference ("{env:GWDG_API_KEY}")
        if env_key.startswith("{env:"):
            api_key = resolve_env_var(env_key)
        else:
            api_key = os.environ.get(env_key) if env_key else None
        if not api_key:
            # Try reading from opencode.jsonc
            oc_provider = opencode_cfg.providers.get(provider_name, {})
            api_key = resolve_env_var(oc_provider.get("options", {}).get("apiKey", ""))
        return {
            "base_url": p["base_url"],
            "api_key": api_key,
            "endpoint": p.get("endpoint", "/models"),
            "name_field": p.get("name_field", "id"),
            "filter": p.get("filter"),
        }

    # Fall back to reading from opencode.jsonc
    oc_provider = opencode_cfg.providers.get(provider_name, {})
    if not oc_provider:
        return None

    options = oc_provider.get("options", {})
    base_url = options.get("baseURL", "")
    endpoint = options.get("endpoint", "/models")
    api_key = resolve_env_var(options.get("apiKey", ""))

    if not base_url:
        return None

    return {
        "base_url": base_url,
        "api_key": api_key,
        "endpoint": endpoint,
        "name_field": "id",
        "filter": None,
    }


# ---------------------------------------------------------------------------
# Fetching models
# ---------------------------------------------------------------------------


def fetch_models(
    base_url: str, api_key: Optional[str], endpoint: str = "/models"
) -> List[Dict[str, Any]]:
    """
    Fetch models from the provider's /v1/models endpoint.
    Assumes OpenAI-compatible response: { "data": [ { "id": "...", ... } ] }

    NOTE: For Anthropic-style pagination (cursor-based), this would need
    to loop with `has_more` / `after_id` parameters. Not implemented yet.
    """
    import urllib.error
    import urllib.request

    url = f"{base_url.rstrip('/')}{endpoint}"
    headers = {"Content-Type": "application/json"}
    if api_key and api_key != "placeholder_dummy":
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(url, headers=headers)
    print(f"  Fetching models from {url}...")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print(f"  ERROR: HTTP {e.code} — {e.read().decode()[:200]}", file=sys.stderr)
        return []
    except Exception as e:
        print(f"  ERROR: {e}", file=sys.stderr)
        return []

    models = data.get("data", [])
    print(f"  Found {len(models)} models from API")
    return models


def format_models(
    models: List[Dict[str, Any]],
    name_field: str = "id",
    filter_pattern: Optional[str] = None,
) -> Dict[str, Dict[str, str]]:
    """
    Format raw API models into OpenCode's expected structure:
    { "model-id": { "name": "Display Name" } }

    Inspired by omniroute's approach: use a configurable name field
    for display names, fall back to model id.
    """
    import re

    result = {}
    for model in models:
        model_id = model.get("id", "")
        if not model_id:
            continue

        # Apply exclusion filter if configured
        if filter_pattern and re.search(filter_pattern, model_id):
            continue

        # Use configured name field, fall back to id
        name = model.get(name_field, model_id)
        if not name or name == model_id:
            # Clean up the id for display: replace hyphens/underscores with spaces
            name = model_id.replace("-", " ").replace("_", " ").title()

        result[model_id] = {"name": name}

    return result


# ---------------------------------------------------------------------------
# Disk cache (inspired by omniroute plugin's diskCache feature)
# ---------------------------------------------------------------------------


def save_cache(provider_name: str, models: dict) -> None:
    """Save the last successful model list to disk for offline fallback."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f"{provider_name}.json"
    with open(cache_file, "w") as f:
        json.dump(models, f, indent=2)
        f.write("\n")
    print(f"  Cached to {cache_file}")


def load_cache(provider_name: str) -> Optional[List[Dict[str, Any]]]:
    """Load cached models if available (used when API is unreachable)."""
    cache_file = CACHE_DIR / f"{provider_name}.json"
    if cache_file.exists():
        with open(cache_file) as f:
            return json.load(f)
    return None


# ---------------------------------------------------------------------------
# Main sync logic
# ---------------------------------------------------------------------------


def sync_provider(
    provider_name: str,
    sync_cfg: dict,
    opencode_cfg: OCConfigReader,
) -> bool:
    """
    Sync models for a single provider.

    Returns True if models were updated, False otherwise.
    """
    print(f"\n{'='*50}")
    print(f"Syncing: {provider_name}")
    print(f"{'='*50}")

    cfg = get_provider_config(sync_cfg, opencode_cfg, provider_name)
    if not cfg:
        print(f"  SKIP: Provider '{provider_name}' not found in config")
        print()
        print("  To add this provider:")
        print(f'    1. Add it to {OPencode_CONFIG} under "provider":')
        print('       "{provider_name}": {{')
        print('         "options": {{')
        print('           "baseURL": "https://api.example.com/v1",')
        print('           "apiKey": "{{env:MY_API_KEY}}"')
        print("         }}")
        print("       }}")
        print("    2. Set the env var: export MY_API_KEY=your-key")
        print("    3. Re-run this script")
        return False

    # Fetch from API
    models = fetch_models(cfg["base_url"], cfg["api_key"], cfg["endpoint"])

    # If fetch failed, try disk cache
    if not models:
        print("  API fetch failed, trying disk cache...")
        cached = load_cache(provider_name)
        if cached:
            models = cached
            print(f"  Using cached model list ({len(models)} models)")
        else:
            print("  No cache available. Skipping.")
            return False

    # Format for OpenCode
    formatted = format_models(models, cfg["name_field"], cfg["filter"])

    if not formatted:
        print("  No models to write. Skipping.")
        return False

    # Show diff summary
    current = opencode_cfg.providers.get(provider_name, {}).get("models", {})
    new_ids = set(formatted.keys())
    old_ids = set(current.keys())
    added = new_ids - old_ids
    removed = old_ids - new_ids

    print(f"  Total: {len(formatted)} models")
    if added:
        print(
            f"  Added: {len(added)} — {', '.join(sorted(added)[:5])}{'...' if len(added) > 5 else ''}"
        )
    if removed:
        print(
            f"  Removed: {len(removed)} — {', '.join(sorted(removed)[:5])}{'...' if len(removed) > 5 else ''}"
        )
    if not added and not removed:
        print("  No changes detected")

    # Update config
    opencode_providers = opencode_cfg.providers
    if provider_name not in opencode_providers:
        opencode_providers[provider_name] = {}

    opencode_providers[provider_name]["models"] = formatted

    # Save updated config
    opencode_cfg.providers = opencode_providers

    # Save
    save_opencode_config(opencode_cfg.cfg)
    save_cache(provider_name, formatted)

    print(f"  ✓ Updated {OPencode_CONFIG} with {len(formatted)} models")
    return True


def list_providers(sync_cfg: dict, opencode_cfg: OCConfigReader) -> None:
    """List all configured providers."""
    sync_providers = set(sync_cfg.get("providers", {}).keys())
    oc_providers = set(opencode_cfg.providers.keys())
    all_providers = sync_providers | oc_providers

    print("Configured providers:")
    for name in sorted(all_providers):
        source = []
        if name in sync_providers:
            source.append("sync-config")
        if name in oc_providers:
            source.append("opencode.jsonc")
        print(f"  {name}  ({', '.join(source)})")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(
        description="Sync provider model lists to opencode.jsonc",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --provider gwdg-ai-academiccloud
  %(prog)s --provider nvidia-nim
  %(prog)s --all
  %(prog)s --list
        """,
    )
    parser.add_argument("--provider", "-p", help="Provider name to sync")
    parser.add_argument(
        "--all", "-a", action="store_true", help="Sync all configured providers"
    )
    parser.add_argument(
        "--list", "-l", action="store_true", help="List configured providers"
    )
    parser.add_argument(
        "--config",
        "-c",
        help="Path to sync-models-config.json (default: ~/.config/opencode/sync-models-config.json)",
    )

    args = parser.parse_args()

    # Load configs
    sync_cfg = load_skill_config() if not args.config else json.load(open(args.config))
    opencode_cfg = OCConfigReader.from_file(str(OPencode_CONFIG))

    if args.list:
        list_providers(sync_cfg, opencode_cfg)
        return

    if not args.provider and not args.all:
        parser.print_help()
        sys.exit(1)

    if args.all:
        sync_providers = set(sync_cfg["providers"].keys())
        oc_providers = set(opencode_cfg.providers.keys())
        providers = sorted(sync_providers | oc_providers)
    else:
        providers = [args.provider]

    # Sync each provider
    updated = 0
    for provider in providers:
        if sync_provider(provider, sync_cfg, opencode_cfg):
            updated += 1

    print(f"\n{'='*50}")
    print(f"Done. {updated}/{len(providers)} providers updated.")


if __name__ == "__main__":
    main()

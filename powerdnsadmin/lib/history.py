import json


def normalize_rrset(rrset):
    """Normalize an RRset dict so ``records`` and ``comments`` are always lists."""
    if not isinstance(rrset, dict):
        return {}
    normalized = dict(rrset)
    records = normalized.get("records")
    normalized["records"] = list(records) if isinstance(records, list) else []
    comments = normalized.get("comments")
    normalized["comments"] = list(comments) if isinstance(comments, list) else []
    return normalized


def normalize_history_detail(detail):
    """Parse and normalize stored history detail JSON without raising on null/corrupt payloads."""
    if not detail:
        return None
    if isinstance(detail, dict):
        parsed = dict(detail)
    else:
        try:
            parsed = json.loads(detail)
        except (TypeError, ValueError):
            return None
    if not isinstance(parsed, dict):
        return None
    for key in ("add_rrsets", "del_rrsets"):
        if key in parsed:
            val = parsed.get(key)
            parsed[key] = [normalize_rrset(item) for item in val] if isinstance(val, list) else []
    return parsed


def get_records(rrset):
    """Return display records with normalized boolean ``disabled`` state and paired comments."""
    rrset = normalize_rrset(rrset)
    if not rrset:
        return []
    comments = rrset["comments"]
    records = []
    for index, record in enumerate(rrset["records"]):
        if not isinstance(record, dict):
            continue
        normalized_record = dict(record)
        if normalized_record.get("disabled") is None:
            normalized_record["disabled"] = False
        else:
            normalized_record["disabled"] = bool(normalized_record["disabled"])
        comment_entry = comments[index] if index < len(comments) and isinstance(comments[index], dict) else None
        normalized_record["comment"] = comment_entry.get("content", None) if comment_entry is not None else None
        records.append(normalized_record)
    return records


def record_is_unchanged(old, new):
    """Return True when two records agree on both activation status and comment."""
    if old["content"] != new["content"]:
        raise ValueError("Can't compare records with different content")
    return bool(old.get("disabled", False)) == bool(new.get("disabled", False)) and old.get("comment") == new.get(
        "comment"
    )


def to_state(record):
    """Return canonical changelog display state dict for a normalized record."""
    return {
        "disabled": bool(record.get("disabled", False)),
        "content": record["content"],
        "comment": record.get("comment", ""),
    }

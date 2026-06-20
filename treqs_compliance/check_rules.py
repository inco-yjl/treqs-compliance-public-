# treqs_compliance/check_rules.py
import re
import yaml


class ComplianceRuleCheckers:
    def __init__(self):
        self.system_rule_checker_map = {
            "required_fields": self.check_required_fields,
            "required_children": self.check_required_children,
            "conditional_required_fields": self.check_conditional_required_fields,
        }

    def check_required_fields(self, context, rule_value, rule):
        content = context.get("content", "")

        if not content:
            return {
                "status": "FAIL",
                "note": "Cannot locate treqs-element block for this system BO"
            }

        yaml_fields, heading_fields = extract_all_fields(content)
        all_fields = yaml_fields.union(heading_fields)

        required = {
            normalize_field(field)
            for field in rule_value
        }

        missing = required - all_fields

        if missing:
            return {
                "status": "FAIL",
                "note": f"Missing required fields: {', '.join(sorted(missing))}"
            }

        return {
            "status": "PASS",
            "note": ""
        }

    def check_required_children(self, context, rule_value, rule):
        """
        Check whether the current parent system BO is addressed by child system BOs.

        Expected link direction:
            child systemBO --address--> parent systemBO

        Child document type is not read from a systemBO document attribute.
        Instead, it is taken from context["system_rule_key_by_uid"], which is built
        in check_compliance by resolving each systemBO to its linked abstractBO title.
        """
        parent_bo = context["system_bo"]
        all_system_bos = context["all_system_bos"]
        system_rule_key_by_uid = context.get("system_rule_key_by_uid", {})

        required_child_types = {
            normalize_document_type(child_type)
            for child_type in rule_value
        }
        found_child_types = set()

        for candidate_child in all_system_bos:
            child_rule_key = system_rule_key_by_uid.get(candidate_child.uid)

            if not child_rule_key:
                continue

            normalized_child_key = normalize_document_type(child_rule_key)

            if normalized_child_key not in required_child_types:
                continue

            for link in candidate_child.outlinks:
                link_type = normalize_document_type(getattr(link, "tlt", ""))

                if (
                    link.target == parent_bo.uid
                    and link_type == normalize_document_type("address")
                ):
                    found_child_types.add(normalized_child_key)

        missing = required_child_types - found_child_types

        if missing:
            return {
                "status": "FAIL",
                "note": (
                    "Missing required child documents linked by address: "
                    + ", ".join(sorted(missing))
                )
            }

        return {
            "status": "PASS",
            "note": ""
        }

    def check_conditional_required_fields(self, context, rule_value, rule):
        content = context.get("content", "")

        if not content:
            return {
                "status": "FAIL",
                "note": "Cannot locate treqs-element block for conditional field checking"
            }

        yaml_data = extract_yaml_data(content)

        if not yaml_data:
            return {
                "status": "WARNING",
                "note": "Cannot evaluate conditional fields because no YAML data was found"
            }

        normalized_yaml_data = {
            normalize_field(key): value
            for key, value in yaml_data.items()
        }

        missing_notes = []

        for condition, required_fields in rule_value.items():
            if "=" not in condition:
                missing_notes.append(f"Invalid condition format: {condition}")
                continue

            field, expected_value = condition.split("=", 1)
            normalized_field = normalize_field(field)
            normalized_expected_value = normalize_field(expected_value)

            actual_value = normalized_yaml_data.get(normalized_field)

            if actual_value is None:
                continue

            if normalize_field(str(actual_value)) == normalized_expected_value:
                existing_fields = set(normalized_yaml_data.keys())
                required = {
                    normalize_field(required_field)
                    for required_field in required_fields
                }
                missing = required - existing_fields

                if missing:
                    missing_notes.append(
                        f"When {field.strip()} is {expected_value.strip()}, "
                        f"missing fields: {', '.join(sorted(missing))}"
                    )

        if missing_notes:
            return {
                "status": "FAIL",
                "note": "; ".join(missing_notes)
            }

        return {
            "status": "PASS",
            "note": ""
        }


def extract_yaml_data(content):
    yaml_blocks = re.findall(
        r"```(?:yaml|yml)\s*\n(.*?)\n```",
        content,
        re.DOTALL | re.IGNORECASE
    )

    data = {}

    for yaml_content in yaml_blocks:
        try:
            parsed = yaml.safe_load(yaml_content)
            if isinstance(parsed, dict):
                data.update(parsed)
        except Exception:
            continue

    return data


def extract_yaml_fields(content):
    return set(extract_yaml_data(content).keys())


def extract_headings(content):
    headings = re.findall(r"^#+\s*(.+)", content, re.MULTILINE)
    return set(headings)


def normalize_field(text):
    if text is None:
        return ""

    return re.sub(r"[^a-zA-Z0-9]+", "", str(text)).lower()


def normalize_document_type(text):
    if text is None:
        return ""

    text = str(text).strip()

    match = re.search(
        r"requirements\s+for\s+(.+?)(?:\s*\(|$)",
        text,
        re.IGNORECASE
    )
    if match:
        text = match.group(1)

    text = re.sub(r"^#+\s*", "", text)
    text = re.sub(r"^\s*\d+(?:\.\d+)*\s*", "", text)
    text = re.sub(r"\(.*?\)", "", text)

    return normalize_field(text)


def extract_all_fields(content):
    yaml_fields = extract_yaml_fields(content)
    headings = extract_headings(content)

    normalized_yaml = {normalize_field(f) for f in yaml_fields}
    normalized_headings = {normalize_field(h) for h in headings}

    return normalized_yaml, normalized_headings


def combine_rule_results(check_results, rule):
    statuses = [r.get("status") for r in check_results]
    notes = [r.get("note") for r in check_results if r.get("note")]

    if "FAIL" in statuses:
        status = "FAIL"
    elif "WARNING" in statuses:
        status = "WARNING"
    else:
        status = "PASS"

    description = rule.get("description")
    if description:
        notes.insert(0, description)

    if not notes:
        notes = ["OK"]

    return {
        "status": status,
        "message": "; ".join(notes),
        "notes": notes
    }

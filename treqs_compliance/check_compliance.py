import logging
import os
import re
import subprocess
import yaml

from treqs_compliance.treqs_element import *
from treqs_compliance.list_elements import list_elements
from treqs_compliance.check_rules import (
    ComplianceRuleCheckers,
    combine_rule_results
)

from reportlab.lib.pagesizes import landscape, legal
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet


class check_compliance:
    def __init__(self):
        self.__logger = logging.getLogger('treqs-on-git.treqs-ng')
        self.__list_items = list_elements()

        self.abstract_bos = []
        self.system_bos = []
        self.abstract_by_uid = {}
        self.trace_map = {}

        self.compliance_results = []
        self.existence_results = []
        self.system_rule_map = {}

        self.rules = {}
        self.normalized_rules = {}
        self.system_rule_key_by_uid = {}

        self.changed_files = set()

        # Rule checker dispatcher from treqs_compliance.check_rules
        self.rule_checkers = ComplianceRuleCheckers()

    def check_compliance(self, recursive, ttim, standards, verbose):
        self.compliance_results = []
        self.standards_list = self.load_standards()

        self.selected_standard = self.prompt_standard_selection()

        parts = self.list_parts(self.selected_standard)
        self.selected_part = self.prompt_part_selection(parts)

        self.part_path = self.get_part_path(
            self.selected_standard,
            self.selected_part
        )

        self.rules = self.load_rules(self.part_path)

        self.normalized_rules = self.build_normalized_rules(self.rules)

        if self.selected_part == "part-8":
            self.run_part8_check()
        else:
            print(f"{self.selected_part} not implemented yet")

        self.export_compliance_report()

    def run_part8_check(self):
        self.existence_results = []
        self.system_rule_map = {}
        self.compliance_results = []

        self.changed_files = self.get_changed_files(base_ref="origin/main")

        self.load_part8_elements()
        self.build_trace_map()
        self.build_system_rule_key_map()

        self.check_existence()
        self.apply_rules()
        self.merge_results()

    def load_part8_elements(self):
        self.__list_items.element_list = []
        self.abstract_bos = self.__list_items.get_element_list(
            self.part_path,
            treqs_type="abstractBoundaryObj"
        )

        self.__list_items.element_list = []
        self.system_bos = self.__list_items.get_element_list(
            None,
            treqs_type="systemLevelBoundaryObj",
            outlinks=True
        )

        self.abstract_by_uid = {
            abstract_bo.uid: abstract_bo
            for abstract_bo in self.abstract_bos
        }

    def build_trace_map(self):
        self.trace_map = {bo.uid: [] for bo in self.abstract_bos}

        for system_bo in self.system_bos:
            for link in system_bo.outlinks:
                if link.target in self.trace_map:
                    self.trace_map[link.target].append(system_bo)

    # ------------------------------------------------------------------
    # Rule map normalization and rule lookup
    # ------------------------------------------------------------------

    def normalize_document_type(self, text):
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
        text = re.sub(r"[^a-zA-Z0-9]+", "", text)

        return text.lower()

    def build_normalized_rules(self, rules):
        normalized = {}

        for rule_key, rule in rules.items():
            normalized_key = self.normalize_document_type(rule_key)

            if not normalized_key:
                continue

            if normalized_key in normalized:
                self.__logger.warning(
                    "Duplicate normalized rule key '%s' from '%s'",
                    normalized_key,
                    rule_key
                )

            normalized[normalized_key] = rule

        return normalized

    def get_document_type_from_abstract_bo(self, abstract_bo):
        return self.normalize_document_type(abstract_bo.label)

    def get_linked_abstract_bo(self, system_bo):
        for link in system_bo.outlinks:
            abstract_bo = self.abstract_by_uid.get(link.target)

            if abstract_bo is not None:
                return abstract_bo

        return None

    def get_rule_key_for_system_bo(self, system_bo):
        linked_abstract_bo = self.get_linked_abstract_bo(system_bo)

        if linked_abstract_bo is None:
            return None

        return self.get_document_type_from_abstract_bo(linked_abstract_bo)

    def build_system_rule_key_map(self):
        self.system_rule_key_by_uid = {}

        for system_bo in self.system_bos:
            rule_key = self.get_rule_key_for_system_bo(system_bo)

            if rule_key:
                self.system_rule_key_by_uid[system_bo.uid] = rule_key

    # ------------------------------------------------------------------
    # Lifecycle and existence checks
    # ------------------------------------------------------------------

    def to_bool(self, value, default=True):
        if value is None:
            return default

        if isinstance(value, bool):
            return value

        value = str(value).strip().lower()

        if value in ["true", "yes", "1"]:
            return True

        if value in ["false", "no", "0"]:
            return False

        return default

    def get_lifecycle_status(self, system_bo):
        return (
            system_bo.attributes.get("status")
            or system_bo.attributes.get("lifecycle")
            or "active"
        ).strip().lower()

    def check_existence(self):
        self.existence_results = []

        for abstract_bo in self.abstract_bos:
            systems = self.trace_map.get(abstract_bo.uid, [])

            require_implementation = self.to_bool(
                abstract_bo.attributes.get("requireImplementation")
                or abstract_bo.attributes.get("require_implementation"),
                default=True
            )

            if require_implementation and not systems:
                fulfilled = "NO"
                status = "FAIL"
                message = "No linked system implementation"
            elif not require_implementation and not systems:
                fulfilled = "N/A"
                status = "PASS"
                message = "System implementation not required"
            else:
                fulfilled = "YES"
                status = "PASS"
                message = "Linked system implementation exists"

            result = {
                "abstract_id": abstract_bo.uid,
                "abstract_label": abstract_bo.label,
                "abstract_location": f"{abstract_bo.file_name}:{abstract_bo.placement}",
                "abstract_rule_key": self.get_document_type_from_abstract_bo(
                    abstract_bo
                ),
                "fulfilled": fulfilled,
                "abstract_status": status,
                "abstract_message": message,
                "linked_systems": [s.uid for s in systems]
            }

            self.existence_results.append(result)

    # ------------------------------------------------------------------
    # CLI selection and standards loading
    # ------------------------------------------------------------------

    def prompt_standard_selection(self):
        print("\nPlease select a standard:")

        for i, standard in enumerate(self.standards_list, start=1):
            print(f"{i}. {standard}")

        selection = input("\nEnter the number: ")

        try:
            index = int(selection) - 1

            if 0 <= index < len(self.standards_list):
                return self.standards_list[index]
            else:
                print("Invalid selection. Try again.")
                return self.prompt_standard_selection()

        except ValueError:
            print("Invalid input. Enter a number.")
            return self.prompt_standard_selection()

    def prompt_part_selection(self, parts):
        print("\nPlease select a part:")

        for i, part in enumerate(parts, start=1):
            print(f"{i}. {part}")

        selection = input("Enter number: ")

        try:
            idx = int(selection) - 1
            return parts[idx]
        except:
            print("Invalid input")
            return self.prompt_part_selection(parts)

    def load_rules(self, part_path):
        import importlib.util

        rules_file = os.path.join(part_path, "rules.py")

        spec = importlib.util.spec_from_file_location("rules", rules_file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        return module.COMPLIANCE_RULES

    def load_standards(self):
        base_path = "compliance"

        if not os.path.exists(base_path):
            raise FileNotFoundError("Compliance directory not found")

        standards = [
            d for d in os.listdir(base_path)
            if os.path.isdir(os.path.join(base_path, d))
        ]

        self.standards_list = standards
        return standards

    def get_standard_path(self, standard):
        return os.path.join("compliance", standard)

    def get_part_path(self, standard, part):
        return os.path.join("compliance", standard, part)

    def list_parts(self, standard):
        standard_path = self.get_standard_path(standard)

        if not os.path.exists(standard_path):
            raise FileNotFoundError(f"{standard} not found")

        parts = [
            d for d in os.listdir(standard_path)
            if os.path.isdir(os.path.join(standard_path, d))
        ]

        return parts

    # ------------------------------------------------------------------
    # Git-based change detection and review evidence
    # ------------------------------------------------------------------

    def get_changed_files(self, base_ref="origin/main"):
        changed = set()

        commands = [
            ["git", "diff", "--name-only"],                  # unstaged changes
            ["git", "diff", "--cached", "--name-only"],      # staged changes
            ["git", "diff", "--name-only", f"{base_ref}...HEAD"],  # branch diff
        ]

        for cmd in commands:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                changed.update(
                    line.strip().replace("\\", "/")
                    for line in result.stdout.splitlines()
                    if line.strip()
                )

        return changed

    def is_system_bo_file_changed(self, system_bo, changed_files):
        file_name = system_bo.file_name.replace("\\", "/")

        return any(
            file_name.endswith(changed_file)
            or changed_file.endswith(file_name)
            for changed_file in changed_files
        )

    def extract_yaml_data(self, content):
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
            except:
                continue

        return data

    def has_review_evidence(self, system_bo):
        file_content = self.load_content(system_bo)

        element_content = self.extract_treqs_element_block(
            file_content,
            system_bo.uid
        )

        yaml_data = self.extract_yaml_data(element_content)

        review_status = str(
            yaml_data.get("review_status", "")
        ).strip().lower()

        reviewed_by = yaml_data.get("reviewed_by")
        reviewed_at = yaml_data.get("reviewed_at")

        return (
            review_status in ["approved", "reviewed", "pass"]
            and reviewed_by
            and reviewed_at
        )

    # ------------------------------------------------------------------
    # Content loading and rule context
    # ------------------------------------------------------------------

    def extract_treqs_element_block(self, content, uid):
        pattern = r"<treqs-element\b[^>]*>.*?</treqs-element>"

        for match in re.finditer(pattern, content, re.DOTALL):
            block = match.group(0)

            if uid in block:
                return block

        return ""

    def load_content(self, system_bo):
        with open(system_bo.file_name, "r", encoding="utf-8") as f:
            return f.read()

    def build_rule_context(self, system_bo, rule_key=None, linked_abstract_bo=None):
        content = self.load_content(system_bo)

        element_content = self.extract_treqs_element_block(
            content,
            system_bo.uid
        )

        return {
            "system_bo": system_bo,
            "file_content": content,
            "content": element_content,
            "rule_key": rule_key,
            "doc_type": rule_key,
            "linked_abstract_bo": linked_abstract_bo,
            "all_system_bos": self.system_bos,
            "system_rule_key_by_uid": self.system_rule_key_by_uid,
            "trace_map": self.trace_map,
            "changed_files": self.changed_files,
            "is_file_changed": self.is_system_bo_file_changed(
                system_bo,
                self.changed_files
            ),
        }

    # ------------------------------------------------------------------
    # System BO rule application
    # ------------------------------------------------------------------

    def apply_rules(self):
        self.system_rule_map = {}

        for system_bo in self.system_bos:
            lifecycle_status = self.get_lifecycle_status(system_bo)

            if lifecycle_status == "inactive":
                self.system_rule_map[system_bo.uid] = {
                    "status": "-",
                    "display_status": "",
                    "message": "Inactive system BO: rule checks skipped",
                    "notes": ["Inactive system BO: rule checks skipped"],
                    "skip_for_overall": True,
                }
                continue

            file_changed = self.is_system_bo_file_changed(
                system_bo,
                self.changed_files
            )

            if file_changed and not self.has_review_evidence(system_bo):
                self.system_rule_map[system_bo.uid] = {
                    "status": "WARNING",
                    "display_status": "WARNING",
                    "message": "File changed; review evidence required before pass",
                    "notes": [
                        "File changed since base branch or working tree",
                        "Missing review_status=approved, reviewed_by, or reviewed_at"
                    ],
                    "skip_for_overall": False,
                }
                continue

            linked_abstract_bo = self.get_linked_abstract_bo(system_bo)
            rule_key = self.get_rule_key_for_system_bo(system_bo)

            if not rule_key:
                self.system_rule_map[system_bo.uid] = {
                    "status": "FAIL",
                    "display_status": "FAIL",
                    "message": (
                        "Cannot determine rule key because no linked abstract BO "
                        "was found"
                    ),
                    "notes": [
                        "The system BO must link to an abstract boundary object"
                    ],
                    "skip_for_overall": False,
                }
                continue

            if rule_key not in self.normalized_rules:
                self.system_rule_map[system_bo.uid] = {
                    "status": "WARNING",
                    "display_status": "WARNING",
                    "message": f"No compliance rule defined for abstract BO title key: {rule_key}",
                    "notes": [
                        f"No normalized compliance rule key matched: {rule_key}"
                    ],
                    "skip_for_overall": False,
                }
                continue

            rule = self.normalized_rules[rule_key]
            context = self.build_rule_context(
                system_bo,
                rule_key=rule_key,
                linked_abstract_bo=linked_abstract_bo
            )

            check_results = []

            for rule_field, rule_value in rule.items():
                if rule_field == "description":
                    continue

                checker = self.rule_checkers.system_rule_checker_map.get(
                    rule_field
                )

                if checker is None:
                    check_results.append({
                        "status": "WARNING",
                        "note": f"No checker implemented for rule field: {rule_field}"
                    })
                    continue

                check_results.append(
                    checker(context, rule_value, rule)
                )

            final_result = combine_rule_results(check_results, rule)
            final_result["display_status"] = final_result.get(
                "display_status",
                final_result.get("status", "")
            )
            final_result["skip_for_overall"] = False
            final_result["rule_key"] = rule_key

            self.system_rule_map[system_bo.uid] = final_result

    # ------------------------------------------------------------------
    # Merge abstract existence results with system rule results
    # ------------------------------------------------------------------

    def merge_results(self):
        self.compliance_results = []

        for item in self.existence_results:
            systems = item["linked_systems"]

            if not systems:
                self.compliance_results.append({
                    "requirement_location": item["abstract_location"],
                    "requirement": item["abstract_label"],
                    "overall_status": item["abstract_status"],
                    "fulfilled": item["fulfilled"],
                    "system_location": "-",
                    "system_status": "-",
                    "message": item["abstract_message"]
                })
                continue

            temp_rows = []
            statuses = []

            for sys_id in systems:
                system_bo = next(
                    (s for s in self.system_bos if s.uid == sys_id),
                    None
                )

                sys_location = "-"

                if system_bo:
                    sys_location = f"{system_bo.file_name}:{system_bo.placement}"

                rule = self.system_rule_map.get(sys_id, {
                    "status": "WARNING",
                    "display_status": "WARNING",
                    "message": "No rule result",
                    "skip_for_overall": False,
                })

                if not rule.get("skip_for_overall", False):
                    statuses.append(rule["status"])

                temp_rows.append({
                    "requirement_location": item["abstract_location"],
                    "requirement": item["abstract_label"],
                    "system_location": sys_location,
                    "system_status": rule.get("display_status", rule["status"]),
                    "message": rule["message"]
                })

            if "FAIL" in statuses:
                overall = "FAIL"
            elif "WARNING" in statuses:
                overall = "WARNING"
            else:
                overall = "PASS"

            for row in temp_rows:
                row["overall_status"] = overall
                row["fulfilled"] = "YES"
                self.compliance_results.append(row)

    # ------------------------------------------------------------------
    # PDF report
    # ------------------------------------------------------------------

    def export_compliance_report(self):
        styles = getSampleStyleSheet()

        cell_style = styles["BodyText"]
        cell_style.fontSize = 7
        cell_style.leading = 9
        cell_style.wordWrap = "CJK"

        def cell(text, style):
            return Paragraph(str(text).replace("\n", "<br/>"), style)

        out_dir = f"compliance/{self.selected_standard}/{self.selected_part}"
        os.makedirs(out_dir, exist_ok=True)

        filename = f"{out_dir}/compliance_report.pdf"

        doc = SimpleDocTemplate(
            filename,
            pagesize=landscape(legal),
            rightMargin=18,
            leftMargin=18,
            topMargin=18,
            bottomMargin=18
        )

        elements = []

        title = Paragraph(
            f"{self.selected_standard} {self.selected_part} Compliance Report",
            styles["Heading1"]
        )
        elements.append(title)
        elements.append(Spacer(1, 12))

        data = [[
            "Requirement",
            "Overall",
            "System BO Location",
            "Status",
            "Notice"
        ]]

        grouped = {}

        for row in self.compliance_results:
            key = row["requirement"]

            if key not in grouped:
                grouped[key] = []

            grouped[key].append(row)

        spans = []
        current_row = 1

        for _, rows in grouped.items():
            start_row = current_row

            for item in rows:
                data.append([
                    cell(item.get("requirement", "")[:90], cell_style),
                    item.get("overall_status", ""),
                    cell(item.get("system_location", ""), cell_style),
                    item.get("system_status", ""),
                    cell(item.get("message", ""), cell_style),
                ])
                current_row += 1

            end_row = current_row - 1

            if end_row > start_row:
                spans.append((start_row, end_row))

        table = Table(
            data,
            repeatRows=1,
            colWidths=[250, 60, 200, 60, 330]
        )

        style = TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9),

            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 8),

            ("GRID", (0, 0), (-1, -1), 0.6, colors.black),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ])

        for start_row, end_row in spans:
            style.add("SPAN", (0, start_row), (0, end_row))
            style.add("SPAN", (1, start_row), (1, end_row))

        for row_idx in range(1, len(data)):
            overall = data[row_idx][1]
            bo = data[row_idx][3]

            if overall == "PASS":
                style.add(
                    "BACKGROUND",
                    (1, row_idx),
                    (1, row_idx),
                    colors.lightgreen
                )
            elif overall == "WARNING":
                style.add(
                    "BACKGROUND",
                    (1, row_idx),
                    (1, row_idx),
                    colors.yellow
                )
            elif overall == "FAIL":
                style.add(
                    "BACKGROUND",
                    (1, row_idx),
                    (1, row_idx),
                    colors.salmon
                )

            if bo == "PASS":
                style.add(
                    "BACKGROUND",
                    (3, row_idx),
                    (3, row_idx),
                    colors.lightgreen
                )
            elif bo == "WARNING":
                style.add(
                    "BACKGROUND",
                    (3, row_idx),
                    (3, row_idx),
                    colors.yellow
                )
            elif bo == "FAIL":
                style.add(
                    "BACKGROUND",
                    (3, row_idx),
                    (3, row_idx),
                    colors.salmon
                )

        table.setStyle(style)
        elements.append(table)

        doc.build(elements)

        self.__logger.log(
            20,
            f"Compliance report exported to {filename}"
        )

from __future__ import annotations

import argparse
import copy
import json
import re
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent
CATEGORIES = (
    "Existence",
    "Relationship",
    "Causality",
    "Conditionality",
    "Temporality",
    "Probability",
    "Evidence",
    "Action",
)


def text(value: Any) -> str:
    if value is None:
        return ""
    value = str(value).replace("\ufeff", "").replace("\u200b", "")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def flat(value: Any) -> str:
    return re.sub(r"\s+", " ", text(value)).strip()


def json_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if not value:
        return []
    try:
        parsed = json.loads(str(value))
        return parsed if isinstance(parsed, list) else [parsed]
    except json.JSONDecodeError:
        return [text(value)]


class Linker:
    def __init__(self, records: dict[str, dict[str, Any]], categories: dict[str, str]):
        self.records = records
        self.categories = categories
        self.ids = list(records)
        docs = [
            f"{record_id} {flat(record.get('name', ''))} "
            f"{flat(record.get('category', ''))} {flat(record.get('text', ''))}"
            for record_id, record in records.items()
        ]
        self.vectorizer = None
        self.matrix = None
        if docs:
            self.vectorizer = TfidfVectorizer(
                lowercase=True,
                stop_words="english",
                ngram_range=(1, 2),
                sublinear_tf=True,
            )
            self.matrix = self.vectorizer.fit_transform(docs)

    def exact(self, value: str, allowed_category: str) -> list[str]:
        found = []
        normalized = flat(value)
        for record_id, record in self.records.items():
            if self.categories.get(record_id) != allowed_category:
                continue
            name = flat(record.get("name", "")).casefold()
            if re.search(
                rf"(?<![A-Z0-9]){re.escape(record_id)}(?![A-Z0-9])",
                normalized,
                re.I,
            ):
                found.append(record_id)
            elif len(name) >= 5 and re.search(
                rf"(?<!\w){re.escape(name)}(?!\w)",
                normalized.casefold(),
            ):
                found.append(record_id)
        return list(dict.fromkeys(found))

    def similar(self, value: str, allowed_category: str, limit: int = 3) -> list[str]:
        if self.vectorizer is None or self.matrix is None or not flat(value):
            return []
        query = self.vectorizer.transform([flat(value)])
        scores = cosine_similarity(query, self.matrix).ravel()
        candidates = sorted(
            (
                (float(score), record_id)
                for score, record_id in zip(scores, self.ids)
                if score >= 0.12
                and self.categories.get(record_id) == allowed_category
            ),
            reverse=True,
        )
        return [record_id for _, record_id in candidates[:limit]]

    def links(self, value: str, allowed_category: str) -> list[str]:
        exact = self.exact(value, allowed_category)
        similar = self.similar(value, allowed_category)
        return list(dict.fromkeys(exact + [item for item in similar if item not in exact]))


def read_templates(template_root: Path) -> dict[str, dict[str, Any]]:
    templates = {}
    for category in CATEGORIES:
        files = sorted((template_root / category).glob("*.json"))
        if not files:
            raise FileNotFoundError(f"No JSON template for category {category}")
        template = json.loads(files[0].read_text(encoding="utf-8"))
        templates[category] = template
    return templates


def clean_output(output_root: Path) -> None:
    for category in CATEGORIES:
        folder = output_root / category
        folder.mkdir(parents=True, exist_ok=True)
        for file in folder.iterdir():
            if file.is_file():
                file.unlink()


def read_tracker(tracker_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    workbook = load_workbook(tracker_path, data_only=True, read_only=True)
    entity_sheet = next(
        sheet for sheet in workbook.worksheets
        if "entity" in sheet.title.lower()
        or "evaluation" in sheet.title.lower()
        or "tips" in sheet.title.lower()
        or "ust" in sheet.title.lower()
    )
    headers = [
        str(value or "").strip()
        for value in next(entity_sheet.iter_rows(min_row=1, max_row=1, values_only=True))
    ]
    entities = []
    for values in entity_sheet.iter_rows(min_row=2, values_only=True):
        if not any(value is not None for value in values):
            continue
        row = dict(zip(headers, values))
        name = text(row.get("entity name"))
        if not name:
            continue
        match = re.match(r"(R\d{3}|M\d{3}|C\d{3}|RULE\d{3}|REG\d{3}|SC\d{3}|IH\d{3})\s*:\s*(.*)", name, re.I)
        if not match:
            continue
        entity_id = match.group(1).upper()
        title = text(match.group(2))
        entities.append({
            "id": entity_id,
            "title": title,
            "category": text(row.get("category")),
            "type": text(row.get("type")),
            "predicate": text(row.get("predicate")).upper(),
            "evaluation_status": text(row.get("evaluation status")),
            "comment": text(row.get("comment")),
            "raw": name,
        })

    task_sheet = next(
        sheet for sheet in workbook.worksheets
        if "knowledge" in sheet.title.lower()
    )
    task_headers = [
        str(value or "").strip()
        for value in next(task_sheet.iter_rows(min_row=1, max_row=1, values_only=True))
    ]
    tasks = []
    for values in task_sheet.iter_rows(min_row=2, values_only=True):
        if not any(value is not None for value in values):
            continue
        row = dict(zip(task_headers, values))
        task_id = text(row.get("task_id")).upper()
        if task_id:
            tasks.append(row)
    workbook.close()
    return entities, tasks


def parse_existence_entities(markdown: str) -> list[dict[str, Any]]:
    start = markdown.find("## 2. Core entity ontology")
    end = markdown.find("### 2.1 Distinguish concept", start)
    section = markdown[start:end if end >= 0 else len(markdown)]
    records = []
    for line in section.splitlines():
        match = re.match(
            r"\|\s*`(ent_[^`]+)`\s*\|\s*([^|]+)\s*\|\s*`([^`]+)`\s*\|\s*([^|]+)\|",
            line,
        )
        if not match:
            continue
        entity_id, name, entity_type, definition = match.groups()
        records.append({
            "id": entity_id,
            "name": text(name),
            "entity_type": text(entity_type),
            "definition": text(definition),
        })
    return records


def parse_evidence_register(markdown: str) -> list[dict[str, Any]]:
    start = markdown.find("### 11.2 Initial evidence register")
    end = markdown.find("### 11.3 Evidence record template", start)
    section = markdown[start:end if end >= 0 else len(markdown)]
    records = []
    for line in section.splitlines():
        match = re.match(
            r"\|\s*`([^`]+)`\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\|",
            line,
        )
        if not match:
            continue
        evidence_id, source, claim, limitations = match.groups()
        records.append({
            "id": evidence_id,
            "name": flat(source),
            "claim": flat(claim),
            "limitations": [text(limitations)],
        })
    return records


def parse_historical_events(markdown: str) -> list[dict[str, Any]]:
    start = markdown.find("### 4.4 Historical episodes")
    end = markdown.find("No episode should be assigned", start)
    section = markdown[start:end if end >= 0 else len(markdown)]
    records = []
    for line in section.splitlines():
        match = re.match(r"\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\|", line)
        if not match or "Period / episode" in line:
            continue
        period, relevance, treatment = match.groups()
        records.append({
            "name": text(period),
            "relevance": text(relevance),
            "treatment": text(treatment),
        })
    return records


def split_relationship(raw_name: str, fallback_title: str, predicate: str) -> tuple[str, str]:
    name = re.sub(r"^[A-Z]+\d{3}\s*:\s*", "", raw_name)
    pattern = rf"\s+{re.escape(predicate)}\s+"
    match = re.search(pattern, name, re.I)
    if match:
        return text(name[:match.start()]), text(name[match.end():])
    for separator in (" INFLUENCE ", " INFLUENCED_BY ", " APPROXIMATELY_EQUALS ",
                      " CORRELATES_WITH ", " MODERATES ", " CONFOUND ",
                      " DETERMINES ", " MEASURES ", " PUBLISHED_BY ",
                      " DISTRIBUTES ", " REPRESENTS ", " IS_DISTINCT_FROM ",
                      " IS_A "):
        if separator.strip() in name.upper():
            left, right = re.split(separator.strip(), name, maxsplit=1, flags=re.I)
            return text(left), text(right)
    return fallback_title, ""


def build_template_output(template: dict[str, Any], values: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(template)
    result.update(values)
    return result


def build_records(
    template_root: Path,
    markdown_path: Path,
    tracker_path: Path,
    output_root: Path,
    clean: bool,
) -> dict[str, int]:
    templates = read_templates(template_root)
    markdown = markdown_path.read_text(encoding="utf-8")
    tracker_entities, tasks = read_tracker(tracker_path)
    existence = parse_existence_entities(markdown)
    evidence_register = parse_evidence_register(markdown)
    historical_events = parse_historical_events(markdown)

    records: dict[str, dict[str, Any]] = {}
    categories: dict[str, str] = {}

    def add(category: str, record_id: str, name: str, source_text: str, values: dict[str, Any]) -> None:
        records[record_id] = {
            "category": category,
            "name": name,
            "text": source_text,
            "values": values,
        }
        categories[record_id] = category

    for item in existence:
        entity_id = item["id"]
        add("Existence", entity_id, item["name"], item["definition"], {
            "entity_id": entity_id,
            "entity_name": item["name"],
            "entity_type": item["entity_type"],
            "parent_class": "UST10Y ontology",
            "definition": item["definition"],
            "alternative_names": [],
            "external_identifiers": [entity_id],
            "geographic_scope": "United States",
            "related_series_ids": ["UST10Y", "DGS10"],
            "valid_from": None,
            "valid_to": None,
            "evidence_ids": [],
            "verification_status": "ontology_seed",
        })
    add("Existence", "SERIES-DGS10", "DGS10", "Daily nominal 10-year constant-maturity Treasury yield.", {
        "entity_id": "SERIES-DGS10",
        "entity_name": "DGS10",
        "entity_type": "MACRO_FINANCIAL_SERIES",
        "parent_class": "UST10Y macro-financial series",
        "definition": "Daily nominal 10-year constant-maturity Treasury yield.",
        "alternative_names": ["UST10Y"],
        "external_identifiers": ["DGS10", "UST10Y"],
        "geographic_scope": "United States",
        "related_series_ids": ["DGS2", "DGS5", "DGS30", "DFII10", "T10YIE"],
        "valid_from": None,
        "valid_to": None,
        "evidence_ids": [],
        "verification_status": "source-defined",
    })

    for item in tracker_entities:
        record_id = item["id"]
        raw_category = item["category"]
        if raw_category == "Relationship":
            subject, obj = split_relationship(item["raw"], item["title"], item["predicate"])
            status = "verified" if item["evaluation_status"].lower() in ("proven", "proved") else (
                "disproved" if item["evaluation_status"].lower() in ("disproven", "disproved") else "pending"
            )
            add(raw_category, record_id, item["title"], item["raw"] + "\n" + item["comment"], {
                "relationship_id": record_id,
                "subject": subject,
                "predicate": item["predicate"],
                "object": obj,
                "product": "",
                "valid_from": None,
                "valid_to": None,
                "revenue_exposure": None,
                "evidence_ids": [],
                "verification_status": status,
            })
        elif raw_category == "Causality":
            # Detailed mechanism text is extracted below from the Markdown.
            add(raw_category, record_id, item["title"], item["raw"], {})
        elif raw_category == "Conditionality":
            operator = ""
            if re.search(r"\bincreas", item["title"], re.I):
                operator = "INCREASING"
            elif re.search(r"\bdecreas|weakening|dominates|not priced", item["title"], re.I):
                operator = "LESS_THAN" if "deteriorat" in item["title"].lower() else "EXISTS"
            elif re.search(r"require|unhedged|exists", item["title"], re.I):
                operator = "EXISTS"
            status = "verified" if item["evaluation_status"].lower() in ("proven", "proved") else "pending"
            add(raw_category, record_id, item["title"], item["raw"] + "\n" + item["comment"], {
                "condition_id": record_id,
                "condition_name": item["title"],
                "variable_entity_id": "ent_ust10y_series" if re.search(r"UST10Y|yield", item["title"], re.I) else "",
                "operator": operator,
                "threshold_value": None,
                "threshold_unit": "",
                "qualitative_value": "",
                "evaluation_period": "",
                "condition_type": item["type"] or ("inference rule" if record_id.startswith("RULE") else "condition"),
                "economic_regime_id": "",
                "definition": item["raw"] + ("\n" + item["comment"] if item["comment"] else ""),
                "evidence_ids": [],
            })
        elif raw_category == "Probability":
            add(raw_category, record_id, item["title"], item["raw"] + "\n" + item["comment"], {})
        elif raw_category == "Temporality (stressed)":
            add("Probability", record_id, item["title"], item["raw"] + "\n" + item["comment"], {})
        elif raw_category == "Evidence":
            add(raw_category, record_id, item["title"], item["raw"] + "\n" + item["comment"], {})

    linker = Linker(records, categories)

    # Parse the 13 detailed mechanism records from Markdown.
    mechanism_pattern = re.compile(
        r"####\s+(M\d{2})\s*[—-]\s*([^\n]+)\n(.*?)(?=\n####\s+M\d{2}\s*[—-]|\n###\s+5\.3)",
        re.S,
    )
    for match in mechanism_pattern.finditer(markdown):
        markdown_id, title, block = match.groups()
        record_id = f"M{int(markdown_id[1:]):03}"
        def field(label: str) -> str:
            found = re.search(rf"\*\*{re.escape(label)}:\*\*\s*(.+)", block, re.I)
            return text(found.group(1)) if found else ""
        cause = field("Cause")
        effect = field("Effect")
        channel = field("Channel")
        mediators = field("Mediators")
        moderators = field("Moderators")
        conditions = field("Conditions")
        opposing = field("Opposing") or field("Opposing / reversal conditions") or field("Opposing conditions")
        lag = field("Lag")
        status = field("Status")
        add("Causality", record_id, title, block, {
            "mechanism_id": record_id,
            "cause_entity_id": (linker.links(cause, "Existence") or [""])[0],
            "effect_entity_id": (linker.links(effect, "Existence") or [""])[0],
            "mechanism_description": channel or flat(block),
            "direction": "positive" if re.search(r"higher|rise|increase|up", effect, re.I) and not re.search(r"fall|lower|down|decrease", effect, re.I) else "conditional",
            "mediators": [text(item) for item in re.split(r"\s*[,;]\s*", mediators) if text(item)],
            "moderators": [text(item) for item in re.split(r"\s*[,;]\s*", moderators) if text(item)],
            "necessary_conditions": [text(conditions)] if conditions else [],
            "sufficient_conditions": [],
            "applicability_conditions": [text(conditions)] if conditions else [],
            "invalidation_conditions": [text(opposing)] if opposing else [],
            "potential_confounders": ["Alternative explanations and identification risk are listed in source text."],
            "lag_min": None,
            "lag_max": None,
            "lag_unit": lag,
            "applicable_regimes": [],
            "geographic_scope": "United States",
            "effect_estimate": None,
            "effect_unit": "",
            "confidence_interval_lower": None,
            "confidence_interval_upper": None,
            "identification_method": "",
            "sample_period": "",
            "supporting_evidence_ids": [],
            "contradicting_evidence_ids": [],
            "alternative_explanations": [text(opposing)] if opposing else [],
            "valid_from": None,
            "valid_to": None,
            "verification_status": flat(status) or "theoretical",
        })

    # Add transmission paths from Markdown.
    start = markdown.find("## 7. Transmission paths")
    end = markdown.find("### 7.1 First-", start)
    path_section = markdown[start:end if end >= 0 else len(markdown)]
    path_index = 1
    for line in path_section.splitlines():
        match = re.match(r"\|\s*`([^`]+)`\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\|", line)
        if not match:
            continue
        path_id, chain, net_effect, conditions = match.groups()
        normalized_id = f"PATH{path_index:03}"
        chain_text = flat(chain)
        add("Causality", normalized_id, path_id, chain_text, {
            "mechanism_id": normalized_id,
            "cause_entity_id": (linker.links(chain_text, "Existence") or [""])[0],
            "effect_entity_id": "",
            "mechanism_description": chain_text,
            "direction": "lowering" if "↓" in net_effect else "raising" if "↑" in net_effect else "conditional",
            "mediators": [item for item in re.split(r"\s*[→>]\s*", chain_text) if item][1:-1],
            "moderators": [flat(conditions)],
            "necessary_conditions": [flat(conditions)],
            "sufficient_conditions": [],
            "applicability_conditions": [flat(conditions)],
            "invalidation_conditions": [],
            "potential_confounders": [],
            "lag_min": None,
            "lag_max": None,
            "lag_unit": "",
            "applicable_regimes": [],
            "geographic_scope": "United States",
            "effect_estimate": None,
            "effect_unit": "",
            "confidence_interval_lower": None,
            "confidence_interval_upper": None,
            "identification_method": "",
            "sample_period": "",
            "supporting_evidence_ids": [],
            "contradicting_evidence_ids": [],
            "alternative_explanations": [],
            "valid_from": None,
            "valid_to": None,
            "verification_status": "source-transmission-path",
        })
        path_index += 1

    # Historical events use the correct Temporality template.
    for index, item in enumerate(historical_events, start=1):
        record_id = f"EVT{index:03}"
        add("Temporality", record_id, item["name"], item["relevance"] + "\n" + item["treatment"], {
            "mechanism_id": record_id,
            "cause": item["relevance"],
            "effect": item["treatment"],
            "direction": "historical_event",
            "mediators": [],
            "moderators": [],
            "lag_months": [],
            "conditions": [],
            "potential_confounders": [],
            "effect_estimate": None,
            "evidence_ids": [],
            "status": "research_anchor",
        })

    # Economic regimes and scenarios use the Probability template.
    for item in tracker_entities:
        if item["id"].startswith("REG"):
            add("Probability", item["id"], item["title"], item["raw"] + "\n" + item["comment"], {
                "scenario_id": item["id"],
                "series_id": "UST10Y",
                "scenario_name": item["title"],
                "originating_shock": "",
                "shock_magnitude": None,
                "shock_unit": "",
                "condition_ids": [],
                "causal_path_ids": [],
                "forecast_origin": None,
                "forecast_horizon": "",
                "expected_outcome": "",
                "expected_value": None,
                "estimated_probability": None,
                "lower_bound": None,
                "upper_bound": None,
                "probability_method": "Qualitative regime classification; probability unspecified",
                "assumptions": [],
                "alternative_outcomes": [],
                "invalidation_conditions": [],
                "evidence_ids": [],
                "model_id": None,
            })
        if item["id"].startswith("SC"):
            add("Probability", item["id"], item["title"], item["raw"] + "\n" + item["comment"], {
                "scenario_id": item["id"],
                "series_id": "UST10Y",
                "scenario_name": item["title"],
                "originating_shock": item["title"],
                "shock_magnitude": None,
                "shock_unit": "",
                "condition_ids": [],
                "causal_path_ids": [],
                "forecast_origin": None,
                "forecast_horizon": "",
                "expected_outcome": "",
                "expected_value": None,
                "estimated_probability": None,
                "lower_bound": None,
                "upper_bound": None,
                "probability_method": "Conditional scenario; probability unspecified",
                "assumptions": [],
                "alternative_outcomes": [],
                "invalidation_conditions": [],
                "evidence_ids": [],
                "model_id": None,
            })

    # Evidence register plus investment hypotheses.
    for item in evidence_register:
        record_id = item["id"]
        add("Evidence", record_id, item["name"], item["claim"], {
            "evidence_id": record_id,
            "document_id": record_id,
            "source_location": "UST10Y Macro Ontology, Initial evidence register",
            "claim": item["claim"],
            "claim_type": "source_register",
            "relevant_entity_ids": linker.links(item["claim"], "Existence"),
            "relevant_mechanism_ids": linker.links(item["claim"], "Causality"),
            "evidence_direction": "supporting",
            "research_methodology": "",
            "limitations": item["limitations"],
            "verification_status": "source-listed",
        })
    for item in tracker_entities:
        if item["id"].startswith("IH"):
            add("Evidence", item["id"], item["title"], item["raw"] + "\n" + item["comment"], {
                "evidence_id": item["id"],
                "document_id": "",
                "source_location": "UST10Y evaluation tracker",
                "claim": item["title"],
                "claim_type": "investment_hypothesis",
                "relevant_entity_ids": linker.links(item["title"], "Existence"),
                "relevant_mechanism_ids": linker.links(item["title"], "Causality"),
                "evidence_direction": "hypothesized",
                "research_methodology": item["type"],
                "limitations": [item["comment"]] if item["comment"] else [],
                "verification_status": item["evaluation_status"].lower() or "pending",
            })

    # KnowledgeImprove tasks use the Action template.
    for index, task in enumerate(tasks, start=1):
        task_id = text(task.get("task_id")) or f"TASK{index:03}"
        required = json_list(task.get("required_data"))
        mechanisms = json_list(task.get("related_mechanism_ids"))
        add("Action", task_id, text(task.get("research_question")), text(task.get("proposed_methodology")), {
            "decision_id": task_id,
            "series_id": text(task.get("series_id")) or "UST10Y",
            "investment_hypothesis": text(task.get("research_question")),
            "affected_asset_ids": [],
            "required_condition_ids": [],
            "supporting_mechanism_ids": mechanisms,
            "supporting_scenario_ids": [],
            "expected_fundamental_impact": text(task.get("expected_information_value")),
            "market_expectations": "",
            "valuation_considerations": "",
            "potential_action": text(task.get("proposed_methodology")),
            "investment_horizon": text(task.get("priority")),
            "key_risks": [f"Data requirement: {item}" for item in required],
            "portfolio_constraints": [],
            "invalidation_conditions": [],
            "supporting_evidence_ids": [],
            "contradicting_evidence_ids": [],
            "decision_time": None,
            "status": text(task.get("status")) or "proposed",
        })

    if clean:
        clean_output(output_root)
    else:
        for category in CATEGORIES:
            (output_root / category).mkdir(parents=True, exist_ok=True)

    counts = {category: 0 for category in CATEGORIES}
    for record_id in sorted(records):
        record = records[record_id]
        category = record["category"]
        values = record["values"]
        if not values:
            continue
        template = templates[category]
        output = build_template_output(template, values)
        if set(output) != set(template):
            raise ValueError(f"Template field mismatch for {record_id} in {category}")
        destination = output_root / category / f"{record_id}.json"
        destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        counts[category] += 1

    for category in CATEGORIES:
        template_keys = set(templates[category])
        for file in (output_root / category).glob("*.json"):
            data = json.loads(file.read_text(encoding="utf-8"))
            if set(data) != template_keys:
                raise ValueError(f"Schema mismatch: {file}")
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description="Build UST10Y ontology category JSON files.")
    parser.add_argument("--markdown", type=Path, default=ROOT / "UST10Y_Macro_Ontology.md")
    parser.add_argument("--tracker", type=Path, default=ROOT / "UST10Y_evaluation_tracker.xlsx")
    parser.add_argument("--templates", type=Path, default=REPO_ROOT / "TIPS30Y" / "ontology_example")
    parser.add_argument("--output", type=Path, default=ROOT / "UST10Y_ontology_json")
    parser.add_argument("--clean-output", action="store_true")
    args = parser.parse_args()

    try:
        counts = build_records(
            args.templates.resolve(),
            args.markdown.resolve(),
            args.tracker.resolve(),
            args.output.resolve(),
            args.clean_output,
        )
    except (OSError, ValueError) as exc:
        print(f"UST10Y ontology conversion failed: {exc}")
        return 1

    print("Generated UST10Y category JSONs:")
    for category in CATEGORIES:
        print(f"  {category}: {counts[category]}")
    print(f"  Total: {sum(counts.values())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

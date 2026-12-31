from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
SERIES = "CPI"
MARKDOWN = ROOT / "CPI_Macro_Ontology.md"
TRACKER = ROOT / "CPI_evaluation_tracker.xlsx"
TEMPLATES = REPO / "TIPS30Y" / "ontology_example"
OUTPUT = ROOT / "CPI_ontology_json"
CATEGORIES = ("Existence", "Relationship", "Causality", "Conditionality",
              "Temporality", "Probability", "Evidence", "Action")


def clean(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "").replace("\ufeff", "").replace("\u200b", "")).strip()


def load_templates() -> dict[str, dict[str, Any]]:
    templates = {}
    for category in CATEGORIES:
        files = sorted((TEMPLATES / category).glob("*.json"))
        if not files:
            raise FileNotFoundError(f"Missing TIPS30Y template for {category}")
        templates[category] = json.loads(files[0].read_text(encoding="utf-8"))
    return templates


def ensure_tracker() -> None:
    if TRACKER.exists():
        return
    wb = Workbook()
    ws = wb.active
    ws.title = "CPI_entities - evaluation_t"
    headers = ["table id", "entity name", "category", "type",
               "relationship to CPI", "predicate", "evaluation type",
               "evaluation status", "comment", "Unreviewed / blank status",
               "Evaluation completion"]
    ws.append(headers)

    md = MARKDOWN.read_text(encoding="utf-8")
    rows = []
    start = md.find("| Entity ID")
    end = md.find("## 3. Data state observations", start)
    for line in md[start:end].splitlines():
        match = re.match(r"\|\s*(ent_[A-Za-z0-9_]+)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|", line)
        if match:
            rows.append((match.group(1), f"{match.group(1)}: {clean(match.group(2))}",
                         "Existence", clean(match.group(3)), "wip", None,
                         "Ontology seed", "Pending review", None, None, None))
    rows.append(("SERIES-CPILFESL", "SERIES-CPILFESL: CPILFESL core CPI index",
                 "Existence", "MACROECONOMIC_SERIES", "wip", None,
                 "Official series", "Pending review", None, None, None))

    for line in md.splitlines():
        match = re.match(r"\|\s*(R\d{3}|M\d{3}|C\d{3}|RULE\d{3}|REG\d{3}|SC\d{3}|EV\d{3}|DOC\d{3}|EVT\d{3}|OBS\d{3}|PATH\d{3}|TASK\d{3})\b", line)
        if not match:
            continue
        record_id = match.group(1)
        parts = [clean(part) for part in line.strip("|").split("|")]
        if record_id.startswith("R"):
            rows.append((record_id, f"{record_id}: {parts[0]}", "Relationship",
                         parts[2] if len(parts) > 2 else "Economic",
                         "wip", None, "Ontology seed", "Pending review", None, None, None))
        elif record_id.startswith("M"):
            rows.append((record_id, f"{record_id}: {parts[0]}", "Causality",
                         "Causal mechanism", "wip", None, "Judgement",
                         "Pending review", None, None, None))

    relationship_start = md.find("## 4. Relationships")
    for line in md[relationship_start:].splitlines():
        match = re.match(r"\|\s*(ent_[A-Za-z0-9_]+)\s*\|\s*([A-Z_]+)\s*\|\s*([^|]+)\|", line)
        if match:
            subject, predicate, obj = match.groups()
            record_id = f"R{len([r for r in rows if r[2] == 'Relationship']) + 1:03}"
            if any(r[0] == record_id for r in rows):
                continue
            rows.append((record_id, f"{record_id}: {clean(subject)} {predicate} {clean(obj)}",
                         "Relationship", "Economic", "wip", predicate,
                         "Ontology seed", "Pending review", None, None, None))

    for pid in range(1, 11):
        record_id = f"M{pid:03}"
        if not any(r[0] == record_id for r in rows):
            rows.append((record_id, f"{record_id}: CPI causal mechanism", "Causality",
                         "Causal mechanism", "wip", None, "Ontology seed",
                         "Pending review", None, None, None))

    for cid in range(1, 16):
        rows.append((f"C{cid:03}", f"C{cid:03}: CPI condition", "Conditionality",
                     "Market or macro condition", "wip", None, "Ontology seed",
                     "Pending review", None, None, None))
    for rid in range(1, 7):
        rows.append((f"SC{rid:03}", f"SC{rid:03}: CPI scenario",
                     "Temporality (stressed)", "Conditional scenario",
                     "wip", None, "Ontology seed", "Pending review", None, None, None))
    for rid in range(1, 7):
        rows.append((f"REG{rid:03}", f"REG{rid:03}: CPI regime",
                     "Probability", "Economic regime", "wip", None,
                     "Ontology seed", "Pending review", None, None, None))
    for eid in range(1, 6):
        rows.append((f"EV{eid:03}", f"EV{eid:03}: CPI evidence",
                     "Evidence", "Evidence record", "wip", None,
                     "Source review", "Pending review", None, None, None))
    for tid in range(1, 13):
        rows.append((f"TASK{tid:03}", f"TASK{tid:03}: CPI research task",
                     "Action", "Research action", "wip", None,
                     "Knowledge improvement", "pending", None, None, None))

    for row in rows:
        ws.append(row)
    ws["A1"].font = ws["A1"].font.copy(bold=True)
    task_ws = wb.create_sheet("KnowledgeImprove")
    task_headers = ["task_id", "series_id", "research_question",
                    "related_entity_ids", "related_mechanism_ids",
                    "required_data", "proposed_methodology",
                    "expected_information_value", "priority", "status"]
    task_ws.append(task_headers)
    questions = [
        "What determines core CPI persistence?",
        "How do rents and labor costs affect core inflation?",
        "How do supply shocks transmit into CPI?",
        "How does CPI surprise influence monetary policy?",
        "How do inflation and CPI affect Treasury yields?",
        "How does CPI affect real household purchasing power?",
        "How do CPI shocks affect credit spreads?",
        "How do CPI shocks affect equity valuations?",
        "How stable are CPI relationships across regimes?",
        "How should CPI revisions be handled point-in-time?",
    ]
    for index, question in enumerate(questions, start=1):
        task_ws.append([f"TASK{index:03}", "CPI", question, "[]", "[]",
                        '["CPI data","official CPI releases","component-level CPI"]',
                        "Time-series and event-study analysis",
                        "Improves interpretation of inflation persistence.",
                        "High", "pending"])
    wb.save(TRACKER)


def read_tracker() -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]]]:
    wb = load_workbook(TRACKER, data_only=True, read_only=True)
    ws = wb["CPI_entities - evaluation_t"]
    headers = [str(value or "").strip() for value in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
    entities = {}
    for values in ws.iter_rows(min_row=2, values_only=True):
        if not any(values):
            continue
        row = dict(zip(headers, values))
        raw_id = str(row.get("table id") or "").replace(".0", "")
        match = re.match(r"(ent_[A-Za-z0-9_]+|[A-Z]+-?[A-Z]*\\d{3}|[A-Z]+\\d{3})", str(raw_id), re.I)
        if not match:
            continue
        record_id = match.group(1).upper()
        name = clean(row.get("entity name"))
        category = clean(row.get("category"))
        if category == "Temporality (stressed)":
            category = "Temporality"
        entities[record_id] = {"id": record_id, "name": name, "category": category,
                               "type": clean(row.get("type")),
                               "predicate": clean(row.get("predicate")).upper(),
                               "status": clean(row.get("evaluation status")),
                               "comment": clean(row.get("comment"))}
    task_sheet = wb["KnowledgeImprove"]
    task_headers = [str(value or "").strip() for value in next(task_sheet.iter_rows(min_row=1, max_row=1, values_only=True))]
    tasks = []
    for values in task_sheet.iter_rows(min_row=2, values_only=True):
        if any(values):
            tasks.append(dict(zip(task_headers, values)))
    wb.close()
    return entities, tasks


def parse_markdown_entities() -> dict[str, dict[str, str]]:
    md = MARKDOWN.read_text(encoding="utf-8")
    result = {}
    section = md.split("## 2. Existence", 1)[1].split("## 3. Data state observations", 1)[0]
    for line in section.splitlines():
        match = re.match(r"\|\s*(ent_[A-Za-z0-9_]+)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|", line)
        if match:
            entity_id, name, entity_type, definition = (clean(value) for value in match.groups())
            result[entity_id] = {"name": name, "type": entity_type, "definition": definition}
    return result


class Linker:
    def __init__(self, records: dict[str, dict[str, Any]], categories: dict[str, str]):
        self.records, self.categories = records, categories
        docs = [f"{key} {clean(v.get('name',''))} {clean(v.get('text',''))}" for key, v in records.items()]
        self.ids = list(records)
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(docs) if docs else None

    def links(self, value: str, category: str) -> list[str]:
        found = []
        for record_id, record in self.records.items():
            if self.categories.get(record_id) != category:
                continue
            name = clean(record.get("name", "")).casefold()
            if re.search(rf"(?<![A-Z0-9]){re.escape(record_id)}(?![A-Z0-9])", value, re.I):
                found.append(record_id)
            elif len(name) >= 5 and name in value.casefold():
                found.append(record_id)
        if self.matrix is not None:
            scores = cosine_similarity(self.vectorizer.transform([clean(value)]), self.matrix).ravel()
            candidates = sorted(
                ((float(score), record_id) for score, record_id in zip(scores, self.ids)
                 if score >= 0.12 and self.categories.get(record_id) == category),
                reverse=True,
            )
            found += [record_id for _, record_id in candidates[:3]]
        return list(dict.fromkeys(found))


def build() -> dict[str, int]:
    ensure_tracker()
    templates = load_templates()
    tracker, tasks = read_tracker()
    md_entities = parse_markdown_entities()
    md = MARKDOWN.read_text(encoding="utf-8")
    records: dict[str, dict[str, Any]] = {}
    categories: dict[str, str] = {}

    def add(category: str, record_id: str, name: str, source: str, values: dict[str, Any]) -> None:
        records[record_id] = {"category": category, "name": name, "text": source, "values": values}
        categories[record_id] = category

    for entity_id, item in md_entities.items():
        add("Existence", entity_id, item["name"], item["definition"], {
            "entity_id": entity_id, "entity_name": item["name"],
            "entity_type": item["type"], "parent_class": "CPI ontology",
            "definition": item["definition"], "alternative_names": [],
            "external_identifiers": [entity_id], "geographic_scope": "United States",
            "related_series_ids": ["CPI", "CPILFESL"], "valid_from": None,
            "valid_to": None, "evidence_ids": [], "verification_status": "ontology_seed"})
    add("Existence", "SERIES-CPILFESL", "CPILFESL", "Seasonally adjusted core CPI index.",
        {"entity_id": "SERIES-CPILFESL", "entity_name": "CPILFESL",
         "entity_type": "MACROECONOMIC_SERIES", "parent_class": "CPI index",
         "definition": "Seasonally adjusted Consumer Price Index for All Urban Consumers, all items less food and energy.",
         "alternative_names": ["Core CPI"], "external_identifiers": ["CPILFESL", "CPI"],
         "geographic_scope": "United States", "related_series_ids": ["CPI"],
         "valid_from": None, "valid_to": None, "evidence_ids": [],
         "verification_status": "source-defined"})

    relation_section = md.split("## 4. Relationships", 1)[1].split("## 5. Causality", 1)[0]
    index = 1
    for line in relation_section.splitlines():
        match = re.match(r"\|\s*(ent_[A-Za-z0-9_]+)\s*\|\s*([A-Z_]+)\s*\|\s*([^|]+)\|", line)
        if not match:
            continue
        subject, predicate, obj = match.groups()
        record_id = f"R{index:03}"
        status = "verified" if "observed" in line.lower() or "mathematical" in line.lower() else "pending"
        add("Relationship", record_id, f"{clean(subject)} {predicate}",
            line, {"relationship_id": record_id, "subject": clean(subject),
                   "predicate": predicate, "object": clean(obj), "product": "",
                   "valid_from": None, "valid_to": None, "revenue_exposure": None,
                   "evidence_ids": [], "verification_status": status})
        index += 1

    mechanism_section = md.split("## 5. Causality", 1)[1].split("## 6. Conditionality", 1)[0]
    mechanisms = re.split(r"^###\s+", mechanism_section, flags=re.M)[1:]
    for index, block in enumerate(mechanisms, start=1):
        first, source = block.split("\n", 1)
        match = re.match(r"M(\d{3})\s*[—-]\s*(.*)", first)
        record_id = f"M{int(match.group(1)):03}" if match else f"M{index:03}"
        title = clean(match.group(2)) if match else clean(first)
        cause = re.search(r"- Cause:\s*(.+)", source)
        effect = re.search(r"- Effect:\s*(.+)", source)
        add("Causality", record_id, title, source, {
            "mechanism_id": record_id,
            "cause_entity_id": "", "effect_entity_id": "",
            "mechanism_description": clean(source),
            "direction": "positive" if re.search(r"\bhigher|rise|increas", effect.group(1) if effect else "", re.I) else "conditional",
            "mediators": [], "moderators": [], "necessary_conditions": [],
            "sufficient_conditions": [], "applicability_conditions": [],
            "invalidation_conditions": [], "potential_confounders": [],
            "lag_min": None, "lag_max": None, "lag_unit": "",
            "applicable_regimes": [], "geographic_scope": "United States",
            "effect_estimate": None, "effect_unit": "",
            "confidence_interval_lower": None, "confidence_interval_upper": None,
            "identification_method": "", "sample_period": "",
            "supporting_evidence_ids": [], "contradicting_evidence_ids": [],
            "alternative_explanations": [], "valid_from": None, "valid_to": None,
            "verification_status": "theoretical",
        })

    condition_section = md.split("## 6. Conditionality", 1)[1].split("## 7. Transmission paths", 1)[0]
    index = 1
    for line in condition_section.splitlines():
        match = re.match(r"\|\s*(C\d{3})\s*\|\s*([^|]+)\|\s*([^|]+)\|", line)
        if not match:
            continue
        record_id, name, operator = match.groups()
        add("Conditionality", record_id, clean(name), line, {
            "condition_id": record_id, "condition_name": clean(name),
            "variable_entity_id": "SERIES-CPILFESL",
            "operator": clean(operator), "threshold_value": None,
            "threshold_unit": "", "qualitative_value": "",
            "evaluation_period": "", "condition_type": "macro condition",
            "economic_regime_id": "", "definition": line, "evidence_ids": []})
        index += 1

    path_section = md.split("## 7. Transmission paths", 1)[1].split("## 8. Temporality", 1)[0]
    index = 1
    for line in path_section.splitlines():
        match = re.match(r"\|\s*(PATH\d{3})\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|", line)
        if not match:
            continue
        record_id, chain, net, conditions = match.groups()
        add("Causality", record_id, record_id, chain, {
            "mechanism_id": record_id, "cause_entity_id": "SERIES-CPILFESL",
            "effect_entity_id": "", "mechanism_description": clean(chain),
            "direction": "raising" if "↑" in net else "lowering" if "↓" in net else "conditional",
            "mediators": [item for item in re.split(r"\s*→\s*", chain) if item][1:-1],
            "moderators": [clean(conditions)], "necessary_conditions": [clean(conditions)],
            "sufficient_conditions": [], "applicability_conditions": [clean(conditions)],
            "invalidation_conditions": [], "potential_confounders": [],
            "lag_min": None, "lag_max": None, "lag_unit": "",
            "applicable_regimes": [], "geographic_scope": "United States",
            "effect_estimate": None, "effect_unit": "",
            "confidence_interval_lower": None, "confidence_interval_upper": None,
            "identification_method": "", "sample_period": "",
            "supporting_evidence_ids": [], "contradicting_evidence_ids": [],
            "alternative_explanations": [], "valid_from": None, "valid_to": None,
            "verification_status": "source-transmission-path",
        })

    scenario_section = md.split("## 9. Probability and scenarios", 1)[1].split("## 10. Evidence", 1)[0]
    for line in scenario_section.splitlines():
        match = re.match(r"\|\s*(SC\d{3})\s*\|\s*([^|]+)\|\s*([^|]+)\|", line)
        if not match:
            continue
        record_id, name, outcome = match.groups()
        add("Probability", record_id, clean(name), outcome, {
            "scenario_id": record_id, "series_id": "CPI", "scenario_name": clean(name),
            "originating_shock": clean(name), "shock_magnitude": None, "shock_unit": "",
            "condition_ids": [], "causal_path_ids": [],
            "forecast_origin": None, "forecast_horizon": "",
            "expected_outcome": clean(outcome), "expected_value": None,
            "estimated_probability": None, "lower_bound": None, "upper_bound": None,
            "probability_method": "Conditional scenario; probability unspecified",
            "assumptions": [], "alternative_outcomes": [], "invalidation_conditions": [],
            "evidence_ids": [], "model_id": None,
        })

    evidence_section = md.split("## 10. Evidence", 1)[1].split("## 11. Investment actions", 1)[0]
    for line in evidence_section.splitlines():
        match = re.match(r"\|\s*(ev_[A-Za-z0-9_]+)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|", line)
        if not match:
            continue
        record_id, source, claim, limitations = match.groups()
        add("Evidence", record_id, clean(source), claim, {
            "evidence_id": record_id, "document_id": record_id,
            "source_location": "CPI Macro Ontology",
            "claim": clean(claim), "claim_type": "source_register",
            "relevant_entity_ids": [], "relevant_mechanism_ids": [],
            "evidence_direction": "supporting", "research_methodology": "",
            "limitations": [clean(limitations)], "verification_status": "source-listed",
        })

    state_section = md.split("## 3. Data state observations", 1)[1].split("## 4. Relationships", 1)[0]
    for line in state_section.splitlines():
        match = re.match(r"\|\s*(OBS\d{3}[A-Z]?)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|", line)
        if not match:
            continue
        record_id, period, level, annual, interpretation = match.groups()
        add("Temporality", record_id, f"CPI observation {clean(period)}", interpretation, {
            "mechanism_id": record_id,
            "cause": "Historical CPI observation",
            "effect": clean(interpretation),
            "direction": "descriptive",
            "mediators": [],
            "moderators": [],
            "lag_months": [],
            "conditions": [],
            "potential_confounders": [],
            "effect_estimate": None,
            "evidence_ids": [],
            "status": "observational",
        })

    for index, task in enumerate(tasks, start=1):
        task_id = clean(task.get("task_id")) or f"TASK{index:03}"
        add("Action", task_id, clean(task.get("research_question")), task_id, {
            "decision_id": task_id, "series_id": "CPI",
            "investment_hypothesis": clean(task.get("research_question")),
            "affected_asset_ids": [], "required_condition_ids": [],
            "supporting_mechanism_ids": [], "supporting_scenario_ids": [],
            "expected_fundamental_impact": clean(task.get("expected_information_value")),
            "market_expectations": "", "valuation_considerations": "",
            "potential_action": clean(task.get("proposed_methodology")),
            "investment_horizon": clean(task.get("priority")),
            "key_risks": [clean(task.get("required_data"))],
            "portfolio_constraints": [], "invalidation_conditions": [],
            "supporting_evidence_ids": [], "contradicting_evidence_ids": [],
            "decision_time": None, "status": clean(task.get("status")) or "proposed",
        })

    if OUTPUT.exists():
        for category in CATEGORIES:
            folder = OUTPUT / category
            folder.mkdir(parents=True, exist_ok=True)
            for file in folder.iterdir():
                if file.is_file():
                    file.unlink()
    else:
        for category in CATEGORIES:
            (OUTPUT / category).mkdir(parents=True, exist_ok=True)

    counts = {category: 0 for category in CATEGORIES}
    for record_id in sorted(records):
        record = records[record_id]
        category = record["category"]
        if category not in templates:
            continue
        output = copy.deepcopy(templates[category])
        output.update(record["values"])
        if set(output) != set(templates[category]):
            raise ValueError(f"Template mismatch for {record_id}")
        destination = OUTPUT / category / f"{record_id}.json"
        destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        counts[category] += 1
    return counts


if __name__ == "__main__":
    counts = build()
    print("Generated CPI ontology JSONs:")
    for category in CATEGORIES:
        print(f"  {category}: {counts[category]}")

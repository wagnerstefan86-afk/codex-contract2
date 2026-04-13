from dataclasses import dataclass


@dataclass
class RuleMatch:
    topic_code: str
    title: str
    category: str
    severity: str
    rationale: str
    recommendation: str
    keyword: str


RULES: list[RuleMatch] = [
    RuleMatch("AUDIT", "Auditrecht eingeschränkt", "Compliance", "Hoch", "Auditrecht ist limitiert.", "Auditrecht konkret verhandeln.", "audit"),
    RuleMatch("CERT", "Zertifikate fehlen", "Nachweise", "Mittel", "Keine klaren Zertifizierungsnachweise.", "ISO/SOC-Nachweise vertraglich verlangen.", "zertifikat"),
    RuleMatch("BCM", "Verfügbarkeitsrisiko", "Betrieb", "Hoch", "BCM/ITSCM ist unklar.", "RTO/RPO und BCM-Prozess vertraglich festhalten.", "verfügbarkeit"),
    RuleMatch("INCIDENT", "Meldepflicht unklar", "Security Incident", "Kritisch", "Meldefristen fehlen oder sind unklar.", "Konkrete Meldefristen ergänzen.", "incident"),
    RuleMatch("SUBPROC", "Subdienstleister ohne Kontrolle", "Lieferkette", "Hoch", "Subdienstleister-Regelungen sind unzureichend.", "Genehmigungs- und Informationspflicht ergänzen.", "subdienstleister"),
    RuleMatch("LIABILITY", "Haftung unausgewogen", "Haftung", "Hoch", "Haftung ist einseitig oder unbegrenzt.", "Haftungskorridor verhandeln.", "haftung"),
    RuleMatch("CHANGE", "Leistungsänderung offen", "Change", "Mittel", "Change-Prozess ist nicht klar geregelt.", "Formale Change-Klausel definieren.", "change request"),
    RuleMatch("EXIT", "Exit-Support fehlt", "Exit", "Hoch", "Rückgabe/Exit-Unterstützung ist unklar.", "Exit-Plan und Rückgabefristen verankern.", "exit"),
]


def generate_findings_for_paragraph(text: str) -> list[RuleMatch]:
    lowered = text.lower()
    results: list[RuleMatch] = []
    for rule in RULES:
        if rule.keyword in lowered:
            results.append(rule)
        if len(results) >= 2:
            break
    return results

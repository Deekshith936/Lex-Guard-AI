CUAD_RISK_MAP = {
    # CRITICAL — Revenue risks (direct financial/IP loss)
    "Uncapped Liability":                 "critical",
    "IP Ownership Assignment":            "critical",
    "Liquidated Damages":                 "critical",
    "Unlimited/All-You-Can-Eat-License":  "critical",
    "Joint IP Ownership":                 "critical",

    # HIGH — Restrictive covenants (restrict business operations)
    "Indemnification":                    "high",
    "Non-Compete":                        "high",
    "Exclusivity":                        "high",
    "Termination For Convenience":        "high",
    "Change Of Control":                  "high",
    "Anti-Assignment":                    "high",
    "Revenue/Profit Sharing":             "high",
    "Price Restrictions":                 "high",
    "Minimum Commitment":                 "high",
    "Volume Restriction":                 "high",
    "Non-Disparagement":                  "high",
    "No-Solicit Of Customers":            "high",
    "No-Solicit Of Employees":            "high",
    "Most Favored Nation":                "high",
    "Cap On Liability":                   "high",
    "License Grant":                      "high",
    "Non-Transferable License":           "high",
    "Audit Rights":                       "high",
    "Insurance":                          "high",
    "Rofr/Rofo/Rofn":                    "high",

    # MEDIUM — General information (standard review clauses)
    "Governing Law":                      "medium",
    "Dispute Resolution":                 "medium",
    "Warranty Duration":                  "medium",
    "Post-Termination Services":          "medium",
    "Renewal Term":                       "medium",
    "Notice Period To Terminate Renewal": "medium",
    "Third Party Beneficiary":            "medium",
    "Covenant Not To Sue":                "medium",
    "Agreement Date":                     "medium",

    # LOW — Administrative boilerplate
    "Document Name":                      "low",
    "Parties":                            "low",
    "Effective Date":                     "low",
    "Expiration Date":                    "low",
    "Counterparts":                       "low",
    "Amendment Exception":                "low",
}

# Conservative default for any unmapped label
DEFAULT_RISK = "medium"

def get_risk(label_name: str) -> str:
    return CUAD_RISK_MAP.get(label_name, DEFAULT_RISK)

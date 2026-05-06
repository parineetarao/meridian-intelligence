"""
Pre-computes baseline stability scores for all 195 countries.
Uses UN voting data (local, no rate limits) and a simplified
conflict proxy from GDELT article counts.

Run once before starting the server:
  cd backend
  python ../scripts/precompute_baselines.py

Output: backend/data/country_baselines.json
"""
import sys
import os
import json
import asyncio
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'backend'))

# ── All 195 UN member states with ISO codes ───────────────────────────────────
COUNTRIES = [
    {"name": "Afghanistan",                    "iso": "AFG", "code": "AF"},
    {"name": "Albania",                         "iso": "ALB", "code": "AL"},
    {"name": "Algeria",                         "iso": "DZA", "code": "DZ"},
    {"name": "Andorra",                         "iso": "AND", "code": "AD"},
    {"name": "Angola",                          "iso": "AGO", "code": "AO"},
    {"name": "Antigua and Barbuda",             "iso": "ATG", "code": "AG"},
    {"name": "Argentina",                       "iso": "ARG", "code": "AR"},
    {"name": "Armenia",                         "iso": "ARM", "code": "AM"},
    {"name": "Australia",                       "iso": "AUS", "code": "AU"},
    {"name": "Austria",                         "iso": "AUT", "code": "AT"},
    {"name": "Azerbaijan",                      "iso": "AZE", "code": "AZ"},
    {"name": "Bahamas",                         "iso": "BHS", "code": "BS"},
    {"name": "Bahrain",                         "iso": "BHR", "code": "BH"},
    {"name": "Bangladesh",                      "iso": "BGD", "code": "BD"},
    {"name": "Barbados",                        "iso": "BRB", "code": "BB"},
    {"name": "Belarus",                         "iso": "BLR", "code": "BY"},
    {"name": "Belgium",                         "iso": "BEL", "code": "BE"},
    {"name": "Belize",                          "iso": "BLZ", "code": "BZ"},
    {"name": "Benin",                           "iso": "BEN", "code": "BJ"},
    {"name": "Bhutan",                          "iso": "BTN", "code": "BT"},
    {"name": "Bolivia",                         "iso": "BOL", "code": "BO"},
    {"name": "Bosnia and Herzegovina",          "iso": "BIH", "code": "BA"},
    {"name": "Botswana",                        "iso": "BWA", "code": "BW"},
    {"name": "Brazil",                          "iso": "BRA", "code": "BR"},
    {"name": "Brunei",                          "iso": "BRN", "code": "BN"},
    {"name": "Bulgaria",                        "iso": "BGR", "code": "BG"},
    {"name": "Burkina Faso",                    "iso": "BFA", "code": "BF"},
    {"name": "Burundi",                         "iso": "BDI", "code": "BI"},
    {"name": "Cabo Verde",                      "iso": "CPV", "code": "CV"},
    {"name": "Cambodia",                        "iso": "KHM", "code": "KH"},
    {"name": "Cameroon",                        "iso": "CMR", "code": "CM"},
    {"name": "Canada",                          "iso": "CAN", "code": "CA"},
    {"name": "Central African Republic",        "iso": "CAF", "code": "CF"},
    {"name": "Chad",                            "iso": "TCD", "code": "TD"},
    {"name": "Chile",                           "iso": "CHL", "code": "CL"},
    {"name": "China",                           "iso": "CHN", "code": "CN"},
    {"name": "Colombia",                        "iso": "COL", "code": "CO"},
    {"name": "Comoros",                         "iso": "COM", "code": "KM"},
    {"name": "Congo",                           "iso": "COG", "code": "CG"},
    {"name": "Costa Rica",                      "iso": "CRI", "code": "CR"},
    {"name": "Cote d'Ivoire",                   "iso": "CIV", "code": "CI"},
    {"name": "Croatia",                         "iso": "HRV", "code": "HR"},
    {"name": "Cuba",                            "iso": "CUB", "code": "CU"},
    {"name": "Cyprus",                          "iso": "CYP", "code": "CY"},
    {"name": "Czech Republic",                  "iso": "CZE", "code": "CZ"},
    {"name": "Democratic Republic of Congo",    "iso": "COD", "code": "CD"},
    {"name": "Denmark",                         "iso": "DNK", "code": "DK"},
    {"name": "Djibouti",                        "iso": "DJI", "code": "DJ"},
    {"name": "Dominica",                        "iso": "DMA", "code": "DM"},
    {"name": "Dominican Republic",              "iso": "DOM", "code": "DO"},
    {"name": "Ecuador",                         "iso": "ECU", "code": "EC"},
    {"name": "Egypt",                           "iso": "EGY", "code": "EG"},
    {"name": "El Salvador",                     "iso": "SLV", "code": "SV"},
    {"name": "Equatorial Guinea",               "iso": "GNQ", "code": "GQ"},
    {"name": "Eritrea",                         "iso": "ERI", "code": "ER"},
    {"name": "Estonia",                         "iso": "EST", "code": "EE"},
    {"name": "Eswatini",                        "iso": "SWZ", "code": "SZ"},
    {"name": "Ethiopia",                        "iso": "ETH", "code": "ET"},
    {"name": "Fiji",                            "iso": "FJI", "code": "FJ"},
    {"name": "Finland",                         "iso": "FIN", "code": "FI"},
    {"name": "France",                          "iso": "FRA", "code": "FR"},
    {"name": "Gabon",                           "iso": "GAB", "code": "GA"},
    {"name": "Gambia",                          "iso": "GMB", "code": "GM"},
    {"name": "Georgia",                         "iso": "GEO", "code": "GE"},
    {"name": "Germany",                         "iso": "DEU", "code": "DE"},
    {"name": "Ghana",                           "iso": "GHA", "code": "GH"},
    {"name": "Greece",                          "iso": "GRC", "code": "GR"},
    {"name": "Grenada",                         "iso": "GRD", "code": "GD"},
    {"name": "Guatemala",                       "iso": "GTM", "code": "GT"},
    {"name": "Guinea",                          "iso": "GIN", "code": "GN"},
    {"name": "Guinea-Bissau",                   "iso": "GNB", "code": "GW"},
    {"name": "Guyana",                          "iso": "GUY", "code": "GY"},
    {"name": "Haiti",                           "iso": "HTI", "code": "HT"},
    {"name": "Honduras",                        "iso": "HND", "code": "HN"},
    {"name": "Hungary",                         "iso": "HUN", "code": "HU"},
    {"name": "Iceland",                         "iso": "ISL", "code": "IS"},
    {"name": "India",                           "iso": "IND", "code": "IN"},
    {"name": "Indonesia",                       "iso": "IDN", "code": "ID"},
    {"name": "Iran",                            "iso": "IRN", "code": "IR"},
    {"name": "Iraq",                            "iso": "IRQ", "code": "IQ"},
    {"name": "Ireland",                         "iso": "IRL", "code": "IE"},
    {"name": "Israel",                          "iso": "ISR", "code": "IL"},
    {"name": "Italy",                           "iso": "ITA", "code": "IT"},
    {"name": "Jamaica",                         "iso": "JAM", "code": "JM"},
    {"name": "Japan",                           "iso": "JPN", "code": "JP"},
    {"name": "Jordan",                          "iso": "JOR", "code": "JO"},
    {"name": "Kazakhstan",                      "iso": "KAZ", "code": "KZ"},
    {"name": "Kenya",                           "iso": "KEN", "code": "KE"},
    {"name": "Kiribati",                        "iso": "KIR", "code": "KI"},
    {"name": "Kuwait",                          "iso": "KWT", "code": "KW"},
    {"name": "Kyrgyzstan",                      "iso": "KGZ", "code": "KG"},
    {"name": "Laos",                            "iso": "LAO", "code": "LA"},
    {"name": "Latvia",                          "iso": "LVA", "code": "LV"},
    {"name": "Lebanon",                         "iso": "LBN", "code": "LB"},
    {"name": "Lesotho",                         "iso": "LSO", "code": "LS"},
    {"name": "Liberia",                         "iso": "LBR", "code": "LR"},
    {"name": "Libya",                           "iso": "LBY", "code": "LY"},
    {"name": "Liechtenstein",                   "iso": "LIE", "code": "LI"},
    {"name": "Lithuania",                       "iso": "LTU", "code": "LT"},
    {"name": "Luxembourg",                      "iso": "LUX", "code": "LU"},
    {"name": "Madagascar",                      "iso": "MDG", "code": "MG"},
    {"name": "Malawi",                          "iso": "MWI", "code": "MW"},
    {"name": "Malaysia",                        "iso": "MYS", "code": "MY"},
    {"name": "Maldives",                        "iso": "MDV", "code": "MV"},
    {"name": "Mali",                            "iso": "MLI", "code": "ML"},
    {"name": "Malta",                           "iso": "MLT", "code": "MT"},
    {"name": "Marshall Islands",                "iso": "MHL", "code": "MH"},
    {"name": "Mauritania",                      "iso": "MRT", "code": "MR"},
    {"name": "Mauritius",                       "iso": "MUS", "code": "MU"},
    {"name": "Mexico",                          "iso": "MEX", "code": "MX"},
    {"name": "Micronesia",                      "iso": "FSM", "code": "FM"},
    {"name": "Moldova",                         "iso": "MDA", "code": "MD"},
    {"name": "Monaco",                          "iso": "MCO", "code": "MC"},
    {"name": "Mongolia",                        "iso": "MNG", "code": "MN"},
    {"name": "Montenegro",                      "iso": "MNE", "code": "ME"},
    {"name": "Morocco",                         "iso": "MAR", "code": "MA"},
    {"name": "Mozambique",                      "iso": "MOZ", "code": "MZ"},
    {"name": "Myanmar",                         "iso": "MMR", "code": "MM"},
    {"name": "Namibia",                         "iso": "NAM", "code": "NA"},
    {"name": "Nauru",                           "iso": "NRU", "code": "NR"},
    {"name": "Nepal",                           "iso": "NPL", "code": "NP"},
    {"name": "Netherlands",                     "iso": "NLD", "code": "NL"},
    {"name": "New Zealand",                     "iso": "NZL", "code": "NZ"},
    {"name": "Nicaragua",                       "iso": "NIC", "code": "NI"},
    {"name": "Niger",                           "iso": "NER", "code": "NE"},
    {"name": "Nigeria",                         "iso": "NGA", "code": "NG"},
    {"name": "North Korea",                     "iso": "PRK", "code": "KP"},
    {"name": "North Macedonia",                 "iso": "MKD", "code": "MK"},
    {"name": "Norway",                          "iso": "NOR", "code": "NO"},
    {"name": "Oman",                            "iso": "OMN", "code": "OM"},
    {"name": "Pakistan",                        "iso": "PAK", "code": "PK"},
    {"name": "Palau",                           "iso": "PLW", "code": "PW"},
    {"name": "Panama",                          "iso": "PAN", "code": "PA"},
    {"name": "Papua New Guinea",                "iso": "PNG", "code": "PG"},
    {"name": "Paraguay",                        "iso": "PRY", "code": "PY"},
    {"name": "Peru",                            "iso": "PER", "code": "PE"},
    {"name": "Philippines",                     "iso": "PHL", "code": "PH"},
    {"name": "Poland",                          "iso": "POL", "code": "PL"},
    {"name": "Portugal",                        "iso": "PRT", "code": "PT"},
    {"name": "Qatar",                           "iso": "QAT", "code": "QA"},
    {"name": "Romania",                         "iso": "ROU", "code": "RO"},
    {"name": "Russia",                          "iso": "RUS", "code": "RU"},
    {"name": "Rwanda",                          "iso": "RWA", "code": "RW"},
    {"name": "Saint Kitts and Nevis",           "iso": "KNA", "code": "KN"},
    {"name": "Saint Lucia",                     "iso": "LCA", "code": "LC"},
    {"name": "Saint Vincent and the Grenadines","iso": "VCT", "code": "VC"},
    {"name": "Samoa",                           "iso": "WSM", "code": "WS"},
    {"name": "San Marino",                      "iso": "SMR", "code": "SM"},
    {"name": "Sao Tome and Principe",           "iso": "STP", "code": "ST"},
    {"name": "Saudi Arabia",                    "iso": "SAU", "code": "SA"},
    {"name": "Senegal",                         "iso": "SEN", "code": "SN"},
    {"name": "Serbia",                          "iso": "SRB", "code": "RS"},
    {"name": "Seychelles",                      "iso": "SYC", "code": "SC"},
    {"name": "Sierra Leone",                    "iso": "SLE", "code": "SL"},
    {"name": "Singapore",                       "iso": "SGP", "code": "SG"},
    {"name": "Slovakia",                        "iso": "SVK", "code": "SK"},
    {"name": "Slovenia",                        "iso": "SVN", "code": "SI"},
    {"name": "Solomon Islands",                 "iso": "SLB", "code": "SB"},
    {"name": "Somalia",                         "iso": "SOM", "code": "SO"},
    {"name": "South Africa",                    "iso": "ZAF", "code": "ZA"},
    {"name": "South Korea",                     "iso": "KOR", "code": "KR"},
    {"name": "South Sudan",                     "iso": "SSD", "code": "SS"},
    {"name": "Spain",                           "iso": "ESP", "code": "ES"},
    {"name": "Sri Lanka",                       "iso": "LKA", "code": "LK"},
    {"name": "Sudan",                           "iso": "SDN", "code": "SD"},
    {"name": "Suriname",                        "iso": "SUR", "code": "SR"},
    {"name": "Sweden",                          "iso": "SWE", "code": "SE"},
    {"name": "Switzerland",                     "iso": "CHE", "code": "CH"},
    {"name": "Syria",                           "iso": "SYR", "code": "SY"},
    {"name": "Taiwan",                          "iso": "TWN", "code": "TW"},
    {"name": "Tajikistan",                      "iso": "TJK", "code": "TJ"},
    {"name": "Tanzania",                        "iso": "TZA", "code": "TZ"},
    {"name": "Thailand",                        "iso": "THA", "code": "TH"},
    {"name": "Timor-Leste",                     "iso": "TLS", "code": "TL"},
    {"name": "Togo",                            "iso": "TGO", "code": "TG"},
    {"name": "Tonga",                           "iso": "TON", "code": "TO"},
    {"name": "Trinidad and Tobago",             "iso": "TTO", "code": "TT"},
    {"name": "Tunisia",                         "iso": "TUN", "code": "TN"},
    {"name": "Turkey",                          "iso": "TUR", "code": "TR"},
    {"name": "Turkmenistan",                    "iso": "TKM", "code": "TM"},
    {"name": "Tuvalu",                          "iso": "TUV", "code": "TV"},
    {"name": "Uganda",                          "iso": "UGA", "code": "UG"},
    {"name": "Ukraine",                         "iso": "UKR", "code": "UA"},
    {"name": "United Arab Emirates",            "iso": "ARE", "code": "AE"},
    {"name": "United Kingdom",                  "iso": "GBR", "code": "GB"},
    {"name": "United States of America",        "iso": "USA", "code": "US"},
    {"name": "Uruguay",                         "iso": "URY", "code": "UY"},
    {"name": "Uzbekistan",                      "iso": "UZB", "code": "UZ"},
    {"name": "Vanuatu",                         "iso": "VUT", "code": "VU"},
    {"name": "Venezuela",                       "iso": "VEN", "code": "VE"},
    {"name": "Vietnam",                         "iso": "VNM", "code": "VN"},
    {"name": "Yemen",                           "iso": "YEM", "code": "YE"},
    {"name": "Zambia",                          "iso": "ZMB", "code": "ZM"},
    {"name": "Zimbabwe",                        "iso": "ZWE", "code": "ZW"},
]

# Known conflict/instability scores — manually set for countries
# where data is sparse or situation is well-known
# Scale: 0 = active war, 100 = fully stable
MANUAL_OVERRIDES = {
    "Syria":       12,
    "Yemen":       10,
    "Somalia":     15,
    "South Sudan": 18,
    "Afghanistan": 14,
    "Myanmar":     22,
    "Sudan":       20,
    "Haiti":       25,
    "Libya":       28,
    "Iraq":        32,
    "Mali":        30,
    "Burkina Faso": 28,
    "North Korea": 35,
    "Russia":      40,
    "Ukraine":     20,
    "Israel":      38,
    "Iran":        42,
    "Venezuela":   38,
    "Ethiopia":    35,
    "Pakistan":    45,
}


def load_un_voting_df():
    """Loads the UN voting CSV."""
    data_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        '..', 'backend', 'data', 'un_voting_data.csv'
    )
    df = pd.read_csv(data_path, low_memory=False)
    df["ms_name"] = df["ms_name"].str.strip().str.upper()
    df["ms_vote"] = df["ms_vote"].str.strip().str.upper()
    df["date"]    = pd.to_datetime(df["date"], errors="coerce")
    df["year"]    = df["date"].dt.year
    return df


def compute_country_stability(country_name: str, df: pd.DataFrame) -> float:
    """
    Computes a baseline stability score for a single country
    using only UN voting data — no external API calls needed.

    Methodology:
    1. Compute how aligned this country is with the global median vote
       (countries that vote with the majority tend to be more stable)
    2. Compute recent voting participation rate
       (countries in conflict often miss votes)
    3. Combine into a 0-100 score

    This is a proxy measure — not as accurate as the full 4-agent score
    but sufficient for the globe's baseline colouring.
    """
    name = country_name.strip().upper()
    country_df = df[df["ms_name"].str.contains(name, na=False)]

    if len(country_df) == 0:
        return 55.0  # Unknown country — neutral default

    # Participation rate — how often does this country vote vs abstain/absent
    recent = country_df[country_df["year"] >= 2015]
    if len(recent) == 0:
        return 55.0

    valid_votes    = recent[recent["ms_vote"].isin(["Y", "N", "A"])]
    participation  = len(valid_votes) / max(len(recent), 1)

    # Compute alignment with majority on each resolution
    # Get all resolutions this country voted on recently
    country_resolutions = set(recent["undl_id"].tolist())

    # For each resolution, find the majority vote
    majority_alignment = []
    sample_resolutions = list(country_resolutions)[:500]  # Sample for speed

    resolution_votes = df[df["undl_id"].isin(sample_resolutions)]

    for res_id in sample_resolutions:
        res_df     = resolution_votes[resolution_votes["undl_id"] == res_id]
        country_vote = recent[recent["undl_id"] == res_id]["ms_vote"].values

        if len(country_vote) == 0:
            continue

        # Find majority vote for this resolution
        vote_counts = res_df["ms_vote"].value_counts()
        if len(vote_counts) == 0:
            continue

        majority_vote = vote_counts.index[0]
        aligned       = country_vote[0] == majority_vote
        majority_alignment.append(1 if aligned else 0)

    if not majority_alignment:
        alignment_score = 0.5
    else:
        alignment_score = sum(majority_alignment) / len(majority_alignment)

    # Combine: 60% weight on majority alignment, 40% on participation
    raw_score = (alignment_score * 0.6 + participation * 0.4) * 100

    # Normalise to 35-85 range — pure UN data can't distinguish
    # between highly stable democracies and moderately stable states
    # Manual overrides handle the extremes
    normalised = 35 + (raw_score / 100) * 50

    return round(normalised, 1)


def main():
    print("Loading UN voting data...")
    df = load_un_voting_df()
    print(f"Loaded {len(df):,} records.")
    print(f"Computing baseline scores for {len(COUNTRIES)} countries...")
    print()

    baselines = []
    errors    = []

    for i, country in enumerate(COUNTRIES):
        name = country["name"]

        # Use manual override if available
        if name in MANUAL_OVERRIDES:
            score = MANUAL_OVERRIDES[name]
            source = "manual"
        else:
            score  = compute_country_stability(name, df)
            source = "un_voting"

        baselines.append({
            "name":         name,
            "iso":          country["iso"],
            "code":         country["code"],
            "stability":    score,
            "source":       source,
        })

        # Progress indicator
        if (i + 1) % 20 == 0:
            print(f"  Processed {i + 1}/{len(COUNTRIES)} countries...")

    # Sort by stability score
    baselines.sort(key=lambda x: x["stability"])

    # Save to JSON
    output_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        '..', 'backend', 'data', 'country_baselines.json'
    )

    with open(output_path, 'w') as f:
        json.dump(baselines, f, indent=2)

    print()
    print(f"Saved {len(baselines)} country baselines to country_baselines.json")
    print()
    print("Most stable countries:")
    for c in sorted(baselines, key=lambda x: x["stability"], reverse=True)[:5]:
        print(f"  {c['name']:30s} {c['stability']:.1f}/100")
    print()
    print("Least stable countries:")
    for c in sorted(baselines, key=lambda x: x["stability"])[:5]:
        print(f"  {c['name']:30s} {c['stability']:.1f}/100")


if __name__ == "__main__":
    main()
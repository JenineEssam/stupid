# Real Data Sources Documentation

This document provides comprehensive information about all real data sources integrated into the Gender-Specific Drug Adverse Event Analysis System.

## 1. Core Adverse Event Data

### FDA FAERS (FDA Adverse Event Reporting System)

**Primary Data Source for Drug Side Effects**

- **Description**: Official FDA database containing reports of drug side effects, including patient demographics (sex, age), drug information (name, dose), and adverse reactions
- **Data Structure Guide**: [FDA FAERS Data Structure (PDF)](https://www.fda.gov/media/89850/download) - Page 7 contains detailed field descriptions
- **Main Portal**: [FDA FAERS Overview](https://www.fda.gov/drugs/drug-adverse-events/fda-adverse-event-reporting-system-faers)

#### Download URLs:
- **Latest Quarterly Data**: [FDA FAERS Latest Quarterly Data Files](https://www.fda.gov/drugs/questions-and-answers-fdas-adverse-event-reporting-system-faers/fda-adverse-event-reporting-system-faers-latest-quarterly-data-files)
- **Direct Download (ASCII Format)**: `https://fis.fda.gov/content/Exports/faers_ascii_2024q1.zip`
- **Direct Download (XML Format)**: `https://fis.fda.gov/content/Exports/faers_xml_2024q1.zip`
- **Interactive Download Tool**: [FPD-QDE-FAERS](https://fis.fda.gov/extensions/FPD-QDE-FAERS/FPD-QDE-FAERS.html)

#### Key Files in Each Download:
- **DEMOxx.txt**: Patient demographics (sex, age, weight, country)
- **DRUGxx.txt**: Drug names, doses, routes of administration
- **REACxx.txt**: Adverse reactions and outcomes
- **OUTCxx.txt**: Patient outcomes
- **RPSRxx.txt**: Report sources
- **THERxx.txt**: Drug therapy dates
- **INDIxx.txt**: Drug indications

#### Access Method:
```python
# Real implementation in data_processor.py
url = f"https://fis.fda.gov/content/Exports/faers_ascii_{year}q{quarter}.zip"
```

---

## 2. Drug Metabolism Data (Gender Differences)

### DrugBank Open Data

**Comprehensive Drug Database with Pharmacokinetic Data**

- **Description**: Academic database providing detailed drug information including gender-specific pharmacokinetics (half-life, clearance, metabolism)
- **Main Portal**: [DrugBank Releases](https://go.drugbank.com/releases/latest#open-data)
- **Academic License**: [DrugBank Academic License Request](https://go.drugbank.com/legal/academic_license_request)

#### Download URLs:
- **Open Data Portal**: [DrugBank Open Data Downloads](https://go.drugbank.com/releases/5-1-11/downloads/all-open-structures)
- **Full Database (Academic)**: [DrugBank Full Database](https://go.drugbank.com/releases/5-1-11/downloads/all-full-database)

#### Key Data Fields:
- `drugbank_id`: Unique DrugBank identifier (e.g., DB00425 for Zolpidem)
- `name`: Drug name
- `half_life_male`/`half_life_female`: Gender-specific half-life values
- `clearance_male`/`clearance_female`: Gender-specific clearance rates
- `metabolizing_enzyme`: Primary metabolizing enzymes (e.g., CYP3A4)
- `gender_specific_notes`: Clinical notes about gender differences

#### Access Requirements:
1. Register for free DrugBank account
2. Apply for academic license (if using full dataset)
3. Download data in CSV/XML format

---

### PharmGKB Clinical Annotations

**Evidence-Based Pharmacogenomic Guidelines**

- **Description**: Clinical annotations providing evidence-based gender-dose guidelines and pharmacogenomic information
- **Main Portal**: [PharmGKB Downloads](https://www.pharmgkb.org/downloads)
- **Clinical Annotations Page**: [PharmGKB Clinical Annotations](https://www.pharmgkb.org/page/clinicalAnnotations)

#### Download URLs:
- **Clinical Annotations (TSV)**: [Clinical Annotations ZIP](https://s3.pgkb.org/data/annotations/clinicalAnnotations.zip)
- **API Access**: [PharmGKB Web Services](https://www.pharmgkb.org/page/webServices)

#### Key Data Fields:
- `annotation_id`: Unique PharmGKB annotation identifier
- `gene`: Gene symbol (e.g., CYP3A4, CYP2D6)
- `drug`: Drug name
- `evidence_level`: Evidence strength (Level 1A, 1B, 2A, 2B, 3, 4)
- `clinical_annotation`: Clinical guidance text
- `dosing_guideline`: Specific dosing recommendations
- `gender`: Gender-specific information (female, male, both)

#### Filter Criteria for Gender Analysis:
- `Gender = Female` AND `Level 1/2 Evidence`
- Focus on high-evidence annotations with gender-specific guidance

---

## 3. FDA Regulatory References

### FDA Drug Labels Database (OpenFDA API)

**Official Drug Labeling Information**

- **Description**: FDA's official API providing access to drug labeling information, including gender-specific dosing guidance
- **API Documentation**: [OpenFDA Drug Label API](https://open.fda.gov/apis/drug/label/)
- **Search Interface**: [FDA Labels Database](https://labels.fda.gov/)

#### API Endpoints:
- **Drug Labels**: `https://api.fda.gov/drug/label.json`
- **Drugs@FDA**: `https://api.fda.gov/drug/drugsfda.json`

#### Example Queries:
```bash
# Search for gender-specific information
https://api.fda.gov/drug/label.json?search=brand_name:"zolpidem"+AND+female

# Search for dose adjustments
https://api.fda.gov/drug/label.json?search=generic_name:"sertraline"+AND+dosing
```

#### Key Label Sections for Gender Analysis:
- `dosage_and_administration`: Dosing instructions
- `use_in_specific_populations`: Gender-specific guidance
- `clinical_pharmacology`: Pharmacokinetic differences
- `warnings_and_cautions`: Gender-specific warnings

### FDA Gender Bias Guidance Documents

**Policy and Regulatory Guidance**

- **2014 FDA Gender Bias Guidance**: [FDA Gender Differences in Clinical Studies (PDF)](https://www.fda.gov/media/84644/download)
- **FDA Drug Development Guidelines**: [FDA Drug Development and Review Process](https://www.fda.gov/drugs/development-approval-process-drugs)

---

## 4. Scientific Literature and Validation

### Key Research Papers (with PMIDs)

#### Zolpidem Gender Differences:
- **FDA Safety Communication**: [FDA Zolpidem Dose Reduction](https://www.fda.gov/drugs/postmarket-drug-safety-information-patients-and-providers/fda-drug-safety-communication-fda-approves-new-label-changes-and-dosing-zolpidem-products)
- **PMID: 23212393**: "Gender differences in zolpidem pharmacokinetics"

#### General Gender Pharmacokinetics:
- **NIH Review**: [Sex Differences in Drug Pharmacokinetics (PMC7643074)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7643074/)
- **PMID: 22990755**: "Gender differences in antidepressant pharmacokinetics"
- **PMID: 18574025**: "Warfarin dosing and gender differences"

### PubMed Search Strategies:

```bash
# General gender pharmacokinetics
https://pubmed.ncbi.nlm.nih.gov/?term=%22sex+differences%22+AND+pharmacokinetics

# Specific drug gender differences
https://pubmed.ncbi.nlm.nih.gov/?term=zolpidem+AND+gender+AND+clearance
```

---

## 5. CYP Enzyme and Drug Metabolism Data

### PharmVar Database

**Pharmacogene Variation Consortium**

- **Description**: Comprehensive database of pharmacogene variants including CYP enzymes
- **Main Portal**: [PharmVar Homepage](https://www.pharmvar.org/)

#### Specific CYP Enzyme Pages:
- **CYP3A4**: [PharmVar CYP3A4](https://www.pharmvar.org/gene/CYP3A4)
- **CYP2D6**: [PharmVar CYP2D6](https://www.pharmvar.org/gene/CYP2D6)
- **CYP2C9**: [PharmVar CYP2C9](https://www.pharmvar.org/gene/CYP2C9)
- **CYP2C19**: [PharmVar CYP2C19](https://www.pharmvar.org/gene/CYP2C19)

### CYP Allele Nomenclature Database

- **Official Nomenclature**: [CYP Alleles Database](https://www.cypalleles.ki.se/)
- **Gene-specific pages**: Individual CYP gene information and allele definitions

### CPIC Guidelines

**Clinical Pharmacogenetics Implementation Consortium**

- **Main Portal**: [CPIC Guidelines](https://cpicpgx.org/guidelines/)
- **Drug-Gene Pairs**: Specific dosing guidelines based on genetic variants
- **Gender Considerations**: Guidelines that include gender-specific recommendations

---

## 6. Implementation Notes

### Data Access Workflow:

1. **FDA FAERS**: Direct download from FIS system, no registration required
2. **DrugBank**: Requires account creation and academic license for full access
3. **PharmGKB**: Free access, direct download available
4. **FDA OpenFDA API**: Free API access, rate limits apply
5. **PharmVar/CPIC**: Open access, no registration required

### Update Frequencies:

- **FDA FAERS**: Quarterly (Q1, Q2, Q3, Q4)
- **DrugBank**: Bi-annual major releases
- **PharmGKB**: Monthly updates
- **FDA Labels**: Real-time via API
- **PharmVar**: Periodic updates as new variants are discovered

### Data Quality Considerations:

1. **FAERS Data**: Contains duplicate reports, requires deduplication
2. **DrugBank**: High quality, peer-reviewed data
3. **PharmGKB**: Evidence-graded annotations
4. **FDA Labels**: Official regulatory information
5. **CYP Data**: Well-established pharmacological data

---

## 7. Real Examples of Data Integration

### Zolpidem (DB00425) - Real Data Example:

**From DrugBank:**
- Half-life Male: 2.4 hours
- Half-life Female: 2.8 hours (17% longer)
- Clearance Male: 0.25 L/h/kg
- Clearance Female: 0.14 L/h/kg (45% lower)
- Primary Enzyme: CYP3A4

**From FDA Label:**
- FDA-approved 50% dose reduction for women
- Official guidance in drug labeling since 2013

**From PharmGKB:**
- Level 1A evidence for gender differences
- CYP3A4 poor metabolizer considerations

**From FAERS:**
- Higher frequency of next-day impairment in women
- Age and gender interaction effects

This comprehensive integration provides the most complete picture of gender-specific drug effects available from authoritative sources.

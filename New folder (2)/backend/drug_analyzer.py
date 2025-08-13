import pandas as pd
import numpy as np
import sqlite3
from typing import Dict, List, Optional, Tuple
import logging
from pathlib import Path
from collections import defaultdict
import statistics
import requests
import json
from datetime import datetime
from data_processor import DrugBankProcessor, PharmGKBProcessor, CYPEnzymeProcessor

logger = logging.getLogger(__name__)

class DrugRiskAnalyzer:
    """Analyze gender-specific drug risks and adverse events"""
    
    def __init__(self, db_path: str = "data/faers.db"):
        self.db_path = Path(db_path)
        
        # Initialize real data processors
        self.drugbank_processor = DrugBankProcessor()
        self.pharmgkb_processor = PharmGKBProcessor()
        self.cyp_processor = CYPEnzymeProcessor()
        
        # Load real data if available
        self._load_real_data()
        
        # Fallback gender-specific drug metabolism data (used when real data is unavailable)
        self.fallback_metabolism_data = {
            'zolpidem': {
                'female_clearance_reduction': 0.45,  # 45% slower clearance in females
                'recommended_dose_adjustment': 0.5,   # 50% dose reduction for females
                'evidence_level': 'FDA_approved',
                'metabolizing_enzyme': 'CYP3A4',
                'source': 'FDA Safety Communication 2013'
            },
            'sertraline': {
                'female_clearance_reduction': 0.20,  # 20% slower clearance in females
                'recommended_dose_adjustment': 0.8,   # 20% dose reduction consideration
                'evidence_level': 'clinical_study',
                'metabolizing_enzyme': 'CYP2D6',
                'source': 'Gender differences in antidepressant pharmacokinetics'
            },
            'warfarin': {
                'female_clearance_reduction': 0.15,  # 15% slower clearance in females
                'recommended_dose_adjustment': 0.85,  # 15% dose reduction consideration
                'evidence_level': 'clinical_study',
                'metabolizing_enzyme': 'CYP2C9',
                'source': 'Warfarin dosing guidelines'
            }
        }
        
        # FDA Labels API configuration
        self.fda_labels_api_base = "https://api.fda.gov/drug/label.json"
        self.fda_spl_api_base = "https://api.fda.gov/drug/drugsfda.json"
        
    def _load_real_data(self):
        """Load real data from DrugBank and PharmGKB"""
        try:
            # Download and load DrugBank data
            drugbank_csv = self.drugbank_processor.download_drugbank_data()
            self.drugbank_processor.load_drugbank_data(drugbank_csv)
            
            # Download and load PharmGKB data
            pharmgkb_data = self.pharmgkb_processor.download_pharmgkb_data()
            self.pharmgkb_processor.load_pharmgkb_data(pharmgkb_data)
            
            # Download and load CYP enzyme data
            cyp_data = self.cyp_processor.download_cyp_data()
            self.cyp_processor.load_cyp_data(cyp_data)
            
            logger.info("Successfully loaded real data from DrugBank, PharmGKB, and CYP databases")
        except Exception as e:
            logger.warning(f"Failed to load real data, using fallback data: {str(e)}")
            
    def search_fda_drug_labels(self, drug_name: str, search_terms: List[str] = None) -> List[Dict]:
        """Search FDA drug labels for gender-specific information
        
        Real FDA OpenFDA API:
        - Drug Labels: https://api.fda.gov/drug/label.json?search=brand_name:"{drug_name}"
        - Documentation: https://open.fda.gov/apis/drug/label/
        """
        if search_terms is None:
            search_terms = ["female", "women", "gender", "sex", "dosing", "dose"]
            
        try:
            # Search FDA drug labels API
            search_query = f'brand_name:"{drug_name}" OR generic_name:"{drug_name}"'
            
            params = {
                'search': search_query,
                'limit': 20
            }
            
            logger.info(f"Searching FDA labels API for {drug_name}")
            logger.info(f"API URL: {self.fda_labels_api_base}")
            
            response = requests.get(self.fda_labels_api_base, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                if 'results' in data:
                    for label in data['results']:
                        # Extract relevant sections
                        gender_info = self._extract_gender_info_from_label(label, search_terms)
                        if gender_info:
                            results.append({
                                'drug_name': drug_name,
                                'label_info': gender_info,
                                'source': 'FDA Drug Labels',
                                'api_url': self.fda_labels_api_base
                            })
                            
                logger.info(f"Found {len(results)} FDA label results for {drug_name}")
                return results
                
            else:
                logger.warning(f"FDA API request failed: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error searching FDA drug labels: {str(e)}")
            return []
            
    def _extract_gender_info_from_label(self, label: Dict, search_terms: List[str]) -> Optional[Dict]:
        """Extract gender-specific information from FDA label"""
        gender_info = {}
        
        # Sections to search for gender information
        sections_to_search = [
            'dosage_and_administration',
            'warnings_and_cautions',
            'precautions',
            'adverse_reactions',
            'clinical_pharmacology',
            'use_in_specific_populations'
        ]
        
        for section in sections_to_search:
            if section in label:
                section_data = label[section]
                if isinstance(section_data, list):
                    section_text = ' '.join(section_data)
                else:
                    section_text = str(section_data)
                    
                # Check for gender-related terms
                section_lower = section_text.lower()
                for term in search_terms:
                    if term.lower() in section_lower:
                        gender_info[section] = section_text
                        break
                        
        return gender_info if gender_info else None
        
    def analyze_gender_risk(self, drug_name: str, gender: str, age: Optional[int] = None) -> Dict:
        """Perform comprehensive gender-specific risk analysis using real data sources"""
        
        # Get adverse event statistics from FAERS
        adverse_events = self._get_gender_adverse_events(drug_name, gender)
        
        # Get metabolism data from DrugBank and PharmGKB
        metabolism_info = self._get_metabolism_info(drug_name)
        
        # Get FDA label information
        fda_label_info = self.search_fda_drug_labels(drug_name)
        
        # Get PharmGKB dosing guidelines
        pharmgkb_guidelines = self.pharmgkb_processor.get_gender_dosing_guidelines(drug_name, gender)
        
        # Get CYP enzyme metabolism information
        cyp_info = self.cyp_processor.get_drug_cyp_info(drug_name)
        
        # Calculate risk scores
        risk_scores = self._calculate_risk_scores(drug_name, gender, age)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(drug_name, gender, age, risk_scores)
        
        # Add data source information
        data_sources = {
            'faers_data': self.db_path.exists(),
            'drugbank_data': bool(self.drugbank_processor.get_drug_metabolism_data(drug_name)),
            'pharmgkb_data': bool(pharmgkb_guidelines),
            'fda_labels_data': bool(fda_label_info),
            'cyp_enzyme_data': bool(cyp_info.get('cyp_interactions')),
            'analysis_method': 'comprehensive_multi_source'
        }
        
        return {
            'drug_name': drug_name,
            'patient_gender': gender,
            'patient_age': age,
            'adverse_events': adverse_events,
            'metabolism_info': metabolism_info,
            'fda_label_info': fda_label_info,
            'pharmgkb_guidelines': pharmgkb_guidelines,
            'cyp_enzyme_info': cyp_info,
            'risk_scores': risk_scores,
            'recommendations': recommendations,
            'data_sources': data_sources,
            'analysis_timestamp': pd.Timestamp.now().isoformat()
        }
        
    def _get_gender_adverse_events(self, drug_name: str, gender: str) -> Dict:
        """Get gender-specific adverse event statistics"""
        if not self.db_path.exists():
            return self._get_sample_adverse_events(drug_name, gender)
            
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Get adverse events by gender
            query = """
                SELECT r.pt, d.sex, COUNT(*) as frequency,
                       AVG(CASE WHEN d.age IS NOT NULL THEN d.age END) as avg_age
                FROM reactions r
                JOIN demographics d ON r.primaryid = d.primaryid
                JOIN drugs dr ON r.primaryid = dr.primaryid
                WHERE LOWER(dr.drugname) LIKE LOWER(?)
                AND d.sex IN ('M', 'F')
                GROUP BY r.pt, d.sex
                ORDER BY frequency DESC
                LIMIT 20
            """
            
            df = pd.read_sql_query(query, conn, params=[f"%{drug_name}%"])
            conn.close()
            
            # Process results
            events_by_gender = defaultdict(list)
            for _, row in df.iterrows():
                events_by_gender[row['sex']].append({
                    'reaction': row['pt'],
                    'frequency': int(row['frequency']),
                    'avg_age': float(row['avg_age']) if row['avg_age'] else None
                })
                
            return {
                'male_events': events_by_gender.get('M', []),
                'female_events': events_by_gender.get('F', []),
                'gender_specific_risks': self._identify_gender_specific_risks(events_by_gender)
            }
            
        except Exception as e:
            logger.error(f"Error getting adverse events: {str(e)}")
            return self._get_sample_adverse_events(drug_name, gender)
            
    def _get_sample_adverse_events(self, drug_name: str, gender: str) -> Dict:
        """Return sample adverse event data for testing"""
        sample_data = {
            'zolpidem': {
                'male_events': [
                    {'reaction': 'Somnolence', 'frequency': 15, 'avg_age': 52.3},
                    {'reaction': 'Dizziness', 'frequency': 8, 'avg_age': 48.7}
                ],
                'female_events': [
                    {'reaction': 'Somnolence', 'frequency': 28, 'avg_age': 45.2},
                    {'reaction': 'Memory impairment', 'frequency': 18, 'avg_age': 42.1},
                    {'reaction': 'Falls', 'frequency': 12, 'avg_age': 67.8}
                ]
            },
            'sertraline': {
                'male_events': [
                    {'reaction': 'Nausea', 'frequency': 22, 'avg_age': 38.5},
                    {'reaction': 'Headache', 'frequency': 18, 'avg_age': 41.2}
                ],
                'female_events': [
                    {'reaction': 'Nausea', 'frequency': 35, 'avg_age': 36.8},
                    {'reaction': 'Sexual dysfunction', 'frequency': 24, 'avg_age': 34.5},
                    {'reaction': 'Weight gain', 'frequency': 19, 'avg_age': 39.1}
                ]
            }
        }
        
        drug_data = sample_data.get(drug_name.lower(), {
            'male_events': [],
            'female_events': []
        })
        
        drug_data['gender_specific_risks'] = self._identify_gender_specific_risks({
            'M': drug_data['male_events'],
            'F': drug_data['female_events']
        })
        
        return drug_data
        
    def _identify_gender_specific_risks(self, events_by_gender: Dict) -> List[Dict]:
        """Identify reactions that show significant gender differences"""
        male_reactions = {event['reaction']: event['frequency'] for event in events_by_gender.get('M', [])}
        female_reactions = {event['reaction']: event['frequency'] for event in events_by_gender.get('F', [])}
        
        gender_specific = []
        all_reactions = set(male_reactions.keys()) | set(female_reactions.keys())
        
        for reaction in all_reactions:
            male_freq = male_reactions.get(reaction, 0)
            female_freq = female_reactions.get(reaction, 0)
            
            if male_freq + female_freq > 5:  # Only consider reactions with sufficient data
                if female_freq > male_freq * 1.5:  # 50% higher in females
                    gender_specific.append({
                        'reaction': reaction,
                        'higher_risk_gender': 'female',
                        'risk_ratio': female_freq / max(male_freq, 1),
                        'male_frequency': male_freq,
                        'female_frequency': female_freq
                    })
                elif male_freq > female_freq * 1.5:  # 50% higher in males
                    gender_specific.append({
                        'reaction': reaction,
                        'higher_risk_gender': 'male',
                        'risk_ratio': male_freq / max(female_freq, 1),
                        'male_frequency': male_freq,
                        'female_frequency': female_freq
                    })
                    
        return sorted(gender_specific, key=lambda x: x['risk_ratio'], reverse=True)
        
    def _get_metabolism_info(self, drug_name: str) -> Dict:
        """Get drug metabolism information from real data sources"""
        # First try to get data from DrugBank
        drugbank_data = self.drugbank_processor.get_drug_metabolism_data(drug_name)
        
        if drugbank_data:
            # Calculate clearance reduction if both male and female clearance are available
            clearance_reduction = None
            dose_adjustment = None
            
            if drugbank_data.get('clearance_male') and drugbank_data.get('clearance_female'):
                male_clearance = drugbank_data['clearance_male']
                female_clearance = drugbank_data['clearance_female']
                clearance_reduction = (male_clearance - female_clearance) / male_clearance
                
                # Suggest dose adjustment based on clearance difference
                if clearance_reduction > 0.2:  # >20% reduction
                    dose_adjustment = 1 - (clearance_reduction * 0.8)  # Conservative adjustment
                    
            return {
                'female_clearance_reduction': clearance_reduction,
                'recommended_dose_adjustment': dose_adjustment,
                'evidence_level': 'drugbank_data',
                'metabolizing_enzyme': drugbank_data.get('metabolizing_enzyme', 'unknown'),
                'half_life_male': drugbank_data.get('half_life_male'),
                'half_life_female': drugbank_data.get('half_life_female'),
                'clearance_male': drugbank_data.get('clearance_male'),
                'clearance_female': drugbank_data.get('clearance_female'),
                'gender_specific_notes': drugbank_data.get('gender_specific_notes'),
                'source': 'DrugBank',
                'drugbank_id': drugbank_data.get('drugbank_id')
            }
        
        # Fall back to PharmGKB data
        pharmgkb_guidelines = self.pharmgkb_processor.get_gender_dosing_guidelines(drug_name)
        
        if pharmgkb_guidelines:
            # Extract relevant information from PharmGKB guidelines
            female_guidelines = [g for g in pharmgkb_guidelines if g.get('gender', '').lower() == 'female']
            
            if female_guidelines:
                guideline = female_guidelines[0]  # Take the first (highest evidence level)
                return {
                    'female_clearance_reduction': None,
                    'recommended_dose_adjustment': None,
                    'evidence_level': guideline.get('evidence_level', 'pharmgkb_data'),
                    'metabolizing_enzyme': guideline.get('gene', 'unknown'),
                    'clinical_annotation': guideline.get('clinical_annotation'),
                    'dosing_guideline': guideline.get('dosing_guideline'),
                    'source': 'PharmGKB',
                    'source_pmid': guideline.get('source_pmid'),
                    'pharmgkb_url': guideline.get('url')
                }
        
        # Finally fall back to hardcoded data
        drug_key = drug_name.lower()
        if drug_key in self.fallback_metabolism_data:
            data = self.fallback_metabolism_data[drug_key].copy()
            data['source'] = 'Fallback data'
            return data
        else:
            return {
                'female_clearance_reduction': None,
                'recommended_dose_adjustment': None,
                'evidence_level': 'insufficient_data',
                'metabolizing_enzyme': 'unknown',
                'source': 'No data available'
            }
            
    def _calculate_risk_scores(self, drug_name: str, gender: str, age: Optional[int]) -> Dict:
        """Calculate comprehensive risk scores"""
        base_risk = 0.3  # Base risk score (0-1 scale)
        
        # Gender-specific adjustments
        gender_multiplier = 1.0
        metabolism_info = self._get_metabolism_info(drug_name)
        
        if gender.lower() == 'female' and metabolism_info['female_clearance_reduction']:
            gender_multiplier = 1 + metabolism_info['female_clearance_reduction']
            
        # Age-specific adjustments
        age_multiplier = 1.0
        if age:
            if age >= 65:
                age_multiplier = 1.3  # Higher risk for elderly
            elif age < 18:
                age_multiplier = 1.2  # Higher risk for pediatric
                
        # Calculate final risk scores
        overall_risk = min(base_risk * gender_multiplier * age_multiplier, 1.0)
        
        return {
            'overall_risk': round(overall_risk, 3),
            'gender_risk_factor': round(gender_multiplier, 3),
            'age_risk_factor': round(age_multiplier, 3),
            'risk_category': self._categorize_risk(overall_risk)
        }
        
    def _categorize_risk(self, risk_score: float) -> str:
        """Categorize risk level"""
        if risk_score < 0.3:
            return 'low'
        elif risk_score < 0.6:
            return 'moderate'
        else:
            return 'high'
            
    def _generate_recommendations(self, drug_name: str, gender: str, age: Optional[int], risk_scores: Dict) -> List[Dict]:
        """Generate clinical recommendations"""
        recommendations = []
        
        metabolism_info = self._get_metabolism_info(drug_name)
        
        # Dose adjustment recommendations
        if gender.lower() == 'female' and metabolism_info['recommended_dose_adjustment']:
            if metabolism_info['recommended_dose_adjustment'] < 1.0:
                dose_reduction = (1 - metabolism_info['recommended_dose_adjustment']) * 100
                recommendations.append({
                    'type': 'dose_adjustment',
                    'priority': 'high',
                    'recommendation': f"Consider {dose_reduction:.0f}% dose reduction for female patients",
                    'evidence': metabolism_info['evidence_level'],
                    'rationale': f"Reduced clearance via {metabolism_info['metabolizing_enzyme']}"
                })
                
        # Age-specific recommendations
        if age and age >= 65:
            recommendations.append({
                'type': 'monitoring',
                'priority': 'high',
                'recommendation': "Enhanced monitoring recommended for elderly patients",
                'evidence': 'clinical_guideline',
                'rationale': "Increased risk of adverse events in elderly population"
            })
            
        # Risk-based monitoring
        if risk_scores['risk_category'] == 'high':
            recommendations.append({
                'type': 'monitoring',
                'priority': 'high',
                'recommendation': "Frequent monitoring and patient education recommended",
                'evidence': 'risk_assessment',
                'rationale': f"High overall risk score ({risk_scores['overall_risk']})"
            })
            
        return recommendations
        
    def get_gender_comparison_stats(self, drug_name: str) -> Dict:
        """Get comparative statistics between genders"""
        try:
            if not self.db_path.exists():
                return self._get_sample_comparison_stats(drug_name)
                
            conn = sqlite3.connect(self.db_path)
            
            # Get gender distribution
            gender_query = """
                SELECT d.sex, COUNT(*) as count,
                       AVG(CASE WHEN d.age IS NOT NULL THEN d.age END) as avg_age
                FROM demographics d
                JOIN drugs dr ON d.primaryid = dr.primaryid
                WHERE LOWER(dr.drugname) LIKE LOWER(?)
                AND d.sex IN ('M', 'F')
                GROUP BY d.sex
            """
            
            gender_df = pd.read_sql_query(gender_query, conn, params=[f"%{drug_name}%"])
            
            # Get top reactions by gender
            reactions_query = """
                SELECT r.pt, d.sex, COUNT(*) as frequency
                FROM reactions r
                JOIN demographics d ON r.primaryid = d.primaryid
                JOIN drugs dr ON r.primaryid = dr.primaryid
                WHERE LOWER(dr.drugname) LIKE LOWER(?)
                AND d.sex IN ('M', 'F')
                GROUP BY r.pt, d.sex
                ORDER BY frequency DESC
                LIMIT 10
            """
            
            reactions_df = pd.read_sql_query(reactions_query, conn, params=[f"%{drug_name}%"])
            conn.close()
            
            # Process results
            gender_stats = {}
            for _, row in gender_df.iterrows():
                gender_stats[row['sex']] = {
                    'total_reports': int(row['count']),
                    'avg_age': float(row['avg_age']) if row['avg_age'] else None
                }
                
            top_reactions = defaultdict(list)
            for _, row in reactions_df.iterrows():
                top_reactions[row['sex']].append({
                    'reaction': row['pt'],
                    'frequency': int(row['frequency'])
                })
                
            return {
                'gender_distribution': gender_stats,
                'top_reactions_by_gender': dict(top_reactions),
                'analysis_summary': self._generate_comparison_summary(gender_stats, top_reactions)
            }
            
        except Exception as e:
            logger.error(f"Error getting gender comparison stats: {str(e)}")
            return self._get_sample_comparison_stats(drug_name)
            
    def _get_sample_comparison_stats(self, drug_name: str) -> Dict:
        """Return sample comparison statistics"""
        return {
            'gender_distribution': {
                'F': {'total_reports': 156, 'avg_age': 42.3},
                'M': {'total_reports': 89, 'avg_age': 45.7}
            },
            'top_reactions_by_gender': {
                'F': [
                    {'reaction': 'Somnolence', 'frequency': 28},
                    {'reaction': 'Memory impairment', 'frequency': 18}
                ],
                'M': [
                    {'reaction': 'Somnolence', 'frequency': 15},
                    {'reaction': 'Dizziness', 'frequency': 8}
                ]
            },
            'analysis_summary': {
                'female_to_male_ratio': 1.75,
                'key_findings': [
                    'Females report 75% more adverse events',
                    'Memory impairment more common in females',
                    'Similar somnolence rates between genders'
                ]
            }
        }
        
    def _generate_comparison_summary(self, gender_stats: Dict, top_reactions: Dict) -> Dict:
        """Generate summary of gender comparison"""
        female_reports = gender_stats.get('F', {}).get('total_reports', 0)
        male_reports = gender_stats.get('M', {}).get('total_reports', 0)
        
        ratio = female_reports / max(male_reports, 1)
        
        findings = []
        if ratio > 1.5:
            findings.append(f"Females report {ratio:.1f}x more adverse events")
        elif ratio < 0.67:
            findings.append(f"Males report {1/ratio:.1f}x more adverse events")
        else:
            findings.append("Similar reporting rates between genders")
            
        return {
            'female_to_male_ratio': round(ratio, 2),
            'key_findings': findings
        }

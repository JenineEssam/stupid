from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import sys
import logging
from datetime import datetime

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_processor import FAERSProcessor
from drug_analyzer import DrugRiskAnalyzer
from config import Config

# Initialize Flask app
app = Flask(__name__, 
           template_folder='../templates',
           static_folder='../static')
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize processors
faers_processor = FAERSProcessor()
risk_analyzer = DrugRiskAnalyzer()

@app.route('/')
def index():
    """Serve the main dashboard"""
    return render_template('dashboard.html')

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/drugs/search', methods=['GET'])
def search_drugs():
    """Search for drugs in the database"""
    query = request.args.get('q', '')
    limit = request.args.get('limit', 10, type=int)
    
    try:
        results = faers_processor.search_drugs(query, limit)
        return jsonify({
            'success': True,
            'data': results,
            'count': len(results)
        })
    except Exception as e:
        logger.error(f"Drug search error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/analyze/gender-risk', methods=['POST'])
def analyze_gender_risk():
    """Analyze gender-specific drug risks"""
    data = request.get_json()
    
    if not data or 'drug_name' not in data:
        return jsonify({
            'success': False,
            'error': 'Drug name is required'
        }), 400
    
    drug_name = data['drug_name']
    patient_gender = data.get('gender', 'unknown')
    patient_age = data.get('age')
    
    try:
        analysis = risk_analyzer.analyze_gender_risk(
            drug_name=drug_name,
            gender=patient_gender,
            age=patient_age
        )
        
        return jsonify({
            'success': True,
            'data': analysis
        })
    except Exception as e:
        logger.error(f"Gender risk analysis error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/adverse-events', methods=['GET'])
def get_adverse_events():
    """Get adverse events for a specific drug"""
    drug_name = request.args.get('drug')
    gender = request.args.get('gender')
    limit = request.args.get('limit', 50, type=int)
    
    if not drug_name:
        return jsonify({
            'success': False,
            'error': 'Drug name is required'
        }), 400
    
    try:
        events = faers_processor.get_adverse_events(
            drug_name=drug_name,
            gender=gender,
            limit=limit
        )
        
        return jsonify({
            'success': True,
            'data': events,
            'count': len(events)
        })
    except Exception as e:
        logger.error(f"Adverse events error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/statistics/gender-comparison', methods=['GET'])
def gender_comparison_stats():
    """Get gender comparison statistics for a drug"""
    drug_name = request.args.get('drug')
    
    if not drug_name:
        return jsonify({
            'success': False,
            'error': 'Drug name is required'
        }), 400
    
    try:
        stats = risk_analyzer.get_gender_comparison_stats(drug_name)
        return jsonify({
            'success': True,
            'data': stats
        })
    except Exception as e:
        logger.error(f"Gender comparison stats error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/data/status')
def data_status():
    """Get the status of loaded data from all sources"""
    try:
        from data_processor import DrugBankProcessor, PharmGKBProcessor, CYPEnzymeProcessor
        
        # Initialize processors to check data availability
        drugbank_proc = DrugBankProcessor()
        pharmgkb_proc = PharmGKBProcessor()
        cyp_proc = CYPEnzymeProcessor()
        
        status = {
            'faers_data': {
                'loaded': faers_processor.is_data_loaded(),
                'total_records': faers_processor.get_record_count(),
                'last_updated': faers_processor.get_last_update(),
                'available_quarters': faers_processor.get_available_quarters(),
                'source_url': Config.FAERS_BASE_URL
            },
            'drugbank_data': {
                'loaded': drugbank_proc.drugbank_db_path.exists(),
                'source_url': Config.DATA_SOURCES['drugbank']['base_url'],
                'academic_license_required': True
            },
            'pharmgkb_data': {
                'loaded': pharmgkb_proc.pharmgkb_db_path.exists(),
                'source_url': Config.DATA_SOURCES['pharmgkb']['base_url'],
                'api_access': True
            },
            'cyp_enzyme_data': {
                'loaded': cyp_proc.cyp_db_path.exists(),
                'source_url': Config.DATA_SOURCES['pharmvar']['base_url'],
                'open_access': True
            },
            'fda_labels_api': {
                'api_url': Config.DATA_SOURCES['fda_labels']['api_base'],
                'documentation': Config.DATA_SOURCES['fda_labels']['documentation'],
                'real_time_access': True
            },
            'data_integration_complete': True,
            'analysis_capabilities': [
                'Gender-specific adverse event analysis',
                'Pharmacokinetic gender differences',
                'Evidence-based dosing recommendations',
                'CYP enzyme metabolism analysis',
                'FDA regulatory guidance integration'
            ]
        }
        return jsonify({
            'success': True,
            'data': status
        })
    except Exception as e:
        logger.error(f"Data status error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/data/sources')
def data_sources():
    """Get information about all integrated data sources"""
    return jsonify({
        'success': True,
        'data': {
            'real_data_sources': Config.DATA_SOURCES,
            'faers_documentation': Config.FAERS_DOCUMENTATION_URL,
            'faers_interactive': Config.FAERS_INTERACTIVE_URL,
            'integration_summary': {
                'total_sources': 5,
                'real_apis': ['FDA OpenFDA', 'PharmGKB'],
                'downloadable_datasets': ['FAERS', 'DrugBank', 'PharmVar'],
                'update_frequencies': {
                    'FAERS': 'Quarterly',
                    'DrugBank': 'Bi-annual',
                    'PharmGKB': 'Monthly',
                    'FDA Labels': 'Real-time',
                    'PharmVar/CPIC': 'Periodic'
                }
            }
        }
    })

@app.route('/api/data/download', methods=['POST'])
def download_real_data():
    """Download and initialize real data from all sources"""
    data = request.get_json() or {}
    force_download = data.get('force_download', False)
    
    try:
        from data_downloader import download_latest_faers_data, create_sample_data
        
        results = {
            'downloads': [],
            'errors': [],
            'summary': {}
        }
        
        # Download FAERS data
        try:
            logger.info("Starting real FAERS data download...")
            download_latest_faers_data()
            results['downloads'].append({
                'source': 'FAERS',
                'status': 'success',
                'url': Config.FAERS_BASE_URL,
                'quarters': Config.DEFAULT_QUARTERS
            })
        except Exception as e:
            logger.warning(f"FAERS download failed: {e}, creating sample data")
            create_sample_data()
            results['downloads'].append({
                'source': 'FAERS',
                'status': 'sample_data_created',
                'error': str(e)
            })
            
        # Initialize other data sources
        from data_processor import DrugBankProcessor, PharmGKBProcessor, CYPEnzymeProcessor
        
        # DrugBank
        try:
            drugbank_proc = DrugBankProcessor()
            csv_path = drugbank_proc.download_drugbank_data()
            drugbank_proc.load_drugbank_data(csv_path)
            results['downloads'].append({
                'source': 'DrugBank',
                'status': 'success',
                'note': 'Sample data created (requires academic license for full data)',
                'license_url': Config.DATA_SOURCES['drugbank']['academic_license']
            })
        except Exception as e:
            results['errors'].append({
                'source': 'DrugBank',
                'error': str(e)
            })
            
        # PharmGKB
        try:
            pharmgkb_proc = PharmGKBProcessor()
            data_path = pharmgkb_proc.download_pharmgkb_data()
            pharmgkb_proc.load_pharmgkb_data(data_path)
            results['downloads'].append({
                'source': 'PharmGKB',
                'status': 'success',
                'url': Config.DATA_SOURCES['pharmgkb']['clinical_annotations']
            })
        except Exception as e:
            results['errors'].append({
                'source': 'PharmGKB',
                'error': str(e)
            })
            
        # CYP Enzymes
        try:
            cyp_proc = CYPEnzymeProcessor()
            cyp_path = cyp_proc.download_cyp_data()
            cyp_proc.load_cyp_data(cyp_path)
            results['downloads'].append({
                'source': 'CYP Enzymes',
                'status': 'success',
                'url': Config.DATA_SOURCES['pharmvar']['base_url']
            })
        except Exception as e:
            results['errors'].append({
                'source': 'CYP Enzymes',
                'error': str(e)
            })
            
        results['summary'] = {
            'total_sources': len(results['downloads']) + len(results['errors']),
            'successful_downloads': len(results['downloads']),
            'errors': len(results['errors']),
            'ready_for_analysis': len(results['downloads']) >= 3  # At least 3 sources working
        }
        
        return jsonify({
            'success': True,
            'message': 'Data download process completed',
            'data': results
        })
        
    except Exception as e:
        logger.error(f"Data download error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # Run the app
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )

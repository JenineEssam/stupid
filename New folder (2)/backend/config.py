import os
from pathlib import Path

class Config:
    """Configuration settings for the Gender-Aware Drug Risk Tool backend"""
    
    # Flask settings
    HOST = os.getenv('HOST', '127.0.0.1')
    PORT = int(os.getenv('PORT', 5000))
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Database settings
    DATA_DIR = Path(os.getenv('DATA_DIR', 'data'))
    DB_PATH = DATA_DIR / 'faers.db'
    
    # FAERS data settings - Real FDA URLs
    FAERS_BASE_URL = 'https://fis.fda.gov/content/Exports/'
    FAERS_INTERACTIVE_URL = 'https://fis.fda.gov/extensions/FPD-QDE-FAERS/FPD-QDE-FAERS.html'
    FAERS_DOCUMENTATION_URL = 'https://www.fda.gov/media/89850/download'
    
    # Latest available quarters (updated for 2024)
    DEFAULT_QUARTERS = [
        {'year': 2024, 'quarter': 1},  # Latest available
        {'year': 2023, 'quarter': 4},
        {'year': 2023, 'quarter': 3}
    ]
    
    # Real Data Source URLs
    DATA_SOURCES = {
        'drugbank': {
            'base_url': 'https://go.drugbank.com/releases/latest#open-data',
            'academic_license': 'https://go.drugbank.com/legal/academic_license_request',
            'open_data': 'https://go.drugbank.com/releases/5-1-11/downloads/all-open-structures'
        },
        'pharmgkb': {
            'base_url': 'https://www.pharmgkb.org/downloads',
            'clinical_annotations': 'https://s3.pgkb.org/data/annotations/clinicalAnnotations.zip',
            'api_docs': 'https://www.pharmgkb.org/page/webServices'
        },
        'fda_labels': {
            'api_base': 'https://api.fda.gov/drug/label.json',
            'spl_api': 'https://api.fda.gov/drug/drugsfda.json',
            'documentation': 'https://open.fda.gov/apis/drug/label/'
        },
        'pharmvar': {
            'base_url': 'https://www.pharmvar.org/',
            'cyp3a4': 'https://www.pharmvar.org/gene/CYP3A4',
            'cyp2d6': 'https://www.pharmvar.org/gene/CYP2D6',
            'cyp2c9': 'https://www.pharmvar.org/gene/CYP2C9'
        },
        'cpic': {
            'guidelines': 'https://cpicpgx.org/guidelines/',
            'base_url': 'https://cpicpgx.org/'
        }
    }
    
    # API settings
    API_RATE_LIMIT = '100 per minute'
    MAX_RESULTS_PER_QUERY = 1000
    
    # Gender-sensitive drugs (high priority for analysis)
    PRIORITY_DRUGS = [
        'zolpidem',
        'sertraline', 
        'warfarin',
        'aspirin',
        'digoxin',
        'propranolol',
        'verapamil',
        'cyclosporine'
    ]
    
    # Risk thresholds
    RISK_THRESHOLDS = {
        'low': 0.3,
        'moderate': 0.6,
        'high': 1.0
    }
    
    # Logging settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    @classmethod
    def init_directories(cls):
        """Initialize required directories"""
        cls.DATA_DIR.mkdir(exist_ok=True)
        
    @classmethod
    def get_faers_url(cls, year: int, quarter: int, format_type: str = 'ascii') -> str:
        """Generate FAERS download URL - Real FDA FIS URLs"""
        filename = f"faers_{format_type}_{year}q{quarter}.zip"
        return cls.FAERS_BASE_URL + filename

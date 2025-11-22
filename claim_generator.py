from typing import Dict
from datetime import datetime

class ClaimGenerator:
    """Generate insurance claim forms."""
    
    def __init__(self):
        pass
    
    def generate_claim(self, patient_data: Dict, service_data: Dict) -> Dict:
        """
        Generate a medical insurance claim form.
        
        Args:
            patient_data: Patient information
            service_data: Service/procedure information
        
        Returns:
            Claim form data
        """
        claim = {
            # Patient Information
            'patient_name': patient_data.get('name', ''),
            'patient_dob': patient_data.get('date_of_birth', ''),
            'patient_id': patient_data.get('id', ''),
            'insurance_plan': patient_data.get('insurance_plan', ''),
            'policy_number': patient_data.get('policy_number', ''),
            'group_number': patient_data.get('group_number', ''),
            
            # Service Information
            'service_date': service_data.get('date', datetime.now().strftime('%Y-%m-%d')),
            'service_description': service_data.get('description', ''),
            'diagnosis_code': service_data.get('diagnosis_code', ''),  # ICD-10
            'procedure_code': service_data.get('procedure_code', ''),  # CPT
            'provider_npi': service_data.get('provider_npi', '1234567890'),
            
            # Financial
            'billed_amount': service_data.get('amount', 0),
            'units': service_data.get('units', 1),
            
            # Metadata
            'claim_id': f"CLM{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'submission_date': datetime.now().isoformat(),
            'status': 'Draft'
        }
        
        return claim
    
    def validate_claim(self, claim: Dict) -> tuple:
        """
        Validate claim form completeness.
        
        Returns:
            (is_valid, missing_fields)
        """
        required_fields = [
            'patient_name', 'patient_dob', 'insurance_plan', 'policy_number',
            'service_description', 'diagnosis_code', 'procedure_code', 'billed_amount'
        ]
        
        missing = [field for field in required_fields if not claim.get(field)]
        
        return (len(missing) == 0, missing)
    
    def get_sample_codes(self) -> Dict:
        """Get sample medical codes for testing."""
        return {
            'diagnosis_codes': {
                'J06.9': 'Upper respiratory infection',
                'I10': 'Essential hypertension',
                'E11.9': 'Type 2 diabetes mellitus',
                'M25.50': 'Pain in unspecified joint',
                'R51': 'Headache'
            },
            'procedure_codes': {
                '99213': 'Office visit, established patient, moderate complexity',
                '99214': 'Office visit, established patient, high complexity',
                '80053': 'Comprehensive metabolic panel',
                '36415': 'Venipuncture',
                '93000': 'Electrocardiogram (EKG)'
            }
        }

# Global claim generator
claim_generator = ClaimGenerator()

from typing import Dict

class EligibilityChecker:
    """Check insurance eligibility and coverage."""
    
    def __init__(self):
        # Sample insurance plans with coverage details
        self.insurance_plans = {
            'PPO Gold': {
                'type': 'PPO',
                'deductible': 1000,
                'out_of_pocket_max': 5000,
                'copay_primary': 25,
                'copay_specialist': 50,
                'coverage_percentage': 80,
                'requires_referral': False,
                'covered_services': ['Office Visit', 'Lab Tests', 'Imaging', 'Surgery', 'Emergency']
            },
            'HMO Basic': {
                'type': 'HMO',
                'deductible': 500,
                'out_of_pocket_max': 3000,
                'copay_primary': 15,
                'copay_specialist': 30,
                'coverage_percentage': 90,
                'requires_referral': True,
                'covered_services': ['Office Visit', 'Lab Tests', 'Preventive Care']
            },
            'Medicare Part B': {
                'type': 'Medicare',
                'deductible': 226,
                'out_of_pocket_max': 99999,  # No limit
                'copay_primary': 0,
                'copay_specialist': 0,
                'coverage_percentage': 80,
                'requires_referral': False,
                'covered_services': ['Office Visit', 'Lab Tests', 'Imaging', 'Surgery', 'Preventive Care']
            },
            'Medicaid': {
                'type': 'Medicaid',
                'deductible': 0,
                'out_of_pocket_max': 0,
                'copay_primary': 0,
                'copay_specialist': 0,
                'coverage_percentage': 100,
                'requires_referral': False,
                'covered_services': ['Office Visit', 'Lab Tests', 'Imaging', 'Emergency', 'Preventive Care']
            }
        }
    
    def check_eligibility(self, insurance_plan: str, service_type: str) -> Dict:
        """
        Check if a service is covered by insurance.
        
        Args:
            insurance_plan: Name of insurance plan
            service_type: Type of service
        
        Returns:
            Eligibility result
        """
        plan = self.insurance_plans.get(insurance_plan)
        
        if not plan:
            return {
                'eligible': False,
                'message': f'Insurance plan "{insurance_plan}" not found in system',
                'coverage': 0
            }
        
        # Check if service is covered
        if service_type not in plan['covered_services']:
            return {
                'eligible': False,
                'message': f'{service_type} is not covered under {insurance_plan}',
                'coverage': 0,
                'requires_prior_auth': True
            }
        
        # Determine copay
        if 'specialist' in service_type.lower():
            copay = plan['copay_specialist']
        else:
            copay = plan['copay_primary']
        
        return {
            'eligible': True,
            'message': f'{service_type} is covered under {insurance_plan}',
            'coverage_percentage': plan['coverage_percentage'],
            'copay': copay,
            'deductible': plan['deductible'],
            'requires_referral': plan['requires_referral'],
            'requires_prior_auth': False
        }
    
    def estimate_patient_cost(self, insurance_plan: str, billed_amount: float, 
                             deductible_met: float = 0) -> Dict:
        """
        Estimate patient's out-of-pocket cost.
        
        Args:
            insurance_plan: Name of insurance plan
            billed_amount: Total billed amount
            deductible_met: Amount of deductible already met this year
        
        Returns:
            Cost breakdown
        """
        plan = self.insurance_plans.get(insurance_plan)
        
        if not plan:
            return {
                'patient_responsibility': billed_amount,
                'insurance_payment': 0,
                'breakdown': 'Insurance plan not found'
            }
        
        deductible = plan['deductible']
        coverage_pct = plan['coverage_percentage'] / 100
        
        # Calculate remaining deductible
        remaining_deductible = max(0, deductible - deductible_met)
        
        # Amount subject to deductible
        deductible_amount = min(billed_amount, remaining_deductible)
        
        # Amount after deductible
        after_deductible = billed_amount - deductible_amount
        
        # Insurance covers percentage of remaining
        insurance_payment = after_deductible * coverage_pct
        
        # Patient pays deductible + coinsurance
        coinsurance = after_deductible * (1 - coverage_pct)
        patient_responsibility = deductible_amount + coinsurance
        
        return {
            'billed_amount': round(billed_amount, 2),
            'deductible_portion': round(deductible_amount, 2),
            'coinsurance_portion': round(coinsurance, 2),
            'patient_responsibility': round(patient_responsibility, 2),
            'insurance_payment': round(insurance_payment, 2),
            'coverage_percentage': plan['coverage_percentage']
        }

# Global eligibility checker
eligibility_checker = EligibilityChecker()

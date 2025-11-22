from typing import Dict, List

class DenialAnalyzer:
    """Analyze claim denials and provide recommendations."""
    
    def __init__(self):
        self.denial_reasons = {
            'Missing required documentation': {
                'category': 'Documentation',
                'recommendation': 'Resubmit with complete medical records, itemized bills, and provider notes.',
                'success_rate': 85
            },
            'Service not covered under plan': {
                'category': 'Coverage',
                'recommendation': 'Review plan benefits. Consider alternative covered procedures or appeal with medical necessity documentation.',
                'success_rate': 30
            },
            'Prior authorization required': {
                'category': 'Authorization',
                'recommendation': 'Obtain prior authorization from insurance before service. Retroactive authorization may be possible in emergencies.',
                'success_rate': 70
            },
            'Incorrect coding': {
                'category': 'Coding Error',
                'recommendation': 'Review ICD-10 and CPT codes. Work with provider to submit corrected claim with proper codes.',
                'success_rate': 90
            },
            'Duplicate claim': {
                'category': 'Administrative',
                'recommendation': 'Verify if claim was previously submitted. If not duplicate, provide clarification and resubmit.',
                'success_rate': 95
            },
            'Out of network provider': {
                'category': 'Network',
                'recommendation': 'Check if provider has out-of-network benefits. Consider filing an appeal if no in-network alternatives were available.',
                'success_rate': 40
            },
            'Timely filing limit exceeded': {
                'category': 'Administrative',
                'recommendation': 'File an appeal explaining delay. Some plans allow exceptions for valid reasons.',
                'success_rate': 25
            }
        }
    
    def analyze_denial(self, denial_reason: str) -> Dict:
        """
        Analyze a denial and provide recommendations.
        
        Args:
            denial_reason: Reason for claim denial
        
        Returns:
            Analysis with recommendations
        """
        denial_info = self.denial_reasons.get(denial_reason)
        
        if not denial_info:
            return {
                'reason': denial_reason,
                'category': 'Other',
                'recommendation': 'Contact insurance company for clarification and appeal options.',
                'success_rate': 50
            }
        
        return {
            'reason': denial_reason,
            **denial_info
        }
    
    def get_appeal_steps(self, denial_reason: str) -> List[str]:
        """Get step-by-step appeal process."""
        common_steps = [
            '1. Review the denial letter and understand the specific reason',
            '2. Gather supporting documentation',
            '3. Write a formal appeal letter',
            '4. Submit within the appeal deadline (typically 180 days)',
            '5. Follow up to confirm receipt and track status'
        ]
        
        reason_specific = {
            'Missing required documentation': [
                '2a. Collect all medical records, bills, and provider notes',
                '2b. Ensure all documents are legible and complete'
            ],
            'Prior authorization required': [
                '2a. Request retroactive authorization if applicable',
                '2b. Provide medical necessity documentation'
            ],
            'Incorrect coding': [
                '2a. Work with provider to identify correct codes',
                '2b. Submit corrected claim form'
            ]
        }
        
        specific = reason_specific.get(denial_reason, [])
        
        # Insert specific steps after step 2
        result = common_steps[:2] + specific + common_steps[2:]
        
        return result

# Global denial analyzer
denial_analyzer = DenialAnalyzer()

from typing import Dict
from datetime import datetime, timedelta
import random

class ClaimProcessor:
    """Process and track insurance claims."""
    
    def __init__(self):
        self.claim_statuses = ['Submitted', 'Under Review', 'Approved', 'Denied', 'Pending Info']
    
    def submit_claim(self, claim: Dict) -> Dict:
        """
        Submit a claim for processing.
        
        Args:
            claim: Claim data
        
        Returns:
            Submission result
        """
        # Update claim status
        claim['status'] = 'Submitted'
        claim['submission_date'] = datetime.now().isoformat()
        
        # Simulate processing time
        estimated_completion = datetime.now() + timedelta(days=random.randint(7, 14))
        
        return {
            'claim_id': claim['claim_id'],
            'status': 'Submitted',
            'submission_date': claim['submission_date'],
            'estimated_completion': estimated_completion.strftime('%Y-%m-%d'),
            'message': 'Claim submitted successfully'
        }
    
    def process_claim(self, claim: Dict) -> Dict:
        """
        Simulate claim processing and approval/denial.
        
        Args:
            claim: Claim data
        
        Returns:
            Processing result
        """
        # Simple approval logic (80% approval rate for demo)
        is_approved = random.random() < 0.8
        
        if is_approved:
            # Approved
            approved_amount = claim['billed_amount'] * 0.8  # 80% typical coverage
            
            return {
                'claim_id': claim['claim_id'],
                'status': 'Approved',
                'approved_amount': round(approved_amount, 2),
                'patient_responsibility': round(claim['billed_amount'] - approved_amount, 2),
                'process_date': datetime.now().isoformat(),
                'message': 'Claim approved for payment'
            }
        else:
            # Denied - pick a random denial reason
            denial_reasons = [
                'Missing required documentation',
                'Service not covered under plan',
                'Prior authorization required',
                'Incorrect coding',
                'Duplicate claim'
            ]
            
            reason = random.choice(denial_reasons)
            
            return {
                'claim_id': claim['claim_id'],
                'status': 'Denied',
                'denial_reason': reason,
                'process_date': datetime.now().isoformat(),
                'message': f'Claim denied: {reason}'
            }
    
    def get_claim_status(self, claim_id: str, days_since_submission: int = 0) -> str:
        """Get current status based on time since submission."""
        if days_since_submission < 3:
            return 'Submitted'
        elif days_since_submission < 7:
            return 'Under Review'
        elif days_since_submission < 14:
            # Randomly approved or denied
            return 'Approved' if random.random() < 0.8 else 'Denied'
        else:
            return 'Approved' if random.random() < 0.9 else 'Denied'

# Global claim processor
claim_processor = ClaimProcessor()

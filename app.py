from flask import Flask, render_template, request, jsonify
from claim_generator import claim_generator
from eligibility_checker import eligibility_checker
from claim_processor import claim_processor
from database import claims_db

app = Flask(__name__)

@app.route('/')
def index():
    """Claim submission page."""
    return render_template('submit_claim.html')

@app.route('/track')
def track():
    """Claim tracking page."""
    claims = claims_db.get_claims()
    return render_template('track_claims.html', claims=claims)

@app.route('/api/submit_claim', methods=['POST'])
def submit_claim_api():
    """Submit a new claim."""
    try:
        data = request.json
        
        patient_data = {
            'name': data['patient_name'],
            'insurance_plan': data['insurance_plan'],
            'policy_number': data.get('policy_number', 'POL123456')
        }
        
        service_data = {
            'description': data['service_description'],
            'diagnosis_code': data['diagnosis_code'],
            'procedure_code': data['procedure_code'],
            'amount': float(data['billed_amount'])
        }
        
        # Generate claim
        claim = claim_generator.generate_claim(patient_data, service_data)
        
        # Save to database
        claims_db.save_claim(claim)
        
        # Submit for processing
        result = claim_processor.submit_claim(claim)
        claims_db.update_claim_status(claim['claim_id'], 'Submitted')
        
        return jsonify({
            'success': True,
            'claim_id': claim['claim_id'],
            'result': result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/check_eligibility', methods=['POST'])
def check_eligibility_api():
    """Check insurance eligibility."""
    try:
        data = request.json
        insurance_plan = data['insurance_plan']
        service_type = data['service_type']
        billed_amount = float(data.get('billed_amount', 0))
        
        eligibility = eligibility_checker.check_eligibility(insurance_plan, service_type)
        
        if eligibility['eligible'] and billed_amount > 0:
            cost_estimate = eligibility_checker.estimate_patient_cost(insurance_plan, billed_amount)
            return jsonify({**eligibility, **cost_estimate})
        
        return jsonify(eligibility)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/codes')
def get_codes():
    """Get sample medical codes."""
    return jsonify(claim_generator.get_sample_codes())

if __name__ == '__main__':
    app.run(debug=True, port=5015)

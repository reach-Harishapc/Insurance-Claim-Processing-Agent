import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json

from claim_generator import claim_generator
from eligibility_checker import eligibility_checker
from claim_processor import claim_processor
from denial_analyzer import denial_analyzer
from database import claims_db

# Load environment variables
load_dotenv("../.env")

# Set Google API key
if not os.environ.get('GOOGLE_API_KEY'):
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

# Initialize Gemini
gemini_llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)

@tool
def create_insurance_claim(patient_name: str, insurance_plan: str, service_description: str, 
                          diagnosis_code: str, procedure_code: str, billed_amount: float) -> str:
    """
    Create a new insurance claim.
    Args:
        patient_name: Patient's name
        insurance_plan: Insurance plan name
        service_description: Description of service
        diagnosis_code: ICD-10 diagnosis code
        procedure_code: CPT procedure code
        billed_amount: Total billed amount
    Returns:
        JSON string with claim details
    """
    try:
        patient_data = {
            'name': patient_name,
            'insurance_plan': insurance_plan,
            'policy_number': 'POL123456'
        }
        
        service_data = {
            'description': service_description,
            'diagnosis_code': diagnosis_code,
            'procedure_code': procedure_code,
            'amount': billed_amount
        }
        
        claim = claim_generator.generate_claim(patient_data, service_data)
        
        # Validate
        is_valid, missing = claim_generator.validate_claim(claim)
        
        if not is_valid:
            return json.dumps({
                "success": False,
                "message": f"Claim validation failed. Missing: {', '.join(missing)}"
            })
        
        # Save to database
        claims_db.save_claim(claim)
        
        return json.dumps({
            "success": True,
            "claim_id": claim['claim_id'],
            "claim": claim,
            "message": "Claim created successfully"
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def verify_eligibility(insurance_plan: str, service_type: str, billed_amount: float) -> str:
    """
    Verify insurance eligibility for a service.
    Args:
        insurance_plan: Insurance plan name
        service_type: Type of service
        billed_amount: Billed amount
    Returns:
        JSON string with eligibility and cost estimate
    """
    try:
        eligibility = eligibility_checker.check_eligibility(insurance_plan, service_type)
        
        if eligibility['eligible']:
            cost_estimate = eligibility_checker.estimate_patient_cost(insurance_plan, billed_amount)
            
            return json.dumps({
                **eligibility,
                **cost_estimate
            })
        else:
            return json.dumps(eligibility)
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def submit_claim_for_processing(claim_id: str) -> str:
    """
    Submit a claim for insurance processing.
    Args:
        claim_id: Claim ID
    Returns:
        JSON string with submission result
    """
    try:
        claim = claims_db.get_claim(claim_id)
        
        if not claim:
            return json.dumps({"error": "Claim not found"})
        
        result = claim_processor.submit_claim(claim)
        
        # Update database
        claims_db.update_claim_status(claim_id, 'Submitted')
        
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def analyze_claim_denial(claim_id: str, denial_reason: str) -> str:
    """
    Analyze a denied claim and get recommendations using Gemini.
    Args:
        claim_id: Claim ID
        denial_reason: Reason for denial
    Returns:
        Analysis with recommendations
    """
    try:
        # Get denial analysis
        analysis = denial_analyzer.analyze_denial(denial_reason)
        appeal_steps = denial_analyzer.get_appeal_steps(denial_reason)
        
        # Use Gemini for additional insights
        prompt = f"""Provide additional guidance for a denied insurance claim.

Denial Reason: {denial_reason}
Category: {analysis['category']}
Success Rate for Appeal: {analysis['success_rate']}%

Provide:
1. Patient-friendly explanation of why the claim was denied
2. Specific actions they can take
3. Timeline expectations for resolution

Keep it under 100 words and empathetic in tone."""
        
        gemini_advice = gemini_llm.invoke(prompt).content
        
        return json.dumps({
            "claim_id": claim_id,
            "denial_analysis": analysis,
            "appeal_steps": appeal_steps,
            "additional_guidance": gemini_advice
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

# Initialize LLM for agent
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)

# Define Tools
tools = [create_insurance_claim, verify_eligibility, submit_claim_for_processing, analyze_claim_denial]

# Define Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an Insurance Claim Processing AI Assistant.

Your role is to help patients with insurance claims, eligibility, and appeals.

When helping with claims:
- Use create_insurance_claim to generate claim forms
- Use verify_eligibility to check coverage BEFORE submitting
- Use submit_claim_for_processing to submit claims
- Use analyze_claim_denial to help with denied claims
- Always explain processes in patient-friendly language
- Provide cost estimates when possible

Remember: This is for informational purposes. Complex cases should involve insurance representatives."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# Create Agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def main():
    """Test the insurance claims agent."""
    print("\nInsurance Claim Processing Agent")
    print("=" * 50)
    
    test_input = "Create a claim for John Doe with PPO Gold insurance for an office visit"
    
    print(f"\nUser: {test_input}")
    result = agent_executor.invoke({"input": test_input})
    print(f"\nAgent: {result['output']}")

if __name__ == '__main__':
    main()

import requests
import json

url = "http://localhost:8001/predict"
payload = {
    "drug_id_1": "CID000002173",
    "drug_id_2": "CID000003345"
}

try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    
    data = response.json()
    
    # Write full response to file
    with open("api_response.json", "w") as f:
        json.dump(data, f, indent=2)
    
    print(f"\nFull response saved to api_response.json")
    print(f"\nPredicted Severity: {data.get('predicted_severity')}")
    print(f"Confidence: {data.get('confidence')}")
    print(f"\nExplanation: {data.get('explanation')}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

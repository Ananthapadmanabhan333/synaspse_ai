# Sample cURL requests for the Synapse AI Backend API

# 1. Fetch current enterprise data (Vendors, Expenses, Sales, Audit Logs)
curl -X GET "http://localhost:8000/api/data"

# 2. Trigger the AI Orchestrator workflow (Requires OpenAI API Key)
curl -X POST "http://localhost:8000/api/orchestrate" \
     -H "X-API-KEY: YOUR_OPENAI_API_KEY" \
     -H "Content-Type: application/json"

# 3. Simulate System Failure (Injects high expenses and vendor delay)
curl -X POST "http://localhost:8000/api/simulate-failure"

# 4. Reset the Database to its original state (with anomalies)
curl -X POST "http://localhost:8000/api/reset-db"

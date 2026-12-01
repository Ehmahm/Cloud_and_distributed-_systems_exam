from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import boto3
import json
import uuid
from pydantic import BaseModel
from typing import List

app = FastAPI()

# 1. ALLOW CORS (For the Dashboard)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. CONNECT TO FLOCI
sqs = boto3.client('sqs', endpoint_url='http://floci:4566', region_name='us-east-1')
dynamodb = boto3.resource('dynamodb', endpoint_url='http://floci:4566', region_name='us-east-1')

QUEUE_NAME = "VaccinationQueue"
QUEUE_URL = "http://floci:4566/000000000000/VaccinationQueue"
TABLE_NAME = "Vaccinations"

# 3. SELF-HEALING STARTUP
try:
    sqs.create_queue(QueueName=QUEUE_NAME)
    dynamodb.create_table(
        TableName=TABLE_NAME,
        KeySchema=[{'AttributeName': 'record_id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'record_id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )
    print("Queue and Table are ready.")
except Exception as e:
    pass

# 4. DATA MODEL (Notice record_id is optional now)
class VaccinationRecord(BaseModel):
    record_id: str = None 
    child_id: str
    facility_id: str
    vaccine_code: str

@app.get("/")
def health_check():
    return {"status": "API is running"}

@app.get("/summary")
def get_summary():
    try:
        table = dynamodb.Table(TABLE_NAME)
        count = table.scan(Select='COUNT')['Count']
        return {"total_vaccinations": count}
    except Exception as e:
        return {"total_vaccinations": 0, "error": str(e)}

@app.post("/sync")
def receive_batch(records: List[VaccinationRecord]):
    for record in records:
        data = record.dict()
        
        # 5. IDEMPOTENCY LOGIC (For E6)
        # If the client didn't send a record_id, generate one. 
        # If they did send one, use theirs to prevent duplicates.
        if not data.get('record_id'):
            data['record_id'] = str(uuid.uuid4())
            
        sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps(data))
    
    return {"status": "success", "message": f"{len(records)} records queued"}
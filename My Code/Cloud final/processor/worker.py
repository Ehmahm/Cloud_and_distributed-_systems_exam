import boto3
import json
import time

# Connect to Floci
sqs = boto3.client('sqs', endpoint_url='http://floci:4566', region_name='us-east-1')
dynamodb = boto3.resource('dynamodb', endpoint_url='http://floci:4566', region_name='us-east-1')

QUEUE_NAME = "VaccinationQueue"
TABLE_NAME = "Vaccinations"

print("Processor started. Waiting 5 seconds for API to boot...")
time.sleep(5) # Prevents the race condition

# Self-healing: Create Queue and Table if they don't exist
try:
    sqs.create_queue(QueueName=QUEUE_NAME)
    dynamodb.create_table(
        TableName=TABLE_NAME,
        KeySchema=[{'AttributeName': 'record_id', 'KeyType': 'HASH'}],
        AttributeDefinitions=[{'AttributeName': 'record_id', 'AttributeType': 'S'}],
        BillingMode='PAY_PER_REQUEST'
    )
    print("Queue and Table are ready.")
except Exception:
    print("Queue and Table already exist.")



while True:
    try:
        queue_url = "http://floci:4566/000000000000/VaccinationQueue"
        table = dynamodb.Table(TABLE_NAME)
        
        # Read up to 10 messages from the queue
        response = sqs.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=10,
            WaitTimeSeconds=2 # Long polling
        )
        
        messages = response.get('Messages', [])
        
        for msg in messages:
            data = json.loads(msg['Body'])
            
            # ACTUALLY SAVE TO DYNAMODB
            table.put_item(Item={
                'record_id': data['record_id'],
                'child_id': data.get('child_id', 'UNKNOWN'),
                'facility_id': data.get('facility_id', 'UNKNOWN'),
                'vaccine_code': data.get('vaccine_code', 'UNKNOWN')
            })
            print(f"Successfully saved to DynamoDB: {data['record_id']}")
            
            # Delete message from queue so it isn't processed twice
            sqs.delete_message(
                QueueUrl=queue_url,
                ReceiptHandle=msg['ReceiptHandle']
            )
            
    except Exception as e:
        print(f"ERROR: {e}")
        time.sleep(2)
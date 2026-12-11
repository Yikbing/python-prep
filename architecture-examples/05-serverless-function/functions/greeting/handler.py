import json
from logic import greet

def handler(event, context):
    params = event.get('queryStringParameters') or {}
    name = params.get('name', 'reader')
    return {'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'message': greet(name)})}

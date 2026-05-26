import json
import boto3
import string
import random
import time
from boto3.dynamodb.conditions import Attr

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
table = dynamodb.Table('url-shortener')

def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))

def lambda_handler(event, context):
    try:
        body = json.loads(event.get('body', '{}'))
        long_url = body.get('url', '').strip()

        if not long_url or not long_url.startswith(('http://', 'https://')):
            return {
                'statusCode': 400,
                'headers': cors_headers(),
                'body': json.dumps({'error': 'Provide a valid URL starting with http:// or https://'})
            }

        # Check if URL already shortened
        existing = table.scan(FilterExpression=Attr('long_url').eq(long_url))
        if existing['Items']:
            item = existing['Items'][0]
            return {
                'statusCode': 200,
                'headers': cors_headers(),
                'body': json.dumps({
                    'short_code': item['short_code'],
                    'long_url': long_url,
                    'already_existed': True
                })
            }

        # Generate unique code
        for _ in range(5):
            code = generate_code()
            check = table.get_item(Key={'short_code': code})
            if 'Item' not in check:
                break

        table.put_item(Item={
            'short_code': code,
            'long_url': long_url,
            'clicks': 0,
            'created_at': int(time.time())
        })

        return {
            'statusCode': 200,
            'headers': cors_headers(),
            'body': json.dumps({'short_code': code, 'long_url': long_url, 'already_existed': False})
        }
    except Exception as e:
        return {'statusCode': 500, 'headers': cors_headers(), 'body': json.dumps({'error': str(e)})}

def cors_headers():
    return {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Access-Control-Allow-Methods': 'POST,OPTIONS'
    }

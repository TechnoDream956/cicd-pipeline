import json
import boto3

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
table = dynamodb.Table('url-shortener')

def lambda_handler(event, context):
    try:
        code = event.get('pathParameters', {}).get('code', '')
        if not code:
            return {'statusCode': 400, 'body': json.dumps({'error': 'Missing code'})}

        response = table.get_item(Key={'short_code': code})
        item = response.get('Item')

        if not item:
            return {
                'statusCode': 404,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'error': f'Short code "{code}" not found'})
            }

        table.update_item(
            Key={'short_code': code},
            UpdateExpression='SET clicks = clicks + :val, last_clicked = :ts',
            ExpressionAttributeValues={':val': 1, ':ts': int(__import__("time").time())}
        )

        return {
            'statusCode': 301,
            'headers': {
                'Location': item['long_url'],
                'Cache-Control': 'no-cache'
            }
        }
    except Exception as e:
        return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}

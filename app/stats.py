import json
import boto3

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
table = dynamodb.Table('url-shortener')

def lambda_handler(event, context):
    try:
        response = table.scan()
        items = response.get('Items', [])
        links = sorted(items, key=lambda x: int(x.get('clicks', 0)), reverse=True)
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
            'body': json.dumps([{
                'short_code': l['short_code'],
                'long_url': l['long_url'],
                'clicks': int(l.get('clicks', 0)),
                'created_at': int(l.get('created_at', 0))
            } for l in links])
        }
    except Exception as e:
        return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}

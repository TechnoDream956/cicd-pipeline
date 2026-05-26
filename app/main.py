from flask import Flask, request, jsonify, redirect
import boto3
import string
import random
import time
from boto3.dynamodb.conditions import Attr

app = Flask(__name__)
dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
table = dynamodb.Table('url-shortener')

def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'url-shortener-api'})

@app.route('/shorten', methods=['POST'])
def shorten():
    data = request.get_json()
    long_url = data.get('url', '').strip()
    if not long_url or not long_url.startswith(('http://', 'https://')):
        return jsonify({'error': 'Provide a valid URL'}), 400
    existing = table.scan(FilterExpression=Attr('long_url').eq(long_url))
    if existing['Items']:
        item = existing['Items'][0]
        return jsonify({'short_code': item['short_code'], 'long_url': long_url, 'already_existed': True})
    for _ in range(5):
        code = generate_code()
        if 'Item' not in table.get_item(Key={'short_code': code}):
            break
    table.put_item(Item={'short_code': code, 'long_url': long_url, 'clicks': 0, 'created_at': int(time.time())})
    return jsonify({'short_code': code, 'long_url': long_url, 'already_existed': False})

@app.route('/<code>', methods=['GET'])
def redirect_url(code):
    response = table.get_item(Key={'short_code': code})
    item = response.get('Item')
    if not item:
        return jsonify({'error': 'Not found'}), 404
    table.update_item(
        Key={'short_code': code},
        UpdateExpression='SET clicks = clicks + :val',
        ExpressionAttributeValues={':val': 1}
    )
    return redirect(item['long_url'], code=301)

@app.route('/stats', methods=['GET'])
def stats():
    items = table.scan().get('Items', [])
    links = sorted(items, key=lambda x: int(x.get('clicks', 0)), reverse=True)
    return jsonify([{'short_code': l['short_code'], 'long_url': l['long_url'], 'clicks': int(l.get('clicks', 0)), 'created_at': int(l.get('created_at', 0))} for l in links])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=False)

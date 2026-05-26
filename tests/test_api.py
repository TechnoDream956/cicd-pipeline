def test_health_endpoint(client):
    res = client.get('/health')
    assert res.status_code == 200
    assert res.get_json()['status'] == 'ok'

def test_shorten_invalid_url(client):
    res = client.post('/shorten', json={'url': 'not-a-url'})
    assert res.status_code == 400

def test_shorten_missing_url(client):
    res = client.post('/shorten', json={})
    assert res.status_code == 400

def test_redirect_missing_code(client):
    res = client.get('/doesnotexist999')
    assert res.status_code == 404

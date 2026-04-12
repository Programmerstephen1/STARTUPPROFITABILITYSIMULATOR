import json
import urllib.request
import urllib.parse


def test_ceoai():
    url = 'http://localhost:5002/api/ask-agent'
    data = {
        'question': 'How should I price my SaaS product?'
    }

    try:
        # Convert data to JSON
        json_data = json.dumps(data).encode('utf-8')

        # Create request
        req = urllib.request.Request(
            url,
            data=json_data,
            headers={'Content-Type': 'application/json'}
        )

        # Make request
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            print('Status Code:', response.getcode())
            print('Response:', json.dumps(result, indent=2))

    except Exception as e:
        print('Error:', e)


if __name__ == '__main__':
    test_ceoai()

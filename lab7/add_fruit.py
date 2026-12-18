
import json
import requests

# Your API Gateway Invoke URL
url = 'https://6kfd655g96.execute-api.us-east-1.amazonaws.com/v1'

# New fruit information
new_fruit = {
    'name': 'Grapes',
    'color': 'Green',
    'flavor': 'Sour'
}

# POST endpoint
final_url = f'{url}/fruit'

# Send POST request
response = requests.post(
    final_url,
    json=new_fruit
)

response.raise_for_status()

print("POST Response:")
print(json.dumps(response.json(), indent=4))

# GET the fruit we just added
final_url = f'{url}/fruit/Grapes'

response = requests.get(
    final_url,
    params={'color': 'Green'}
)

response.raise_for_status()

print("GET Response:")
print(json.dumps(response.json(), indent=4))


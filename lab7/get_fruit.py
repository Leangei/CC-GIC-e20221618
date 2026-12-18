
import json
import requests

# Your API Gateway Invoke URL
url = 'https://6kfd655g96.execute-api.us-east-1.amazonaws.com/v1'

# Fruit information
fruit = 'Apple'
color = 'Red'

# Build the endpoint URL
final_url = f'{url}/fruit/{fruit}'

# Send GET request
response = requests.get(
    final_url,
    params={'color': color}
)

# Check the response
response.raise_for_status()

# Display the result
print(json.dumps(response.json(), indent=4))


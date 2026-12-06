import json

import requests

url = "http://localhost:5000/api/2.0/mlflow/model-versions/search"
response = requests.get(url=url, params={"filter": "name='ElasticnetWineModel'"})
response.raise_for_status()
parsed = response.json()

# Model stages are deprecated, so report the most recently registered version.
latest = max(parsed["model_versions"], key=lambda v: int(v["version"]))
print(json.dumps(latest, indent=4))

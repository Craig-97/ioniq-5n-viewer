import json,subprocess
q={"collections":["sentinel-2-l2a"],"bbox":[-3.52,56.12,-3.49,56.14],"datetime":"2023-04-01T00:00:00Z/2026-12-01T00:00:00Z","query":{"eo:cloud_cover":{"lt":12}},"limit":100}
print(subprocess.run(['curl','-sS','-m','40','-X','POST','-H','content-type: application/json','-d',json.dumps(q),'https://earth-search.aws.element84.com/v1/search'],capture_output=True,text=True).stdout[:600])

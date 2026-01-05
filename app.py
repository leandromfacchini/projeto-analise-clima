import http.client
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import json

# Definir periodo de anlise
start = datetime(2025, 1, 1)
end = datetime(2025, 1, 1)

conn = http.client.HTTPSConnection("meteostat.p.rapidapi.com")

headers = {
    'x-rapidapi-key': "1f0f2c0ca6msh2653e4b599c3427p18ad50jsnb9e9abc84de9",
    'x-rapidapi-host': "meteostat.p.rapidapi.com"
}

url = f"/point/monthly?lat=52.5244&lon=13.4105&alt=43&start=2020-01-01&end=2020-12-31"
conn.request(
    "GET", "/point/monthly?lat=52.5244&lon=13.4105&alt=43&start=2020-01-01&end=2020-12-31", headers=headers)

res = conn.getresponse()
data = res.read()
respostaJson = json.loads(data.decode("utf-8"))
#print(respostaJson)
print()
print(respostaJson["data"])

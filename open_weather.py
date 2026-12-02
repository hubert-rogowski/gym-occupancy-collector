import requests

class Weather:
    def __init__(self, endpoint, appid,long,lat):
        self.endpoint=endpoint
        self.appid=appid
        self.lat=lat
        self.long=long

    def get_weather_data(self):
        params={
            "lat":self.lat,
            "lon":self.long,
            "appid":self.appid,
        }

        response = requests.get(url=self.endpoint,params=params,timeout=10)
        response.raise_for_status()

        data=response.json()
        return data  

from flask import Flask, render_template
import requests

app = Flask(__name__)

@app.route('/')
def index():
    weather = get_weather()
    return render_template('index.html', weather=weather)

def get_weather():
    api_key= 'a889f485d9971f7afff2a9144ed67577'
    lat= '41.9464'
    lon= '-87.7042'
    url= f'http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&units=imperial&appid={api_key}'
    response = requests.get(url)
    data = response.json()
    return data['main']['temp'] if response.status_code == 200 else 'N/A'

if __name__== '__main__':
    app.run(host='0.0.0.0' , port=5000)



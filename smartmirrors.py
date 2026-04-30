import tkinter as tk
import time
import requests
from PIL import Image, ImageTk
from io import BytesIO
import datetime

# Configuration

WEATHER_API_KEY = "a889f485d9971f7afff2a9144ed67577"
NEWS_API_KEY = "a1619d7ff96a40f995d4a69496b20afd"
CITY = "Chicago"
COUNTRY = "US"

# Window Setup

root = tk.Tk()
root.configure(bg="black")

width = root.winfo_screenwidth()
height = root.winfo_screenheight()
root.geometry(f"{width}x{height}+0+0")
root.overrideredirect(True)

root.attributes("-topmost",True)
root.focus_set()

def close(event=None):
    root.destroy()

root.bind("<Escape>", close)

# Fonts

LARGE_FONT = ("Arial", 100, "bold")
MEDIUM_FONT = ("Arial", 40)
SMALL_FONT = ("Arial", 24)

# Layout

left = tk.Frame(root, bg="black")
left.pack(side="left", anchor="n", padx=50, pady=50)

right = tk.Frame(root, bg="black")
right.pack(side="right", anchor="n", padx=50, pady=50)


# UI

time_label = tk.Label(right, font=LARGE_FONT, fg="white", bg="black")
time_label.pack(anchor="e")

date_label = tk.Label(right, font=MEDIUM_FONT, fg="white", bg="black")
date_label.pack(anchor="e")

# Weather 

weather_frame = tk.Frame(left, bg="black")
weather_frame.pack(anchor="w")

weather_icon_label = tk.Label(weather_frame, bg="black")
weather_icon_label.pack(side="left", padx=10)

weather_label = tk.Label(weather_frame, font=SMALL_FONT, fg="white", bg="black", justify="left")
weather_label.pack(side="left")

# Forecast 
forecast_label = tk.Label(left, font=SMALL_FONT, fg="white", bg="black", justify="left")
forecast_label.pack(anchor="w", pady=20)


# News

news_label = tk.Label(left, font=SMALL_FONT, fg="white", bg="black", justify="left", wraplength=800)
news_label.pack(anchor="w")


# Time

def update_time():
    time_label.config(text=time.strftime("%I:%M %p"))
    date_label.config(text=time.strftime("%A, %B %d"))
    root.after(1000, update_time)

# Night Dimming

def update_brightness():
    hour = int(time.strftime("%H"))

    if 22<= hour or hour < 6:
       root.attributes("-alpha", 0.5) #night
    else:
       root.attributes("-alpha", 1.0) #Day

    root.after(60000, update_brightness)


# Icons

def get_icon(icon_code, size=(100, 100)):
    try:
        url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
        response = requests.get(url, timeout=5)
        img_data = response.content

        image = Image.open(BytesIO(img_data)).resize(size)
        return ImageTk.PhotoImage(image)

    except:
        return None


# WEATHER + FORECAST

def get_weather():
    try:
        # Current weather
        url = f"http://api.openweathermap.org/data/2.5/weather?q={CITY},{COUNTRY}&units=imperial&appid={WEATHER_API_KEY}"
        data = requests.get(url, timeout=5).json()

        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"].title()
        icon_code = data["weather"][0]["icon"]

        weather_label.config(text=f"{CITY}\n{temp:.0f}°F\n{desc}")

        icon_img = get_icon(icon_code)
        if icon_img:
            weather_icon_label.config(image=icon_img)
            weather_icon_label.image = icon_img  

        # Forecast (next 5 periods ~ 15 hours)
        f_url = f"http://api.openweathermap.org/data/2.5/forecast?q={CITY},{COUNTRY}&units=imperial&appid={WEATHER_API_KEY}"
        f_data = requests.get(f_url, timeout=5).json()

        forecast_text = "Forecast:\n"
        for item in f_data["list"][:5]:
            t = item["main"]["temp"]
            desc = item["weather"][0]["main"]
            time_str = item["dt_txt"][11:16]

            forecast_text += f"{time_str}  {t:.0f}°F  {desc}\n"

        forecast_label.config(text=forecast_text)

    except Exception as e:
        weather_label.config(text="Weather unavailable")
        forecast_label.config(text="Forecast unavailable")

    root.after(900000, get_weather)  # every 15 min


# News

headlines = []
news_index = 0

def get_news():
    global headlines
    try:
        url = f"https://newsapi.org/v2/top-headlines?country=us&pageSize=5&apiKey={NEWS_API_KEY}"
        data = requests.get(url, timeout=5).json()

        headlines = []
        for a in data.get("articles", [])[:5]:
            title = a["title"]
            if len(title) > 80:
                title = title[:80] + "..."
            headlines.append(title)

    except:
        headlines = ["News unavailable"]

    root.after(900000, get_news)

def rotate_news():
    global news_index
    if headlines:
        news_label.config(text="• " + headlines[news_index])
        news_index = (news_index + 1) % len(headlines)

    root.after(5000, rotate_news)


# START

update_time()
update_brightness()
get_weather()
get_news()
rotate_news()

root.mainloop()

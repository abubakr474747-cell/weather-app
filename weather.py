# Name:  
# Student Number:  

# This file is provided to you as a starting point for the "weather.py" program of the Project
# of Programming Principles in Semester 1, 2026.  It aims to give you just enough code to help ensure
# that your program is well structured.  Please use this file as the basis of your work.
# You are not required to reference it.


# Import necessary module(s).
import tkinter
import tkinter.messagebox
import json
import urllib.request
import datetime


# OpenWeather API key – replace with your own key from https://openweathermap.org/
API_KEY = 'YOUR_API_KEY_HERE'


class ProgramGUI:
    def __init__(self):
        # This is the constructor of the class.
        # It is responsible for loading the data from the text file and creating the user interface.
        # See the "Constructor of the GUI Class of weather.py" section of the assignment brief.

        # --- Load locations from file (only once at startup) ---
        try:
            with open('locations.txt', 'r') as file:
                self.locations = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            self.locations = []

        # Index of the currently displayed location
        self.index = 0

        # --- Build the main window ---
        self.window = tkinter.Tk()
        self.window.title('Weather App')
        self.window.resizable(False, False)

        # Padding constants
        PAD = 10

        # --- Top frame: location name and navigation buttons ---
        top_frame = tkinter.Frame(self.window)
        top_frame.pack(pady=PAD)

        self.btn_previous = tkinter.Button(
            top_frame, text='< Previous', width=10, command=self.previous
        )
        self.btn_previous.grid(row=0, column=0, padx=PAD)

        self.lbl_location = tkinter.Label(
            top_frame, text='', font=('Arial', 14, 'bold'), width=30
        )
        self.lbl_location.grid(row=0, column=1, padx=PAD)

        self.btn_next = tkinter.Button(
            top_frame, text='Next >', width=10, command=self.next
        )
        self.btn_next.grid(row=0, column=2, padx=PAD)

        # --- Middle frame: icon and main weather details ---
        mid_frame = tkinter.Frame(self.window)
        mid_frame.pack(pady=PAD)

        # Weather icon displayed on the left
        self.lbl_icon = tkinter.Label(mid_frame)
        self.lbl_icon.grid(row=0, column=0, rowspan=3, padx=PAD * 2)

        # Weather description, temperature, and feels-like
        self.lbl_description = tkinter.Label(
            mid_frame, text='', font=('Arial', 12)
        )
        self.lbl_description.grid(row=0, column=1, sticky='w')

        self.lbl_temperature = tkinter.Label(
            mid_frame, text='', font=('Arial', 12)
        )
        self.lbl_temperature.grid(row=1, column=1, sticky='w')

        self.lbl_feels_like = tkinter.Label(
            mid_frame, text='', font=('Arial', 12)
        )
        self.lbl_feels_like.grid(row=2, column=1, sticky='w')

        # --- Detail frame: humidity, wind, sunrise, sunset ---
        detail_frame = tkinter.Frame(self.window)
        detail_frame.pack(pady=PAD)

        self.lbl_humidity = tkinter.Label(detail_frame, text='', font=('Arial', 11))
        self.lbl_humidity.grid(row=0, column=0, padx=PAD, sticky='w')

        self.lbl_wind = tkinter.Label(detail_frame, text='', font=('Arial', 11))
        self.lbl_wind.grid(row=1, column=0, padx=PAD, sticky='w')

        self.lbl_gust = tkinter.Label(detail_frame, text='', font=('Arial', 11))
        self.lbl_gust.grid(row=2, column=0, padx=PAD, sticky='w')

        self.lbl_sunrise = tkinter.Label(detail_frame, text='', font=('Arial', 11))
        self.lbl_sunrise.grid(row=0, column=1, padx=PAD, sticky='w')

        self.lbl_sunset = tkinter.Label(detail_frame, text='', font=('Arial', 11))
        self.lbl_sunset.grid(row=1, column=1, padx=PAD, sticky='w')

        # Fetch and display weather for the first location (if any)
        if self.locations:
            self.show_weather()
        else:
            tkinter.messagebox.showwarning(
                'No Locations',
                'No locations found in locations.txt.\n'
                'Please add locations using admin.py first.'
            )

                # Disable navigation buttons if only one location
        if len(self.locations) <= 1:
            self.btn_previous.config(state=tkinter.DISABLED)
            self.btn_next.config(state=tkinter.DISABLED)

        self.window.mainloop()


    def degrees_to_compass(self, degrees):
        """Convert a wind direction in degrees to a compass point string."""
        directions = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
        # Each compass sector is 45 degrees; add 22.5 to centre each bracket
        index = int((degrees + 22.5) / 45) % 8
        return directions[index]


    def format_location_label(self, location):
        """Return a display string for the location label."""
        result = location['name']
        if location.get('state'):
            result += ', ' + location['state']
        result += ', ' + location['country']
        return result


    def show_weather(self):
        # This method requests and displays the weather of the current location in the GUI.
        # See Point 1 of the "Methods in the GUI class of weather.py" section of the assignment brief.

        location = self.locations[self.index]

        # Update location label
        self.lbl_location.config(text=self.format_location_label(location))

        # Build the Current Weather API URL
        lat = location['lat']
        lon = location['lon']
        url = (
            f'http://api.openweathermap.org/data/2.5/weather'
            f'?lat={lat}&lon={lon}&appid={API_KEY}&units=metric'
        )

        try:
            with urllib.request.urlopen(url) as response:
                weather = json.loads(response.read().decode())
        except Exception as e:
            tkinter.messagebox.showerror('API Error', f'Could not retrieve weather data:\n{e}')
            return

        # --- Parse weather data ---
        description = weather['weather'][0]['description'].capitalize()
        icon_code = weather['weather'][0]['icon']
        temp = weather['main']['temp']
        feels_like = weather['main']['feels_like']
        humidity = weather['main']['humidity']
        wind_speed_ms = weather['wind']['speed']
        wind_speed_kmh = wind_speed_ms * 3.6          # convert m/s to km/h
        wind_deg = weather['wind'].get('deg', 0)
        wind_gust_ms = weather['wind'].get('gust')    # optional
        sunrise_ts = weather['sys']['sunrise']
        sunset_ts = weather['sys']['sunset']
        timezone_offset = weather.get('timezone', 0)  # offset in seconds from UTC

        # Convert sunrise/sunset to local time using the city's UTC offset
        sunrise_time = datetime.datetime.utcfromtimestamp(sunrise_ts + timezone_offset)
        sunset_time = datetime.datetime.utcfromtimestamp(sunset_ts + timezone_offset)
        sunrise_str = sunrise_time.strftime('%I:%M %p')
        sunset_str = sunset_time.strftime('%I:%M %p')

        # Wind direction as compass point
        wind_direction = self.degrees_to_compass(wind_deg)

        # --- Load weather icon ---
        icon_path = f'images/{icon_code}.png'
        try:
            self.icon_image = tkinter.PhotoImage(file=icon_path)
            self.lbl_icon.config(image=self.icon_image)
        except Exception:
            # If the icon file is missing, clear the image label
            self.lbl_icon.config(image='')
            self.icon_image = None

        # --- Update GUI labels ---
        self.lbl_description.config(text=f'Description: {description}')
        self.lbl_temperature.config(text=f'Temperature: {temp:.1f} \u00b0C')
        self.lbl_feels_like.config(text=f'Feels like:  {feels_like:.1f} \u00b0C')
        self.lbl_humidity.config(text=f'Humidity:   {humidity}%')
        self.lbl_wind.config(
            text=f'Wind:       {wind_speed_kmh:.1f} km/h {wind_direction}'
        )

        # Show gust label only when gust data is available
        if wind_gust_ms is not None:
            wind_gust_kmh = wind_gust_ms * 3.6
            self.lbl_gust.config(text=f'Gust:       {wind_gust_kmh:.1f} km/h')
        else:
            self.lbl_gust.config(text='')

        self.lbl_sunrise.config(text=f'Sunrise:  {sunrise_str}')
        self.lbl_sunset.config(text=f'Sunset:   {sunset_str}')


    def previous(self):
        # This method decreases the index attribute to navigate to the prior location.
        # See Point 2 of the "Methods in the GUI class of weather.py" section of the assignment brief.
        if not self.locations:
            return
        self.index = (self.index - 1) % len(self.locations)
        self.show_weather()


    def next(self):
        # This method increases the index attribute to navigate to the next location.
        # See Point 3 of the "Methods in the GUI class of weather.py" section of the assignment brief.
        if not self.locations:
            return
        self.index = (self.index + 1) % len(self.locations)
        self.show_weather()


# Create an object of the ProgramGUI class to begin the program.
gui = ProgramGUI()

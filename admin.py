# Name:  
# Student Number:  

# This file is provided to you as a starting point for the "admin.py" program of the Project
# of Programming Principles in Semester 1, 2026.  It gives you just enough code to help ensure
# that your program is well structured.  Use this file as the basis of your work.
# You are not required to reference it.


# Import necessary module(s).
import json
import urllib.request


# OpenWeather API key – replace with your own key from https://openweathermap.org/
API_KEY = 'YOUR_API_KEY_HERE'


# This function repeatedly prompts for input until something other than whitespace is entered.
# See Point 1 of the "Functions in admin.py" section of the assignment brief.
def input_something(prompt):
    """Repeatedly prompt the user until a non-whitespace value is entered."""
    while True:
        value = input(prompt)
        if value.strip():
            return value
        print('Please enter something.')


# This function returns a location's name, state (if applicable) and country in a single string.
# See Point 2 of the "Functions in admin.py" section of the assignment brief.
def format_location(location):
    """Return a formatted string: 'Name, State, Country' or 'Name, Country'."""
    result = location['name']
    if location.get('state'):
        result += ', ' + location['state']
    result += ', ' + location['country']
    return result


# This function repeatedly prompts for input until a valid item is chosen from a list.
# See Point 3 of the "Functions in admin.py" section of the assignment brief.
def select_option(prompt, options):
    """Display a numbered list and return the zero-based index of the chosen option."""
    for i, option in enumerate(options, 1):
        print(f'{i}. {option}')
    while True:
        try:
            choice = int(input(prompt))
            if 1 <= choice <= len(options):
                return choice - 1
            print(f'Invalid choice. Please enter a number between 1 and {len(options)}.')
        except ValueError:
            print(f'Invalid choice. Please enter a number between 1 and {len(options)}.')


# This function opens "locations.txt" in write mode and writes data to it in JSON format.
# See Point 4 of the "Functions in admin.py" section of the assignment brief.
def save_data(data):
    """Write the list of locations to locations.txt as formatted JSON."""
    with open('locations.txt', 'w') as file:
        json.dump(data, file, indent=4)


# Here is where you attempt to open data.txt and read the data into a "data" variable.
# If the file does not exist or does not contain JSON data, set "data" to an empty list instead.
# This is the only time that the program should need to read anything from the file.
# See Point 1 of the "Requirements of admin.py" section of the assignment brief.
try:
    with open('locations.txt', 'r') as file:
        data = json.load(file)
except (FileNotFoundError, json.JSONDecodeError):
    data = []


# Print welcome message, then enter the endless loop which prompts the user for a choice.
# See Point 2 of the "Requirements of admin.py" section of the assignment brief.
print('Welcome to the Weather App Admin Program.')

while True:
    print('\nChoose [a]dd, [l]ist, [s]earch, [v]iew, [d]elete or [q]uit.')
    choice = input('> ').lower()

    if choice == 'a':
        # Add a new location.
        # See Point 3 of the "Requirements of admin.py" section of the assignment brief.
        city = input_something('Enter city/town name: ')

        # Call the OpenWeather Geocoding API to look up matching locations.
        url = (
            f'http://api.openweathermap.org/geo/1.0/direct'
            f'?q={urllib.request.quote(city)}&limit=4&appid={API_KEY}'
        )
        try:
            with urllib.request.urlopen(url) as response:
                results = json.loads(response.read().decode())
        except Exception as e:
            print(f'Error contacting API: {e}')
            continue

        if not results:
            print('No results found.')
            continue

        # Show the results and ask the user to choose one.
        options = [format_location(loc) for loc in results]
        print('Select a location:')
        index = select_option('> ', options)

        chosen = results[index]

        # Build the location entry, including state only if present.
        entry = {
            'name': chosen['name'],
            'country': chosen['country'],
            'lat': chosen['lat'],
            'lon': chosen['lon'],
        }
        if chosen.get('state'):
            entry['state'] = chosen['state']

        data.append(entry)
        save_data(data)
        print('Location added.')

    elif choice == 'l':
        # List the current locations.
        # See Point 4 of the "Requirements of admin.py" section of the assignment brief.
        if not data:
            print('No saved locations.')
        else:
            for i, location in enumerate(data, 1):
                print(f'{i}. {format_location(location)}')

    elif choice == 's':
        # Search the current locations.
        # See Point 5 of the "Requirements of admin.py" section of the assignment brief.
        term = input_something('Enter search term: ').lower()
        found_any = False
        for i, location in enumerate(data, 1):
            name = location['name'].lower()
            country = location['country'].lower()
            state = location.get('state', '').lower()
            if term in name or term in country or (state and term in state):
                print(f'{i}. {format_location(location)}')
                found_any = True
        if not found_any:
            print('No matching locations found.')

    elif choice == 'v':
        # View a location.
        # See Point 6 of the "Requirements of admin.py" section of the assignment brief.
        if not data:
            print('No saved locations.')
        else:
            options = [format_location(loc) for loc in data]
            print('Select a location to view:')
            index = select_option('> ', options)
            loc = data[index]
            print(f'Name:      {loc["name"]}')
            if loc.get('state'):
                print(f'State:     {loc["state"]}')
            print(f'Country:   {loc["country"]}')
            print(f'Latitude:  {loc["lat"]}')
            print(f'Longitude: {loc["lon"]}')

    elif choice == 'd':
        # Delete a location.
        # See Point 7 of the "Requirements of admin.py" section of the assignment brief.
        if not data:
            print('No saved locations.')
        else:
            options = [format_location(loc) for loc in data]
            print('Select a location to delete:')
            index = select_option('> ', options)
            deleted = format_location(data[index])
            data.pop(index)
            save_data(data)
            print(f'Location deleted: {deleted}')

    elif choice == 'q':
        # Quit the program.
        # See Point 8 of the "Requirements of admin.py" section of the assignment brief.
        print('Goodbye from <Name> (<Student Number>).')
        break

    else:
        # Print "invalid choice" message.
        # See Point 9 of the "Requirements of admin.py" section of the assignment brief.
        print('Invalid choice.')

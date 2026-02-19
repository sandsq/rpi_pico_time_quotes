# Rui Santos & Sara Santos - Random Nerd Tutorials
# Complete project details at https://RandomNerdTutorials.com/raspberry-pi-pico-i2c-lcd-display-micropython/

from machine import Pin, SoftI2C
from time_quote.modules.pico_i2c_lcd import I2cLcd
import time
from time import sleep
import ujson
import utime

# Define the LCD I2C address and dimensions
I2C_ADDR = 0x27
I2C_NUM_ROWS = 2
I2C_NUM_COLS = 16

# Initialize I2C and LCD objects
i2c = SoftI2C(sda=Pin(4), scl=Pin(5), freq=400000)
lcd = I2cLcd(i2c, I2C_ADDR, I2C_NUM_ROWS, I2C_NUM_COLS)

cached_quotes = None
cached_time_of_day = None

def get_time_of_day():
    current_time = utime.localtime()
    hour = current_time[3]
    
    if 6 <= hour < 12:
        return 'morning'
    elif 12 <= hour < 18:
        return 'afternoon'
    elif 18 <= hour < 22:
        return 'evening'
    else: 
        return 'night'

def load_quotes_for_time_of_day(time_of_day=None):
    if time_of_day is None:
        time_of_day = get_time_of_day()
    
    filename = f'{time_of_day}_quotes.json'
    
    try:
        with open(filename, 'r') as f:
            quotes = ujson.load(f)
        
        print(f'Loaded {time_of_day} quotes: {len(quotes)} time slots')
        return quotes
    
    except Exception as e:
        print(f'Error loading {filename}: {e}')
        return {}

def get_quotes_with_cache():
    global cached_quotes, cached_time_of_day
    
    current_time_of_day = get_time_of_day()
    
    if cached_time_of_day != current_time_of_day:
        print(f'Time of day changed from {cached_time_of_day} to {current_time_of_day}, reloading quotes...')
        cached_quotes = load_quotes_for_time_of_day(current_time_of_day)
        cached_time_of_day = current_time_of_day
    
    return cached_quotes

def get_quote_for_current_time():
    quotes = get_quotes_with_cache()
    
    if not quotes:
        return []
    
    current_time = utime.localtime()
    hour = current_time[3]
    minute = current_time[4]
    
    time_str = '{:02d}:{:02d}'.format(hour, minute)
    
    if time_str in quotes:
        return quotes[time_str][0]
    else:
        return []

# def scroll_message(message, placeholder, delay=0.3):
#     # Add spaces to the beginning of the message to make it appear from the right
#     message = " " * I2C_NUM_COLS + message + " "
#     # Scroll through the message
#     for i in range(len(message) - I2C_NUM_COLS + 1):
#         lcd.move_to(0, 0)
#         lcd.putstr(message[i:i + I2C_NUM_COLS])
#         sleep(delay)

def scroll_message(message, current_time, delay=0.1):
    lcd.move_to(0, 1)
    lcd.putstr(current_time)
    message_in_words = message.split()
    # test_message = ["hello", "there", "another", "word", "here"]
    for i in range(len(message_in_words)):
        new_word = message_in_words[i]
        new_word = " " * (I2C_NUM_COLS - len(new_word)) + new_word + " "
        # lcd.clear()
        lcd.move_to(0, 0)
        lcd.putstr(new_word)
        sleep(delay)
    
# def scroll_message(message, current_time, delay=0.3):
#     lcd.move_to(0, 1)
#     lcd.putstr(current_time)
    
#     words = message.split()
#     display_buffer = []  # List to hold words currently on display
    
#     for word in words:
#         # Add the new word to the buffer
#         display_buffer.append(word)
        
#         # Build the display string from the buffer
#         display_text = " ".join(display_buffer)
        
#         # If the text is too long, remove words from the beginning
#         while len(display_text) > I2C_NUM_COLS:
#             display_buffer.pop(0)  # Remove the first word
#             display_text = " ".join(display_buffer)
        
#         # Pad with spaces on the left if needed to right-align
#         if len(display_text) < I2C_NUM_COLS:
#             display_text = " " * (I2C_NUM_COLS - len(display_text)) + display_text
        
#         lcd.move_to(0, 0)
#         lcd.putstr(display_text)
#         sleep(delay)
    
#     # Clear out remaining words by scrolling them off the left
#     while len(display_buffer) > 0:
#         display_buffer.pop(0)
#         if display_buffer:
#             display_text = " ".join(display_buffer)
#             display_text = " " * (I2C_NUM_COLS - len(display_text)) + display_text
#         else:
#             display_text = " " * I2C_NUM_COLS
        
#         lcd.move_to(0, 0)
#         lcd.putstr(display_text)
#         sleep(delay)

try:
    while True:
        localtime = utime.localtime()
        current_time = f"{localtime[3]:02d}:{localtime[4]:02d}"

        current_quote = get_quote_for_current_time()

        # lcd.clear()
        # lcd.move_to(0, 1)
        # lcd.putstr(current_time)

        scroll_message(current_quote, current_time)

except KeyboardInterrupt:
    # Turn off the display when the code is interrupted by the user
    print("Keyboard interrupt")
    lcd.backlight_off()
    lcd.display_off()
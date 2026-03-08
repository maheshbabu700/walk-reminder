import time
import requests
from pynput import mouse, keyboard

# --- Configuration ---
SERVER_URL = 'http://127.0.0.1:5000/log'
IDLE_THRESHOLD_SECONDS = 30  # Keep at 30 for testing. Change to 1800 (30 mins) for real life!

# --- State Variables ---
last_activity_time = time.time()
is_idle = False

def notify_server(event_type):
    """Sends an HTTP POST request to your Flask server to log the activity."""
    try:
        response = requests.post(SERVER_URL, json={"type": event_type})
        if response.status_code == 201:
            print(f"[{time.strftime('%X')}] Successfully logged: {event_type}")
        else:
            print(f"[{time.strftime('%X')}] Server responded with error: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print(f"[{time.strftime('%X')}] Error: Could not connect to server. Is app.py running?")

def reset_timer(*args):
    """Resets the idle timer whenever hardware activity is detected."""
    global last_activity_time, is_idle
    last_activity_time = time.time()
    
    # If you were idle and just moved the mouse, tell the server you are Active again!
    if is_idle:
        is_idle = False
        notify_server("Active")

# --- Hardware Listeners ---
mouse_listener = mouse.Listener(
    on_move=reset_timer,
    on_click=reset_timer,
    on_scroll=reset_timer
)

keyboard_listener = keyboard.Listener(
    on_press=reset_timer
)

if __name__ == '__main__':
    print("🚀 Starting WalkReminder Global Tracker...")
    print(f"⏱️ Idle threshold set to {IDLE_THRESHOLD_SECONDS} seconds.")
    print("Press Ctrl+C to stop.")
    
    # Start listening to hardware in the background
    mouse_listener.start()
    keyboard_listener.start()
    
    # Log an initial 'Active' state when you first run the script
    notify_server("Active")

    try:
        # Main monitoring loop
        while True:
            current_time = time.time()
            time_since_last_activity = current_time - last_activity_time
            
            # If time exceeded the threshold and we aren't already marked as idle...
            if time_since_last_activity >= IDLE_THRESHOLD_SECONDS and not is_idle:
                is_idle = True
                notify_server("Idle")
                
            # Sleep for 1 second so the script doesn't drain your CPU
            time.sleep(1) 
            
    except KeyboardInterrupt:
        print("\n🛑 Tracker stopped.")
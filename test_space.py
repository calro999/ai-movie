from gradio_client import Client, handle_file
import os

try:
    print("Connecting to LTX-Video Space...")
    client = Client("Lightricks/LTX-Video")
    print("Success connecting to space!")
except Exception as e:
    print(f"Error: {e}")

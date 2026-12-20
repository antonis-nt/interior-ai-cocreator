import os
import base64

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

input_path = "images/room_test.jpg"
output_path = "outputs/redesign_01.png"

prompt = """
Redesign this living room in a warm Scandinavian style.

Keep the following unchanged:
- the overall room layout
- the sofa
- the floor
- the windows
- the walls and room structure

Change the interior design by adding:
- warm neutral colors
- light wood elements
- soft warm lighting
- a textured rug
- simple Scandinavian decoration

The result should look photorealistic and should clearly remain the same room.
"""

result = client.images.edit(
    model="gpt-image-2.6-flare",
    image=open(input_path, "rb"),
    prompt=prompt
)

if not result.data:
    raise RuntimeError("No image data was returned by the API.")

image_base64 = result.data[0].b64_json

if not image_base64:
    raise RuntimeError("The API returned an image result without base64 data.")

image_bytes = base64.b64decode(image_base64)


with open(output_path, "wb") as file:
    file.write(image_bytes)

print(f"Image saved to: {output_path}")
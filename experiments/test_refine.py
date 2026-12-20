import os
import base64

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

input_path = "outputs/redesign_01.png"
output_path = "outputs/redesign_02.png"

prompt = """
Refine this existing interior design.

Keep the current room structure, layout, sofa, windows, fireplace,
floor, shelving and overall Scandinavian style unchanged.

Make only these changes:
- make the rug slightly darker
- remove most of the plants
- replace the coffee table with a lighter wood coffee table

Do not redesign the entire room.
Do not change the camera angle or room geometry.
Do not add other new furniture or decorations.
Keep everything else as close as possible to the input image.

The result should remain photorealistic.
"""

result = client.images.edit(
    model="gpt-image-2.6-flare",
    image=open(input_path, "rb"),
    prompt=prompt,
    size="1024x768",
    quality="medium"
)

if not result.data:
    raise RuntimeError("No image data was returned by the API.")

image_base64 = result.data[0].b64_json

if not image_base64:
    raise RuntimeError("The API returned an image result without base64 data.")

image_bytes = base64.b64decode(image_base64)

with open(output_path, "wb") as file:
    file.write(image_bytes)

print(f"Refined image saved to: {output_path}")
import base64
import io
import uuid
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image


load_dotenv()

client = OpenAI()

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)


def prepare_uploaded_image(
    image_bytes: bytes,
    original_filename: str,
    max_side: int = 1024,
) -> str:
    """
    Saves an uploaded image locally and resizes it so that its longest
    side is no larger than 1024 pixels.

    The aspect ratio is preserved.
    """

    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    width, height = image.size

    if max(width, height) > max_side:
        scale = max_side / max(width, height)

        new_width = int(width * scale)
        new_height = int(height * scale)

        image = image.resize(
            (new_width, new_height),
            Image.Resampling.LANCZOS,
        )

    unique_id = uuid.uuid4().hex[:8]

    output_path = OUTPUT_DIR / f"input_{unique_id}.jpg"

    image.save(
        output_path,
        format="JPEG",
        quality=90,
        optimize=True,
    )

    return str(output_path)


def _get_output_size(image_path: str) -> str:
    """
    Creates an output size close to the input image's aspect ratio.

    The longest edge is 1024 pixels and dimensions are rounded
    to multiples of 16 for the image API.
    """

    with Image.open(image_path) as image:
        width, height = image.size

    if width >= height:
        output_width = 1024
        output_height = round((1024 * height / width) / 16) * 16
        output_height = max(output_height, 512)
    else:
        output_height = 1024
        output_width = round((1024 * width / height) / 16) * 16
        output_width = max(output_width, 512)

    return f"{output_width}x{output_height}"


def _edit_image(
    image_path: str,
    prompt: str,
    prefix: str,
) -> str:
    """
    Internal helper used for both initial redesigns and refinements.
    """

    output_size = _get_output_size(image_path)

    with open(image_path, "rb") as image_file:
        result = client.images.edit(
            model="gpt-image-2.6-flare",
            image=image_file,
            prompt=prompt,
            size=output_size,
            quality="medium",
        )

    if not result.data:
        raise RuntimeError("No image data was returned by the API.")

    image_base64 = result.data[0].b64_json

    if not image_base64:
        raise RuntimeError(
            "The API returned an image result without base64 data."
        )

    image_bytes = base64.b64decode(image_base64)

    unique_id = uuid.uuid4().hex[:8]
    output_path = OUTPUT_DIR / f"{prefix}_{unique_id}.png"

    with open(output_path, "wb") as file:
        file.write(image_bytes)

    return str(output_path)


def generate_redesign(
    image_path: str,
    user_preferences: str,
    design_name: str,
    design_description: str,
    additional_request: str = "",
) -> str:
    """
    Generates the first redesigned version of the room.
    """

    prompt = f"""
Redesign the room in this photograph.

USER'S ORIGINAL PREFERENCES:
{user_preferences}

SELECTED DESIGN DIRECTION:
{design_name}

DESIGN DESCRIPTION:
{design_description}

ADDITIONAL USER REQUEST:
{additional_request if additional_request else "No additional request."}

Important requirements:

- Keep the same room and camera viewpoint.
- Preserve the architectural structure.
- Preserve walls, windows, doors, fireplace, ceiling, and room geometry.
- Do not invent a completely different room.
- Respect anything the user specifically asks to keep unchanged.
- Furniture and decoration may be changed when appropriate for the selected design.
- The redesign should clearly reflect the selected design direction.
- Make the result photorealistic and believable as a redesign of the original room.
"""

    return _edit_image(
        image_path=image_path,
        prompt=prompt,
        prefix="redesign",
    )


def refine_redesign(
    image_path: str,
    user_feedback: str,
) -> str:
    """
    Refines an already-generated room based on new user feedback.
    """

    prompt = f"""
Refine this existing interior design according to the user's feedback.

USER FEEDBACK:
{user_feedback}

Important requirements:

- Keep the current room and camera viewpoint.
- Preserve the current architectural structure and room geometry.
- Keep the existing design style unless the user specifically asks to change it.
- Make only the changes requested by the user.
- Keep everything else as close as possible to the input image.
- Do not unnecessarily redesign the entire room.
- Keep the result photorealistic.
"""

    return _edit_image(
        image_path=image_path,
        prompt=prompt,
        prefix="refinement",
    )
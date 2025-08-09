import requests
import os
import base64  # We no longer need base64, but keeping it in case of future API changes
from typing import Optional
from logger import setup_logger
from config import IMAGE_SAVE_DIR, MODELSLAB_API_KEY

logger = setup_logger(__name__)


class ImageClient:
    """
    A client to handle interactions with the ModelsLab Text-to-Image API.
    """

    def __init__(self, api_key: Optional[str] = MODELSLAB_API_KEY):
        if not api_key:
            raise ValueError("MODELSLAB_API_KEY is not set.")
        self.api_key = api_key
        self.api_url = "https://modelslab.com/api/v6/realtime/text2img"

    def generate_image(
        self, prompt: str, filename_prefix: str = "trend_image"
    ) -> Optional[str]:
        """
        Generates an image using ModelsLab API by first getting a URL,
        then downloading the image from that URL.
        """
        try:
            logger.info("Requesting image generation from ModelsLab API...")

            payload = {
                "key": self.api_key,
                "prompt": prompt,
                "negative_prompt": "deformed, bad anatomy, disfigured, poorly drawn face, bad proportions",
                "width": "1024",
                "height": "1024",
                "samples": "1",
                "num_inference_steps": "20",
                "safety_checker": False,
                "enhance_prompt": True,
                "seed": None,
                "guidance_scale": 7.5,
            }

            headers = {"Content-Type": "application/json"}

            # --- Step 1: Request the image generation ---
            api_response = requests.post(
                self.api_url, headers=headers, json=payload, timeout=90
            )
            api_response.raise_for_status()
            data = api_response.json()

            if data.get("status") == "success":
                # --- THIS IS THE CRITICAL FIX ---
                # The response contains a URL, not image data.
                image_url = data["output"][0]
                logger.info(
                    f"Image generation successful. Downloading from: {image_url}"
                )

                # --- Step 2: Download the image from the provided URL ---
                image_download_response = requests.get(image_url, timeout=60)
                image_download_response.raise_for_status()

                # The raw binary content of the download is the image data.
                img_data = image_download_response.content

                os.makedirs(IMAGE_SAVE_DIR, exist_ok=True)
                filepath = os.path.join(
                    IMAGE_SAVE_DIR, f"{filename_prefix}_{os.urandom(4).hex()}.png"
                )

                with open(filepath, "wb") as f:
                    f.write(img_data)

                logger.info(f"Image successfully saved to {filepath}")
                return filepath
            else:
                error_message = data.get("message", "Unknown error from ModelsLab API.")
                logger.error(
                    f"Image generation failed. API responded with status: '{data.get('status')}'. Message: {error_message}"
                )
                return None

        except requests.exceptions.RequestException as e:
            # This will catch errors from both the POST and GET requests.
            if e.response is not None:
                logger.error(
                    f"An API request failed. Status: {e.response.status_code}. Response: {e.response.text}"
                )
            else:
                logger.error(f"An API request failed: {e}")
            return None
        except (KeyError, IndexError):
            logger.error(f"Failed to parse URL from ModelsLab response: {data}")
            return None
        except Exception as e:
            logger.exception(
                f"An unexpected error occurred during image processing: {e}"
            )
            return None

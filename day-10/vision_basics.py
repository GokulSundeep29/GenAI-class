"""Class 10 - Part A: send a picture with a question. (Slides: vision-idea, vision-code)

Run:   python vision_basics.py                              # the sample laptop photo
       python vision_basics.py samples/phone_ok.png
       python vision_basics.py my_photo.jpg "What brand is this?"   # your own photo
"""
import sys

from media import MODEL, client, image_part, user_message

path = sys.argv[1] if len(sys.argv) > 1 else "samples/cracked_laptop.png"
question = sys.argv[2] if len(sys.argv) > 2 else "Describe this photo in 3 short sentences. Is anything damaged?"

r = client.responses.create(model=MODEL, input=user_message(question, image_part(path)))
print(f"Photo: {path}\nQ: {question}\n\n{r.output_text}")
print(f"\nInput tokens: {r.usage.input_tokens}  (a picture costs tokens too)")

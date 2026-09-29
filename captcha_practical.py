import random
import string

from captcha.image import ImageCaptcha


def generate_captcha(length=6):
    characters = string.ascii_letters + string.digits
    return "".join(random.choice(characters) for _ in range(length))


captcha_text = generate_captcha()
captcha_image = ImageCaptcha(width=280, height=90)
captcha_image.write(captcha_text, "captcha.png")

print("CAPTCHA image created: captcha.png")
print(f"CAPTCHA text for testing: {captcha_text}")
print("Open the image and enter the CAPTCHA text.")

for attempt in range(1, 4):
    user_input = input(f"Enter CAPTCHA (Attempt {attempt}/3): ")

    if user_input == captcha_text:
        print("CAPTCHA Matched")
        break

    print("CAPTCHA Not Matched")
else:
    print("Maximum attempts reached. CAPTCHA verification failed.")
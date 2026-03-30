import openai
import requests
from PIL import Image, ImageDraw, ImageFont
import io
import os
from datetime import datetime
from dotenv import load_dotenv

def get_themes(text, api_key):
    client = openai.OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "Extract key themes from the following text. Return them as a comma-separated list."},
            {"role": "user", "content": text}
        ]
    )
    themes = response.choices[0].message.content.strip()
    return [theme.strip() for theme in themes.split(',')]

def search_image(themes, api_key, num=3):
    query = '+'.join(themes).replace(' ', '+')
    url = f"https://api.pexels.com/v1/search?query={query}&per_page={num}"
    headers = {"Authorization": api_key}
    response = requests.get(url, headers=headers)
    data = response.json()
    urls = [photo['src']['large'] for photo in data['photos']]
    return urls

def download_image(url):
    response = requests.get(url)
    return Image.open(io.BytesIO(response.content))

def overlay_text(image, text):
    img = image.convert('RGBA')
    
    # Add full translucent overlay
    overlay = Image.new('RGBA', img.size, (0,0,0,100))  # semi-transparent black
    img = Image.alpha_composite(img, overlay)
    
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()
    
    # Split text into lines if too long
    lines = []
    words = text.split()
    current_line = ""
    for word in words:
        test_line = current_line + " " + word if current_line else word
        bbox = draw.textbbox((0,0), test_line, font=font)
        if bbox[2] - bbox[0] > img.size[0] - 40:
            if current_line:
                lines.append(current_line)
            current_line = word
        else:
            current_line = test_line
    if current_line:
        lines.append(current_line)
    
    # Calculate heights for each line
    line_bboxes = [draw.textbbox((0,0), line, font=font) for line in lines]
    line_heights = [bbox[3] - bbox[1] for bbox in line_bboxes]
    max_height = max(line_heights) if line_heights else 0
    line_spacing = max_height + 5  # padding between lines
    total_height = len(lines) * line_spacing - 5  # approximate
    
    # Position at center
    img_width, img_height = img.size
    y_start = (img_height - total_height) // 2
    
    for i, (line, bbox, height) in enumerate(zip(lines, line_bboxes, line_heights)):
        text_width = bbox[2] - bbox[0]
        x = (img_width - text_width) // 2
        y_line = y_start + i * line_spacing
        
        # Draw text with baseline at y_line + height
        y = y_line + height
        draw.text((x, y), line, fill="white", font=font)
    
    return img

if __name__ == "__main__":
    load_dotenv()
    openai_key = os.getenv("OPENAI_API_KEY")
    pexels_key = os.getenv("PEXELS_API_KEY")
    
    if not openai_key or not pexels_key:
        print("Error: API keys not found. Please set OPENAI_API_KEY and PEXELS_API_KEY in .env file.")
        exit(1)
    
    text = input("Enter the text for the IG post: ")
    
    themes = get_themes(text, openai_key)
    print(f"Extracted themes: {themes}")
    
    # Create timestamped folder
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_name = f"ig_posts_{timestamp}"
    os.makedirs(folder_name, exist_ok=True)
    print(f"Created folder: {folder_name}")
    
    image_urls = search_image(themes, pexels_key, 3)
    if image_urls:
        for i, url in enumerate(image_urls, 1):
            img = download_image(url)
            result = overlay_text(img, text)
            result.save(os.path.join(folder_name, f"ig_post_{i}.png"))
            print(f"IG post image {i} saved as {os.path.join(folder_name, f'ig_post_{i}.png')}")
    else:
        print("No suitable images found for the themes.")
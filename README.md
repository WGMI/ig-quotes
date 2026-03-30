# IG Post Generator

This script generates Instagram post images by extracting themes from input text using OpenAI, finding relevant images on Pexels, and overlaying the text with a translucent background.

## Requirements

- Python 3.x
- OpenAI API key
- Pexels API key

## Installation

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root and add your API keys:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   PEXELS_API_KEY=your_pexels_api_key_here
   ```

## Usage

Run the script:
```
python main.py
```

Enter the text when prompted. The script will:
1. Extract themes from the text using OpenAI
2. Search for up to 3 images on Pexels based on the themes
3. Overlay the text on each image with a translucent background
4. Create a new timestamped folder (e.g., `ig_posts_20260330_143022`)
5. Save the results inside the folder as `ig_post_1.png`, `ig_post_2.png`, `ig_post_3.png` (or fewer if fewer images are found)

## Notes

- The script uses GPT-3.5-turbo for theme extraction
- Images are searched with per_page=1, so only one image is used
- Text is wrapped to fit the image width
- Font defaults to Arial if available, otherwise system default
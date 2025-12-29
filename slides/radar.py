import hashlib
import requests
from PIL import Image, ImageFilter
import io
import os
from typing import List, Tuple, Dict

def lat_lon_to_pixel(lat: float, lon: float, config: dict) -> Tuple[int, int]:
    """Convert lat/lon coordinates to pixel coordinates for radar images."""
    lon_range = config['UpperRightLong'] - config['LowerLeftLong']
    lat_range = config['UpperRightLat'] - config['LowerLeftLat']
    
    x = int((lon - config['LowerLeftLong']) / lon_range * config['OriginalImageWidth'])
    y = int((config['UpperRightLat'] - lat) / lat_range * config['OriginalImageHeight'])
    
    return x, y

def lat_lon_to_pixel_basemap(lat: float, lon: float, basemap_width: int, basemap_height: int, config: dict) -> Tuple[int, int]:
    """Convert lat/lon coordinates to pixel coordinates for basemap (different dimensions)."""
    lon_range = config['UpperRightLong'] - config['LowerLeftLong']
    lat_range = config['UpperRightLat'] - config['LowerLeftLat']
    
    x = int((lon - config['LowerLeftLong']) / lon_range * basemap_width)
    y = int((config['UpperRightLat'] - lat) / lat_range * basemap_height)
    
    return x, y

def crop_to_bounds(img: Image.Image, config: dict, crop_bounds: Dict[str, float], is_basemap: bool = False) -> Image.Image:
    """Crop image to specified lat/lon bounds."""
    if is_basemap:
        x1, y1 = lat_lon_to_pixel_basemap(crop_bounds['upper_lat'], crop_bounds['lower_lon'], img.width, img.height, config)
        x2, y2 = lat_lon_to_pixel_basemap(crop_bounds['lower_lat'], crop_bounds['upper_lon'], img.width, img.height, config)
    else:
        x1, y1 = lat_lon_to_pixel(crop_bounds['upper_lat'], crop_bounds['lower_lon'], config)
        x2, y2 = lat_lon_to_pixel(crop_bounds['lower_lat'], crop_bounds['upper_lon'], config)
    
    # Ensure coordinates are in correct order
    x1, x2 = min(x1, x2), max(x1, x2)
    y1, y2 = min(y1, y2), max(y1, y2)
    
    return img.crop((x1, y1, x2, y2))

def remove_black_background(img: Image.Image, threshold: int = 10) -> Image.Image:
    """Remove black background by making it transparent."""
    img = img.convert('RGBA')
    data = img.getdata()
    
    new_data = []
    for item in data:
        # If pixel is mostly black, make it transparent
        if item[0] < threshold and item[1] < threshold and item[2] < threshold:
            new_data.append((0, 0, 0, 0))
        else:
            new_data.append(item)
    
    img.putdata(new_data)
    return img

def wxpro(img: Image.Image) -> Image.Image:
    img = img.convert('RGBA')
    pixels = img.load()
    width, height = img.size
    
    # Weather Channel modified colors -> Original radar colors
    color_mappings = [
        # Rain colors (green -> yellow -> orange -> red)
        ((64, 204, 85), (99, 235, 99)),      # light green
        ((0, 153, 0), (28, 158, 52)),        # med green
        ((0, 102, 0), (0, 63, 0)),           # dark green
        ((191, 204, 85), (251, 235, 2)),     # yellow
        ((191, 153, 0), (238, 109, 2)),      # orange
        ((255, 51, 0), (210, 11, 6)),        # red-orange
        ((191, 51, 0), (169, 5, 3)),         # red
        ((64, 0, 0), (128, 0, 0)),           # dark red
        
        # Mix colors (purple/pink for mixed precip)
        ((253, 130, 215), (255, 160, 207)),  # light purple
        ((208, 94, 176), (217, 110, 163)),   # med purple
        ((190, 70, 150), (192, 77, 134)),    # purple
        ((170, 50, 130), (174, 51, 112)),    # dark purple
        ((170, 50, 130), (146, 13, 79)),     # darker purple
        
        # Snow colors (grey/white -> cyan/blue)
        ((150, 150, 150), (138, 248, 255)),  # light cyan
        ((180, 180, 180), (110, 203, 212)),  # cyan
        ((210, 210, 210), (82, 159, 170)),   # blue-cyan
        ((230, 230, 230), (40, 93, 106)),    # dark blue
        ((230, 230, 230), (13, 49, 64)),     # darkest blue
    ]
    
    # Create a tolerance for color matching (within 10 units per channel)
    tolerance = 10
    
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            
            # Skip transparent pixels
            if a < 10:
                continue
            
            # Check each color mapping
            for modified_color, original_color in color_mappings:
                mr, mg, mb = modified_color
                
                # Check if current pixel matches modified color (within tolerance)
                if (abs(r - mr) <= tolerance and 
                    abs(g - mg) <= tolerance and 
                    abs(b - mb) <= tolerance):
                    # Replace with original color
                    pixels[x, y] = original_color + (a,)
                    break
    
    return img

def smooth_image(img: Image.Image) -> Image.Image:
    """Apply very light smoothing to reduce pixelation without blurring."""
    # Just a single light smooth pass to reduce harsh pixel edges
    # without making everything blurry
    img = img.filter(ImageFilter.SMOOTH)
    return img

def sharpen_image(img: Image.Image) -> Image.Image:
    """Apply sharpening to get crisp, clear edges without artifacts."""
    # Use UnsharpMask with parameters tuned for radar data
    # Higher radius and percent for clear, sharp edges
    img = img.filter(ImageFilter.UnsharpMask(radius=2.0, percent=100, threshold=3))
    return img

def create_radar_gif(
    provider_logo_file,
    background_file,
    location="55433",
    width=720,
    height=480,
    headend_id=123456,
    api_key="ffceedd2d76153109a6648d57eccd1bd",
    border_image_path='./assets/wxscanxl/USRadarBordersFlattened.png',
    duration=200,  # milliseconds per frame
    frames_dir='./tmp/frames',
):
    """
    Main function to create animated radar GIF.
    
    Args:
        api_key: API key for the weather service
        border_image_path: Path to border overlay image
        crop_bounds: Dict with 'lower_lat', 'upper_lat', 'lower_lon', 'upper_lon'
        output_path: Output GIF file path
        output_size: Size of output GIF (width, height)
        duration: Duration per frame in milliseconds
        frames_dir: Directory to save individual frames
        location_id: ID for caching frames (default: 123456)
    """
    output_size = (width, height)
    location_id = headend_id
    # Radar configuration
    config = {
        "LowerLeftLong": -126.834935,
        "LowerLeftLat": 22.197152,
        "UpperRightLong": -65.178922,
        "UpperRightLat": 50.231604,
        "VerticalAdjustment": 1.1985928,
        "OriginalImageWidth": 4096,
        "OriginalImageHeight": 1968,
        "MaxImages": 24,
        "Gap": 4,
        "ImagesInterval": 300,
        "Expiration": 10800,
        "DeletePadding": 1800,
        "FileNameDateFormat": "yyyyMMddHHmm"
    }

    data = fetch_weather_data(location)
    crop_bounds = {
        "lower_lat": data["location"]["latitude"] - 3,
        "upper_lat": data["location"]["latitude"] + 3,
        "lower_lon": data["location"]["longitude"] - 4,
        "upper_lon": data["location"]["longitude"] + 4,
    }
    output_path = f"out/{headend_id}/radar.gif" 
    
    # Create frames directory if it doesn't exist
    os.makedirs(frames_dir, exist_ok=True)
    
    # Fetch timestamps
    print("Fetching timestamps...")
    timestamps_url = f"https://rnwtr.minnwx.com/api/maps/timestamps-v2/radar-us?apiKey={api_key}"
    response = requests.get(timestamps_url, timeout=30)
    response.raise_for_status()
    timestamps = response.json()
    
    # Build TIFF URLs from timestamps (last 24 frames = 2 hours at 5 min intervals)
    base_url = "http://rnwtr.minnwx.com/api/maps/raw/radar-us"
    tiff_urls = [(ts, f"{base_url}/{ts}") for ts in timestamps[:24]]
    
    print(f"Processing {len(tiff_urls)} radar images (last 2 hours)...")
    
    processed_frames = []
    loc_hash = hashlib.md5(location.encode()).hexdigest()[:8]
    # Download and process each TIFF
    for i, (timestamp, url) in enumerate(tiff_urls):
        # Check if frame already exists in cache
        #print(timestamp.split(".tif")[0])
        #print(timestamp.split(".tif")[0].split("/")[-1])
        frame_filename = f"{loc_hash}_{location_id}_frame_{timestamp.split(".tif")[0].split("/")[-1]}.png"
        frame_path = os.path.join(frames_dir, frame_filename)
        
        if os.path.exists(frame_path):
            print(f"Loading cached frame {i+1}/{len(tiff_urls)}: {frame_filename}")
            try:
                img = Image.open(frame_path).convert('RGBA')
                processed_frames.append(img)
                continue
            except Exception as e:
                print(f"  Error loading cached frame, will reprocess: {e}")
        
        try:
            print(f"Downloading and processing image {i+1}/{len(tiff_urls)}...")
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            # Load TIFF
            img = Image.open(io.BytesIO(response.content))
            
            # Remove black background
            img = remove_black_background(img)
            img = wxpro(img)

            # Crop to specified bounds (radar dimensions)
            img = crop_to_bounds(img, config, crop_bounds, is_basemap=False)
            
            # Smooth the image
            img = smooth_image(img)
            img = sharpen_image(img)

            # Resize to output size
            img = img.resize(output_size, Image.Resampling.LANCZOS)
            
            # Save individual frame with timestamp
            img.save(frame_path)
            print(f"  Saved frame to {frame_path}")
            
            processed_frames.append(img)
            
        except Exception as e:
            print(f"Error processing image {i+1}: {e}")
            continue
    
    if not processed_frames:
        print("No frames were successfully processed!")
        return
    
    print(f"Successfully processed {len(processed_frames)} frames")
    
    # Load and process border image
    print("Loading and processing border image...")
    border_img = Image.open(border_image_path).convert('RGBA')
    print(f"Border image size: {border_img.width}x{border_img.height}")
    
    # Crop border to same bounds (basemap dimensions are different)
    border_img = crop_to_bounds(border_img, config, crop_bounds, is_basemap=True)
    print(f"Cropped border image size: {border_img.width}x{border_img.height}")
    
    # Resize border to match output size
    border_img = border_img.resize(output_size, Image.Resampling.LANCZOS)
    header = Image.open("./assets/wxscanxl/radar-doppler.png").convert("RGBA")
    
    # Overlay border on each frame
    print("Creating composite frames for GIF...")
    final_frames = []
    for i, frame in enumerate(processed_frames):
        print(f"  Compositing frame {i+1}/{len(processed_frames)}")
        
        composite = Image.new('RGBA', output_size, (255, 255, 255, 255))
        composite.paste(border_img, (0, 0), border_img)

        composite.paste(frame, (0, 0), frame)

        composite.paste(header, (0, 0), header)

        provider_logo = Image.open(provider_logo_file).convert("RGBA")
        provider_logo = provider_logo.resize(((int(provider_logo.width * (720 / 640))), provider_logo.height))
        composite.alpha_composite(provider_logo, (int((76 / (720 / 640))), 402))
        
        
        rgb_frame = Image.new('RGB', composite.size, (255, 255, 255))
        rgb_frame.paste(composite, (0, 0), composite)
        
        final_frames.append(rgb_frame)
    
    # Save as animated GIF
    print(f"Saving animated GIF with {len(final_frames)} frames to {output_path}...")
    final_frames[0].save(
        output_path.replace('.gif', '.apng'),  # Change extension
        save_all=True,
        append_images=final_frames[1:],
        duration=duration,
        loop=0,
        optimize=False,
        format='PNG'  # Specify PNG format for APNG
    )
    
    print(f"Done! Animated GIF with {len(final_frames)} frames saved to {output_path}")
    print(f"Individual frames saved to {frames_dir}/")

def fetch_weather_data(location="55433"):
    url = f"https://rnwtr.minnwx.com/api/weather/cc?apiKey=ffceedd2d76153109a6648d57eccd1bd&location={location}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

# Example usage
if __name__ == "__main__":    
    # Minnesota region bounds
    create_radar_gif("data/123456/comcast.png", None)
from slides.local_obs import generate_weather_image as _generate_weather_image

def generate_weather_image(location, provider_logo_file, background_file, width=720, height=480, headend_id=000000, config_path=None):
    return _generate_weather_image(
        location=location,
        provider_logo_file=provider_logo_file,
        background_file=background_file,
        width=width,
        height=height,
        headend_id=headend_id,
        config_path=config_path,
        offset=4,
        suffix="2",
    )

if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 4:
        location = sys.argv[1]
        provider_logo = sys.argv[2]
        background = sys.argv[3]
        headend_id = sys.argv[4]
        location_2 = sys.argv[5] if len(sys.argv) > 5 else None
        location_3 = sys.argv[6] if len(sys.argv) > 6 else None
        location_4 = sys.argv[7] if len(sys.argv) > 7 else None
        output = generate_weather_image((location, location_2, location_3, location_4), provider_logo, background, headend_id=headend_id)
        print(f"Image saved to: {output}")
    else:
        print("Usage: python local_obs2.py <location> <provider_logo_file> <background_file> <headend_id> [loc2] [loc3] [loc4]")

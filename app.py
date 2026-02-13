import paho.mqtt.client as mqtt
import json
import time
import os
import zipfile
import shutil
import yaml
import slides.almanac
import slides.ext_1
import slides.ext_2
import slides.ext_3
import slides.cc
import slides.extd_fcst
import slides.local_obs
import slides.local_obs2
import slides.splash
import slides.provider
import slides.radar

BROKER_HOST = "192.168.1.12"
BROKER_PORT = 8080
API_KEY = "b63e4baafd92c9e03f888927d8741d59"

active_headends = {}

DEFAULT_HEADEND_ID = "000000"


def _normalize_headend_id(raw_headend: str):
    """Normalize headend id to 6 digits or fall back to default.

    - If the id is not all digits or exceeds 6 chars, return default and flag to use default config.
    - If the id is shorter than 6 digits, left-pad with zeros.
    """
    if not raw_headend or not str(raw_headend).isdigit():
        return DEFAULT_HEADEND_ID, True

    raw_headend = str(raw_headend)
    if len(raw_headend) > 6:
        return DEFAULT_HEADEND_ID, True

    return raw_headend.zfill(6), False

def load_headend_config(headend_id):
    """Load configuration for a specific headend"""
    config_path = f"data/{headend_id}/config.yaml"
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading config for {headend_id}: {e}")
        return None


def load_default_config():
    try:
        with open("newconf.yaml", "r") as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading default config: {e}")
        return {}

def save_headend_config(headend_id, config_data):
    """Save configuration for a specific headend"""
    config_path = f"out/{headend_id}/config.yaml"
    try:
        # Ensure the directory exists
        os.makedirs(os.path.dirname(config_path), exist_ok=True)

        with open(config_path, 'w') as f:
            yaml.safe_dump(
                config_data,
                f,
                default_flow_style=False,  # block style
                sort_keys=False,           # preserve order
                allow_unicode=True
            )

        return True
    except Exception as e:
        print(f"Error saving config for {headend_id}: {e}")
        return False

def generate_slides_for_headend(headend_id, config):
    """Generate all requested slides for a headend"""
    output_dir = os.path.join('./out', headend_id)
    os.makedirs(output_dir, exist_ok=True)

    # Clear existing files
    for file in os.listdir(output_dir):
        file_path = os.path.join(output_dir, file)
        if os.path.isfile(file_path):
            os.remove(file_path)
    generated_files = [] 
    locationsForRegional = ()

    default_products_durations = {
        "cc": 8,
        "36hr": 10,
        "extended": 12,
        "regional_obs": 10,
        "almanac": 10,
        "radar": 18
    }

    # Ensure config has a duration dict
    config.setdefault("duration", {})

    # Build final durations (config overrides defaults)
    durations = {}
    for product, default_duration in default_products_durations.items():
        durations[product] = config["duration"].get(product, default_duration)

    manifest = {
        "saveNewConfig": True,
        "durations": durations
    }

    manifest_path = os.path.join(output_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    try:
        for loc in config['location']['secondary']:
            locationsForRegional = locationsForRegional + (loc,)
    except Exception:
        locationsForRegional = ("Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island")
    shutil.copy2('assets/wxscanxl/upgrading.png', output_dir)
    generated_files.append(output_dir + '/upgrading.png')
    try:
        if not config['headend_id']:
            shutil.copy2('assets/wxscanxl/urgent_noheadend.png', output_dir)
            generated_files.append(output_dir + '/urgent_noheadend.png')
    except Exception:
        # copy noheadend to out dir
        shutil.copy2('assets/wxscanxl/urgent_noheadend.png', output_dir)
        generated_files.append(output_dir + '/urgent_noheadend.png')
    try:
        provider_logo = f"data/{headend_id}/{config['provider']['logo']}"
        if not os.path.exists(provider_logo):
            provider_logo = "assets/wxscanxl/nologo.png"
    except Exception:
        provider_logo = "assets/wxscanxl/nologo.png"
    
    width = 720
    height = 480
    location = "Miami, FL"
    try:
        location = config['location']['primary']
    except Exception:
        config['location'] = {}
        config['products'] = {}
        config['lineup'] = {}
        config['products']['cc'] = True
        config['products']['36hr'] = True
        config['products']['extended'] = True
        config['products']['regional_obs'] = True
        config['products']['almanac'] = True
        config['products']['splash'] = False
        config['products']['provider'] = False
        config['products']['radar'] = False
        config['lineup'] = ["splash", "provider", "cc", "regional_obs", "radar", "36hr", "extended", "almanac"]
        config['location']['primary'] = "New York City"
        config['location']['secondary'] = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"]
        config['provider'] = {
            'name': "Default Provider",
            'logo': "providerlogo.png"
        }
        config['headend_id'] = headend_id
        config['provider'] = {}
        config['provider']['name'] = "Default Provider"
        config['provider']['logo'] = "providerlogo.png"
        location = "New York City"
    try:
        if config['output']['resolution'] == "4:3":
            width = 640
            height = 480
    except Exception:
        config['output'] = {}
        config['output']['resolution'] = "2:3"
        config['output']['logo-section'] = True
        width = 720
        height = 480

    products = config.get('products', {})
    products.setdefault('splash', True)
    products.setdefault('provider', False)
    products.setdefault('radar', False)
    config_path = f"data/{headend_id}/config.yaml"
    custom_assets = config.get('custom_assets', {}) if isinstance(config, dict) else {}

    def resolve_background(product_key):
        if custom_assets.get('enabled'):
            bg_name = custom_assets.get('backgrounds', {}).get(product_key)
            if bg_name:
                path = f"data/{headend_id}/{bg_name}"
                print(f"Using custom background for {product_key}: {path} (exists={os.path.exists(path)})")
                return path
            path = f"data/{headend_id}/cc_bg.png"
            print(f"Using cc_bg fallback for {product_key}: {path} (exists={os.path.exists(path)})")
            return path
        path = "data/123456/Background.png"
        print(f"Using default background for {product_key}: {path} (exists={os.path.exists(path)})")
        return path
    
    save_headend_config(headend_id, config)
    generated_files.append(f"out/{headend_id}/config.yaml")


    if products.get('cc', False):
        bg_file = resolve_background('cc')
        try:
            output_file = slides.cc.generate_weather_image(
                location=location,  # You may want to get this from config
                provider_logo_file=provider_logo,
                background_file=bg_file,
                width = width,
                height = height,
                headend_id=headend_id,
                config_path=config_path
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated CC slide: {output_file}")
        except Exception as e:
            print(f"Error generating CC slide: {e}")

    if products.get('splash', False):
        try:
            output_file = slides.splash.generate_splash_slide(
                headend_id=headend_id,
                provider_logo_file=provider_logo,
                width=width,
                height=height,
                config_path=config_path
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated Splash slide: {output_file}")
        except Exception as e:
            print(f"Error generating Splash slide: {e}")

    if products.get('provider', False):
        try:
            output_file = slides.provider.generate_provider_slide(
                headend_id=headend_id,
                provider_logo_file=provider_logo,
                width=width,
                height=height,
                config_path=config_path
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated Provider slide: {output_file}")
        except Exception as e:
            print(f"Error generating Provider slide: {e}")
    
    if products.get('36hr', False):
        bg_file = resolve_background('36hr')
        try:
            output_file = slides.ext_1.generate_weather_image(
                location=location,  # You may want to get this from config
                provider_logo_file=provider_logo,
                background_file=bg_file,
                width = width,
                height = height,
                headend_id=headend_id,
                config_path=config_path
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated 36hr slide 1 : {output_file}")

            output_file = slides.ext_2.generate_weather_image(
                location=location,  # You may want to get this from config
                provider_logo_file=provider_logo,
                background_file=bg_file,
                width=width,
                height=height,
                headend_id=headend_id,
                config_path=config_path
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated 36hr slide 2: {output_file}")

            output_file = slides.ext_3.generate_weather_image(
                location=location,  # You may want to get this from config
                provider_logo_file=provider_logo,
                background_file=bg_file,
                width=width,
                height=height,
                headend_id=headend_id,
                config_path=config_path
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated 36hr slide 3: {output_file}")
        except Exception as e:
            print(f"Error generating 36hr slide: {e}")

    if products.get('radar', False):
        try:
            output_file = slides.radar.create_radar_gif(
                location=location,  # You may want to get this from config
                provider_logo_file=provider_logo,
                background_file=None,
                width = width,
                height = height,
                headend_id=headend_id
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated Radar slide: {output_file}")
        except Exception as e:
            print(f"Error generating Radar slide: {e}")
    
    if products.get('regional_obs', False):
        bg_file = resolve_background('regional')
        try:
            output_file = slides.local_obs.generate_weather_image(
                location=locationsForRegional,  # You may want to get this from config
                provider_logo_file=provider_logo,
                background_file=bg_file,
                width = width,
                height = height,
                headend_id=headend_id,
                config_path=config_path
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated Regional OBS slide: {output_file}")

            output_file2 = slides.local_obs2.generate_weather_image(
                location=locationsForRegional,
                provider_logo_file=provider_logo,
                background_file=bg_file,
                width = width,
                height = height,
                headend_id=headend_id,
                config_path=config_path
            )
            if output_file2:
                generated_files.append(output_file2)
                print(f"Generated Regional OBS slide 2: {output_file2}")
        except Exception as e:
            print(f"Error generating Regional OBS slide: {e}")

    if products.get('extended', False):
        bg_file = resolve_background('extended')
        try:
            output_file = slides.extd_fcst.generate_weather_image(
                location=location,  # You may want to get this from config
                provider_logo_file=provider_logo,
                background_file=bg_file,
                width = width,
                height = height,
                headend_id=headend_id,
                config_path=config_path
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated Extended Forecast slide: {output_file}")
        except Exception as e:
            print(f"Error generating Extended Forecast slide: {e}")

    if products.get('almanac', False):
        bg_file = resolve_background('almanac')
        try:
            output_file = slides.almanac.generate_weather_image(
                location=location,  # You may want to get this from config
                provider_logo_file=provider_logo,
                background_file=bg_file,
                width = width,
                height = height,
                headend_id=headend_id,
                config_path=config_path
            )
            if output_file:
                generated_files.append(output_file)
                print(f"Generated Almanac slide: {output_file}")
        except Exception as e:
            print(f"Error generating Almanac slide: {e}")

    # Add other products here (36hr, golf, airport) as needed
    # if products.get('36hr', False):
    #     # Generate 36 hour forecast
    #     pass
    
    return generated_files

def create_and_send_zip(client, headend_id, config):
    """Create zip file from output directory and publish it"""
    output_dir = "out/" + headend_id
    zip_filename = f"res_{headend_id}_{int(time.time())}.zip"
    zip_path = f"./tmp/{zip_filename}"
    
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(output_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, output_dir)
                    zipf.write(file_path, arcname)
                    print(f"  Added to zip: {arcname}")
        
        with open(zip_path, 'rb') as f:
            zip_data = f.read()
        
        topic = f"wxsxl/{headend_id}"
        result = client.publish(topic, zip_data, qos=1)
        
        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print(f"Published zip to {topic} (size: {len(zip_data)} bytes)")
        else:
            print(f"Failed to publish zip to {topic}")
        
        os.remove(zip_path)
        
        for file in os.listdir(output_dir):
            file_path = os.path.join(output_dir, file)
            if os.path.isfile(file_path):
                os.remove(file_path)
        print(f"  Cleaned up output directory: {output_dir}")
        
    except Exception as e:
        print(f"Error creating/sending zip: {e}")
        if os.path.exists(zip_path):
            os.remove(zip_path)

def on_connect(client, userdata, flags, rc):
    """Callback when connected to broker"""
    if rc == 0:
        print("Connected successfully!")
        client.subscribe("uploads/#", qos=1)
        print("Subscribed to uploads/# to monitor for client subscriptions")
    else:
        print(f"Connection failed with code: {rc}")
        if rc == 5:
            print("Authentication failed - check your API key")

def on_message(client, userdata, msg):
    """Callback when message is received"""
    topic = msg.topic
    
    if topic.startswith("uploads/"):
        incoming_headend = topic.split("/")[1]
        headend_id, force_default = _normalize_headend_id(incoming_headend)
        print(f"\n{'='*60}")
        print(f"Received upload for headend: {incoming_headend} (normalized: {headend_id})")
        print(f"{'='*60}")
        
        temp_zip_path = f"./tmp/upload_{headend_id}_{int(time.time())}.zip"
        
        try:
            with open(temp_zip_path, 'wb') as f:
                f.write(msg.payload)
            
            if not zipfile.is_zipfile(temp_zip_path):
                print(f"Invalid zip file received for headend {headend_id}")
                os.remove(temp_zip_path)
                return
            
            print(f"Valid zip file received (size: {len(msg.payload)} bytes)")
            
            dest_dir = f"data/{headend_id}"
            os.makedirs(dest_dir, exist_ok=True)
            
            with zipfile.ZipFile(temp_zip_path, 'r') as zip_ref:
                zip_ref.extractall(dest_dir)
                extracted_files = zip_ref.namelist()
                print(f"Extracted {len(extracted_files)} files to {dest_dir}")
                for file in extracted_files:
                    print(f"  - {file}")
            
            os.remove(temp_zip_path)
            
            config = load_headend_config(headend_id) if not force_default else None
            if not config:
                print(f"No valid configuration found or headend rejected; using default config")
                config = load_default_config()
            
            print(f"\nGenerating slides for headend {headend_id}...")
            generated_files = generate_slides_for_headend(headend_id, config)
            print(f"Generated {len(generated_files)} slides")
            
            print(f"Creating and sending zip file...")
            create_and_send_zip(client, headend_id, config)
            
        except zipfile.BadZipFile:
            print(f"Corrupted zip file received for headend {headend_id}")
            if os.path.exists(temp_zip_path):
                os.remove(temp_zip_path)
        except Exception as e:
            print(f"Error processing upload: {e}")
            if os.path.exists(temp_zip_path):
                os.remove(temp_zip_path)
        
        print(f"{'='*60}\n")
def on_publish(client, userdata, mid):
    """Callback when message is published"""
    print(f"Message {mid} delivered")

def on_subscribe(client, userdata, mid, granted_qos):
    """Callback when subscription is confirmed"""
    print(f"Subscription confirmed (mid: {mid}, QoS: {granted_qos})")

client = mqtt.Client(client_id="wxs_xl_publisher")
client.username_pw_set(username="", password=API_KEY)

client.on_connect = on_connect
client.on_message = on_message
client.on_publish = on_publish
client.on_subscribe = on_subscribe

print(f"Connecting to MQTT broker at {BROKER_HOST}:{BROKER_PORT}...")
try:
    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    print("Starting message loop...")
    print("Waiting for subscription messages on uploads/# ...")
    print("Press Ctrl+C to stop\n")
    
    client.loop_forever()
    
except KeyboardInterrupt:
    print("\nShutting down...")
    client.loop_stop()
    client.disconnect()
    print("Disconnected from broker")
except Exception as e:
    print(f"Error: {e}")
    client.loop_stop()
    client.disconnect()
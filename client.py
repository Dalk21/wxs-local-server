import os
import time
import io
import json
import zipfile
import pygame
import yaml
import paho.mqtt.client as mqtt
from pathlib import Path
import random
from PIL import Image

# Connection defaults (overridable via env vars)
MQTT_HOST = os.getenv("MQTT_HOST", "expatriates2.opentele.lol")
MQTT_PORT = int(os.getenv("MQTT_PORT", "443"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "b63e4baafd92c9e03f888927d8741d59")
MQTT_WS_PATH = os.getenv("MQTT_WS_PATH", "/")
BROKER_HOST = MQTT_HOST
BROKER_PORT = MQTT_PORT
USERNAME = MQTT_USERNAME
PASSWORD = MQTT_PASSWORD

HEADEND_ID = None

def publish_topic(headend_id: str) -> str:
    # Server expects uploads on uploads/<headend_id>
    return f"uploads/{headend_id}"


def status_topic(headend_id: str) -> str:
    # Not currently emitted by the server, kept for potential future use
    return f"wxsxl/{headend_id}/status"


def product_topic(headend_id: str) -> str:
    # Generated assets are published on wxsxl/<headend_id>
    return f"wxsxl/{headend_id}"

UPLOAD_DIR = "./upload"
CONFIG_FILE = "./config.yaml"
UPGRADING_IMAGE = "./upgrading.png"
TRACKS_DIR = "./tracks"


def load_headend_id() -> str:
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle) or {}
            candidate = data.get("headend_id")
            if candidate:
                return str(candidate)
    # fallback: random 6-digit id
    return f"{random.randint(0, 999999):06d}"


HEADEND_ID = load_headend_id()

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(TRACKS_DIR, exist_ok=True)

class MusicPlayer:
    def __init__(self, tracks_dir):
        pygame.mixer.init()
        self.tracks_dir = tracks_dir
        self.playlist = []
        self.current_track_index = 0
        self.load_playlist()
    
    def load_playlist(self):
        """Load all music files from tracks directory"""
        supported_formats = ('.mp3', '.ogg', '.wav')
        
        if not os.path.exists(self.tracks_dir):
            print(f"Tracks directory not found: {self.tracks_dir}")
            return
        
        self.playlist = []
        for file in os.listdir(self.tracks_dir):
            if file.lower().endswith(supported_formats):
                self.playlist.append(os.path.join(self.tracks_dir, file))
        
        if self.playlist:
            random.shuffle(self.playlist)
            print(f"Loaded {len(self.playlist)} tracks")
        else:
            print("No music tracks found")
    
    def play(self):
        """Start playing music"""
        if not self.playlist:
            return
        
        try:
            pygame.mixer.music.load(self.playlist[self.current_track_index])
            pygame.mixer.music.play()
            print(f"Playing: {os.path.basename(self.playlist[self.current_track_index])}")
        except Exception as e:
            print(f"Error playing track: {e}")
    
    def next_track(self):
        """Play next track in playlist"""
        if not self.playlist:
            return
        
        self.current_track_index = (self.current_track_index + 1) % len(self.playlist)
        self.play()
    
    def update(self):
        """Check if current track finished and play next"""
        if not self.playlist:
            return
        
        if not pygame.mixer.music.get_busy():
            self.next_track()
    
    def stop(self):
        """Stop music playback"""
        pygame.mixer.music.stop()

class WeatherDisplay:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((720, 480), pygame.RESIZABLE)
        pygame.display.set_caption("Expatriates In Paris")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.original_assets = {}  # Store original surfaces or gif frames
        self.assets = {}  # Will store scaled surfaces
        self.gif_data = {}  # Store GIF animation data: {filename: {'frames': [...], 'durations': [...], 'current_frame': 0, 'last_frame_time': 0}}
        self.display_order = []
        self.product_durations = {}  # Store duration per product
        self.asset_to_product = {}
        self.current_index = 0
        self.last_switch_time = time.time()
        self.display_duration = 5  # default seconds per asset
        
        # Initialize music player
        self.music_player = MusicPlayer(TRACKS_DIR)
        self.music_player.play()
        
        # Load upgrading image as fallback
        self.upgrading_img_original = None
        if os.path.exists(UPGRADING_IMAGE):
            self.upgrading_img_original = pygame.image.load(UPGRADING_IMAGE)
    
    def scale_surface_to_fit(self, surface, target_width, target_height):
        """Scale surface to fill the entire window (stretch to fit)"""
        if surface is None:
            return None
        
        # Convert to 32-bit if needed (for GIFs and other indexed color formats)
        if surface.get_bitsize() < 24:
            surface = surface.convert_alpha()
        
        # Simply stretch to fill the entire window dimensions
        return pygame.transform.smoothscale(surface, (target_width, target_height))
    

    def load_gif_frames(self, gif_data):
        """Load all frames from a GIF"""
        frames = []
        durations = []
        
        try:
            gif_buffer = io.BytesIO(gif_data)
            pil_image = Image.open(gif_buffer)
            
            # Extract all frames
            frame_num = 0
            while True:
                try:
                    pil_image.seek(frame_num)
                    # Convert PIL image to pygame surface
                    frame = pil_image.convert('RGBA')
                    mode = frame.mode
                    size = frame.size
                    data = frame.tobytes()
                    
                    pygame_surface = pygame.image.fromstring(data, size, mode)
                    frames.append(pygame_surface)
                    
                    # Get frame duration (in milliseconds)
                    duration = pil_image.info.get('duration', 100)  # default 100ms
                    durations.append(duration / 1000.0)  # convert to seconds
                    
                    frame_num += 1
                except EOFError:
                    break
            
            return frames, durations
        except Exception as e:
            print(f"Error loading GIF frames: {e}")
            return None, None
        """Scale surface to fill the entire window (stretch to fit)"""
        if surface is None:
            return None
        
        # Convert to 32-bit if needed (for GIFs and other indexed color formats)
        if surface.get_bitsize() < 24:
            surface = surface.convert_alpha()
        
        # Simply stretch to fill the entire window dimensions
        return pygame.transform.smoothscale(surface, (target_width, target_height))
    
    def rescale_all_assets(self):
        """Rescale all assets to current window size"""
        window_width, window_height = self.screen.get_size()
        
        self.assets = {}
        for name, original_surface in self.original_assets.items():
            self.assets[name] = self.scale_surface_to_fit(original_surface, window_width, window_height)
    
    def load_config(self, config_data):
        """Parse config and return ordered list of products"""
        try:
            config = yaml.safe_load(config_data)
            return config
        except Exception as e:
            print(f"Error parsing config: {e}")
            return []
    
    def load_assets_from_zip(self, zip_data):
        """Load assets from received zip file (in memory)"""
        global HEADEND_ID
        try:
            zip_buffer = io.BytesIO(zip_data)
            with zipfile.ZipFile(zip_buffer, 'r') as zf:
                self.original_assets = {}
                self.gif_data = {}
                config_data = None
                manifest = None
                urgent_files = []
                all_files = zf.namelist()
                
                # First, get config
                if "config.yaml" in all_files:
                    config_data = zf.read("config.yaml").decode('utf-8')
                    if not os.path.exists(CONFIG_FILE):
                        # Save config locally
                        with open(CONFIG_FILE, "w", encoding="utf-8") as handle:
                            handle.write(config_data)

                if "upgrading.png" in all_files:
                    if not os.path.exists(UPGRADING_IMAGE):
                        upgrading_data = zf.read("upgrading.png")
                        with open(UPGRADING_IMAGE, "wb") as handle:
                            handle.write(upgrading_data)

                if "manifest.json" in all_files:
                    try:
                        manifest = json.loads(zf.read("manifest.json").decode('utf-8'))
                    except Exception as manifest_error:
                        print(f"Error parsing manifest: {manifest_error}")
                        manifest = None
                
                # Load all image/gif files (keep originals)

                for filename in all_files:
                    pure_name = Path(filename).name

                    if pure_name.lower().startswith("urgent") and (
                        filename.lower().endswith(".png") or 
                        filename.lower().endswith(".gif")
                    ):
                        urgent_files.append(pure_name)
                    
                    if filename.lower().endswith(".png"):
                        img_data = zf.read(filename)
                        img_buffer = io.BytesIO(img_data)
                        surface = pygame.image.load(img_buffer)
                        self.original_assets[pure_name] = surface
                    
                    elif filename.lower().endswith(".apng"):
                        img_data = zf.read(filename)
                        frames, durations = self.load_gif_frames(img_data)
                        
                        if frames and len(frames) > 0:
                            # Store first frame as the original asset
                            self.original_assets[pure_name] = frames[0]
                            # Store GIF animation data
                            self.gif_data[pure_name] = {
                                'original_frames': frames,
                                'frames': frames,  # Will be replaced with scaled versions
                                'durations': durations,
                                'current_frame': 0,
                                'last_frame_time': time.time()
                            }
                        else:
                            print(f"Could not load GIF: {filename}")
                
                # Build display order and get durations
                self.display_order = []
                self.product_durations = {}
                self.asset_to_product = {}
                
                # Parse config
                if config_data:
                    ordered_products = self.load_config(config_data)
                    #print(ordered_products)
                    
                    # Use manifest if available for durations and files
                    duration_dict = (manifest or {}).get("duration") or ordered_products.get("duration", {})
                    for product, duration in duration_dict.items():
                        self.product_durations[product] = duration

                    files_mapping = (manifest or {}).get("files", {})

                    # Add urgent files first
                    for urgent in urgent_files:
                        if urgent in self.original_assets:
                            self.display_order.append(urgent)
                            self.asset_to_product[urgent] = "urgent"

                    order_dict = ordered_products.get("order", {})
                    sorted_products = sorted(order_dict, key=order_dict.get)

                    for product in sorted_products:
                        for asset in self.original_assets:
                            if product == "radar" and asset.startswith("radar.") and asset.split(".")[-1] in ("gif", "apng"):
                                self.display_order.append(asset)
                                self.asset_to_product[asset] = product

                            elif asset.startswith(f"xl_{product}") and asset.endswith(".png"):
                                self.display_order.append(asset)
                                self.asset_to_product[asset] = product


                    remote_headend = (manifest or {}).get("headend_id")
                    if remote_headend and remote_headend != HEADEND_ID:
                        print(f"Warning: received package for headend {remote_headend}, expected {HEADEND_ID}")
                
                # Scale all assets to current window size
                self.rescale_all_assets()
                
                print(f"Loaded {len(self.original_assets)} assets")
                print(f"Display order: {self.display_order}")
                print(f"Product durations: {self.product_durations}")
                
                # Reset to start of cycle
                self.current_index = 0
                self.last_switch_time = time.time()
                
        except Exception as e:
            print(f"Error loading assets from zip: {e}")
            import traceback
            traceback.print_exc()
    
    def get_current_duration(self):
        """Get duration for current asset based on product"""
        if not self.display_order or self.current_index >= len(self.display_order):
            return self.display_duration
        
        current_asset = self.display_order[self.current_index]
        
        # Find which product this asset belongs to
        product_name = self.asset_to_product.get(current_asset)
        if product_name:
            return self.product_durations.get(product_name, self.display_duration)

        return self.display_duration
    
    def update(self):
        """Update display logic"""
        current_time = time.time()
        
        # Get current asset duration
        current_duration = self.get_current_duration()
        
        # Switch to next asset after duration
        if current_time - self.last_switch_time > current_duration:
            if self.display_order:
                self.current_index = (self.current_index + 1) % len(self.display_order)
                # Reset GIF animation when switching to a new asset
                if self.display_order[self.current_index] in self.gif_data:
                    self.gif_data[self.display_order[self.current_index]]['current_frame'] = 0
                    self.gif_data[self.display_order[self.current_index]]['last_frame_time'] = current_time
            self.last_switch_time = current_time
        
        # Update GIF animation if current asset is a GIF
        if self.display_order and self.current_index < len(self.display_order):
            current_asset = self.display_order[self.current_index]
            if current_asset in self.gif_data:
                gif_info = self.gif_data[current_asset]
                frame_duration = gif_info['durations'][gif_info['current_frame']]
                
                if current_time - gif_info['last_frame_time'] > frame_duration:
                    gif_info['current_frame'] = (gif_info['current_frame'] + 1) % len(gif_info['frames'])
                    gif_info['last_frame_time'] = current_time
        
        # Update music player (check if track finished)
        self.music_player.update()
    
    def draw(self):
        """Draw current asset stretched to fill window"""
        window_width, window_height = self.screen.get_size()
        self.screen.fill((0, 0, 0))
        
        if self.display_order and len(self.display_order) > 0:
            current_asset_name = self.display_order[self.current_index]
            
            # Check if it's a GIF
            if current_asset_name in self.gif_data:
                gif_info = self.gif_data[current_asset_name]
                surface = gif_info['frames'][gif_info['current_frame']]
                self.screen.blit(surface, (0, 0))
            elif current_asset_name in self.assets:
                surface = self.assets[current_asset_name]
                # Stretch to fill entire window
                self.screen.blit(surface, (0, 0))
        elif self.upgrading_img_original:
            # Show upgrading image if no assets available
            upgrading_scaled = self.scale_surface_to_fit(self.upgrading_img_original, window_width, window_height)
            if upgrading_scaled:
                self.screen.blit(upgrading_scaled, (0, 0))
        
        pygame.display.flip()
    
    def run(self):
        """Main display loop"""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                elif event.type == pygame.VIDEORESIZE:
                    # Window was resized, rescale all assets
                    self.screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                    self.rescale_all_assets()
            
            self.update()
            self.draw()
            self.clock.tick(60)
        
        self.music_player.stop()
        pygame.quit()

# Global display instance
display = None

def on_connect(client, userdata, flags, rc, properties=None):
    print("Connected with result code:", rc)
    topics = [
        (product_topic(HEADEND_ID), 1),
        (status_topic(HEADEND_ID), 0),
    ]
    for topic, qos in topics:
        client.subscribe(topic, qos=qos)
        print(f"Subscribed to {topic}")

def on_message(client, userdata, msg):
    global display
    print(f"Message received on topic: {msg.topic}")
    
    # Check for zip file signature (PK\x03\x04)
    if msg.topic == product_topic(HEADEND_ID) and msg.payload[:4] == b"PK\x03\x04":
        print("Received ZIP file, loading assets...")
        if display:
            display.load_assets_from_zip(msg.payload)
    elif msg.topic == status_topic(HEADEND_ID):
        try:
            status_payload = json.loads(msg.payload.decode("utf-8"))
            print(f"Status update: {status_payload}")
        except Exception:
            print(f"Status message: {msg.payload}")
    else:
        print("Received message is not a ZIP file")

def create_upload_zip():
    """Create a zip file containing upload folder contents and config.yaml"""
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        # Add config.yaml
        if os.path.exists(CONFIG_FILE):
            zf.write(CONFIG_FILE, "config.yaml")
        
        # Add all files from upload directory
        if os.path.exists(UPLOAD_DIR):
            for root, dirs, files in os.walk(UPLOAD_DIR):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, UPLOAD_DIR)
                    zf.write(file_path, arcname)
    
    return zip_buffer.getvalue()

def send_upload_zip(client):
    """Send upload folder and config as zip to server"""
    try:
        zip_data = create_upload_zip()
        topic = publish_topic(HEADEND_ID)
        client.publish(topic, payload=zip_data, qos=1)
        print(f"Sent upload package to topic {topic}")
    except Exception as e:
        print(f"Error creating/sending upload zip: {e}")

def main():
    global display
    
    print(f"Using headend id {HEADEND_ID}")

    # Initialize display
    display = WeatherDisplay()
    
    # Create MQTT client
    # Use WebSockets transport to match the server (cloudflared terminates TLS on 443)
    # Use modern callback API to silence deprecation warning and WebSockets transport for Cloudflare tunnel
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, transport="websockets")
    # WebSocket path is configurable (defaults to /mqtt for tunnels/reverse proxies)
    client.ws_set_options(path=MQTT_WS_PATH)
    client.tls_set()
    if USERNAME or PASSWORD:
        client.username_pw_set(username=USERNAME or "", password=PASSWORD or None)
    elif BROKER_PORT == 443:
        # Cloudflare provides a public cert; use default CA bundle
        client.tls_set()
        client.tls_insecure_set(False)
    client.on_connect = on_connect
    client.on_message = on_message
    
    # Connect
    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    client.loop_start()
    
    # Give time to connect, then send initial upload
    time.sleep(1)
    send_upload_zip(client)
    
    # Run display (blocking)
    try:
        display.run()
    except KeyboardInterrupt:
        print("Shutting down...")
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()
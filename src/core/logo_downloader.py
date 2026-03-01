"""
Auto-download missing logos for Custom() nodes in diagrams using web search.
"""

import re
import requests
from pathlib import Path
from PIL import Image
from io import BytesIO


def search_logo_url(name: str) -> str:
    """Search for a logo URL using DuckDuckGo image search.
    
    Returns the first high-quality image URL, or None if not found.
    """
    try:
        # DuckDuckGo instant answer API (no auth required)
        search_query = f"{name} logo official png"
        api_url = f"https://api.duckduckgo.com/?q={search_query}&format=json&no_html=1"
        
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Try to get image from Icon or Image field
        if data.get("Image"):
            return data["Image"]
        
        # Fallback: construct a likely logo URL from the official website
        # This is a heuristic for common patterns
        fallback_urls = [
            f"https://{name.lower()}.io/img/logo.png",
            f"https://{name.lower()}.com/logo.png",
            f"https://{name.lower()}.org/logo.png",
            f"https://raw.githubusercontent.com/{name.lower()}/{name.lower()}/main/logo.png",
        ]
        
        for url in fallback_urls:
            try:
                head = requests.head(url, timeout=5)
                if head.status_code == 200:
                    return url
            except:
                continue
        
        return None
        
    except Exception as e:
        print(f"   ⚠️  Logo search failed for '{name}': {e}")
        return None


def download_logo(name: str, output_path: Path) -> bool:
    """Download a logo from the web and save it to the assets directory.
    
    Returns True if successful, False otherwise.
    """
    url = search_logo_url(name)
    
    if not url:
        print(f"   ⚠️  No logo found for '{name}' — using generic Server() instead")
        return False
    
    try:
        print(f"   📥 Downloading {name} logo from {url}...")
        response = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
        
        # Convert to PNG if needed
        img = Image.open(BytesIO(response.content))
        
        # Convert RGBA to RGB if saving as PNG (diagrams lib needs RGB or RGBA)
        if img.mode == 'RGBA':
            # Keep RGBA
            pass
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(output_path, 'PNG')
        print(f"   ✅ Saved {name} logo to {output_path}")
        return True
        
    except Exception as e:
        print(f"   ❌ Failed to download {name} logo: {e}")
        return False


def ensure_logo_exists(logo_path: str, project_root: Path) -> str:
    """Ensure a logo file exists, downloading it if necessary.
    
    Args:
        logo_path: Relative path like "assets/streamlit.png"
        project_root: Absolute path to project root
        
    Returns:
        Absolute path to the logo file, or None if download failed
    """
    abs_path = project_root / logo_path
    
    if abs_path.exists():
        return str(abs_path)
    
    # Extract name from path (e.g., "assets/streamlit.png" → "streamlit")
    name = abs_path.stem
    
    if download_logo(name, abs_path):
        return str(abs_path)
    
    return None

import subprocess
import sys

print("Testing FFmpeg Installation...")
print("=" * 60)

try:
    result = subprocess.run(
        ['ffmpeg', '-version'], 
        capture_output=True, 
        text=True,
        timeout=5
    )
    
    if result.returncode == 0:
        print("✅ FFmpeg is installed!")
        print(result.stdout.split('\n')[0])
    else:
        print("❌ FFmpeg command failed")
        sys.exit(1)
        
except FileNotFoundError:
    print("❌ FFmpeg is NOT installed or not in PATH")
    print("\nInstall FFmpeg:")
    print("1. Download from: https://www.gyan.dev/ffmpeg/builds/")
    print("2. Extract to C:\\ffmpeg")
    print("3. Add C:\\ffmpeg\\bin to System PATH")
    print("4. Restart terminal")
    sys.exit(1)
    
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)

print("\nTesting pydub...")
try:
    from pydub import AudioSegment
    print("✅ pydub is installed")
except ImportError:
    print("❌ pydub not installed")
    print("Run: pip install pydub")
    sys.exit(1)

print("\n" + "=" * 60)
print("All dependencies are ready!")
print("=" * 60)

import sys
import subprocess
import argparse
from pathlib import Path


def check_dependencies():
    import os
    import platform
    
    system = platform.system()
    if system == 'Darwin':
        common_paths = [
            '/opt/homebrew/bin/ffmpeg',
            '/usr/local/bin/ffmpeg',
            '/opt/local/bin/ffmpeg',
        ]
        install_msg = "brew install ffmpeg"
        find_cmd = "which ffmpeg"
    elif system == 'Windows':
        common_paths = [
            r'C:\Program Files\ffmpeg\bin\ffmpeg.exe',
            r'C:\ffmpeg\bin\ffmpeg.exe',
            os.path.expanduser(r'~\ffmpeg\bin\ffmpeg.exe'),
            r'C:\ProgramData\chocolatey\bin\ffmpeg.exe',
        ]
        install_msg = "install ffmpeg"
        find_cmd = "where ffmpeg"
    else: 
        common_paths = [
            '/usr/bin/ffmpeg',
            '/usr/local/bin/ffmpeg',
            '/snap/bin/ffmpeg',
        ]
        install_msg = "install ffmpeg"
        find_cmd = "which ffmpeg"
    
    try:
        subprocess.run(['yt-dlp', '--version'], 
                     capture_output=True, 
                     check=True)
        print(" yt-dlp found")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(" yt-dlp not found")
        print("  run pip install yt-dlp")
        sys.exit(1)
    
    ffmpeg_found = False
    ffmpeg_cmd = 'ffmpeg.exe' if system == 'Windows' else 'ffmpeg'
    
    try:
        subprocess.run([ffmpeg_cmd, '-version'], 
                      capture_output=True, 
                      check=True)
        print(" ffmpeg found in PATH")
        ffmpeg_found = True
    except (subprocess.CalledProcessError, FileNotFoundError):
        for path in common_paths:
            if os.path.exists(path):
                print(f" ffmpeg found at {path}")
                dir_path = os.path.dirname(path)
                if system == 'Windows':
                    os.environ['PATH'] = f"{dir_path};{os.environ['PATH']}"
                else:
                    os.environ['PATH'] = f"{dir_path}:{os.environ['PATH']}"
                ffmpeg_found = True
                break
    
    if not ffmpeg_found:
        print(" ffmpeg not found")
        print("\nSearched locations:")
        for path in common_paths:
            print(f"  {path}")
        print(f"\nto find ffmpeg location, run:")
        print(f"  {find_cmd}")
        print(f"\nif not installed, run:")
        print(f"  {install_msg}")
        sys.exit(1)


def download_video(url, output_path=None, quality='best'):
    if output_path:
        output_template = str(Path(output_path) / '%(title)s.%(ext)s')
    else:
        output_template = '%(title)s.%(ext)s'
    
    cmd = [
        'yt-dlp',
        '-f', f'bestvideo[height<={quality.replace("p", "")}]+bestaudio/best' if quality != 'best' else 'best',
        '--merge-output-format', 'mp4',
        '-o', output_template,
        url
    ]
    
    print(f"downloading video from: {url}")
    print(f"quality: {quality}")
    print(f"output: {output_path or 'current directory'}\n")
    
    try:
        subprocess.run(cmd, check=True)
        print("\n download completed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"\n download failed: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\ndownload cancelled by user.")
        sys.exit(0)


def main():
    parser = argparse.ArgumentParser(
        description='YouTube Video Downloader',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument(
        'url',
        help='video URL'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='output directory',
        default=None
    )
    
    parser.add_argument(
        '-q', '--quality',
        help='quality: best, 1080p, 720p, 480p (default: best)',
        choices=['best', '1080p', '720p', '480p'],
        default='best'
    )
    
    args = parser.parse_args()
    
    check_dependencies()
    
    download_video(args.url, args.output, args.quality)


if __name__ == '__main__':
    main()

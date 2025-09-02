from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn
from rich.console import Console
from pathlib import Path
import imageio_ffmpeg as ffmpeg
import subprocess

def merge(video_file, audio_file, output_file):
  try:
    ffmpeg_exe = ffmpeg.get_ffmpeg_exe()

    cmd = [
      ffmpeg_exe,
      '-i', video_file,
      '-i', audio_file,
      '-c:v', 'copy',
      '-c:a', 'copy',
      '-y',
      output_file
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
      return True
    else:
      return False

  except Exception as e:
    return False

def get_file(url, video_data, session_builder, config):
  total_size = (video_data['video_size'] + video_data['audio_size']) / (1024 * 1024)
  session = session_builder.create_new_session('download')

  session.headers.update({
    'Referer': url,
  })

  download_path = Path(config.download.download_path)

  console = Console()
  with Progress(
    TextColumn("[bold cyan]{task.description}", justify="right"),
    BarColumn(bar_width=None),
    "[progress.percentage]{task.percentage:>3.1f}%",
    "•",
    TextColumn("[green]{task.completed:.1f}/{task.total:.1f} MB"),
    "•",
    TimeRemainingColumn(),
    console=console,
    transient=False,
  ) as progress:
    total_task = progress.add_task(f"{video_data['title'][:20]}", total=total_size)
    try:
      video_file = download_path / f'{video_data['title']}_video.m4s'
      with session.get(video_data['video_url'], stream=True) as response:
        response.raise_for_status()
        with open(video_file, 'wb') as f:
          for chunk in response.iter_content(chunk_size=8192):
            if chunk:
              f.write(chunk)
              progress.update(total_task, advance=(len(chunk)/(1024 * 1024)))

      audio_file = download_path / f'{video_data['title']}_audio.m4s'
      with session.get(video_data['audio_url'], stream=True) as response:
        response.raise_for_status()
        with open(audio_file, 'wb') as f:
          for chunk in response.iter_content(chunk_size=8192):
            if chunk:
              f.write(chunk)
              progress.update(total_task, advance=(len(chunk)/(1024 * 1024)))

      progress.columns = (TextColumn("[bold cyan]{task.description}"),)
      progress.update(total_task, description='Merging files')

      output_file = Path(download_path / f'{video_data['title']}.mp4')
      status = merge(video_file, audio_file, output_file)
      if status:
        progress.update(total_task, description=f"✅ {video_data['title'][:20]} merge completed")
        video_file.unlink()
        audio_file.unlink()
      else:
        progress.columns = (TextColumn("[bold red]{task.description}"),)
        progress.update(total_task, description=f'❌ {video_data["title"][:20]} merge files failed')

    except Exception as e:
      progress.columns = (TextColumn("[bold red]{task.description}"),)
      progress.update(total_task, description=f'❌ {video_data["title"][:20]} download failed!')
      print('download err:', e)
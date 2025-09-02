from json import load
import yaml
from pathlib import Path
import shutil
import sys

from .models import Config, AppConfig, DownloadConfig, VideoConfig, AudioConfig, LoginConfig

def load_config() -> Config:
  config_path = Path.home() / '.epic-bili-downloader' / 'config.yaml'
  app_config_file = Path(__file__).parent.parent / 'utils' / 'app.yaml'
  # move config file
  if not config_path.exists():
    print(f'config file not found. Automatically move default config to {config_path}, you can change it in {config_path}.')

    # utils.config.yaml
    default_config_file = Path(__file__).parent.parent / 'utils' / 'config.yaml'

    try:
      if not config_path.parent.exists():
        config_path.parent.mkdir(parents=True, exist_ok=True)

      shutil.copy(default_config_file, config_path)
    except Exception as e:
      print(f'Failed to move default config: {e}')
      print('Please move it manually.')

    print('Load default config')
    config_path = default_config_file

  # load config
  with open(config_path, 'r') as f:
    config_data = yaml.safe_load(f)

  with open(app_config_file, 'r') as f:
    app_data = yaml.safe_load(f)

  config_data['app'] = app_data['app']

  # set download path
  # no download_path in config file, use default path
  if not config_data['download']['download_path'].strip():
    default_download_path = Path.home() / 'Downloads'
    if not default_download_path.exists():
      if (Path.home() / '下载').exists():
        default_download_path = Path.home() / '下载'
      else:
        default_download_path = None
    if default_download_path:
      config_data['download']['download_path'] = default_download_path
      print(f'download_path is empty, use default path: {default_download_path}')
    else:
      print('ERR: download_path is empty, use default path failed!')
      print('Please set download_path in config.yaml')
      sys.exit(1)

  # config the existence of download_path
  if not Path(config_data['download']['download_path']).exists():
    print('ERR: download_path is not exists!')
    print('Please set download_path in config.yaml')
    sys.exit(1)

  return Config(
    app=AppConfig(**config_data['app']),
    login=LoginConfig(**config_data['login']),
    download=DownloadConfig(**config_data['download']),
    video=VideoConfig(**config_data['video']),
    audio=AudioConfig(**config_data['audio'])
  )
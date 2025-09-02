import requests
import copy
from pathlib import Path
from rich import progress

from .config_parser import load_config
from .build_headers import HeadersBuilder
from .bili_parser import Bili
from .build_session import SessionBuilder
from .download_file import get_file

def run_cli(url):

  config = load_config()

  session_builder = SessionBuilder(config)

  if url.startswith('BV'):
    url = f'https://www.bilibili.com/video/{url}'

  bili = Bili(url, config, session_builder.session)

  if bili.is_success:
    video_data = bili.video_data

    get_file(url, video_data, session_builder, config)

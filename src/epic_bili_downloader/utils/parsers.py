import argparse

from .actions import VerboseAction

def create_parser(mode):
  if mode == 'webui':
    parser = argparse.ArgumentParser(
      prog='epic-bilidown',
      description='Epic Bili Downloader - B站视频下载工具'
    )

    parser.add_argument('webui', help='Launch WEB page')
    parser.add_argument('--port', type=int, default=12345, help='Port number')
    parser.add_argument('--host', type=str, default='127.0.0.1', help='Host address')
    parser.add_argument('--verbose', action=VerboseAction, help='verbose mode')
    parser.add_argument('--version', '-v', action='version', version='Epic Bili Downloader 0.1.0')
    return parser

  elif mode == 'cli':
    parser = argparse.ArgumentParser(
      prog='epic-bilidown',
      description='Epic Bili Downloader - B站视频下载工具'
    )

    parser.add_argument('url', nargs='?', help='[video url] or [BVid]]')
    parser.add_argument('-o', '--output', default='./downloads', help='output folder')
    parser.add_argument('-q', '--quality', type=int, default=1080, help='video quality')
    parser.add_argument('--verbose', action=VerboseAction, help='verbose mode')
    parser.add_argument('--version', '-v', action='version', version='Epic Bili Downloader 0.1.0')
    return parser

  else:
    raise ValueError(f'Invalid mode: {mode}')
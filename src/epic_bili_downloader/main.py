import sys

from .core.cli import run_cli
from .core.webui import run_webui

def main():

  if len(sys.argv) == 1:
    print('Uasge: ebd url')
    print('Forexample: ebd https://www.bilibili.com/video/BV12345678')
    print('Or: ebd BV12345678')
  elif len(sys.argv) >= 2 and sys.argv[1] == 'webui':
    run_webui()
  else:
    run_cli(url=sys.argv[1])

if __name__ == "__main__":
  main()
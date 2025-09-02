import argparse
from .system import detect_os

class VerboseAction(argparse.Action):
  def __init__(self, option_strings, dest, **kwargs):
    super().__init__(option_strings, dest, nargs=0, **kwargs)

  def __call__(self, parser, namespace, values, option_string=None):
    print(f'🖥️ Os Type: {detect_os().value}')
    setattr(namespace, self.dest, True)
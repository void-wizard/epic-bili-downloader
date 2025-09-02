import platform
from enum import Enum

class OSType(Enum):
  """操作系统枚举类型"""
  WINDOWS = 'windows'
  MACOS = 'macos'
  LINUX = 'linux'
  UNKNOWN = 'unknown'

def detect_os() -> OSType:
  """获取操作系统类型"""

  system = platform.system().lower()
  if 'windows' in system:
    return OSType.WINDOWS
  elif 'darwin' in system:
    return OSType.MACOS
  elif 'linux' in system:
    return OSType.LINUX
  else:
    return OSType.UNKNOWN

from pathlib import Path
from typing import Optional

def load_cookie() -> Optional[str]:
  cookie_file = Path.home() / '.epic-bili-downloader' / 'cookie.txt'

  if cookie_file.exists():
    with open(cookie_file, 'r', encoding='utf-8') as f:
      return f.read().strip()
  else:
    print(f'WARNING: cookie file not found. You can put the cookie info in {cookie_file}')
    return None
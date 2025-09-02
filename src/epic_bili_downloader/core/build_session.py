from hmac import new
import requests
import time
import qrcode
from pathlib import Path
from http.cookiejar import LWPCookieJar
import shutil
import matplotlib
matplotlib.rcParams['toolbar'] = 'None'
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

from .build_headers import HeadersBuilder
class SessionBuilder:
  def __init__(self, config):
    self._config = config
    self.session = requests.Session()
    self.headers_builder = HeadersBuilder()
    self.headers = self.headers_builder.headers['login']

    self._init_cookies()

    if self._config.login.auto_login:
      self._auto_login()

  def _auto_login(self):
    # check login status
    login_status = self._check_login()
    if not login_status:
      self._login()

  def _check_login(self):
    # check login status
    nav_url = 'https://api.bilibili.com/x/web-interface/nav'
    self.session_update('check')

    try:
      response = self.session.get(nav_url, timeout=10)

      if response.json().get('data', {}).get('isLogin'):
        return True
      else:
        return False
    except Exception as _:
      pass
    return False

  def _login(self):
    # login
    # QR-code-based login
    self.session.cookies.clear()
    self.session_update('login')
    qrcode_url = 'https://passport.bilibili.com/x/passport-login/web/qrcode/generate'

    res = self.session.get(qrcode_url)
    print(res.text)
    res =res.json()

    if res['code'] != 0:
      raise Exception('获取二维失败，res:', res.get('message'))

    qrcode_url, qrcode_key = res['data']['url'], res['data']['qrcode_key']

    # save & display the qrcode
    qr=qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(qrcode_url)

    qr.make(fit=True)
    img=qr.make_image(fill_color='black', back_color='white')
    img_path = Path.home() / '.epic-bili-downloader' / 'bili_qrcode.png'
    img.save(str(img_path))

    # show qrcode
    fig ,ax = plt.subplots()
    fig.canvas.toolbar_visible = False
    ax.axis('off')
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)

    img = mpimg.imread(img_path)
    ax.imshow(img, cmap='gray')

    plt.show(block=False)
    plt.pause(0.1)


    # check login status with qrcode_key
    check_url = 'https://passport.bilibili.com/x/passport-login/web/qrcode/poll'
    params = {'qrcode_key': qrcode_key}
    for _ in range(10):
      res = self.session.get(check_url, params=params).json()
      code = res['data']['code']

      if code == 0:
        print('success.')
        print(self.session.cookies)
        self._save_cookies()
        return True
      elif code == 86038:
        print('二维码失效')
        return False
      elif code == 86090:
        plt.close('all')
        print('等待确认')
      elif code == 86101:
        print('二维码未扫描')
      else:
        print('unkonw code:', str(code))

      time.sleep(3)
    plt.close('all')

  def session_update(self, purpose):
    self.session.headers = self.headers_builder.headers[purpose]

  def _save_cookies(self):
    try:
      self.session.cookies.save(ignore_discard=True, ignore_expires=True)
    except Exception as e:
      print(f'Failed to save cookies: {e}')

  def _init_cookies(self):
    self._cookies_file = Path.home() / '.epic-bili-downloader' / 'bili_cookies.txt'
    try:
      if not self._cookies_file.exists():
        default_cookies_file = Path(__file__).parent.parent / 'utils' / 'bili_cookies.txt'
        shutil.copy(default_cookies_file, self._cookies_file)

      self.session.cookies = LWPCookieJar(str(self._cookies_file))
      self.session.cookies.load(ignore_discard=True, ignore_expires=True)
    except Exception as e:
      print(f'Failed to load cookies: {e}')

  def create_new_session(self, purpose='download'):
    self.session_update(purpose)
    new_session = requests.Session()
    new_session.headers.update(self.session.headers.copy())
    for cookie in self.session.cookies:
      new_session.cookies.set(cookie.name, cookie.value)

    return new_session
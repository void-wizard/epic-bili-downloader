import json
import re
from typing import Dict

from .models import video_stream, audio_stream, VideoData
from ..utils import VIDEO_QUALITY_MAP, VIDEO_CODEC_MAP, AUDIO_QUALITY_MAP, AUDIO_CODEC_MAP

class Bili:
  def __init__(self, url: str, config, session, retry_count:int=3, timeout: int=6):
    self.url = url
    self.config = config
    self.session = session
    self.retry_count = retry_count
    self.timeout = timeout

    self.html_text = self._get_text()
    self.video_data = self._video_parser()
    self.is_success = self.video_data is not None

    # self._close()

  def _get(self):
    # get response
    for attemp in range(self.retry_count):
      try:
        response = self.session.get(
          url = self.url,
          timeout = self.timeout,
          allow_redirects = True
        )

        if response.status_code == 200:
          return response
        else:
          print(f'ERR: get response failed, status code: {response.status_code}')

      except Exception as e:
        print(f'ERR: get response failed: {e}')

    return None

  def _get_text(self):
    # extract text from response
    response = self._get()
    if response.status_code == 200:
      html_text = response.text
      return html_text
    else:
      return None

  def _video_parser(self):
    # extract video & audio info
    # all qualities
    state_pattern = r'window\.__INITIAL_STATE__\s*=\s*({.*?});'
    playinfo_pattern = r'window\.__playinfo__\s*=\s*({.*?})</script>'

    state_match = re.search(state_pattern, self.html_text, re.DOTALL)
    playinfo_match = re.search(playinfo_pattern, self.html_text, re.DOTALL)

    if state_match and playinfo_match:
      state = json.loads(state_match.group(1))
      playinfo = json.loads(playinfo_match.group(1))

    # get all videos info
    video_streams = []
    for stream in playinfo['data']['dash']['video']:
      vs = video_stream(
        quality_id = stream['id'],
        baseurl=stream['baseUrl'],
        bandwidth=stream['bandwidth'],
        codec=stream['codecs'],
        file_size=stream.get('size', 0),
        width=stream.get('width', 0),
        height=stream.get('height', 0),
        frame_rate=stream.get('frameRate', '0')
      )
      if vs.file_size == 0:
        vs.file_size = self._get_size_from_url(vs.baseurl)
      video_streams.append(vs)

    # get all audios info
    audio_streams = []
    for stream in playinfo['data']['dash']['audio']:
      aus = audio_stream(
        quality_id=stream['id'],
        baseurl=stream['baseUrl'],
        bandwidth=stream['bandwidth'],
        codec=stream['codecs'],
        file_size=stream.get('size', 0)
      )
      if aus.file_size == 0:
        aus.file_size = self._get_size_from_url(aus.baseurl)
      audio_streams.append(aus)

    video_data = state['videoData']

    # sort by quality
    video_streams = sorted(video_streams, key=lambda x: x.quality_id, reverse=True)
    audio_streams = sorted(audio_streams, key=lambda x: x.quality_id, reverse=True)

    video_url, audio_url, video_size, audio_size, video_quality, audio_quality = self._select_quality(video_streams, audio_streams)

    return {
      'title': video_data['title'],
      'bvid': str(video_data['bvid']),
      'aid': str(video_data['aid']),
      'duration': video_data['duration'],
      'pic': video_data['pic'],
      'video_url': video_url,
      'audio_url': audio_url,
      'video_size': video_size,
      'audio_size': audio_size,
      'video_quality': video_quality,
      'audio_quality': audio_quality
    }

  def _close(self):
    self.session.close()

  def _get_size_from_url(self, baseurl):
    # extract file size from Content-Range
    size = 0

    try:
      response = self.session.get(
          baseurl,
          timeout=3,
          allow_redirects=True,
          headers={
            'Range': 'bytes=0-0',
            'Referer': 'https://www.bilibili.com/',
            'User-Agent': self.session.headers.get('User-Agent', ''),
          }
      )

      content_range = response.headers.get('Content-Range', '')

      if content_range and '/' in content_range:
        size = int(content_range.split('/')[-1])

    except Exception as _:
      pass

    return size

  def _select_quality(self, video_streams, audio_streams):
    target_quality_video = self.config.video.quality
    target_codec_video = self.config.video.codec

    target_quality_audio = self.config.audio.quality
    target_codec_audio = self.config.audio.codec

    target_video_id = VIDEO_QUALITY_MAP.get(target_quality_video, 0)
    target_video_codec = VIDEO_CODEC_MAP.get(target_codec_video.lower(), '')
    target_audio_id = AUDIO_QUALITY_MAP.get(target_quality_audio, 0)
    target_audio_codec = AUDIO_CODEC_MAP.get(target_codec_audio.lower(), '')

    video_url = None
    audio_url = None

    video_size = 0
    audio_size = 0

    # extract video & audio url
    for item in video_streams:
      if (item.quality_id == target_video_id) and (item.codec.startswith(target_video_codec)):
        video_url = item.baseurl
        video_size = item.file_size
        video_quality = item.quality_id

    for item in audio_streams:
      if (item.quality_id == target_audio_id) and (item.codec.startswith(target_audio_codec)):
        audio_url = item.baseurl
        audio_size = item.file_size
        audio_quality = item.quality_id

    if video_url is None:
      video_url = video_streams[0].baseurl
      video_size = video_streams[0].file_size
      video_quality = video_streams[0].quality_id

    if audio_url is None:
      audio_url = audio_streams[0].baseurl
      audio_size = audio_streams[0].file_size
      audio_quality = audio_streams[0].quality_id

    return video_url, audio_url, video_size, audio_size, video_quality, audio_quality

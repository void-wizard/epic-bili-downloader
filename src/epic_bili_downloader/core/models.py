from dataclasses import dataclass
from typing import List

@dataclass
class AppConfig:
  name: str
  version: str

@dataclass
class DownloadConfig:
  download_path: str

@dataclass
class VideoConfig:
  codec: str
  quality: str

@dataclass
class AudioConfig:
  codec: str
  quality: str

@dataclass
class LoginConfig:
  auto_login: bool

@dataclass
class Config:
  app: AppConfig
  login: LoginConfig
  download: DownloadConfig
  video: VideoConfig
  audio: AudioConfig

@dataclass
class video_stream:
  quality_id: int
  baseurl: str
  bandwidth: int
  codec: str
  file_size: int
  width: int
  height: int
  frame_rate: str

@dataclass
class audio_stream:
  quality_id: int
  baseurl: str
  bandwidth: int
  codec: str
  file_size: int

@dataclass
class VideoData:
  title: str
  bvid: str
  aid: str
  duration: int
  pic: str
  video: List[video_stream]
  audio: List[audio_stream]
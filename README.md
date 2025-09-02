# Epic Bili Downloader

> A tool to download bilibili videos.
>
> Test Video: ebd BV1CAY9zdECN

## 1. Usage:

### 1.1 Configuring EBD

```shell
# This is the default config.yaml:

# ***********************************************************************************
# ** Move the config.yaml file to the directory: ~/.epic-bili-downloader           **
# ** If no configuration file is found in ~/.epic-bili-downloader,                 **
# ** EBD will automatically generate a default config file with the content below. **
# ***********************************************************************************
login:
  auto_login: true

download:
  download_path: ""

video:
  codec: "h264"
  quality: "1080"

audio:
  codec: "aac"
  quality: "128k"
```

### 1.2 Download video by EBD

```shell
# a. use bvid to download video:
ebd BV1234567890

# b. use url link to download video:
ebd https://www.bilibili.com/video/BV1234567890
```

## 2. Additional Notes

>- If `auto_login` is set to `True`, EBD will enable QR-code-based login and automatically save cookies.
>- If the specified video or audio quality is unavailable, EBD will automatically retrieve the highest available quality for both video and audio.

## 3. ToDo List:

- [ ] Add support for downloading multi-episode videos.
- [ ] Add support for downloading video playlists.
- [ ] Add support for downloading favorite collections.
- [ ] Implement multi-threaded downloading functionality.
- [ ] Improve the aesthetics of output messages.
- [ ] Introduce testing functionality.
- [ ] Add an automatic configuration command.
- [ ] Provide additional configurable options (partially implemented, not yet exposed).
- [ ] Enable execution logging.
- [ ] Develop a WebUI-based downloading interface (long-term plan).